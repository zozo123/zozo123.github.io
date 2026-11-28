/* Interactive Observatory widgets for zozo123.github.io.
 * Pure vanilla DOM + SVG rendering matching exact formulas in zozo123/ariflow-swfactory
 * (src/swfactory/liquid_annealing.py, phase_control.py) and arXiv:2607.09689.
 */
(() => {
  const ARCH_LAYERS = [
    {
      id: "intent",
      step: "01 · INTENT & GATES",
      name: "Work Orders & Factory Cells",
      summary:
        "Durable issue x target identity lives in a Factory Cell with monotonic epoch fencing and human intent/plan gates. Workers and containers are disposable; intent and accepted-input digests survive failure.",
      scope: "Implemented in swfactory/cells.py (Sep 6, 2026 commit 05f35f0) and docs/liquid-methodology.md (Sep 7, 2026 commit 9904a93).",
      links: [
        { label: "Liquid methodology", url: "/liquid-software-factory/" },
        { label: "SWFactory cells.py", url: "https://github.com/zozo123/ariflow-swfactory/blob/main/src/swfactory/cells.py" }
      ]
    },
    {
      id: "scheduler",
      step: "02 · LIFECYCLE",
      name: "Fixed Airflow Control Graph",
      summary:
        "Apache Airflow remains the sole lifecycle scheduler (setup -> intent -> gate -> spec -> plan -> gate -> build_and_test -> review -> deliver). Per-issue Plan.work graphs stay data (max 64 DAG nodes), preventing scheduler churn.",
      scope: "Pinned Airflow 3.3.2 + upstream SandboxToolset #68847 merged Aug 13, 2026; Plan.work validated in swfactory/models.py.",
      links: [
        { label: "Linear to dynamic graphs", url: "/linear-to-dynamic-graphs/" },
        { label: "Airflow PR #68847", url: "https://github.com/apache/airflow/pull/68847" }
      ]
    },
    {
      id: "sandboxes",
      step: "03 · EXECUTION",
      name: "Disposable Cells, Forks & Workspaces",
      summary:
        "Sandboxes isolate untrusted builds; ForgeFS prevents stale reads and preserves losing concurrent agent edits as explicit forks; opt-in fork_wave fans parallel-safe nodes out over live snapshot providers.",
      scope: "ForgeFS v0.4.0 (Rust CLI), fork_wave.py (Oct 16, 2026 commit c4ee502, experimental on Boat), Cambridge Speculative Sandboxes papers (Oct 13, 2026).",
      links: [
        { label: "ForgeFS repo", url: "https://github.com/zozo123/forgefs" },
        { label: "Cambridge papers", url: "https://github.com/zozo123/cam-talk-london-26/tree/main/speculative-sandboxes" }
      ]
    },
    {
      id: "anneal",
      step: "04 · CONVERGENCE",
      name: "Liquid Annealing & Phase Control",
      summary:
        "Correctness, verification, and risk specialist lanes fan in deterministically. Dimensionless diagnostics (defect energy, surface penalty, driving force, phase & control mode) guide search under a hard search-only authority boundary.",
      scope: "Implemented in swfactory/liquid_annealing.py (Sep 16, 2026) and phase_control.py (Sep 20, 2026 commit edb1fa0); mirrored in Rust swf_domain.",
      links: [
        { label: "Physics of factories", url: "/physics-of-software-factories/" },
        { label: "liquid_annealing.py", url: "https://github.com/zozo123/ariflow-swfactory/blob/main/src/swfactory/liquid_annealing.py" }
      ]
    },
    {
      id: "verify",
      step: "05 · EVIDENCE & MERGE",
      name: "External Verifiers & Singular Authority",
      summary:
        "Generating a patch never buys permission to merge it. Host Delivery Guards check exact patches outside the child, Evidence-Aware MapReduce rejects duplicated evidence IDs, and DeltaOS Gym proves behavior with CBMC and Linux 7.1.4.",
      scope: "arXiv:2607.09689, Zenity NYC paper (Oct 21, 2026), DeltaOS Gym (0/71 wrong accepted across 355 runs), Ratchet & Delivery Guard.",
      links: [
        { label: "Evidence & authority", url: "/evidence-and-authority/" },
        { label: "arXiv:2607.09689", url: "https://arxiv.org/abs/2607.09689" },
        { label: "DeltaOS Gym", url: "https://zozo123.github.io/deltaos-gym/" }
      ]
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

  function escapeHtml(s) {
    return String(s).replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", "\"": "&quot;", "'": "&#39;" }[c]));
  }

  function evaluateAnnealing(obs) {
    const defectEnergy = 8 * obs.blockers + 3 * obs.majors + 0.75 * obs.minors + 0.1 * obs.nits + (obs.testsGreen ? 0 : 8);
    const breadth = Math.min(obs.changedFiles / 20, 1);
    const risk = Math.min(obs.riskyFiles / 6, 1);
    const surfacePenalty = Math.min(1, 0.65 * breadth + 0.35 * risk);
    const temperature = Math.min(1, defectEnergy / (defectEnergy + 5) + 0.25 * surfacePenalty);
    const beta = Math.min(20, 1 / Math.max(temperature, 0.05));
    const order = Math.max(0, 1 - temperature);
    const cleanliness = 1 / (1 + defectEnergy);
    const drivingForce = Math.max(0.05, Math.min(1, ((obs.testsGreen ? 1 : 0) + obs.laneCoverage + cleanliness) / 3));
    const barrier = Math.pow(surfacePenalty + 0.05, 3) / Math.pow(drivingForce, 2);
    const crossing = Math.exp(-barrier / Math.max(temperature, 0.05));
    const actionable = obs.blockers + obs.majors;
    const crystallized = obs.testsGreen && obs.laneCoverage >= 1 && actionable === 0;
    let phase = "gas";
    if (obs.exhausted && !obs.testsGreen) phase = "jammed";
    else if (obs.blockers > 0 || !obs.testsGreen) phase = "critical";
    else if (obs.stagnated && actionable > 0) phase = "glass";
    else if (crystallized) phase = "crystal";
    else if (actionable > 0) phase = "liquid";
    const modeMap = { gas: "measure", liquid: "anneal", critical: "measure", crystal: "verify", glass: "perturb", jammed: "drain" };
    return {
      defectEnergy,
      surfacePenalty,
      temperature,
      beta,
      order,
      drivingForce,
      barrier,
      crossing,
      phase,
      mode: modeMap[phase],
      crystallized
    };
  }

  function buildArchMarkup(activeId) {
    const active = ARCH_LAYERS.find((x) => x.id === activeId) || ARCH_LAYERS[0];
    const buttons = ARCH_LAYERS.map((layer) =>
      `<button type="button" class="arch-node${layer.id === active.id ? " is-active" : ""}" data-arch-id="${layer.id}">
        <span class="arch-node-step">${layer.step}</span>
        <span class="arch-node-name">${escapeHtml(layer.name)}</span>
      </button>`
    ).join("");
    const links = active.links.map((l) => `<a href="${escapeHtml(l.url)}">${escapeHtml(l.label)} →</a>`).join("");
    const tl = TIMELINE.map((t) =>
      `<div class="tl-item"><span class="tl-date">${escapeHtml(t.date)}</span><span class="tl-title">${escapeHtml(t.title)}</span><p class="tl-meta">${escapeHtml(t.meta)}</p></div>`
    ).join("");
    return `
      <div class="arch-nodes" role="tablist" aria-label="Architecture layers">${buttons}</div>
      <div class="arch-detail" role="tabpanel">
        <h4>${escapeHtml(active.name)}</h4>
        <p>${escapeHtml(active.summary)}</p>
        <p class="tl-meta" style="margin-top:8px;"><strong>Primary evidence &amp; scope:</strong> ${escapeHtml(active.scope)}</p>
        <div class="arch-links">${links}</div>
      </div>
      <div class="timeline-rail" aria-label="Verifiable chronology">${tl}</div>
    `;
  }

  function mountArchitecture(root) {
    let activeId = "intent";
    const draw = () => {
      root.innerHTML = buildArchMarkup(activeId);
      root.querySelectorAll("[data-arch-id]").forEach((btn) => {
        btn.addEventListener("click", () => {
          activeId = btn.dataset.archId;
          draw();
        });
      });
    };
    draw();
  }

  function renderLiquidSvg(res) {
    const w = 640, h = 220;
    const xT = 56 + res.temperature * 520;
    const yO = 175 - res.order * 130;
    const crossingW = Math.max(4, Math.min(520, res.crossing * 520));
    const curves = [];
    for (let i = 0; i <= 40; i++) {
      const t = i / 40;
      const x = 56 + t * 520;
      const ord = Math.max(0, 1 - t);
      const y = 175 - ord * 130;
      curves.push(`${i === 0 ? "M" : "L"}${x.toFixed(1)},${y.toFixed(1)}`);
    }
    const barColor = res.phase === "crystal" ? "#7ef0c2" : res.phase === "jammed" || res.phase === "critical" ? "#ff806f" : "#e8b75a";
    return `<svg viewBox="0 0 ${w} ${h}" role="img" aria-label="Thermodynamic annealing phase trajectory">
      <rect width="${w}" height="${h}" fill="#191510"/>
      <line x1="56" y1="175" x2="576" y2="175" stroke="#6f6657" stroke-width="1"/>
      <line x1="56" y1="45" x2="56" y2="175" stroke="#6f6657" stroke-width="1"/>
      <path d="${curves.join(" ")}" fill="none" stroke="#b8892c" stroke-width="2" stroke-dasharray="4 4"/>
      <rect x="56" y="192" width="520" height="8" fill="#2d261e"/>
      <rect x="56" y="192" width="${crossingW.toFixed(1)}" height="8" fill="${barColor}"/>
      <circle cx="${xT.toFixed(1)}" cy="${yO.toFixed(1)}" r="9" fill="${barColor}" stroke="#f6f1e6" stroke-width="2"/>
      <text x="56" y="25" fill="#e8b75a" font-family="IBM Plex Mono, monospace" font-size="11">ORDER PARAMETER (1 - T) VS EFFECTIVE TEMPERATURE T</text>
      <text x="56" y="189" fill="#cfc7b6" font-family="IBM Plex Mono, monospace" font-size="10">T = 0.0 (frozen)</text>
      <text x="488" y="189" fill="#cfc7b6" font-family="IBM Plex Mono, monospace" font-size="10">T = 1.0 (hot)</text>
      <text x="56" y="214" fill="#7ef0c2" font-family="IBM Plex Mono, monospace" font-size="10">CROSSING PROXY P = ${res.crossing.toFixed(3)} · BARRIER B = ${res.barrier.toFixed(3)}</text>
      <text x="${Math.min(430, Math.max(70, xT - 30)).toFixed(1)}" y="${Math.max(40, yO - 14).toFixed(1)}" fill="#f6f1e6" font-family="IBM Plex Mono, monospace" font-size="11">${res.phase.toUpperCase()} (${res.mode})</text>
    </svg>`;
  }

  function mountLiquidSim(root) {
    const PRESETS = {
      liquid: { label: "Active Review (Liquid)", blockers: 0, majors: 2, minors: 3, changedFiles: 8, riskyFiles: 1, testsGreen: true, stagnated: false, exhausted: false },
      critical: { label: "Red Suite (Critical)", blockers: 1, majors: 1, minors: 2, changedFiles: 12, riskyFiles: 3, testsGreen: false, stagnated: false, exhausted: false },
      glass: { label: "Repeated Loop (Glass)", blockers: 0, majors: 2, minors: 1, changedFiles: 6, riskyFiles: 2, testsGreen: true, stagnated: true, exhausted: false },
      jammed: { label: "Budget Gone (Jammed)", blockers: 1, majors: 2, minors: 4, changedFiles: 18, riskyFiles: 4, testsGreen: false, stagnated: true, exhausted: true },
      crystal: { label: "Ready to Verify (Crystal)", blockers: 0, majors: 0, minors: 1, changedFiles: 5, riskyFiles: 0, testsGreen: true, stagnated: false, exhausted: false }
    };
    const state = { ...PRESETS.liquid, nits: 2, laneCoverage: 1 };

    root.innerHTML = `
      <div class="obs-grid">
        <div class="obs-controls">
          <div class="obs-presets">
            ${Object.entries(PRESETS).map(([k, p]) => `<button type="button" class="obs-chip${k === "liquid" ? " is-active" : ""}" data-preset="${k}">${p.label}</button>`).join("")}
          </div>
          <div class="obs-field"><label for="la-blockers">Blockers (8 pts each)</label><output id="o-blockers"></output><input id="la-blockers" type="range" min="0" max="5" step="1" value="${state.blockers}"></div>
          <div class="obs-field"><label for="la-majors">Major findings (3 pts each)</label><output id="o-majors"></output><input id="la-majors" type="range" min="0" max="8" step="1" value="${state.majors}"></div>
          <div class="obs-field"><label for="la-minors">Minor findings (0.75 pts)</label><output id="o-minors"></output><input id="la-minors" type="range" min="0" max="10" step="1" value="${state.minors}"></div>
          <div class="obs-field"><label for="la-changed">Changed files (/20 breadth)</label><output id="o-changed"></output><input id="la-changed" type="range" min="1" max="25" step="1" value="${state.changedFiles}"></div>
          <div class="obs-field"><label for="la-risky">Trust-boundary risky files (/6)</label><output id="o-risky"></output><input id="la-risky" type="range" min="0" max="8" step="1" value="${state.riskyFiles}"></div>
          <div class="obs-toggles">
            <label><input type="checkbox" id="la-tests" ${state.testsGreen ? "checked" : ""}> Tests green</label>
            <label><input type="checkbox" id="la-stagnated" ${state.stagnated ? "checked" : ""}> Stagnated signature</label>
            <label><input type="checkbox" id="la-exhausted" ${state.exhausted ? "checked" : ""}> Budget exhausted</label>
          </div>
        </div>
        <div class="obs-visual">
          <div class="obs-kpi-row">
            <div class="obs-kpi"><span class="obs-kpi-l">Phase · Mode</span><span class="obs-kpi-v is-phase" id="k-phase"></span></div>
            <div class="obs-kpi"><span class="obs-kpi-l">Defect Energy</span><span class="obs-kpi-v" id="k-energy"></span></div>
            <div class="obs-kpi"><span class="obs-kpi-l">Temp T / Beta</span><span class="obs-kpi-v" id="k-temp"></span></div>
            <div class="obs-kpi"><span class="obs-kpi-l">Crystallized?</span><span class="obs-kpi-v" id="k-crys"></span></div>
          </div>
          <div class="obs-svg-frame" id="la-svg"></div>
          <p class="obs-note">Exact equations from <code>src/swfactory/liquid_annealing.py</code>: <code>phase</code> and <code>control_mode</code> carry <strong><code>authority = "search-only"</code></strong>. Even when <code>crystal</code> is reached, ordinary Delivery Guard, branch protection, and human merge review still control promotion.</p>
        </div>
      </div>
    `;

    const sync = () => {
      root.querySelector("#o-blockers").textContent = state.blockers;
      root.querySelector("#o-majors").textContent = state.majors;
      root.querySelector("#o-minors").textContent = state.minors;
      root.querySelector("#o-changed").textContent = state.changedFiles;
      root.querySelector("#o-risky").textContent = state.riskyFiles;
      const res = evaluateAnnealing(state);
      root.querySelector("#k-phase").textContent = `${res.phase} → ${res.mode}`;
      root.querySelector("#k-energy").textContent = res.defectEnergy.toFixed(2);
      root.querySelector("#k-temp").textContent = `${res.temperature.toFixed(2)} / ${res.beta.toFixed(1)}`;
      root.querySelector("#k-crys").textContent = res.crystallized ? "YES (verify)" : "NO";
      root.querySelector("#la-svg").innerHTML = renderLiquidSvg(res);
    };

    const bind = (id, key, isBool) => {
      root.querySelector(id).addEventListener("input", (e) => {
        state[key] = isBool ? e.target.checked : Number(e.target.value);
        root.querySelectorAll("[data-preset]").forEach((b) => b.classList.remove("is-active"));
        sync();
      });
    };
    bind("#la-blockers", "blockers");
    bind("#la-majors", "majors");
    bind("#la-minors", "minors");
    bind("#la-changed", "changedFiles");
    bind("#la-risky", "riskyFiles");
    bind("#la-tests", "testsGreen", true);
    bind("#la-stagnated", "stagnated", true);
    bind("#la-exhausted", "exhausted", true);

    root.querySelectorAll("[data-preset]").forEach((btn) => {
      btn.addEventListener("click", () => {
        const p = PRESETS[btn.dataset.preset];
        Object.assign(state, p);
        root.querySelector("#la-blockers").value = p.blockers;
        root.querySelector("#la-majors").value = p.majors;
        root.querySelector("#la-minors").value = p.minors;
        root.querySelector("#la-changed").value = p.changedFiles;
        root.querySelector("#la-risky").value = p.riskyFiles;
        root.querySelector("#la-tests").checked = p.testsGreen;
        root.querySelector("#la-stagnated").checked = p.stagnated;
        root.querySelector("#la-exhausted").checked = p.exhausted;
        root.querySelectorAll("[data-preset]").forEach((b) => b.classList.toggle("is-active", b === btn));
        sync();
      });
    });

    sync();
  }

  function mountEvidenceSim(root) {
    const st = { forks: 8, rho: 0.70, basePass: 0.35 };
    root.innerHTML = `
      <div class="obs-grid">
        <div class="obs-controls">
          <div class="obs-field"><label for="ev-forks">Parallel forked branches (k)</label><output id="o-forks"></output><input id="ev-forks" type="range" min="1" max="16" step="1" value="${st.forks}"></div>
          <div class="obs-field"><label for="ev-rho">Shared-prompt / evidence overlap (rho)</label><output id="o-rho"></output><input id="ev-rho" type="range" min="0" max="0.95" step="0.05" value="${st.rho}"></div>
          <div class="obs-field"><label for="ev-pass">Independent first-branch pass prob (p)</label><output id="o-pass"></output><input id="ev-pass" type="range" min="0.05" max="0.85" step="0.05" value="${st.basePass}"></div>
          <p class="obs-note">Under equicorrelation rho, effective sample size is <code>K_eff = k / (1 + (k - 1) * rho)</code> (GLS/equicorrelation check from <em>Speculative Sandboxes</em>), while overlapping <code>evidence_ids</code> are refused by <code>arXiv:2607.09689</code>.</p>
        </div>
        <div class="obs-visual">
          <div class="obs-kpi-row">
            <div class="obs-kpi"><span class="obs-kpi-l">Raw Workers k</span><span class="obs-kpi-v" id="k-raw"></span></div>
            <div class="obs-kpi"><span class="obs-kpi-l">Effective K_eff</span><span class="obs-kpi-v is-phase" id="k-keff"></span></div>
            <div class="obs-kpi"><span class="obs-kpi-l">Naive Pass Est</span><span class="obs-kpi-v" id="k-naive"></span></div>
            <div class="obs-kpi"><span class="obs-kpi-l">Decorrelated Pass</span><span class="obs-kpi-v" id="k-corr"></span></div>
          </div>
          <div class="obs-svg-frame" id="ev-svg"></div>
        </div>
      </div>
    `;

    const draw = () => {
      const { forks, rho, basePass } = st;
      root.querySelector("#o-forks").textContent = forks;
      root.querySelector("#o-rho").textContent = rho.toFixed(2);
      root.querySelector("#o-pass").textContent = `${Math.round(basePass * 100)}%`;

      const kEff = (n) => n / (1 + (n - 1) * rho);
      const passProb = (n) => 1 - Math.pow(1 - basePass, n);
      const ke = kEff(forks);
      root.querySelector("#k-raw").textContent = String(forks);
      root.querySelector("#k-keff").textContent = ke.toFixed(2);
      root.querySelector("#k-naive").textContent = `${Math.round(passProb(forks) * 100)}%`;
      root.querySelector("#k-corr").textContent = `${Math.round(passProb(ke) * 100)}%`;

      const w = 640, h = 228;
      const ptsRaw = [], ptsEff = [];
      for (let n = 1; n <= 16; n++) {
        const x = 56 + ((n - 1) / 15) * 520;
        const yRaw = 192 - (n / 16) * 112;
        const yEff = 192 - (kEff(n) / 16) * 112;
        ptsRaw.push(`${n === 1 ? "M" : "L"}${x.toFixed(1)},${yRaw.toFixed(1)}`);
        ptsEff.push(`${n === 1 ? "M" : "L"}${x.toFixed(1)},${yEff.toFixed(1)}`);
      }
      const xNow = 56 + ((forks - 1) / 15) * 520;
      const yEffNow = 192 - (ke / 16) * 112;
      root.querySelector("#ev-svg").innerHTML = `<svg viewBox="0 0 ${w} ${h}" role="img" aria-label="Raw forks vs effective independent evidence curve">
        <rect width="${w}" height="${h}" fill="#191510"/>
        <text x="56" y="22" fill="#e8b75a" font-family="IBM Plex Mono, monospace" font-size="11">EFFECTIVE INFORMATION K_eff VS NAIVE WORKER COUNT k</text>
        <text x="56" y="42" fill="#ff806f" font-family="IBM Plex Mono, monospace" font-size="11">-- naive count (treats copies as independent)</text>
        <text x="56" y="60" fill="#7ef0c2" font-family="IBM Plex Mono, monospace" font-size="11">— K_eff = k / (1 + (k - 1)*rho) = ${ke.toFixed(2)} independent eq.</text>
        <line x1="56" y1="192" x2="576" y2="192" stroke="#6f6657" stroke-width="1"/>
        <line x1="56" y1="74" x2="56" y2="192" stroke="#6f6657" stroke-width="1"/>
        <path d="${ptsRaw.join(" ")}" fill="none" stroke="#ff806f" stroke-width="2" stroke-dasharray="5 4"/>
        <path d="${ptsEff.join(" ")}" fill="none" stroke="#7ef0c2" stroke-width="3"/>
        <circle cx="${xNow.toFixed(1)}" cy="${yEffNow.toFixed(1)}" r="7" fill="#7ef0c2" stroke="#f6f1e6" stroke-width="2"/>
        <text x="56" y="212" fill="#cfc7b6" font-family="IBM Plex Mono, monospace" font-size="10">k = 1 worker</text>
        <text x="512" y="212" fill="#cfc7b6" font-family="IBM Plex Mono, monospace" font-size="10">k = 16 workers</text>
      </svg>`;
    };

    root.querySelector("#ev-forks").addEventListener("input", (e) => { st.forks = Number(e.target.value); draw(); });
    root.querySelector("#ev-rho").addEventListener("input", (e) => { st.rho = Number(e.target.value); draw(); });
    root.querySelector("#ev-pass").addEventListener("input", (e) => { st.basePass = Number(e.target.value); draw(); });
    draw();
  }

  function initObservatory(container) {
    const mode = container.dataset.observatory || "full";
    if (mode === "liquid") { mountLiquidSim(container); return; }
    if (mode === "evidence") { mountEvidenceSim(container); return; }
    if (mode === "arch") { mountArchitecture(container); return; }

    const tabs = [
      { id: "arch", label: "Systems Stack & Chronology", mount: mountArchitecture },
      { id: "liquid", label: "Liquid Annealing & Phase Control", mount: mountLiquidSim },
      { id: "evidence", label: "Forks vs. Independent Evidence", mount: mountEvidenceSim }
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
      ${tabs.map((t, i) => `<div class="obs-panel" role="tabpanel" data-obs-panel="${t.id}"${i === 0 ? "" : " hidden"}></div>`).join("")}
    `;
    tabs.forEach((t) => t.mount(container.querySelector(`[data-obs-panel="${t.id}"]`)));
    container.querySelectorAll("[data-obs-tab]").forEach((btn) => {
      btn.addEventListener("click", () => {
        const id = btn.dataset.obsTab;
        container.querySelectorAll("[data-obs-tab]").forEach((b) => b.setAttribute("aria-selected", String(b === btn)));
        container.querySelectorAll("[data-obs-panel]").forEach((p) => { p.hidden = p.dataset.obsPanel !== id; });
      });
    });
  }

  document.querySelectorAll("[data-observatory]").forEach(initObservatory);
})();
