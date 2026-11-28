/* Interactive Observatory widgets for zozo123.github.io.
 * Pure vanilla DOM + SVG rendering matching zozo123/ariflow-swfactory
 * (src/swfactory/liquid_annealing.py, phase_control.py) and arXiv:2607.09689.
 */
((rootScope) => {
  const ARCH_LAYERS = [
    {
      id: "intent", step: "01 · INTENT & GATES", name: "Work Orders & Factory Cells",
      summary: "Durable issue x target identity lives in a Factory Cell with monotonic epoch fencing and human intent/plan gates. Workers and containers are disposable; intent and accepted-input digests survive failure.",
      scope: "Implemented in swfactory/cells.py (Sep 6, 2026 commit 05f35f0) and docs/liquid-methodology.md (Sep 7, 2026 commit 9904a93).",
      links: [{ label: "Liquid methodology", url: "/liquid-software-factory/" }, { label: "SWFactory cells.py", url: "https://github.com/zozo123/ariflow-swfactory/blob/main/src/swfactory/cells.py" }]
    },
    {
      id: "scheduler", step: "02 · LIFECYCLE", name: "Fixed Airflow Control Graph",
      summary: "Apache Airflow remains the sole lifecycle scheduler (setup -> intent -> gate -> spec -> plan -> gate -> build_and_test -> review -> deliver). Per-issue Plan.work graphs stay data (max 64 DAG nodes), preventing scheduler churn.",
      scope: "Pinned Airflow 3.3.2 + upstream SandboxToolset #68847 merged Aug 13, 2026; Plan.work validated in swfactory/models.py.",
      links: [{ label: "Linear to dynamic graphs", url: "/linear-to-dynamic-graphs/" }, { label: "Airflow PR #68847", url: "https://github.com/apache/airflow/pull/68847" }]
    },
    {
      id: "sandboxes", step: "03 · EXECUTION", name: "Disposable Cells, Forks & Workspaces",
      summary: "Sandboxes isolate untrusted builds; ForgeFS prevents stale reads and preserves losing concurrent agent edits as explicit forks; opt-in fork_wave fans parallel-safe nodes out over live snapshot providers.",
      scope: "ForgeFS v0.4.0 (Rust CLI), fork_wave.py (Oct 16, 2026 commit c4ee502, experimental on Boat), Cambridge Speculative Sandboxes papers (Oct 13, 2026).",
      links: [{ label: "ForgeFS repo", url: "https://github.com/zozo123/forgefs" }, { label: "Cambridge papers", url: "https://github.com/zozo123/cam-talk-london-26/tree/main/speculative-sandboxes" }]
    },
    {
      id: "anneal", step: "04 · CONVERGENCE", name: "Liquid Annealing & Phase Control",
      summary: "Correctness, verification, and risk specialist lanes fan in deterministically. Dimensionless diagnostics (defect energy, surface penalty, driving force, phase & control mode) guide search under a hard search-only authority boundary.",
      scope: "Implemented in swfactory/liquid_annealing.py (Sep 16, 2026) and phase_control.py (Sep 20, 2026 commit edb1fa0); mirrored in Rust swf_domain.",
      links: [{ label: "Physics of factories", url: "/physics-of-software-factories/" }, { label: "liquid_annealing.py", url: "https://github.com/zozo123/ariflow-swfactory/blob/main/src/swfactory/liquid_annealing.py" }]
    },
    {
      id: "verify", step: "05 · EVIDENCE & MERGE", name: "External Verifiers & Singular Authority",
      summary: "Generating a patch never buys permission to merge it. Host Delivery Guards check exact patches outside the child, Evidence-Aware MapReduce rejects duplicated evidence IDs, and DeltaOS Gym proves behavior with CBMC and Linux 7.1.4.",
      scope: "arXiv:2607.09689, Zenity NYC paper (Oct 21, 2026), DeltaOS Gym (0/71 wrong accepted across 355 runs), Ratchet & Delivery Guard.",
      links: [{ label: "Evidence & authority", url: "/evidence-and-authority/" }, { label: "arXiv:2607.09689", url: "https://arxiv.org/abs/2607.09689" }, { label: "DeltaOS Gym", url: "https://zozo123.github.io/deltaos-gym/" }]
    }
  ];

  const TIMELINE = [
    { date: "2026-06-17 · arXiv", title: "Evidence-Aware MapReduce", meta: "arXiv:2607.09689 separates snapshot fork fan-out from independent evidence." },
    { date: "2026-07-10 · Talk", title: "Airflow Sandbox Townhall", meta: "Public talk on ephemeral sandbox execution and parallel fan-out/fan-in." },
    { date: "2026-08-13 · Upstream", title: "Airflow SandboxToolset (#68847)", meta: "Merged shell/file sandbox boundary into Apache Airflow." },
    { date: "2026-09-03 · Commit 273d7ed", title: "SWFactory 1.0 Architecture", meta: "Fixed Airflow DAGs, Delivery Guard, Ratchet, Requirement Trace." },
    { date: "2026-09-06 · Commit 05f35f0", title: "Factory Cells & Epoch Fencing", meta: "Durable issue x target identity with SQLite journal and stale-writer refusal." },
    { date: "2026-09-07 · Commit 9904a93", title: "Liquid Software Factory", meta: "Canonical methodology: create entropy in search, destroy entropy before promotion." },
    { date: "2026-09-16 · Commit 22f0109", title: "Liquid Annealed Review", meta: "Specialist lanes, defect energy, nucleation barrier, crystallization rules." },
    { date: "2026-09-20 · Commit edb1fa0", title: "Phase-Aware Control", meta: "6 phases, 7 search-only modes, hysteresis; Python & Rust contract parity." },
    { date: "2026-10-13 · Papers", title: "Cambridge Speculative Papers", meta: "Acceptance-Aware Forkable Compute & Evidence Frontiers." },
    { date: "2026-10-16 · Commit c4ee502", title: "Parallel Fork Wave Execution", meta: "Plan.work parallel_safe fan-out over live forkable sandboxes." },
    { date: "2026-10-21 · Paper + Lab", title: "Zenity NYC Four Doors", meta: "Controller verification outside child folder; key, folder, wire, verdict." },
    { date: "2026-11 · Systems", title: "ForgeFS v0.4 & DeltaOS Gym", meta: "Content-addressed stale-read refusal & CBMC/eBPF Linux 7.1.4 grading." }
  ];

  const MODE_MAP = { gas: "measure", liquid: "anneal", critical: "measure", crystal: "verify", glass: "perturb", jammed: "drain" };
  const PRESETS = {
    gas: { label: "Open Lanes (Gas)", blockers: 0, majors: 0, minors: 1, changedFiles: 4, riskyFiles: 0, testsGreen: true, laneCoverage: 2 / 3, stagnated: false, exhausted: false },
    liquid: { label: "Active Review (Liquid)", blockers: 0, majors: 2, minors: 3, changedFiles: 8, riskyFiles: 1, testsGreen: true, laneCoverage: 1, stagnated: false, exhausted: false },
    critical: { label: "Red Suite (Critical)", blockers: 1, majors: 1, minors: 2, changedFiles: 12, riskyFiles: 3, testsGreen: false, laneCoverage: 1, stagnated: false, exhausted: false },
    glass: { label: "Repeated Loop (Glass)", blockers: 0, majors: 2, minors: 1, changedFiles: 6, riskyFiles: 2, testsGreen: true, laneCoverage: 1, stagnated: true, exhausted: false },
    jammed: { label: "Budget Gone (Jammed)", blockers: 1, majors: 2, minors: 4, changedFiles: 18, riskyFiles: 4, testsGreen: false, laneCoverage: 1, stagnated: true, exhausted: true },
    crystal: { label: "Ready to Verify (Crystal)", blockers: 0, majors: 0, minors: 1, changedFiles: 5, riskyFiles: 0, testsGreen: true, laneCoverage: 1, stagnated: false, exhausted: false }
  };

  function evaluateAnnealing(obs) {
    const defectEnergy = 8 * obs.blockers + 3 * obs.majors + 0.75 * obs.minors + 0.1 * obs.nits + (obs.testsGreen ? 0 : 8);
    const surfacePenalty = Math.min(1, 0.65 * Math.min(obs.changedFiles / 20, 1) + 0.35 * Math.min(obs.riskyFiles / 6, 1));
    const temperature = Math.min(1, defectEnergy / (defectEnergy + 5) + 0.25 * surfacePenalty);
    const beta = Math.min(20, 1 / Math.max(temperature, 0.05));
    const order = Math.max(0, 1 - temperature);
    const drivingForce = Math.max(0.05, Math.min(1, ((obs.testsGreen ? 1 : 0) + obs.laneCoverage + 1 / (1 + defectEnergy)) / 3));
    const barrier = Math.pow(surfacePenalty + 0.05, 3) / Math.pow(drivingForce, 2);
    const crossing = Math.exp(-barrier / Math.max(temperature, 0.05));
    const actionable = obs.blockers + obs.majors;
    const crystallized = obs.testsGreen && obs.laneCoverage >= 1 && actionable === 0;
    const phase =
      obs.exhausted && !obs.testsGreen ? "jammed" :
      obs.blockers > 0 || !obs.testsGreen ? "critical" :
      obs.stagnated && actionable > 0 ? "glass" :
      crystallized ? "crystal" :
      actionable > 0 ? "liquid" : "gas";
    return { defectEnergy, surfacePenalty, temperature, beta, order, drivingForce, barrier, crossing, phase, mode: MODE_MAP[phase], crystallized, authority: "search-only" };
  }

  function equicorrelation(forks, rho, basePass) {
    const kEff = (n) => n / (1 + (n - 1) * rho);
    const passProb = (n) => 1 - Math.pow(1 - basePass, n);
    const effectiveK = kEff(forks);
    return { raw: forks, effectiveK, naivePass: passProb(forks), decorrelatedPass: passProb(effectiveK), kEff };
  }

  if (typeof module !== "undefined" && module.exports) {
    module.exports = { ARCH_LAYERS, TIMELINE, PRESETS, evaluateAnnealing, equicorrelation };
  }
  if (typeof document === "undefined") return;

  const esc = (s) => String(s).replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", "\"": "&quot;", "'": "&#39;" }[c]));
  const sliderHtml = (s, val) => `<div class="obs-field"><label for="${s.id}">${s.label}</label><output id="o-${s.id}"></output><input id="${s.id}" type="range" min="${s.min}" max="${s.max}" step="${s.step}" value="${val}"></div>`;
  const kpiHtml = (cards) => `<div class="obs-kpi-row">${cards.map(([id, lbl, cls]) => `<div class="obs-kpi"><span class="obs-kpi-l">${lbl}</span><span class="obs-kpi-v${cls ? " " + cls : ""}" id="${id}"></span></div>`).join("")}</div>`;
  const pathFrom = (pts) => pts.map(([x, y], i) => `${i ? "L" : "M"}${x.toFixed(1)},${y.toFixed(1)}`).join(" ");

  function mountArchitecture(root) {
    let activeId = "intent";
    const draw = () => {
      const active = ARCH_LAYERS.find((x) => x.id === activeId) || ARCH_LAYERS[0];
      root.innerHTML = `
        <div class="arch-nodes" role="tablist" aria-label="Architecture layers">
          ${ARCH_LAYERS.map((l) => `<button type="button" class="arch-node${l.id === active.id ? " is-active" : ""}" data-arch-id="${l.id}"><span class="arch-node-step">${l.step}</span><span class="arch-node-name">${esc(l.name)}</span></button>`).join("")}
        </div>
        <div class="arch-detail" role="tabpanel">
          <h4>${esc(active.name)}</h4>
          <p>${esc(active.summary)}</p>
          <p class="tl-meta" style="margin-top:8px;"><strong>Primary evidence &amp; scope:</strong> ${esc(active.scope)}</p>
          <div class="arch-links">${active.links.map((l) => `<a href="${esc(l.url)}">${esc(l.label)} →</a>`).join("")}</div>
        </div>
        <div class="timeline-rail" aria-label="Verifiable chronology">
          ${TIMELINE.map((t) => `<div class="tl-item"><span class="tl-date">${esc(t.date)}</span><span class="tl-title">${esc(t.title)}</span><p class="tl-meta">${esc(t.meta)}</p></div>`).join("")}
        </div>`;
      root.querySelectorAll("[data-arch-id]").forEach((btn) => btn.addEventListener("click", () => { activeId = btn.dataset.archId; draw(); }));
    };
    draw();
  }

  function renderLiquidSvg(res) {
    const xT = 56 + res.temperature * 520, yO = 175 - res.order * 130;
    const barW = Math.max(4, Math.min(520, res.crossing * 520));
    const col = res.phase === "crystal" ? "#7ef0c2" : res.phase === "jammed" || res.phase === "critical" ? "#ff806f" : "#e8b75a";
    const diag = pathFrom(Array.from({ length: 21 }, (_, i) => [56 + (i / 20) * 520, 175 - Math.max(0, 1 - i / 20) * 130]));
    return `<svg viewBox="0 0 640 220" role="img" aria-label="Thermodynamic annealing phase trajectory">
      <rect width="640" height="220" fill="#191510"/>
      <line x1="56" y1="175" x2="576" y2="175" stroke="#6f6657"/><line x1="56" y1="45" x2="56" y2="175" stroke="#6f6657"/>
      <path d="${diag}" fill="none" stroke="#b8892c" stroke-width="2" stroke-dasharray="4 4"/>
      <rect x="56" y="192" width="520" height="8" fill="#2d261e"/><rect x="56" y="192" width="${barW.toFixed(1)}" height="8" fill="${col}"/>
      <circle cx="${xT.toFixed(1)}" cy="${yO.toFixed(1)}" r="9" fill="${col}" stroke="#f6f1e6" stroke-width="2"/>
      <text x="56" y="25" fill="#e8b75a" font-family="IBM Plex Mono, monospace" font-size="11">ORDER PARAMETER (1 - T) VS EFFECTIVE TEMPERATURE T</text>
      <text x="56" y="189" fill="#cfc7b6" font-family="IBM Plex Mono, monospace" font-size="10">T = 0.0 (frozen)</text>
      <text x="488" y="189" fill="#cfc7b6" font-family="IBM Plex Mono, monospace" font-size="10">T = 1.0 (hot)</text>
      <text x="56" y="214" fill="#7ef0c2" font-family="IBM Plex Mono, monospace" font-size="10">CROSSING PROXY P = ${res.crossing.toFixed(3)} · BARRIER B = ${res.barrier.toFixed(3)}</text>
      <text x="${Math.min(430, Math.max(70, xT - 30)).toFixed(1)}" y="${Math.max(40, yO - 14).toFixed(1)}" fill="#f6f1e6" font-family="IBM Plex Mono, monospace" font-size="11">${res.phase.toUpperCase()} (${res.mode})</text>
    </svg>`;
  }

  function mountLiquidSim(root) {
    const state = { ...PRESETS.liquid, nits: 2 };
    const sliders = [
      { id: "la-blockers", key: "blockers", label: "Blockers (8 pts each)", min: 0, max: 5, step: 1 },
      { id: "la-majors", key: "majors", label: "Major findings (3 pts each)", min: 0, max: 8, step: 1 },
      { id: "la-minors", key: "minors", label: "Minor findings (0.75 pts)", min: 0, max: 10, step: 1 },
      { id: "la-changed", key: "changedFiles", label: "Changed files (/20 breadth)", min: 1, max: 25, step: 1 },
      { id: "la-risky", key: "riskyFiles", label: "Trust-boundary risky files (/6)", min: 0, max: 8, step: 1 }
    ];
    root.innerHTML = `<div class="obs-grid">
      <div class="obs-controls">
        <div class="obs-presets">${Object.entries(PRESETS).map(([k, p]) => `<button type="button" class="obs-chip${k === "liquid" ? " is-active" : ""}" data-preset="${k}">${p.label}</button>`).join("")}</div>
        ${sliders.map((s) => sliderHtml(s, state[s.key])).join("")}
        <div class="obs-toggles">
          <label><input type="checkbox" id="la-tests" checked> Tests green</label>
          <label><input type="checkbox" id="la-lanes" checked> All 3 lanes complete</label>
          <label><input type="checkbox" id="la-stagnated"> Stagnated signature</label>
          <label><input type="checkbox" id="la-exhausted"> Budget exhausted</label>
        </div>
      </div>
      <div class="obs-visual">
        ${kpiHtml([["k-phase", "Phase · Mode", "is-phase"], ["k-energy", "Defect Energy", ""], ["k-temp", "Temp T / Beta", ""], ["k-crys", "Crystallized?", ""]])}
        <div class="obs-svg-frame" id="la-svg"></div>
        <p class="obs-note">Exact equations from <code>src/swfactory/liquid_annealing.py</code>: <code>phase</code> and <code>control_mode</code> carry <strong><code>authority = "search-only"</code></strong>. Even when <code>crystal</code> is reached, Delivery Guard and human merge review still gate promotion.</p>
      </div>
    </div>`;

    const sync = () => {
      sliders.forEach((s) => { root.querySelector(`#o-${s.id}`).textContent = state[s.key]; });
      const res = evaluateAnnealing(state);
      root.querySelector("#k-phase").textContent = `${res.phase} → ${res.mode}`;
      root.querySelector("#k-energy").textContent = res.defectEnergy.toFixed(2);
      root.querySelector("#k-temp").textContent = `${res.temperature.toFixed(2)} / ${res.beta.toFixed(1)}`;
      root.querySelector("#k-crys").textContent = res.crystallized ? "YES (verify)" : "NO";
      root.querySelector("#la-svg").innerHTML = renderLiquidSvg(res);
    };
    sliders.forEach((s) => root.querySelector(`#${s.id}`).addEventListener("input", (e) => { state[s.key] = Number(e.target.value); sync(); }));
    [["#la-tests", "testsGreen"], ["#la-stagnated", "stagnated"], ["#la-exhausted", "exhausted"]].forEach(([sel, k]) =>
      root.querySelector(sel).addEventListener("change", (e) => { state[k] = e.target.checked; sync(); }));
    root.querySelector("#la-lanes").addEventListener("change", (e) => { state.laneCoverage = e.target.checked ? 1 : 2 / 3; sync(); });
    root.querySelectorAll("[data-preset]").forEach((btn) => btn.addEventListener("click", () => {
      Object.assign(state, PRESETS[btn.dataset.preset]);
      sliders.forEach((s) => { root.querySelector(`#${s.id}`).value = state[s.key]; });
      root.querySelector("#la-tests").checked = state.testsGreen;
      root.querySelector("#la-lanes").checked = state.laneCoverage >= 1;
      root.querySelector("#la-stagnated").checked = state.stagnated;
      root.querySelector("#la-exhausted").checked = state.exhausted;
      root.querySelectorAll("[data-preset]").forEach((b) => b.classList.toggle("is-active", b === btn));
      sync();
    }));
    sync();
  }

  function mountEvidenceSim(root) {
    const st = { forks: 8, rho: 0.70, basePass: 0.35 };
    const sliders = [
      { id: "ev-forks", key: "forks", label: "Parallel forked branches (k)", min: 1, max: 16, step: 1, fmt: (v) => String(v) },
      { id: "ev-rho", key: "rho", label: "Shared-prompt / evidence overlap (rho)", min: 0, max: 0.95, step: 0.05, fmt: (v) => v.toFixed(2) },
      { id: "ev-pass", key: "basePass", label: "Independent first-branch pass prob (p)", min: 0.05, max: 0.85, step: 0.05, fmt: (v) => `${Math.round(v * 100)}%` }
    ];
    root.innerHTML = `<div class="obs-grid">
      <div class="obs-controls">
        ${sliders.map((s) => sliderHtml(s, st[s.key])).join("")}
        <p class="obs-note">Under equicorrelation rho, effective sample size is <code>K_eff = k / (1 + (k - 1) * rho)</code> (GLS/equicorrelation check from <em>Speculative Sandboxes</em>), while overlapping <code>evidence_ids</code> are refused by <code>arXiv:2607.09689</code>.</p>
      </div>
      <div class="obs-visual">
        ${kpiHtml([["k-raw", "Raw Workers k", ""], ["k-keff", "Effective K_eff", "is-phase"], ["k-naive", "Naive Pass Est", ""], ["k-corr", "Decorrelated Pass", ""]])}
        <div class="obs-svg-frame" id="ev-svg"></div>
      </div>
    </div>`;

    const draw = () => {
      sliders.forEach((s) => { root.querySelector(`#o-${s.id}`).textContent = s.fmt(st[s.key]); });
      const eq = equicorrelation(st.forks, st.rho, st.basePass);
      root.querySelector("#k-raw").textContent = String(eq.raw);
      root.querySelector("#k-keff").textContent = eq.effectiveK.toFixed(2);
      root.querySelector("#k-naive").textContent = `${Math.round(eq.naivePass * 100)}%`;
      root.querySelector("#k-corr").textContent = `${Math.round(eq.decorrelatedPass * 100)}%`;
      const rawPts = Array.from({ length: 16 }, (_, i) => [56 + (i / 15) * 520, 192 - ((i + 1) / 16) * 112]);
      const effPts = Array.from({ length: 16 }, (_, i) => [56 + (i / 15) * 520, 192 - (eq.kEff(i + 1) / 16) * 112]);
      const [xNow, yNow] = effPts[st.forks - 1];
      root.querySelector("#ev-svg").innerHTML = `<svg viewBox="0 0 640 228" role="img" aria-label="Raw forks vs effective independent evidence curve">
        <rect width="640" height="228" fill="#191510"/>
        <text x="56" y="22" fill="#e8b75a" font-family="IBM Plex Mono, monospace" font-size="11">EFFECTIVE INFORMATION K_eff VS NAIVE WORKER COUNT k</text>
        <text x="56" y="42" fill="#ff806f" font-family="IBM Plex Mono, monospace" font-size="11">-- naive count (treats copies as independent)</text>
        <text x="56" y="60" fill="#7ef0c2" font-family="IBM Plex Mono, monospace" font-size="11">— K_eff = k / (1 + (k - 1)*rho) = ${eq.effectiveK.toFixed(2)} independent eq.</text>
        <line x1="56" y1="192" x2="576" y2="192" stroke="#6f6657"/><line x1="56" y1="74" x2="56" y2="192" stroke="#6f6657"/>
        <path d="${pathFrom(rawPts)}" fill="none" stroke="#ff806f" stroke-width="2" stroke-dasharray="5 4"/>
        <path d="${pathFrom(effPts)}" fill="none" stroke="#7ef0c2" stroke-width="3"/>
        <circle cx="${xNow.toFixed(1)}" cy="${yNow.toFixed(1)}" r="7" fill="#7ef0c2" stroke="#f6f1e6" stroke-width="2"/>
        <text x="56" y="212" fill="#cfc7b6" font-family="IBM Plex Mono, monospace" font-size="10">k = 1 worker</text>
        <text x="512" y="212" fill="#cfc7b6" font-family="IBM Plex Mono, monospace" font-size="10">k = 16 workers</text>
      </svg>`;
    };
    sliders.forEach((s) => root.querySelector(`#${s.id}`).addEventListener("input", (e) => { st[s.key] = Number(e.target.value); draw(); }));
    draw();
  }

  function initObservatory(container) {
    const mode = container.dataset.observatory || "full";
    const direct = { liquid: mountLiquidSim, evidence: mountEvidenceSim, arch: mountArchitecture }[mode];
    if (direct) return direct(container);

    const tabs = [
      { id: "arch", label: "Systems Stack & Chronology", mount: mountArchitecture, done: false },
      { id: "liquid", label: "Liquid Annealing & Phase Control", mount: mountLiquidSim, done: false },
      { id: "evidence", label: "Forks vs. Independent Evidence", mount: mountEvidenceSim, done: false }
    ];
    container.innerHTML = `
      <div class="obs-head">
        <div class="obs-head-meta">
          <span class="obs-kicker mono">Interactive Research Console · Yossi Eliaz (2026)</span>
          <h3 class="obs-title">Software Factories, Liquid Phase Control &amp; Forkable Evidence</h3>
        </div>
        <span class="obs-auth-pill mono">authority = "search-only" · public source equations</span>
      </div>
      <div class="obs-tabs" role="tablist" aria-label="Observatory views">
        ${tabs.map((t, i) => `<button type="button" class="obs-tab" role="tab" aria-selected="${i === 0}" data-obs-tab="${t.id}">${t.label}</button>`).join("")}
      </div>
      ${tabs.map((t, i) => `<div class="obs-panel" role="tabpanel" data-obs-panel="${t.id}"${i === 0 ? "" : " hidden"}></div>`).join("")}`;

    const show = (id) => {
      tabs.forEach((t) => {
        const on = t.id === id;
        container.querySelector(`[data-obs-tab="${t.id}"]`).setAttribute("aria-selected", String(on));
        const panel = container.querySelector(`[data-obs-panel="${t.id}"]`);
        panel.hidden = !on;
        if (on && !t.done) { t.mount(panel); t.done = true; }
      });
    };
    container.querySelectorAll("[data-obs-tab]").forEach((btn) => btn.addEventListener("click", () => show(btn.dataset.obsTab)));
    show("arch");
  }

  document.querySelectorAll("[data-observatory]").forEach(initObservatory);
  rootScope.__OBSERVATORY__ = { evaluateAnnealing, equicorrelation, ARCH_LAYERS, TIMELINE, PRESETS };
})(typeof globalThis !== "undefined" ? globalThis : window);
