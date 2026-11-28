#!/usr/bin/env python3
"""Render dedicated interactive articles for Software Factories & Forkable Compute."""
from __future__ import annotations

import html
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SITE = "https://zozo123.github.io/"
HOME = "https://yossieliaz.netlify.app/"
NAME = "Yossi Eliaz"


def h(val: object) -> str:
    return html.escape(str(val), quote=True)


ARCH_SVG = """<svg viewBox="0 0 820 260" role="img" aria-label="Liquid Software Factory Entropy Funnel Diagram">
  <rect width="820" height="260" fill="#191510"/>
  <rect x="24" y="28" width="155" height="90" fill="#241f18" stroke="#e8b75a" stroke-width="1.5"/>
  <text x="38" y="54" fill="#e8b75a" font-family="IBM Plex Mono, monospace" font-size="11">DURABLE INTENT</text>
  <text x="38" y="78" fill="#f6f1e6" font-family="Georgia, serif" font-size="16">Factory Cell</text>
  <text x="38" y="100" fill="#cfc7b6" font-family="IBM Plex Mono, monospace" font-size="10.5">(cell_id, epoch N)</text>

  <line x1="179" y1="73" x2="225" y2="73" stroke="#b8892c" stroke-width="2"/>
  <rect x="225" y="18" width="210" height="222" fill="#211c15" stroke="#c23a1e" stroke-dasharray="5 4" stroke-width="1.5"/>
  <text x="240" y="42" fill="#ff806f" font-family="IBM Plex Mono, monospace" font-size="11">SEARCH ENTROPY (TEMP)</text>
  <rect x="242" y="56" width="176" height="38" fill="#2d261e" stroke="#6f6657"/>
  <text x="254" y="79" fill="#f6f1e6" font-family="IBM Plex Mono, monospace" font-size="11">Sandbox A · isolated</text>
  <rect x="242" y="106" width="176" height="38" fill="#2d261e" stroke="#6f6657"/>
  <text x="254" y="129" fill="#f6f1e6" font-family="IBM Plex Mono, monospace" font-size="11">Sandbox B · fork_wave</text>
  <rect x="242" y="156" width="176" height="38" fill="#2d261e" stroke="#6f6657"/>
  <text x="254" y="179" fill="#f6f1e6" font-family="IBM Plex Mono, monospace" font-size="11">Review Lanes · anneal</text>
  <text x="242" y="220" fill="#cfc7b6" font-family="IBM Plex Mono, monospace" font-size="10">No direct merge authority</text>

  <line x1="435" y1="125" x2="480" y2="125" stroke="#e8b75a" stroke-width="2"/>
  <rect x="480" y="55" width="155" height="140" fill="#241f18" stroke="#7ef0c2" stroke-width="1.5"/>
  <text x="494" y="80" fill="#7ef0c2" font-family="IBM Plex Mono, monospace" font-size="11">FENCE &amp; VERIFY</text>
  <text x="494" y="106" fill="#f6f1e6" font-family="IBM Plex Mono, monospace" font-size="11">1. Check epoch == N</text>
  <text x="494" y="128" fill="#f6f1e6" font-family="IBM Plex Mono, monospace" font-size="11">2. Delivery Guard</text>
  <text x="494" y="150" fill="#f6f1e6" font-family="IBM Plex Mono, monospace" font-size="11">3. Ratchet &amp; JUnit</text>
  <text x="494" y="172" fill="#f6f1e6" font-family="IBM Plex Mono, monospace" font-size="11">4. Evidence IDs</text>

  <line x1="635" y1="125" x2="672" y2="125" stroke="#7ef0c2" stroke-width="2"/>
  <rect x="672" y="75" width="124" height="100" fill="#13221d" stroke="#7ef0c2" stroke-width="1.5"/>
  <text x="686" y="102" fill="#7ef0c2" font-family="IBM Plex Mono, monospace" font-size="11">AUTHORITY</text>
  <text x="686" y="126" fill="#f6f1e6" font-family="Georgia, serif" font-size="15">Human / PR</text>
  <text x="686" y="150" fill="#cfc7b6" font-family="IBM Plex Mono, monospace" font-size="10.5">Singular merge</text>
</svg>"""

GRAPH_SVG = """<svg viewBox="0 0 820 245" role="img" aria-label="Fixed Airflow Lifecycle Graph Hosting Dynamic Plan.work Waves">
  <rect width="820" height="245" fill="#191510"/>
  <text x="26" y="30" fill="#e8b75a" font-family="IBM Plex Mono, monospace" font-size="11">FIXED AIRFLOW CONTROL PLANE (airflow_home · DAG id = blueprint.name)</text>
  <g font-family="IBM Plex Mono, monospace" font-size="11" fill="#f6f1e6">
    <rect x="26" y="46" width="84" height="36" fill="#241f18" stroke="#6f6657"/><text x="42" y="68">intent</text>
    <line x1="110" y1="64" x2="132" y2="64" stroke="#b8892c" stroke-width="1.5"/>
    <rect x="132" y="46" width="102" height="36" fill="#241f18" stroke="#7ef0c2"/><text x="145" y="68" fill="#7ef0c2">gate_intent</text>
    <line x1="234" y1="64" x2="256" y2="64" stroke="#b8892c" stroke-width="1.5"/>
    <rect x="256" y="46" width="110" height="36" fill="#241f18" stroke="#6f6657"/><text x="272" y="68">spec + plan</text>
    <line x1="366" y1="64" x2="388" y2="64" stroke="#b8892c" stroke-width="1.5"/>
    <rect x="388" y="46" width="102" height="36" fill="#241f18" stroke="#7ef0c2"/><text x="404" y="68" fill="#7ef0c2">gate_plan</text>
    <line x1="490" y1="64" x2="512" y2="64" stroke="#b8892c" stroke-width="1.5"/>
    <rect x="512" y="46" width="134" height="36" fill="#2b1b18" stroke="#c23a1e"/><text x="526" y="68" fill="#ff806f">build_and_test</text>
    <line x1="646" y1="64" x2="668" y2="64" stroke="#b8892c" stroke-width="1.5"/>
    <rect x="668" y="46" width="126" height="36" fill="#241f18" stroke="#e8b75a"/><text x="682" y="68">review + deliver</text>
  </g>
  <line x1="579" y1="82" x2="579" y2="114" stroke="#c23a1e" stroke-width="2" stroke-dasharray="4 3"/>
  <rect x="64" y="114" width="692" height="108" fill="#211c15" stroke="#c23a1e" stroke-width="1.5"/>
  <text x="82" y="138" fill="#ff806f" font-family="IBM Plex Mono, monospace" font-size="11">DATA-ONLY ISSUE GRAPH (Plan.work &lt;= 64 nodes · opt-in swfactory.fork_wave)</text>
  <g font-family="IBM Plex Mono, monospace" font-size="11" fill="#f6f1e6">
    <rect x="82" y="156" width="170" height="44" fill="#2d261e" stroke="#b8892c"/><text x="96" y="182">Wave 1: tests (root)</text>
    <line x1="252" y1="178" x2="292" y2="165" stroke="#7ef0c2" stroke-width="1.5"/>
    <line x1="252" y1="178" x2="292" y2="195" stroke="#7ef0c2" stroke-width="1.5"/>
    <rect x="292" y="148" width="198" height="30" fill="#13221d" stroke="#7ef0c2"/><text x="304" y="167">Child fork A (HEAD==sha, noEnv)</text>
    <rect x="292" y="184" width="198" height="30" fill="#13221d" stroke="#7ef0c2"/><text x="304" y="203">Child fork B (HEAD==sha, noEnv)</text>
    <line x1="490" y1="163" x2="534" y2="178" stroke="#e8b75a" stroke-width="1.5"/>
    <line x1="490" y1="199" x2="534" y2="178" stroke="#e8b75a" stroke-width="1.5"/>
    <rect x="534" y="156" width="204" height="44" fill="#2d261e" stroke="#e8b75a"/><text x="548" y="182">Parent verifies &amp; delivers</text>
  </g>
</svg>"""

TRUST_SVG = """<svg viewBox="0 0 820 220" role="img" aria-label="Four Sandbox Doors and Host Verification Boundary">
  <rect width="820" height="220" fill="#191510"/>
  <text x="26" y="28" fill="#e8b75a" font-family="IBM Plex Mono, monospace" font-size="11">TRUST BOUNDARY: UNTRUSTED WORKSPACE VS HOST CONTROLLER VERIFICATION</text>
  <rect x="26" y="48" width="240" height="148" fill="#2b1b18" stroke="#c23a1e" stroke-width="1.5"/>
  <text x="42" y="72" fill="#ff806f" font-family="IBM Plex Mono, monospace" font-size="11">WORKER / SANDBOX (/work)</text>
  <text x="42" y="98" fill="#f6f1e6" font-family="IBM Plex Mono, monospace" font-size="11">1. Key    -&gt; task-scoped lease</text>
  <text x="42" y="122" fill="#f6f1e6" font-family="IBM Plex Mono, monospace" font-size="11">2. Folder -&gt; ro shared mounts</text>
  <text x="42" y="146" fill="#f6f1e6" font-family="IBM Plex Mono, monospace" font-size="11">3. Wire   -&gt; brokered upload</text>
  <text x="42" y="170" fill="#ff806f" font-family="IBM Plex Mono, monospace" font-size="11">4. Verdict -&gt; CANNOT self-certify</text>

  <line x1="266" y1="122" x2="318" y2="122" stroke="#e8b75a" stroke-width="2"/>
  <rect x="318" y="48" width="250" height="148" fill="#211c15" stroke="#b8892c" stroke-width="1.5"/>
  <text x="334" y="72" fill="#e8b75a" font-family="IBM Plex Mono, monospace" font-size="11">HOST CONTROLLER (OUTSIDE)</text>
  <text x="334" y="98" fill="#f6f1e6" font-family="IBM Plex Mono, monospace" font-size="11">Ratchet: revert net regression</text>
  <text x="334" y="122" fill="#f6f1e6" font-family="IBM Plex Mono, monospace" font-size="11">Delivery Guard: protected paths</text>
  <text x="334" y="146" fill="#f6f1e6" font-family="IBM Plex Mono, monospace" font-size="11">Evidence MapReduce: overlap err</text>
  <text x="334" y="170" fill="#7ef0c2" font-family="IBM Plex Mono, monospace" font-size="11">ForgeFS: exit 4 on stale read</text>

  <line x1="568" y1="122" x2="616" y2="122" stroke="#7ef0c2" stroke-width="2"/>
  <rect x="616" y="64" width="178" height="116" fill="#13221d" stroke="#7ef0c2" stroke-width="1.5"/>
  <text x="632" y="92" fill="#7ef0c2" font-family="IBM Plex Mono, monospace" font-size="11">RECEIPT / GATE</text>
  <text x="632" y="118" fill="#f6f1e6" font-family="Georgia, serif" font-size="15">Verified PR</text>
  <text x="632" y="142" fill="#cfc7b6" font-family="IBM Plex Mono, monospace" font-size="10.5">Bound to exact SHA</text>
  <text x="632" y="160" fill="#cfc7b6" font-family="IBM Plex Mono, monospace" font-size="10.5">+ human merge</text>
</svg>"""


ARTICLES = [
    {
        "slug": "liquid-software-factory",
        "kicker": "Methodology · Git commit 9904a93 (Sep 7, 2026)",
        "title": "What Is a Liquid Software Factory?",
        "standfirst": "Durable intent, disposable execution, singular authority, and deterministic convergence: why twenty parallel workers must never become twenty control planes.",
        "date": "2026-09-07",
        "meta": [
            ("Author", "Yossi Eliaz"),
            ("Git author date", "2026-09-07 (commit 9904a93) &amp; 2026-09-06 (cells 05f35f0)"),
            ("Primary source", '<a href="https://github.com/zozo123/ariflow-swfactory/blob/main/docs/liquid-methodology.md">docs/liquid-methodology.md</a>'),
        ],
        "og": "assets/og/liquid-factory-card.png",
        "body": f"""
<p><strong>Create entropy where exploration benefits from it; destroy entropy before promotion.</strong> That single rule summarizes the Liquid Software Factory methodology codified in <a href="https://github.com/zozo123/ariflow-swfactory/commit/9904a93e9821c99b5fe119879b628734dcaeb64f">commit <code>9904a93</code></a> inside <a href="https://github.com/zozo123/ariflow-swfactory"><code>zozo123/ariflow-swfactory</code></a> (Git author date: September 7, 2026; documented here as public repository history rather than an external priority claim).</p>

<blockquote>Parallelism is cheap. Authority is singular. Twenty workers may explore candidate fixes; they do not get twenty schedulers, twenty Cell epochs, or twenty competing rights to publish to <code>main</code>.</blockquote>

<figure class="diagram-figure">{ARCH_SVG}<figcaption class="diagram-caption">Fig. 1 — Separating broad exploratory entropy inside disposable sandboxes from singular epoch-fenced verification and human promotion.</figcaption></figure>

<h2>1. Disposable execution vs. durable control plane</h2>
<p>Traditional CI assumes a runner mirrors a branch. Autonomous software engineering breaks that assumption: coding agents crash mid-edit, retry across providers, or diverge across parallel speculative attempts. Liquid development separates what is allowed to vanish from what must stay immutable:</p>

<div class="table-scroll"><table class="matrix-table"><thead><tr><th>Disposable / revisable motion</th><th>Durable control-plane record</th></tr></thead><tbody>
<tr><td>Worker processes and model sessions</td><td>Work order and stable <strong>Factory Cell</strong> identity (<code>issue x target</code>)</td></tr>
<tr><td>Sandboxes, VMs, containers, leases</td><td>Monotonic <code>epoch</code>, owner, policy, and accepted-input digests</td></tr>
<tr><td>Candidate branches and speculative diffs</td><td>Approved <code>intent.md</code> and <code>plan.json</code> revisions</td></tr>
<tr><td>An individual sandbox execution attempt</td><td>Airflow lifecycle state, operation journal, and delivery receipts</td></tr>
</tbody></table></div>

<h2>2. Epoch fencing and recovering by observation</h2>
<p>Every external side effect carries a three-part identity conceptualizing ownership, generation, and action: <code>(cell_id, epoch, operation_key)</code>. Fencing, idempotency, and observation solve three distinct failure modes:</p>
<ul>
  <li><strong>Fencing</strong> rejects a returning stale worker from epoch 3 once takeover advances the Cell to epoch 4 — even if that worker presents an otherwise valid idempotency key.</li>
  <li><strong>Idempotency</strong> ensures repeated attempts within the same authorized epoch converge without duplicating side effects.</li>
  <li><strong>Observation</strong> reconciles ambiguous crashes by inspecting external SCM state first and recording <code>committed</code>, <code>definitely_absent</code>, <code>divergent</code>, or unresolved <code>in_doubt</code> repair debt surfaced in <code>swf attention</code>.</li>
</ul>

<h2>Interactive Architecture &amp; Lineage Explorer</h2>
<div class="observatory" data-observatory="arch"></div>
""",
    },
    {
        "slug": "physics-of-software-factories",
        "kicker": "Physics of Control · Commits 22f0109 & edb1fa0 (Sep 2026)",
        "title": "The Physics of Autonomous Engineering",
        "standfirst": "How Liquid Annealing and Phase-Aware Control turn defect counts, surface area, and verifier disagreement into measurable, strictly search-only feedback.",
        "date": "2026-09-20",
        "meta": [
            ("Author", "Yossi Eliaz"),
            ("Git author dates", "2026-09-16 (22f0109) &amp; 2026-09-20 (edb1fa0)"),
            ("Modules", '<a href="https://github.com/zozo123/ariflow-swfactory/blob/main/src/swfactory/liquid_annealing.py">liquid_annealing.py</a> · <a href="https://github.com/zozo123/ariflow-swfactory/blob/main/src/swfactory/phase_control.py">phase_control.py</a>'),
        ],
        "og": "assets/og/physics-factory-card.png",
        "body": """
<p>Calling an AI workflow “liquid” or “annealed” is empty metaphor unless it produces falsifiable diagnostics. In <code>zozo123/ariflow-swfactory</code> (<a href="https://github.com/zozo123/ariflow-swfactory/commit/22f01091034b84e405c7fc31748966e044160558"><code>22f0109</code></a> and <a href="https://github.com/zozo123/ariflow-swfactory/commit/edb1fa0"><code>edb1fa0</code></a>), review convergence and swarm search posture emit dimensionless order parameters mirrored across Python (<code>swfactory.phase_control</code>) and Rust (<code>swf_domain::phase_control</code>).</p>

<blockquote>Every phase assessment emits <code>{"authority": "search-only"}</code>. <em>Crystal</em> means “verify exact bytes now” — never permission to skip a human gate or self-merge.</blockquote>

<h2>Interactive Liquid Annealing &amp; Phase Simulator</h2>
<p>Adjust blockers, major defects, diff breadth, risky files, and test status below. This runs the exact formulas implemented in <code>src/swfactory/liquid_annealing.py</code>:</p>
<div class="observatory" data-observatory="liquid"></div>

<h2>1. The dimensionless annealing equations</h2>
<pre><code>defect_energy    = 8*blockers + 3*majors + 0.75*minors + 0.10*nits + (8 if !tests_green)
surface_penalty  = min(1, 0.65 * min(changed_files/20, 1) + 0.35 * min(risky_files/6, 1))
temperature T    = min(1, defect_energy / (defect_energy + 5) + 0.25 * surface_penalty)
beta             = min(20, 1 / max(T, 0.05))
order_parameter  = max(0, 1 - T)
driving_force    = max(0.05, min(1, (tests_green + lane_coverage + 1/(1 + defect_energy)) / 3))
barrier          = (surface_penalty + 0.05)^3 / driving_force^2
crossing_prob    = exp(-barrier / max(T, 0.05))</code></pre>

<h2>2. Six phases &amp; hysteresis</h2>
<div class="table-scroll"><table class="matrix-table"><thead><tr><th>Phase</th><th>Observable meaning</th><th>Control Mode</th><th>Failure if misread</th></tr></thead><tbody>
<tr><td><code>gas</code></td><td>High candidate dispersion, weak coherence</td><td><code>diverge</code> / <code>measure</code></td><td>Converging too early and losing independent hypotheses</td></tr>
<tr><td><code>liquid</code></td><td>Mobile exploration with useful specialist structure</td><td><code>anneal</code></td><td>Over-constraining search before structure settles</td></tr>
<tr><td><code>critical</code></td><td>Blockers, red tests, high disagreement or supercritical branching (<code>R &gt;= 1</code>)</td><td><code>measure</code></td><td>Spawning unmeasured workers instead of auditing verifiers</td></tr>
<tr><td><code>glass</code></td><td>Same material-defect signature repeats; stalled mobility</td><td><code>perturb</code></td><td>Mistaking stasis for finished stability</td></tr>
<tr><td><code>jammed</code></td><td>Budget/cleanup/queue debt dominates progress</td><td><code>drain</code></td><td>Pushing more work onto a saturated factory</td></tr>
<tr><td><code>crystal</code></td><td>Tests green, all specialist lanes complete, zero blockers/majors</td><td><code>verify</code></td><td>Confusing clean heuristics with formal proof or merge permission</td></tr>
</tbody></table></div>

<p>To stop noisy snapshots from oscillating across transitions, <code>phase_control.py</code> encodes asymmetric hysteresis bands: transitions directly into <code>crystal</code> or <code>jammed</code> happen without artificial delay, while leaving <code>glass</code>, <code>jammed</code>, or <code>crystal</code> requires stronger order/debt reversal.</p>
""",
    },
    {
        "slug": "linear-to-dynamic-graphs",
        "kicker": "Execution Graphs · Commits dada479 & c4ee502 (Oct 2026)",
        "head_title": "Linear Pipelines to Dynamic Execution Graphs",
        "title": "From Linear Pipelines to Dynamic Graphs & Forkable Compute",
        "standfirst": "Why generating per-issue Airflow DAG Python files breaks at scale — and how fixed lifecycle graphs host validated Plan.work DAGs and speculative fork waves.",
        "date": "2026-10-16",
        "meta": [
            ("Author", "Yossi Eliaz"),
            ("References", "Airflow Summit 2026 · Cambridge SRG · Oct 2026 commits dada479, c4ee502"),
            ("Docs", '<a href="https://github.com/zozo123/ariflow-swfactory/blob/main/docs/lifecycle.md">lifecycle.md</a> · <a href="https://github.com/zozo123/cam-talk-london-26/tree/main/speculative-sandboxes">Cambridge papers</a>'),
        ],
        "og": "assets/og/dynamic-graphs-card.png",
        "body": f"""
<p>Early AI coding loops look linear: prompt, edit, test, pray. Yet real repository work splits cleanly into independent leaves — tests, schema updates, docs, isolated adapters — while the <em>governance lifecycle</em> (intake, human intent gate, plan gate, build/review, delivery, cleanup) must remain predictable. Dynamically rewriting Airflow Python DAG files for every issue creates scheduler churn and unbounded DAG cardinality.</p>

<figure class="diagram-figure">{GRAPH_SVG}<figcaption class="diagram-caption">Fig. 2 — Fixed Airflow scheduling above data-only Plan.work DAGs (max 64 nodes) and opt-in swfactory.fork_wave child forks.</figcaption></figure>

<h2>1. Fixed control graph, dynamic data graph</h2>
<p>As documented in <a href="https://github.com/zozo123/ariflow-swfactory/blob/main/docs/lifecycle.md"><code>docs/lifecycle.md</code></a>, <code>swfactory</code> keeps the Airflow DAG topology constant per blueprint while validating each issue's <code>plan.json</code> as an explicit data DAG (<code>&lt;= 64</code> nodes, rejecting cycles, undeclared files, duplicate IDs, and missing dependencies). Work nodes declare a <code>parallel_safe</code> hint — always safe to serialize, or fanned out when admission gates pass.</p>

<h2>2. Hard admission gates for fork waves</h2>
<p>Codified in <a href="https://github.com/zozo123/ariflow-swfactory/commit/c4ee502c3845bfb0ea1234d6c32cce7e7f71b3bc">commit <code>c4ee502</code></a> (Oct 16, 2026) and generalized in the Cambridge companion papers (<a href="https://github.com/zozo123/cam-talk-london-26/blob/main/speculative-sandboxes/acceptance-aware-forkable-compute.pdf">Speculative Sandboxes</a> &amp; <a href="https://github.com/zozo123/cam-talk-london-26/blob/main/speculative-sandboxes/physics-guided/evidence-frontiers.pdf">Evidence Frontiers</a>), a wave only forks when every boundary holds:</p>
<ul>
  <li><strong>Immutable parent checkpoint:</strong> parent parked cleanly; every child verifies <code>HEAD == checkpoint</code> before launching an agent.</li>
  <li><strong>Budget &amp; lease isolation:</strong> sibling leases expire no later than the stage TTL and carry deterministic idempotency keys.</li>
  <li><strong>Credential-free children:</strong> workers fork without publishing tokens (<code>noEnv</code>); only the parent verifies unified diffs and delivers.</li>
</ul>

<h2>Interactive Fork Count vs. Effective Evidence</h2>
<div class="observatory" data-observatory="evidence"></div>
""",
    },
    {
        "slug": "software-factory-glossary",
        "kicker": "Taxonomy & Primitive Matrix · Architecture Reference",
        "head_title": "Factory Glossary: Cells, Sandboxes & Leases",
        "title": "Software Factory Glossary: Cells vs. Sandboxes vs. Machines",
        "standfirst": "Why a Factory Cell is not a container, a Lease is not current epoch authority, and generating a candidate never confers merge permission.",
        "date": "2026-11-28",
        "meta": [
            ("Author", "Yossi Eliaz"),
            ("Sources", '<a href="https://github.com/zozo123/ariflow-swfactory/blob/main/docs/system-map.md">system-map.md</a> · <a href="https://github.com/zozo123/ariflow-swfactory/blob/main/docs/liquid-methodology.md">liquid-methodology.md</a> · <a href="https://github.com/zozo123/forgefs">ForgeFS</a>'),
        ],
        "og": "assets/og/glossary-card.png",
        "body": """
<p>Most confusion in agentic infrastructure comes from collapsing four separate abstractions — <em>work identity</em>, <em>execution isolation</em>, <em>workspace versioning</em>, and <em>mutation authority</em> — onto one box called “the sandbox.”</p>

<h2>1. Primitive comparison matrix</h2>
<div class="table-scroll"><table class="matrix-table"><thead><tr><th>Primitive</th><th>Identity unit</th><th>Survives crash?</th><th>Owns merge / external write?</th><th>Example open artifact</th></tr></thead><tbody>
<tr><td><strong>Factory Cell</strong></td><td><code>issue x target</code> repo</td><td>Yes (control-plane DB)</td><td>Tracks monotonic <code>epoch</code> &amp; repair debt</td><td><code>swfactory/cells.py</code></td></tr>
<tr><td><strong>Execution Sandbox</strong></td><td>Scoped process / microVM / container</td><td>No — disposable</td><td>Never holds ambient publication keys</td><td>Airflow <code>SandboxToolset #68847</code>, Crabbox</td></tr>
<tr><td><strong>Content-Addressed Workspace</strong></td><td>BLAKE3 snapshot + named ref CAS</td><td>Yes — on-disk object store</td><td>Refuses check-in on stale read deps (exit 4)</td><td><code>ForgeFS v0.4.0</code></td></tr>
<tr><td><strong>Worktree / Branch</strong></td><td>Git checkout + mutable ref</td><td>Local disk</td><td>Mutable unless protected on host</td><td>Git / <code>candidate_worktree.py</code></td></tr>
<tr><td><strong>Worker / Lease</strong></td><td>Time-bounded token &amp; agent call</td><td>Expires or revoked</td><td>Subject to host epoch fence</td><td><code>swfactory/credential_lease.py</code></td></tr>
</tbody></table></div>

<h2>2. Authoritative terminology</h2>
<div class="table-scroll"><table class="matrix-table"><thead><tr><th>Term</th><th>Exact definition</th><th>Common conflation avoided</th></tr></thead><tbody>
<tr><td><strong>Search vs. Authority</strong></td><td>Search proposes reversible candidates; authority binds durable state or external effects through policy and epoch gates.</td><td>Letting an LLM reviewer score double as deploy permission.</td></tr>
<tr><td><strong>Epoch &amp; Fence</strong></td><td>Monotonic generation checked at the mutation boundary: rejects stale owners from earlier epochs.</td><td>Confusing an idempotency key with live ownership authority.</td></tr>
<tr><td><strong>Entropy Token</strong></td><td>Noise/prompt seed that diversifies search trajectories.</td><td>Treating sampling variety as independent statistical proof.</td></tr>
<tr><td><strong>Objective Digest</strong></td><td>Content-addressed hash of the loss/test specification comparing candidates.</td><td>Letting workers mutate tests mid-flight so broken code passes.</td></tr>
<tr><td><strong>Execution vs. Evidence Frontier</strong></td><td>Speculative branches may run ahead; trusted progress crosses only externally verified edges.</td><td>Counting unverified speculative descendants toward readiness.</td></tr>
<tr><td><strong>Delivery Guard &amp; Ratchet</strong></td><td>Host-side verification reverting net test regressions and refusing protected-path edits using raw patch bytes.</td><td>Trusting a sandboxed agent's own test summary.</td></tr>
<tr><td><strong>Evidence-Aware MapReduce</strong></td><td>Associative Gaussian/Wald precision pooling rejecting overlapping <code>evidence_ids</code> and preserving lineage.</td><td>Treating repeated shared failures across forks as unanimous consensus.</td></tr>
</tbody></table></div>
""",
    },
    {
        "slug": "factory-chronology",
        "kicker": "Public Lineage & Attribution Record · 2026",
        "head_title": "History & Lineage: Sandboxes to Liquid SWFactory",
        "title": "History & Lineage: Airflow Sandboxes to Liquid SWFactory & ForgeFS",
        "standfirst": "Tracing how upstream execution isolation, durable Factory Cells, Liquid Annealing, forkable sandboxes, and formal verification evolved across public commits and papers.",
        "date": "2026-11-28",
        "meta": [
            ("Author", "Yossi Eliaz"),
            ("Scope note", "Git author dates record repository history cleanly, distinct from external product launches"),
        ],
        "og": "assets/og/chronology-card.png",
        "body": """
<p>Public intellectual history is clearest when primary commits, upstream pull requests, peer-reviewed publications, and conference papers sit side by side without conflating internal proprietary work and public research.</p>

<blockquote>Note on dates: commit timestamps cited below are verified <strong>Git author dates</strong> in public repositories (<code>zozo123/*</code>, <code>apache/airflow</code>, <code>bazelbuild/bazel</code>), recorded honestly alongside public conference and arXiv timestamps rather than claimed as legal priority over third-party launches.</blockquote>

<h2>Interactive Stack &amp; Public Chronology Explorer</h2>
<div class="observatory" data-observatory="arch"></div>

<h2>Verified progression across layers</h2>
<ol>
  <li><strong>Stage 1 — Upstream Isolation &amp; Build Determinism:</strong> Landed <a href="https://github.com/apache/airflow/pull/68847"><code>SandboxToolset (#68847)</code></a> in Apache Airflow (Aug 13, 2026) plus Islo/Boat/OpenSandbox/OpenShell backends, <a href="https://github.com/zozo123/zozo123/blob/main/UPSTREAM.md#bazelbuildbazel--7-landed-via-copybara">Bazel Copybara reproducibility fixes</a>, and 66 PRs in OpenClaw Crabbox.</li>
  <li><strong>Stage 2 — Durable Software Factory Control Plane:</strong> Released <code>swfactory 1.0</code> (Sep 3, commit <code>273d7ed</code>) and Factory Cell / epoch fencing (Sep 6, commit <code>05f35f0</code>), proving Airflow could own lifecycle retries while sandboxes stayed ephemeral.</li>
  <li><strong>Stage 3 — Liquid Methodology &amp; Phase-Aware Control:</strong> Codified <a href="../liquid-software-factory/">Liquid methodology</a> (Sep 7, <code>9904a93</code>), <a href="../physics-of-software-factories/">Liquid annealed review</a> (Sep 16, <code>22f0109</code>), and cross-language Python/Rust <a href="https://github.com/zozo123/ariflow-swfactory/blob/main/docs/phase-control.md">phase control</a> (Sep 20, <code>edb1fa0</code>).</li>
  <li><strong>Stage 4 — Forkable Compute, Four Doors &amp; Formal Proof Suites:</strong> Authored <a href="https://arxiv.org/abs/2607.09689"><code>arXiv:2607.09689</code></a>, Cambridge SRG speculative papers (Oct 13–15), live <a href="https://github.com/zozo123/ariflow-swfactory/commit/c4ee502c3845bfb0ea1234d6c32cce7e7f71b3bc"><code>fork_wave</code></a> execution (Oct 16), Zenity NYC verification boundary paper (Oct 21), <a href="https://github.com/zozo123/forgefs">ForgeFS v0.4.0</a> concurrent stale-read refusal, and <a href="https://zozo123.github.io/deltaos-gym/">DeltaOS Gym</a> CBMC/eBPF grading.</li>
</ol>
""",
    },
    {
        "slug": "evidence-and-authority",
        "kicker": "Trust Boundaries · Building the Factory That Builds the Product",
        "title": "Evidence, Verification & Publication Boundaries",
        "standfirst": "Why generating a candidate, running its verifier, and authorizing publication must occupy disjoint trust zones across SWFactory, ForgeFS, NYC Four Doors, and DeltaOS Gym.",
        "date": "2026-11-28",
        "meta": [
            ("Author", "Yossi Eliaz"),
            ("Artifacts", '<a href="https://github.com/zozo123/nyc-talk">nyc-talk</a> · <a href="https://github.com/zozo123/boltzmann-mapreduce">boltzmann-mapreduce</a> · <a href="https://github.com/zozo123/deltaos-gym">deltaos-gym</a> · <a href="https://github.com/zozo123/forgefs">forgefs</a>'),
        ],
        "og": "assets/og/evidence-authority-card.png",
        "body": f"""
<p>In both single-agent runs and forkable multi-agent campaigns, failures happen when an untrusted workspace supplies the standards used to judge it. Four independent projects in this portfolio enforce the same architectural boundary from different angles:</p>

<figure class="diagram-figure">{TRUST_SVG}<figcaption class="diagram-caption">Fig. 3 — Separating untrusted workspace execution from host verification, stale-read refusal, and signed human merge authority.</figcaption></figure>

<h2>1. The Four Doors (Zenity NYC paper)</h2>
<p>In <a href="https://github.com/zozo123/nyc-talk/blob/main/paper/paper.pdf"><em>Your Agent Escaped Without Escaping the Sandbox</em></a>, even a worker trapped inside a networkless bubblewrap sandbox with a read-only checker flipped <code>FAIL</code> to <code>PASS</code> simply by editing <code>expected.json</code> inside its writable <code>/work</code> directory. Keeping truth in an external controller process (<code>CASES</code> outside <code>/work</code>) rejected the broken binary immediately.</p>

<h2>2. Host-side harnesses inside SWFactory</h2>
<ul>
  <li><strong>Dialect Card &amp; Requirement Trace:</strong> renders immutable commands and maps planned tests by JUnit ID against the reviewed commit.</li>
  <li><strong>Ratchet:</strong> keeps a repair only if it produces a net gain (losing 1 test requires gaining 3) and reverts regressions immediately on the host.</li>
  <li><strong>Delivery Guard &amp; Adherence Audit:</strong> verifies base-passing tests stay green and inspects raw <code>format-patch</code> bytes on the host to reject edits to protected paths.</li>
</ul>

<h2>3. Concurrent stale-read refusal &amp; formal kernel proof receipts</h2>
<p><a href="https://github.com/zozo123/forgefs">ForgeFS</a> records every read dependency in a session and refuses check-in (exit code <code>4</code>) when a read input changed concurrently, while preserving losing writers as forks. <a href="https://zozo123.github.io/deltaos-gym/">DeltaOS Gym</a> grades Linux and eBPF tasks with CBMC model checking over all inputs plus the Linux 7.1.4 kernel verifier — rejecting 71/71 invalid candidates across 355 runs while accepting 85/85 valid implementations.</p>

<h2>Interactive Evidence Pooling vs. Duplicated Forks</h2>
<div class="observatory" data-observatory="evidence"></div>
""",
    },
]


def render_article(art: dict, idx: int, all_articles: list[dict]) -> str:
    prev_art = all_articles[idx - 1] if idx > 0 else None
    next_art = all_articles[idx + 1] if idx + 1 < len(all_articles) else None
    nav_cards = []
    if prev_art:
        nav_cards.append(
            f'<a class="series-link" href="../{h(prev_art["slug"])}/"><span class="series-dir">← Previous</span><span class="series-title">{h(prev_art["title"])}</span></a>'
        )
    nav_cards.append(
        '<a class="series-link" href="../#factories"><span class="series-dir">↑ Index</span><span class="series-title">Collected Works &amp; Observatory</span></a>'
    )
    if next_art:
        nav_cards.append(
            f'<a class="series-link" href="../{h(next_art["slug"])}/"><span class="series-dir">Next →</span><span class="series-title">{h(next_art["title"])}</span></a>'
        )

    ld = {
        "@context": "https://schema.org",
        "@type": "TechArticle",
        "headline": art["title"],
        "description": art["standfirst"],
        "datePublished": art["date"],
        "url": f"{SITE}{art['slug']}/",
        "image": f"{SITE}{art['og']}",
        "author": {"@type": "Person", "@id": f"{HOME}#person", "name": NAME, "jobTitle": "Principal Engineer, AI Systems"},
    }
    meta_html = " &nbsp;·&nbsp; ".join(f"<span><strong>{h(k)}:</strong> {v}</span>" for k, v in art["meta"])
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<meta name="theme-color" content="#f6f1e6">
<title>{h(art.get("head_title", art["title"]))} — {h(NAME)}</title>
<meta name="description" content="{h(art["standfirst"])}">
<meta name="author" content="{h(NAME)}">
<link rel="canonical" href="{SITE}{h(art['slug'])}/">
<meta property="og:type" content="article">
<meta property="og:site_name" content="{h(NAME)}">
<meta property="og:title" content="{h(art['title'])}">
<meta property="og:description" content="{h(art['standfirst'])}">
<meta property="og:url" content="{SITE}{h(art['slug'])}/">
<meta property="og:image" content="{SITE}{h(art['og'])}">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="../assets/favicon.svg" type="image/svg+xml">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Fraunces:ital,opsz,wght@0,9..144,300..900;1,9..144,300..900&amp;family=Spectral:ital,wght@0,300;0,400;0,500;1,300;1,400&amp;family=IBM+Plex+Mono:wght@400;500;600&amp;display=swap" rel="stylesheet">
<link rel="stylesheet" href="../css/style.css">
<link rel="stylesheet" href="../css/visuals.css">
<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False, separators=(",", ":"))}</script>
</head>
<body>
<a class="skip-link mono" href="#main">Skip to content</a>
<header class="masthead">
  <div class="masthead-inner">
    <a class="mono mast-id" href="../">Y.&nbsp;Eliaz — Collected&nbsp;Works</a>
    <nav class="mast-nav mono" aria-label="Primary">
      <a href="../#factories">§01 Factories</a>
      <a href="../#writing">§02 Agents</a>
      <a href="../#science">§03 Papers</a>
      <a href="../#talks">§05 Talks</a>
      <a href="{HOME}">Profile&nbsp;↗</a>
      <a class="mast-gh" href="https://github.com/zozo123">GitHub&nbsp;↗</a>
    </nav>
  </div>
</header>
<main id="main" class="article-main">
  <p class="article-crumb"><a href="../">Collected Works</a> / <a href="../#factories">Software Factories &amp; Forkable Compute</a></p>
  <p class="article-kicker">{h(art["kicker"])}</p>
  <h1 class="article-title">{h(art["title"])}</h1>
  <p class="article-standfirst">{h(art["standfirst"])}</p>
  <div class="article-meta-bar">{meta_html}</div>
  <article class="article-body">
    {art["body"].strip()}
  </article>
  <nav class="series-nav" aria-label="Series navigation">
    {''.join(nav_cards)}
  </nav>
</main>
<footer class="colophon">
  <div class="asterism mono" aria-hidden="true">✻&nbsp;&nbsp;✻&nbsp;&nbsp;✻</div>
  <p class="mono colophon-note">© {h(NAME)} · Canonical publication layer at zozo123.github.io</p>
</footer>
<script defer src="../js/observatory.js"></script>
</body>
</html>
"""


def build_all() -> list[str]:
    paths: list[str] = []
    for idx, art in enumerate(ARTICLES):
        out_dir = ROOT / art["slug"]
        out_dir.mkdir(parents=True, exist_ok=True)
        out_file = out_dir / "index.html"
        out_file.write_text(render_article(art, idx, ARTICLES), encoding="utf-8")
        paths.append(f"{art['slug']}/index.html")
    return paths


if __name__ == "__main__":
    written = build_all()
    print(f"wrote {len(written)} article pages: {', '.join(written)}")
