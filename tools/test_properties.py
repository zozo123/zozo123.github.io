#!/usr/bin/env python3
"""Formal property, cross-language parity, determinism, and regression tests."""
from __future__ import annotations

import ast
import hashlib
import html as html_mod
import json
import math
import os
import random
import re
import subprocess
import sys
import unittest
import xml.etree.ElementTree as ET
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import tools.build_articles as build_articles
import tools.build_index as build_index

ALL_PHASES = {"gas", "liquid", "critical", "glass", "jammed", "crystal"}
MODE_FOR_PHASE = {"gas": "measure", "liquid": "anneal", "critical": "measure", "crystal": "verify", "glass": "perturb", "jammed": "drain"}


def py_eval_annealing(obs: dict) -> dict:
    de = 8.0 * obs["blockers"] + 3.0 * obs["majors"] + 0.75 * obs["minors"] + 0.10 * obs["nits"] + (0.0 if obs["testsGreen"] else 8.0)
    sp = min(1.0, 0.65 * min(obs["changedFiles"] / 20.0, 1.0) + 0.35 * min(obs["riskyFiles"] / 6.0, 1.0))
    temp = min(1.0, de / (de + 5.0) + 0.25 * sp)
    beta = min(20.0, 1.0 / max(temp, 0.05))
    order = max(0.0, 1.0 - temp)
    df = max(0.05, min(1.0, ((1.0 if obs["testsGreen"] else 0.0) + obs["laneCoverage"] + 1.0 / (1.0 + de)) / 3.0))
    barrier = ((sp + 0.05) ** 3) / (df ** 2)
    crossing = math.exp(-barrier / max(temp, 0.05))
    act = obs["blockers"] + obs["majors"]
    crys = obs["testsGreen"] and obs["laneCoverage"] >= 1.0 and act == 0
    if obs["exhausted"] and not obs["testsGreen"]:
        phase = "jammed"
    elif obs["blockers"] > 0 or not obs["testsGreen"]:
        phase = "critical"
    elif obs["stagnated"] and act > 0:
        phase = "glass"
    elif crys:
        phase = "crystal"
    elif act > 0:
        phase = "liquid"
    else:
        phase = "gas"
    return {
        "defectEnergy": round(de, 6), "surfacePenalty": round(sp, 6), "temperature": round(temp, 6),
        "beta": round(beta, 6), "order": round(order, 6), "drivingForce": round(df, 6),
        "barrier": round(barrier, 6), "crossing": round(crossing, 6),
        "phase": phase, "mode": MODE_FOR_PHASE[phase], "crystallized": crys, "authority": "search-only",
    }


def _run_node(expr: str, payload: object = None) -> object:
    mod_path = str(ROOT / "js" / "observatory.js")
    script = f"const mod = require({json.dumps(mod_path)}); const inp = JSON.parse(require('fs').readFileSync(0,'utf8')); {expr}"
    out = subprocess.check_output(["node", "-e", script], input=json.dumps(payload), text=True)
    return json.loads(out)


class HtmlCollect(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.refs: list[tuple[str, str, str]] = []
        self.ids: set[str] = set()
        self.meta_og_image: list[str] = []
        self.in_title = False
        self.titles: list[str] = []
        self._buf: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        d = {k: (v or "") for k, v in attrs}
        if "id" in d:
            self.ids.add(d["id"])
        for k in ("href", "src", "srcset"):
            if k in d:
                for part in (d[k].split(",") if k == "srcset" else [d[k]]):
                    url = part.strip().split()[0]
                    if url:
                        self.refs.append((tag, k, url))
        if tag == "meta" and d.get("property") == "og:image":
            self.meta_og_image.append(d.get("content", ""))
        if tag == "title":
            self.in_title = True
            self._buf = []

    def handle_data(self, data: str) -> None:
        if self.in_title:
            self._buf.append(data)

    def handle_endtag(self, tag: str) -> None:
        if tag == "title" and self.in_title:
            self.titles.append(html_mod.unescape("".join(self._buf)))
            self.in_title = False


class PropertySuite(unittest.TestCase):
    def test_cross_language_annealing_and_upstream_parity(self) -> None:
        cases = [
            {"round": 0, "changedFiles": cf, "riskyFiles": rf, "blockers": b, "majors": m, "minors": mi, "nits": 2, "testsGreen": tg, "laneCoverage": lc, "stagnated": st, "exhausted": ex}
            for b in (0, 1, 5) for m in (0, 1, 8) for mi in (0, 10) for cf in (0, 1, 20, 25)
            for rf in (0, 6, 8) for tg in (False, True) for lc in (0.0, 2 / 3, 1.0)
            for st in (False, True) for ex in (False, True)
            if (b, m) in ((0, 0), (1, 0), (0, 1), (5, 8))
        ]
        rng = random.Random(20261128)
        for _ in range(500):
            cases.append({
                "round": rng.randint(0, 4), "changedFiles": rng.randint(0, 30), "riskyFiles": rng.randint(0, 10),
                "blockers": rng.randint(0, 6), "majors": rng.randint(0, 10), "minors": rng.randint(0, 12),
                "nits": rng.randint(0, 6), "testsGreen": rng.choice([False, True]),
                "laneCoverage": rng.choice([0.0, 1 / 3, 2 / 3, 1.0]),
                "stagnated": rng.choice([False, True]), "exhausted": rng.choice([False, True]),
            })
        js_res = _run_node("console.log(JSON.stringify(inp.map(mod.evaluateAnnealing)))", cases)

        upstream_eval = None
        upstream_src = ROOT.parent / "ariflow-swfactory" / "src"
        if upstream_src.exists():
            sys.path.insert(0, str(upstream_src))
            from swfactory.liquid_annealing import AnnealingObservation, evaluate as up_eval
            upstream_eval = (AnnealingObservation, up_eval)

        phases_seen = set()
        for c, j in zip(cases, js_res):
            ref = py_eval_annealing(c)
            phases_seen.add(j["phase"])
            self.assertEqual((j["phase"], j["mode"], j["crystallized"], j["authority"]),
                             (ref["phase"], ref["mode"], ref["crystallized"], "search-only"))
            for k in ("defectEnergy", "surfacePenalty", "temperature", "beta", "order", "drivingForce", "barrier", "crossing"):
                self.assertAlmostEqual(round(j[k], 6), ref[k], places=5)
                if k == "temperature":
                    self.assertTrue(0.0 <= j[k] <= 1.0)
                if k == "beta":
                    self.assertTrue(1.0 <= j[k] <= 20.0)
                if k == "order":
                    self.assertAlmostEqual(j[k], max(0.0, 1.0 - j["temperature"]), places=9)
            if upstream_eval is not None:
                ObsCls, eval_fn = upstream_eval
                up = eval_fn(ObsCls(
                    round=c["round"], changed_files=c["changedFiles"], risky_files=c["riskyFiles"],
                    blockers=c["blockers"], majors=c["majors"], minors=c["minors"], nits=c["nits"],
                    tests_green=c["testsGreen"], lane_coverage=c["laneCoverage"], stagnated=c["stagnated"], exhausted=c["exhausted"],
                ))
                self.assertEqual((j["phase"], j["mode"], j["crystallized"]), (up.phase, str(up.control_mode), up.crystallized))
                self.assertAlmostEqual(round(j["crossing"], 6), up.crossing_probability, places=6)
        self.assertEqual(phases_seen, ALL_PHASES)

    def test_annealing_presets_reach_all_six_phases_and_monotonicity(self) -> None:
        presets = _run_node("console.log(JSON.stringify(Object.values(mod.PRESETS).map(p => mod.evaluateAnnealing({...p, nits: 2}))))", {})
        self.assertEqual({p["phase"] for p in presets}, ALL_PHASES)

        rng = random.Random(991)
        pairs = []
        for _ in range(200):
            base = {"changedFiles": rng.randint(1, 20), "riskyFiles": rng.randint(0, 6), "blockers": rng.randint(0, 4), "majors": rng.randint(0, 6), "minors": rng.randint(0, 8), "nits": 2, "testsGreen": rng.choice([True, False]), "laneCoverage": 1.0, "stagnated": False, "exhausted": False}
            worse_def = {**base, "blockers": base["blockers"] + 1}
            wider_surf = {**base, "changedFiles": base["changedFiles"] + 5, "riskyFiles": base["riskyFiles"] + 2}
            pairs.append((base, worse_def, wider_surf))
        out = _run_node("console.log(JSON.stringify(inp.map(([a,b,c]) => [mod.evaluateAnnealing(a), mod.evaluateAnnealing(b), mod.evaluateAnnealing(c)])))", pairs)
        for a, b, c in out:
            self.assertGreaterEqual(b["defectEnergy"], a["defectEnergy"])
            self.assertGreaterEqual(b["temperature"], a["temperature"])
            self.assertGreaterEqual(c["surfacePenalty"], a["surfacePenalty"])
            self.assertGreaterEqual(c["barrier"], a["barrier"])
            self.assertLessEqual(c["crossing"], a["crossing"])

    def test_equicorrelation_proofs(self) -> None:
        samples = [(k, rho, p) for k in (1, 2, 4, 8, 16) for rho in (0.0, 0.25, 0.5, 0.7, 0.95) for p in (0.05, 0.35, 0.85)]
        out = _run_node("console.log(JSON.stringify(inp.map(([k,r,p]) => ({k,r,p, res: mod.equicorrelation(k, r, p), hi: mod.equicorrelation(k, Math.min(0.99, r + 0.04), p)}))))", samples)
        for row in out:
            r = row["res"]
            self.assertTrue(1.0 <= r["effectiveK"] <= row["k"] + 1e-12)
            if row["r"] == 0.0:
                self.assertAlmostEqual(r["effectiveK"], row["k"], places=9)
            if row["k"] == 1:
                self.assertAlmostEqual(r["effectiveK"], 1.0, places=9)
            self.assertGreaterEqual(r["naivePass"] + 1e-12, r["decorrelatedPass"])
            if row["k"] > 1:
                self.assertLess(row["hi"]["effectiveK"], r["effectiveK"])

    def test_ast_clock_purity_and_determinism(self) -> None:
        forbidden = {"now", "today", "time", "monotonic", "perf_counter", "random", "randint", "urandom"}
        for py in (ROOT / "tools" / "build_index.py", ROOT / "tools" / "build_articles.py"):
            tree = ast.parse(py.read_text("utf-8"))
            for node in ast.walk(tree):
                if isinstance(node, ast.Call):
                    name = node.func.attr if isinstance(node.func, ast.Attribute) else getattr(node.func, "id", "")
                    self.assertNotIn(name, forbidden, f"Non-deterministic call {name} in {py.name}")

        def snap(tz: str) -> dict[str, str]:
            env = {**os.environ, "TZ": tz, "PYTHONDONTWRITEBYTECODE": "1"}
            subprocess.run([sys.executable, "-B", str(ROOT / "tools" / "build_index.py")], cwd=ROOT, env=env, check=True, stdout=subprocess.DEVNULL)
            files = ["index.html", "404.html", "sitemap.xml", "llms.txt", "feed.xml", "robots.txt"] + [f"{a['slug']}/index.html" for a in build_articles.ARTICLES]
            return {f: hashlib.sha256((ROOT / f).read_bytes()).hexdigest() for f in files}

        self.assertEqual(snap("UTC"), snap("America/New_York"))

    def test_html_xml_titles_og_links_and_grid_parity(self) -> None:
        ET.parse(ROOT / "feed.xml")
        ET.parse(ROOT / "sitemap.xml")
        for svg in (ROOT / "assets" / "og").glob("*.svg"):
            ET.parse(svg)
        self.assertIn(build_index.h(build_index.TITLE), (ROOT / "assets" / "og" / "card.svg").read_text("utf-8"))

        data = json.loads((ROOT / "data" / "works.json").read_text("utf-8"))
        visuals_css = (ROOT / "css" / "visuals.css").read_text("utf-8")
        self.assertIn('href$="#essays"', visuals_css, "Subpage masthead rule must use href$ suffix matching")
        has_odd_span = ".figure-grid-2 > .figure-card:last-child:nth-child(odd)" in visuals_css
        for sec in data["sections"]:
            if sec.get("grid2") and (len(sec["items"]) % 2 != 0):
                self.assertTrue(sec["id"] == "talks" and has_odd_span, f"Section {sec['id']} uses 2-col grid with unhandled odd count")
        tl_len = _run_node("console.log(JSON.stringify(mod.TIMELINE.length))", {})
        self.assertEqual(tl_len % 4, 0, "Timeline cards must fill 4-col grid cleanly")

        pages = ["index.html", "404.html"] + [f"{a['slug']}/index.html" for a in build_articles.ARTICLES]
        for p in pages:
            fp = ROOT / p
            raw = fp.read_text("utf-8")
            # Strip <script> and href/src query attributes before checking for raw unescaped '&'
            stripped = re.sub(r"<script[^>]*>.*?</script>", "", raw, flags=re.S)
            stripped = re.sub(r'\b(?:href|src)="[^"]*"', "", stripped)
            self.assertIsNone(re.search(r"&(?![a-zA-Z0-9#]+;)", stripped), f"{p}: unescaped raw '&'")
            parser = HtmlCollect()
            parser.feed(raw)
            self.assertTrue(parser.titles and len(parser.titles[0]) <= 70, f"{p} title length > 70: {parser.titles}")
            for og in parser.meta_og_image:
                self.assertRegex(og, r"\.png(\?|$)", f"{p} og:image should stay raster PNG for social scrapers: {og}")
            for tag, attr, val in parser.refs:
                if val.startswith(("http://", "https://", "mailto:", "data:")):
                    continue
                if val.startswith("#"):
                    self.assertIn(val[1:], parser.ids, f"{p}: missing local anchor {val}")
                    continue
                if "/" in p:
                    self.assertFalse(val.startswith("/"), f"{p}: use portable ../ instead of {val}")
                target = val.split("#", 1)[0].split("?", 1)[0]
                if not target:
                    continue
                cand = (ROOT / target.lstrip("/")) if target.startswith("/") else (fp.parent / target).resolve()
                if cand.is_dir():
                    cand = cand / "index.html"
                self.assertTrue(cand.exists(), f"{p}: broken local {attr}={val!r}")


if __name__ == "__main__":
    unittest.main(verbosity=2)
