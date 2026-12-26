#!/usr/bin/env python3
"""Render index.html, 404.html, article pages, sitemap.xml, llms.txt, feed.xml, and robots.txt.

Every output is pure static HTML/XML from data/works.json and build_articles.py;
zero clock/random calls exist so builds remain 100% deterministic.
Run: python3 -B tools/build_index.py  (or import tools.build_index)
"""
from __future__ import annotations

import hashlib
import html
import json
from datetime import date, datetime, timezone
from email.utils import format_datetime
from pathlib import Path

try:
    from tools import build_articles
except ImportError:
    import build_articles

ROOT = Path(__file__).resolve().parents[1]
SITE = "https://zozo123.github.io/"
HOME = "https://yossieliaz.netlify.app/"
NAME = "Yossi Eliaz"
JOB_TITLE = "Principal Engineer, AI Systems"
TITLE = f"{JOB_TITLE} · Incredibuild"
FONTS_URL = (
    "https://fonts.googleapis.com/css2?family=Fraunces:ital,opsz,wght@0,9..144,300..900;"
    "1,9..144,300..900&family=Spectral:ital,wght@0,300;0,400;0,500;1,300;1,400&family=IBM+Plex+Mono:wght@400;500;600&display=swap"
)
PROFILES = [
    ("GitHub", "https://github.com/zozo123", ""),
    ("LinkedIn", "https://www.linkedin.com/in/yossi-eliaz/", ""),
    ("Google Scholar", "https://scholar.google.com/citations?user=NL1ZyOgAAAAJ", ""),
    ("X", "https://x.com/YossiEliaz", ""),
    ("Professional site", HOME, "profile, CV, and publications"),
]
SAME_AS = [url for _, url, _ in PROFILES]
# Static fallback; js/main.js replaces it with the live value from the GitHub API.
YEARS_ON_GITHUB = 15
MONTHS = ("Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec")


def h(value: object) -> str:
    return html.escape(str(value), quote=True)


def page_url(item: dict) -> str:
    return item.get("url") or f"{SITE}{item['slug']}/"


def thumb(item: dict) -> str:
    return item.get("image") or f"assets/thumbs/{item['slug']}.jpg"


def og_image() -> str:
    """Share-card URL. The card is drawn by hand, so stop if it no longer carries TITLE."""
    svg = (ROOT / "assets" / "og" / "card.svg").read_text(encoding="utf-8")
    if h(TITLE) not in svg:
        raise SystemExit("assets/og/card.svg does not carry TITLE: update it and re-render card.png (see README.md)")
    return f"{SITE}assets/og/card.png?v={hashlib.sha256(svg.encode('utf-8')).hexdigest()[:8]}"


def labels(item: dict) -> tuple[str, str]:
    on_site = page_url(item).startswith(SITE)
    return item.get("badge") or ("live page" if on_site else "slides & code"), item.get("cta") or ("View live →" if on_site else "View on GitHub →")


def html_shell(
    *,
    title: str,
    description: str,
    main_html: str,
    canonical: str = "",
    og_type: str = "",
    og_title: str = "",
    og_image_url: str = "",
    json_ld_str: str = "",
    robots: str = "",
    prefix: str = "",
    nav_prefix: str = "",
    body_cls: str = "",
    extra_head: str = "",
    pre_main: str = "",
    scripts: list[str] | None = None,
    compact_nav: bool = False,
    footer_links: bool = False,
    footer_note: str = "",
) -> str:
    if len(title) > 70:
        raise ValueError(f"<title> exceeds 70 chars ({len(title)}): {title!r}")
    meta_parts = [
        '<meta charset="UTF-8">',
        '<meta name="viewport" content="width=device-width, initial-scale=1.0">',
        '<meta name="theme-color" content="#f6f1e6">',
        '<meta name="color-scheme" content="light">',
        f'<meta name="robots" content="{h(robots)}">' if robots else "",
        f"<title>{h(title)}</title>",
        f'<meta name="description" content="{h(description)}">',
        f'<meta name="author" content="{h(NAME)}">',
        f'<link rel="canonical" href="{h(canonical)}">' if canonical else "",
        f'<meta property="og:type" content="{h(og_type)}"><meta property="og:site_name" content="{h(NAME)}"><meta property="og:title" content="{h(og_title or title)}"><meta property="og:description" content="{h(description)}"><meta property="og:url" content="{h(canonical)}">' if og_type else "",
        f'<meta property="og:image" content="{h(og_image_url)}"><meta name="twitter:card" content="summary_large_image">' if og_image_url else "",
        extra_head,
        f'<link rel="icon" href="{h(prefix)}assets/favicon.svg" type="image/svg+xml">',
        '<link rel="preconnect" href="https://fonts.googleapis.com">',
        '<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>',
        f'<link href="{h(FONTS_URL)}" rel="stylesheet">',
        f'<link rel="stylesheet" href="{h(prefix)}css/style.css">',
        f'<link rel="stylesheet" href="{h(prefix)}css/visuals.css">',
        f'<script type="application/ld+json">{json_ld_str}</script>' if json_ld_str else "",
    ]
    nav_items = (
        f'<a href="{h(nav_prefix)}#work">Work</a>'
        if compact_nav
        else (
            f'<a href="{h(nav_prefix)}#work">Work</a>'
            f'<a href="{h(nav_prefix)}#factories">§01 Factories</a>'
            f'<a href="{h(nav_prefix)}#writing">§02 Agents</a>'
            f'<a href="{h(nav_prefix)}#science">§03 Papers</a>'
            f'<a href="{h(nav_prefix)}#essays">§04 Essays</a>'
            f'<a href="{h(nav_prefix)}#talks">§05 Talks</a>'
            f'<a class="mast-feature" href="{SITE}the-living-layer/">THE LIVING LAYER</a>'
        )
    )
    cls_attr = f' class="{h(body_cls)}"' if body_cls else ""
    foot_nav = (
        '<p class="colophon-sign">Build → measure → <em>write it down.</em></p>'
        '<nav class="colophon-links mono" aria-label="Profiles">'
        f'<a href="{HOME}">Professional site</a>'
        '<a href="https://github.com/zozo123">GitHub</a>'
        '<a href="https://www.linkedin.com/in/yossi-eliaz/">LinkedIn</a>'
        '<a href="https://scholar.google.com/citations?user=NL1ZyOgAAAAJ&amp;hl=en">Scholar</a>'
        '<a href="https://x.com/YossiEliaz">𝕏</a></nav>'
        if footer_links
        else ""
    )
    scr_html = "\n".join(f'<script defer src="{h(s)}"></script>' for s in (scripts or []))
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
{chr(10).join(p for p in meta_parts if p)}
</head>
<body{cls_attr}>
<a class="skip-link mono" href="#main">Skip to content</a>
{pre_main}<header class="masthead">
  <div class="masthead-inner">
    <a class="mono mast-id" href="{h(prefix or SITE)}">Y.&nbsp;Eliaz — Collected&nbsp;Works</a>
    <nav class="mast-nav mono" aria-label="Primary">
      {nav_items}
      <a href="{HOME}">Profile&nbsp;↗</a>
      <a class="mast-gh" href="https://github.com/zozo123">GitHub&nbsp;↗</a>
    </nav>
  </div>
</header>
{main_html}
<footer class="colophon">
  <div class="asterism mono" aria-hidden="true">✻&nbsp;&nbsp;✻&nbsp;&nbsp;✻</div>
  {foot_nav}<p class="mono colophon-note">{footer_note or f"© {h(NAME)}"}</p>
</footer>
{scr_html}
</body>
</html>
"""


def card(item: dict, number: int, *, plate: bool = False, flip: bool = False) -> str:
    badge, cta = labels(item)
    fig = f'<span class="fig-caption"><span class="fc-no">Fig. {number:02d}</span><span class="fc-live">● {h(badge)}</span></span>'
    body = f'<span class="figure-body"><span class="figure-title">{h(item["title"])}</span><span class="figure-tldr">{h(item["tldr"])}</span><span class="mono figure-link">{h(cta)}</span></span>'
    img = f'<span class="figure-thumb"><img src="{h(thumb(item))}" alt="{h(item["title"])}: page preview" width="760" height="400" loading="lazy" decoding="async"></span>'
    if plate:
        cls = "figure-card plate plate-flip reveal" if flip else "figure-card plate reveal"
        return f'<a class="{cls}" href="{h(page_url(item))}">{img}<span class="fig-side">{fig}{body}</span></a>'
    return f'<a class="figure-card reveal" href="{h(page_url(item))}">{img}{fig}{body}</a>'


def link_card(item: dict, number: int) -> str:
    badge, cta = labels(item)
    url = h(page_url(item))
    links = [(cta, page_url(item))] + [(m["label"], m["url"]) for m in item.get("more", [])]
    anchors = "".join(f'<a class="mono figure-link" href="{h(u)}">{h(lbl)}</a>' for lbl, u in links)
    return (
        f'<article class="figure-card selected-card link-card reveal">'
        f'<a class="figure-thumb" href="{url}" tabindex="-1" aria-hidden="true"><img src="{h(thumb(item))}" alt="" width="760" height="400" loading="lazy" decoding="async"></a>'
        f'<span class="fig-caption"><span class="fc-no">Fig. {number:02d}</span><span class="fc-live">● {h(badge)}</span></span>'
        f'<span class="figure-body"><a class="figure-title" href="{url}">{h(item["title"])}</a><span class="figure-tldr">{h(item["tldr"])}</span><span class="figure-links">{anchors}</span></span>'
        "</article>"
    )


def selected_card(item: dict) -> str:
    live = "● live" if page_url(item).startswith(SITE) else "● code"
    return (
        f'<article class="figure-card selected-card reveal">'
        f'<a class="figure-thumb" href="{h(page_url(item))}" tabindex="-1" aria-hidden="true"><img src="{h(thumb(item))}" alt="" width="760" height="400" loading="lazy" decoding="async"></a>'
        f'<span class="fig-caption"><span class="fc-no">{h(item["kicker"])}</span><span class="fc-live">{live}</span></span>'
        f'<span class="figure-body"><a class="figure-title" href="{h(page_url(item))}">{h(item["title"])}</a><span class="figure-tldr">{h(item["tldr"])}</span><a class="mono figure-link" href="{h(item["link_url"])}">{h(item["link"])}</a></span>'
        "</article>"
    )


def section(sec: dict, start: int) -> tuple[str, int]:
    items = sec["items"]
    cards, n = [], start
    for i, item in enumerate(items):
        n += 1
        if sec.get("linked"):
            cards.append(link_card(item, n))
            continue
        if item.get("more"):
            raise SystemExit(f'{item["slug"]}: "more" links need a section with "linked": true')
        closing = sec.get("plate") and i == len(items) - 1 and len(items) > 2 and (len(items) - 2) % 3 == 0
        cards.append(card(item, n, plate=bool(sec.get("plate") and (i == 0 or closing)), flip=bool(closing)))
    grid = "figure-grid figure-grid-2" if sec.get("grid2") else "figure-grid"
    obs = '<div class="observatory" data-observatory="full"></div>\n  ' if sec["id"] == "factories" else ""
    return f"""
<section class="section" id="{h(sec['id'])}">
  <div class="asterism mono reveal" aria-hidden="true">✻&nbsp;&nbsp;✻&nbsp;&nbsp;✻</div>
  <div class="section-head reveal">
    <span class="mono section-no">{h(sec['no'])}</span>
    <h2>{sec['title_html']}</h2>
    <p class="section-sub">{h(sec['sub'])}</p>
  </div>
  {obs}<div class="{grid}">
    {''.join(cards)}
  </div>
</section>""", n


def json_ld(data: dict) -> str:
    person = {
        "@type": "Person", "@id": f"{HOME}#person", "name": NAME, "jobTitle": JOB_TITLE, "url": HOME,
        "sameAs": SAME_AS + [SITE], "alumniOf": {"@type": "CollegeOrUniversity", "name": "University of Houston"},
        "knowsAbout": ["AI agent sandboxes", "CI and build acceleration", "Computational genomics", "Machine learning", "Computer vision", "Physics"],
    }
    works = [data["featured"]] + data["selected"] + [i for sec in data["sections"] for i in sec["items"]]
    parts = [{"@type": "CreativeWork", "name": i["title"], "url": page_url(i), "description": i["tldr"], "author": {"@id": f"{HOME}#person"}} for i in works]
    graph = {
        "@context": "https://schema.org",
        "@graph": [
            person,
            {"@type": "WebSite", "@id": f"{SITE}#site", "url": SITE, "name": f"{NAME}: Writing & experiments", "author": {"@id": f"{HOME}#person"}},
            {"@type": "CollectionPage", "url": SITE, "name": f"{NAME}: Collected works", "isPartOf": {"@id": f"{SITE}#site"}, "author": {"@id": f"{HOME}#person"}, "hasPart": parts},
        ],
    }
    return json.dumps(graph, ensure_ascii=False, separators=(",", ":"))


def render(data: dict) -> str:
    sections, n = [], 0
    for sec in data["sections"]:
        markup, n = section(sec, n)
        sections.append(markup)
    all_urls = [page_url(i) for i in data["selected"]] + [data["featured"]["url"]] + [page_url(i) for s in data["sections"] for i in s["items"]]
    total_pages = len({u for u in all_urls if u.startswith(SITE)})
    toc = "".join(f'<li><a href="#{h(s["id"])}"><span class="toc-no">§{s["no"][-2:]}</span><span class="toc-t">{h(s["toc"])}</span><span class="toc-dots"></span><span class="toc-n">{len(s["items"]):02d}</span></a></li>' for s in data["sections"])
    f = data["featured"]
    updated = date.fromisoformat(data["updated"])
    main_html = f"""<main id="main">
<section class="hero" aria-labelledby="hero-name">
  <div class="hero-rule mono reveal in-load">
    <span class="hr-tag">eliaz : 2026 · living preprint · v3</span><span class="hero-rule-line"></span>
    <time id="updated" datetime="{updated.isoformat()}"><span class="hr-word">Updated </span>{MONTHS[updated.month - 1]} {updated.day}, {updated.year}</time>
  </div>
  <h1 class="hero-title" id="hero-name">
    <span class="ht-line reveal in-load d1">Yossi</span>
    <span class="hero-title-row">
      <em class="ht-line reveal in-load d2">Eliaz</em>
      <span class="hero-portrait reveal in-load d3" aria-hidden="true">
        <picture><source srcset="assets/yossi.webp" type="image/webp"><img src="assets/yossi.jpg" alt="" width="240" height="240" decoding="async"></picture>
      </span>
    </span>
  </h1>
  <div class="hero-meta">
    <div class="hero-left reveal in-load d3">
      <p class="hero-abstract">
        <span class="mono abstract-label">Abstract</span>
        <strong>{h(TITLE)}</strong><br>AI, Genomics, Physics.
        At Incredibuild, I build AI execution infrastructure and lead GTM strategy and technical partnerships.
        My background spans Linux kernels, computational genomics, and machine learning for autonomous driving.
        <span class="thin">I have a PhD from the University of Houston. I am a Senior Lecturer at HIT.</span>
      </p>
      <div class="hero-affil mono">
        <span class="affil-label">Correspondence</span>
        <a href="https://github.com/zozo123">GitHub</a><sup>1</sup>
        <a href="https://scholar.google.com/citations?user=NL1ZyOgAAAAJ&amp;hl=en">Scholar</a><sup>2</sup>
        <a href="https://www.linkedin.com/in/yossi-eliaz/">LinkedIn</a><sup>3</sup>
        <a href="https://x.com/YossiEliaz">𝕏</a><sup>4</sup>
        <a href="https://youtube.com/channel/UCkm7FnFBfaKUNKQBLF7TDOQ">YouTube</a><sup>5</sup>
        <a href="{HOME}">Professional site</a><sup>6</sup>
      </div>
    </div>
    <nav class="toc reveal in-load d4" aria-label="Contents">
      <span class="mono toc-head">Contents</span>
      <ol class="mono">
        <li><a href="#work"><span class="toc-no">✦</span><span class="toc-t">Selected work</span><span class="toc-dots"></span><span class="toc-n">{len(data['selected']):02d}</span></a></li>
        {toc}
        <li><a href="#stats"><span class="toc-no">§{len(data['sections']) + 1:02d}</span><span class="toc-t">Receipts</span><span class="toc-dots"></span><span class="toc-n">02</span></a></li>
      </ol>
    </nav>
  </div>
  <div class="hero-stats reveal in-load d5">
    <div class="stat"><span class="stat-n" data-count="{total_pages}">{total_pages}</span><span class="mono stat-l">live pages here</span></div>
    <div class="stat"><span class="stat-n" data-count="{YEARS_ON_GITHUB}" data-live="years">{YEARS_ON_GITHUB}</span><span class="mono stat-l">years on GitHub</span></div>
  </div>
</section>
<section class="section selected" id="work" aria-labelledby="work-title">
  <div class="section-head reveal">
    <span class="mono section-no">✦ Selected work</span>
    <h2 id="work-title">Now <em>building</em></h2>
    <p class="section-sub">Systems for coding agents, and one genome-scale measurement. Each states its limits.</p>
  </div>
  <div class="figure-grid">{"".join(selected_card(i) for i in data["selected"])}</div>
</section>
<div class="mission">
  <div class="mission-copy">
    <div class="mission-kicker">THESIS 001 • 2026</div>
    <div class="mission-title">THE LIVING LAYER</div>
    <div class="mission-body">A speculative architecture thesis.<br>What if sandboxes were the universal execution primitive, and one governed database held UI, logic, state, history, and policy?<br>Software would be instantiated, not deployed.</div>
  </div>
  <div class="mission-action">
    <a class="mission-link" href="{SITE}the-living-layer/">Read the thesis →</a>
    <div class="mission-meta">ESSAY • HYPOTHESIS • SINGLE FILE</div>
  </div>
</div>
<section class="latest" id="latest">
  <div class="latest-inner">
    <div class="latest-body reveal">
      <span class="mono kicker">{h(f['kicker'])}</span>
      <h2>{f['title_html']}</h2>
      <p>{h(f['tldr'])}</p>
      <a class="mono read-cta" href="{h(f['url'])}">Read it live&nbsp;→</a>
    </div>
    <a class="latest-plate reveal" href="{h(f['url'])}">
      <img src="assets/thumbs/{h(f['slug'])}.jpg" alt="{h(f['title'])}: live page" width="760" height="475" loading="lazy" decoding="async">
      <span class="mono plate-caption">Fig. 00 — captured live</span>
    </a>
  </div>
</section>
{"".join(sections)}
<section class="section" id="stats">
  <div class="asterism mono reveal" aria-hidden="true">✻&nbsp;&nbsp;✻&nbsp;&nbsp;✻</div>
  <div class="section-head reveal">
    <span class="mono section-no">§ {len(data['sections']) + 1:02d}</span>
    <h2>Receipts</h2>
    <p class="section-sub">Public activity, continuously updated.</p>
  </div>
  <div class="stats-cards reveal">
    <a href="https://stackoverflow.com/users/1031417/0x90" class="stat-embed">
      <img src="https://github-readme-stackoverflow.vercel.app/?userID=1031417&amp;layout=compact" alt="Stack Overflow profile of 0x90" width="495" height="195" loading="lazy" decoding="async">
      <span class="mono">Stack Overflow — 0x90</span>
    </a>
    <a href="https://github.com/zozo123" class="stat-embed">
      <img src="https://github-readme-streak-stats-six-orcin.vercel.app/?user=zozo123&amp;mode=weekly&amp;date_format=M%20j%5B%2C%20Y%5D&amp;hide_border=true&amp;stroke=d9cdb5&amp;ring=c23a1e&amp;fire=c23a1e&amp;currStreakNum=191510&amp;sideNums=191510&amp;currStreakLabel=97290f&amp;sideLabels=4a4237&amp;dates=6f6657&amp;background=fffdf7" alt="GitHub weekly contribution streak for zozo123" width="495" height="195" loading="lazy" decoding="async">
      <span class="mono">GitHub streak — weekly</span>
    </a>
  </div>
</section>
</main>"""
    extra_head = (
        '<meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">'
        '<meta property="og:image:alt" content="Yossi Eliaz, Writing &amp; experiments"><meta name="twitter:site" content="@YossiEliaz">'
        f'<link rel="alternate" type="text/markdown" href="{SITE}llms.txt" title="Agent index">'
        f'<link rel="alternate" type="application/rss+xml" title="{h(NAME)} — Collected Works RSS" href="{SITE}feed.xml">'
    )
    grain = '<svg class="grain-defs" width="0" height="0" aria-hidden="true"><filter id="grain"><feTurbulence type="fractalNoise" baseFrequency="0.9" numOctaves="2" stitchTiles="stitch"/><feColorMatrix type="saturate" values="0"/></filter></svg><div class="grain" aria-hidden="true"></div>'
    return html_shell(
        title="Yossi Eliaz — Collected works: writing & experiments",
        description=f"Writing and live experiments by {NAME} ({TITLE}) on agent sandboxes, CI, genomics, and physics.",
        canonical=SITE,
        og_type="website",
        og_image_url=og_image(),
        json_ld_str=json_ld(data),
        body_cls="no-js",
        extra_head=extra_head,
        pre_main=grain,
        main_html=main_html,
        scripts=["js/main.js", "js/observatory.js"],
        footer_links=True,
        footer_note="Set in Fraunces, Spectral &amp; IBM Plex Mono · figures are live captures or share cards · © Yossi Eliaz",
    )


def not_found() -> str:
    return html_shell(
        title=f"Not found · {NAME}",
        description=f"Nothing is published at this address on {NAME}'s writing site.",
        robots="noindex",
        prefix=SITE,
        nav_prefix=SITE,
        body_cls="page-404",
        compact_nav=True,
        main_html=f"""<main id="main" class="hero not-found">
  <div class="hero-rule mono"><span class="hr-tag">Error 404 · not found</span><span class="hero-rule-line"></span></div>
  <h1 class="hero-title">Not <em>found.</em></h1>
  <p class="section-sub">Nothing is published at this address. The page may have moved, or the link may be mistyped.</p>
  <nav class="hero-affil mono" aria-label="Where to go next">
    <a href="{SITE}">Collected works</a><a href="{HOME}">Professional site</a><a href="{SITE}sitemap.xml">Sitemap</a><a href="{SITE}llms.txt">llms.txt</a>
  </nav>
</main>""",
    )


def sitemap(data: dict) -> str:
    urls = [SITE, SITE + "forgefs/"] + [page_url(i) for i in data["selected"] if page_url(i).startswith(SITE)] + [data["featured"]["url"]]
    for item in (i for sec in data["sections"] for i in sec["items"]):
        urls += [page_url(item)] + item.get("alternates", [])
    seen, rows = set(), []
    for u in urls:
        if u.startswith(SITE) and u not in seen:
            seen.add(u)
            rows.append(f"<url><loc>{h(u)}</loc></url>")
    return '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">' + "".join(rows) + "</urlset>\n"


def llms(data: dict) -> str:
    lines = [
        f"# {NAME}: Writing & experiments", "",
        f"> {NAME} — {TITLE}. Current work: AI execution infrastructure (agent sandboxes, CI runners, caching, build acceleration), GTM strategy, and technical partnerships at Incredibuild. Earlier work: computational genomics (3D genome, Hi-C, ENCODE pipelines, CRISPR), autonomous-driving perception at Mobileye, and physics. PhD from the University of Houston. Senior Lecturer at HIT.", "",
        f"This site collects Yossi Eliaz's writing, field guides, and live experiments. Professional profile, CV, and publications: {HOME} (research index: {HOME}research/).", "",
        "## Selected work", "", *[f"- [{i['title']}]({page_url(i)}): {i['tldr']}" for i in data["selected"]],
        "", "## Featured essay", "", f"- [{data['featured']['title']}]({data['featured']['url']}): {data['featured']['tldr']}",
    ]
    for sec in data["sections"]:
        lines += ["", f"## {sec['toc']}", ""]
        for i in sec["items"]:
            more = "".join(f" [{m['label'].removesuffix(' →')}]({m['url']})" for m in i.get("more", []))
            lines.append(f"- [{i['title']}]({page_url(i)}): {i['tldr']}{more}")
    lines += ["", "## Profiles", ""] + [f"- [{name}]({url})" + (f": {note}" if note else "") for name, url, note in PROFILES]
    return "\n".join(lines) + "\n"


def _rfc2822(iso_day: str) -> str:
    return format_datetime(datetime.fromisoformat(f"{iso_day}T00:00:00+00:00").astimezone(timezone.utc), usegmt=True)


def feed(articles: list[dict], updated_iso: str) -> str:
    items = "\n".join(
        f"""    <item>
      <title>{h(art['title'])}</title>
      <link>{h(SITE + art['slug'] + '/')}</link>
      <guid isPermaLink="true">{h(SITE + art['slug'] + '/')}</guid>
      <pubDate>{h(_rfc2822(art['date']))}</pubDate>
      <description>{h(art['standfirst'])}</description>
    </item>"""
        for art in sorted(articles, key=lambda a: a["date"], reverse=True)
    )
    return f"""<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0" xmlns:atom="http://www.w3.org/2005/Atom">
  <channel>
    <title>{h(NAME)} — Software Factories &amp; Collected Works</title>
    <link>{SITE}</link>
    <description>Architecture notes, interactive simulators, and research on Liquid Software Factories, forkable compute, and execution evidence.</description>
    <language>en</language>
    <lastBuildDate>{h(_rfc2822(updated_iso))}</lastBuildDate>
    <atom:link href="{SITE}feed.xml" rel="self" type="application/rss+xml" />
    <atom:link href="{HOME}updates/index.xml" rel="alternate" type="application/rss+xml" />
{items}
  </channel>
</rss>
"""


def main() -> None:
    data = json.loads((ROOT / "data" / "works.json").read_text(encoding="utf-8"))
    articles = build_articles.ARTICLES
    for idx, art in enumerate(articles):
        out = ROOT / art["slug"] / "index.html"
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(build_articles.render_article(art, idx, articles, html_shell), encoding="utf-8")
    (ROOT / "index.html").write_text(render(data), encoding="utf-8")
    (ROOT / "404.html").write_text(not_found(), encoding="utf-8")
    (ROOT / "sitemap.xml").write_text(sitemap(data), encoding="utf-8")
    (ROOT / "llms.txt").write_text(llms(data), encoding="utf-8")
    (ROOT / "feed.xml").write_text(feed(articles, data["updated"]), encoding="utf-8")
    (ROOT / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {SITE}sitemap.xml\n", encoding="utf-8")
    print(f"wrote index.html, 404.html, sitemap.xml, llms.txt, feed.xml, robots.txt + {len(articles)} article pages")


if __name__ == "__main__":
    main()
