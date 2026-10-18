"""Build rich interactive glassmorphic GitHub Pages in / and docs/."""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

CSS = """/* Dreamy Lilac + Crystal Blue Glassmorphic Interactive Pages */
:root {
  --ink: #241f42;
  --muted: #4b466d;
  --accent: #9F99D1;
  --accent-2: #86BADA;
  --accent-3: #DBAAD7;
  --glass-bg: rgba(250, 248, 255, 0.74);
  --glass-strong: rgba(255, 255, 255, 0.86);
  --glass-border: rgba(255, 255, 255, 0.74);
  --shadow: 0 22px 54px rgba(46, 38, 86, 0.20);
}
body.dark-glass {
  --ink: #f8f6ff;
  --muted: #d9d4f2;
  --glass-bg: rgba(34, 30, 58, 0.68);
  --glass-strong: rgba(24, 21, 44, 0.82);
  --glass-border: rgba(219, 170, 215, 0.30);
  --shadow: 0 26px 64px rgba(0, 0, 0, 0.48);
}
* { box-sizing: border-box; }
body {
  margin: 0;
  font-family: "Plus Jakarta Sans", "Segoe UI", system-ui, sans-serif;
  color: var(--ink);
  min-height: 100vh;
  background-image: linear-gradient(135deg, rgba(62,56,104,0.36), rgba(134,186,218,0.24), rgba(255,227,179,0.22)), url("__BG_URL__");
  background-size: cover; background-position: center; background-attachment: fixed;
}
.nav {
  position: sticky; top: 14px; z-index: 20;
  max-width: 1140px; margin: 14px auto 0; padding: 12px 22px;
  display: flex; align-items: center; justify-content: space-between; gap: 14px;
  background: var(--glass-strong);
  backdrop-filter: blur(22px) saturate(165%); -webkit-backdrop-filter: blur(22px) saturate(165%);
  border: 1px solid var(--glass-border); border-radius: 999px; box-shadow: var(--shadow);
}
.brand { font-family: Georgia, serif; font-weight: 700; font-size: 1.05rem; }
.nav-links { display: flex; gap: 14px; align-items: center; flex-wrap: wrap; }
.nav-links a { color: var(--ink); text-decoration: none; font-size: 0.9rem; font-weight: 600; opacity: 0.88; }
.btn-glass {
  cursor: pointer; border: 1px solid var(--glass-border);
  background: linear-gradient(135deg, rgba(159,153,209,0.38), rgba(134,186,218,0.38));
  color: var(--ink); padding: 8px 15px; border-radius: 999px; font-weight: 700; font-size: 0.84rem;
}
main { max-width: 1140px; margin: 26px auto 64px; padding: 0 18px; display: grid; gap: 22px; }
.glass-card {
  background: var(--glass-bg);
  backdrop-filter: blur(22px) saturate(160%); -webkit-backdrop-filter: blur(22px) saturate(160%);
  border: 1px solid var(--glass-border); border-radius: 26px; padding: 30px; box-shadow: var(--shadow);
}
.pill {
  display: inline-block; padding: 6px 14px; border-radius: 999px;
  background: linear-gradient(135deg, rgba(159,153,209,0.32), rgba(219,170,215,0.32));
  border: 1px solid rgba(159, 153, 209, 0.58);
  font-size: 0.78rem; font-weight: 700; letter-spacing: 0.08em; text-transform: uppercase;
}
h1 { font-family: Georgia, serif; font-size: clamp(2rem, 4vw, 3rem); margin: 14px 0 10px; line-height: 1.12; }
h2 { font-family: Georgia, serif; font-size: 1.55rem; margin: 0 0 14px; }
.lead { font-size: 1.05rem; line-height: 1.6; color: var(--muted); max-width: 76ch; }
.kpi-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 16px; margin-top: 22px; }
.kpi { padding: 20px; border-radius: 20px; background: var(--glass-strong); border: 1px solid var(--glass-border); }
.kpi-label { font-size: 0.75rem; font-weight: 700; letter-spacing: 0.07em; color: var(--muted); text-transform: uppercase; }
.kpi-value { font-family: Georgia, serif; font-size: 1.95rem; font-weight: 700; margin-top: 6px; }
.cli-bar {
  margin-top: 18px; display: flex; align-items: center; justify-content: space-between; gap: 12px;
  padding: 12px 16px; border-radius: 14px; background: rgba(34, 30, 58, 0.90); color: #f8f6ff;
  font-family: ui-monospace, SFMono-Regular, monospace; font-size: 0.85rem; overflow-x: auto;
}
.sim-grid { display: grid; grid-template-columns: 1.05fr 0.95fr; gap: 22px; align-items: start; }
@media (max-width: 820px) { .sim-grid { grid-template-columns: 1fr; } }
.slider-row { margin-bottom: 14px; }
.slider-row label { display: flex; justify-content: space-between; font-weight: 600; font-size: 0.92rem; margin-bottom: 6px; }
input[type="range"] { width: 100%; accent-color: #6E65B8; }
.sim-out { display: grid; grid-template-columns: 1fr 1fr; gap: 12px; }
.live-bars { margin-top: 14px; padding: 16px; border-radius: 18px; background: var(--glass-strong); border: 1px solid var(--glass-border); }
.bar-track { height: 14px; border-radius: 999px; background: rgba(159,153,209,0.22); overflow: hidden; margin: 6px 0 12px; }
.bar-fill { height: 100%; border-radius: 999px; transition: width 0.2s ease; }
.tabs { display: flex; gap: 10px; flex-wrap: wrap; margin-bottom: 16px; }
.tab-btn, .filter-pill {
  cursor: pointer; padding: 8px 15px; border-radius: 999px; border: 1px solid var(--glass-border);
  background: var(--glass-strong); color: var(--ink); font-weight: 700; font-size: 0.84rem;
}
.tab-btn.active, .filter-pill.active { background: #3E3868; color: #FFE3B3; border-color: transparent; }
.tab-panel { display: none; }
.tab-panel.active { display: block; }
table { width: 100%; border-collapse: collapse; margin-top: 10px; font-size: 0.92rem; }
th, td { text-align: left; padding: 10px 12px; border-bottom: 1px solid var(--glass-border); }
details { margin-top: 10px; padding: 14px 18px; border-radius: 16px; background: var(--glass-strong); border: 1px solid var(--glass-border); }
summary { cursor: pointer; font-weight: 700; }
img.evidence { width: 100%; border-radius: 18px; border: 1px solid var(--glass-border); margin-top: 12px; }
footer { text-align: center; font-size: 0.86rem; color: #ffffff; text-shadow: 0 1px 6px rgba(0,0,0,0.65); }
"""


def build_html(m: dict, asset_prefix: str) -> str:
    slice_rows = "".join(
        f"<tr data-status=\"{'regressed' if s['net_delta_pct'] < 0 else 'improved'}\">"
        f"<td><code>{s['slice_name']}</code></td><td>{s['baseline_pct']:.1f}%</td>"
        f"<td>{s['candidate_pct']:.1f}%</td><td><strong>{s['net_delta_pct']:+.1f}%</strong></td>"
        f"<td>+{s['improvements']} / -{s['regressions']}</td><td>{s['judge_inflation_pct']:+.1f}%</td></tr>"
        for s in m["slices"]
    )
    power_rows = "".join(
        f"<tr><td>{r['mde_pct']:.1f}%</td><td><strong>{r['required_n']}</strong> paired items</td></tr>"
        for r in m["power_curve"]
    )
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>genai-eval-noise-gate | Statistical Eval Explorer</title>
  <link rel="stylesheet" href="styles.css" />
</head>
<body>
  <nav class="nav">
    <div class="brand">genai-eval-noise-gate</div>
    <div class="nav-links">
      <a href="#simulator">Live Simulator</a>
      <a href="#inspector">Slice Inspector</a>
      <a href="#claims">Claims</a>
      <a href="#adrs">ADRs</a>
      <button id="themeToggle" class="btn-glass" type="button">Dark Glass</button>
    </div>
  </nav>
  <main>
    <section class="glass-card">
      <span class="pill">GenAI Evaluation &amp; Release Gate</span>
      <h1>A +2.5% eval bump on 200 items is noise when 16 previously passing cases regress.</h1>
      <p class="lead">
        Statistical LLM promotion gate auditing paired McNemar significance (Yates-corrected), 95% confidence intervals,
        per-slice regression asymmetry, and LLM-as-a-Judge inflation against human gold labels.
      </p>
      <div class="kpi-grid">
        <div class="kpi"><div class="kpi-label">Net Accuracy Delta</div><div class="kpi-value">+{m['net_delta_pct']:.1f}%</div></div>
        <div class="kpi"><div class="kpi-label">McNemar Chi2 (Crit 3.84)</div><div class="kpi-value">{m['mcnemar_stat']:.2f}</div></div>
        <div class="kpi"><div class="kpi-label">Judge Inflation Bias</div><div class="kpi-value">+{m['judge_inflation_pct']:.1f}%</div></div>
        <div class="kpi"><div class="kpi-label">Test Line Coverage</div><div class="kpi-value">{m['coverage_line_pct']:.1f}%</div></div>
      </div>
      <div class="cli-bar">
        <code id="cliCmd">PYTHONPATH=src python3 -m eval_noise_gate.cli --input docs/fixtures/eval_sample.json</code>
        <button id="copyCli" class="btn-glass" type="button">Copy CLI</button>
      </div>
    </section>

    <section id="simulator" class="glass-card">
      <h2>Interactive Paired Eval Significance Simulator</h2>
      <p class="lead">Drag paired flip counts and sample size to watch McNemar chi-square, 95% CI, and the release gate verdict update in real time.</p>
      <div class="sim-grid">
        <div>
          <div class="slider-row">
            <label><span>Eval Set Size (N)</span><span id="valN">200</span></label>
            <input id="slN" type="range" min="50" max="600" value="200" step="10" />
          </div>
          <div class="slider-row">
            <label><span>Improvements (Fail -&gt; Pass)</span><span id="valImp">21</span></label>
            <input id="slImp" type="range" min="0" max="60" value="21" step="1" />
          </div>
          <div class="slider-row">
            <label><span>Regressions (Pass -&gt; Fail)</span><span id="valReg">16</span></label>
            <input id="slReg" type="range" min="0" max="40" value="16" step="1" />
          </div>
          <div class="live-bars">
            <div style="font-size:0.84rem;font-weight:700;">Live Flip Ratio (Gains vs. Regressions)</div>
            <div class="bar-track"><div id="barImp" class="bar-fill" style="background:#86BADA;width:57%;"></div></div>
            <div class="bar-track"><div id="barReg" class="bar-fill" style="background:#DBAAD7;width:43%;"></div></div>
          </div>
        </div>
        <div class="sim-out">
          <div class="kpi"><div class="kpi-label">Net Accuracy Delta</div><div class="kpi-value" id="outDelta">+2.5%</div></div>
          <div class="kpi"><div class="kpi-label">McNemar Chi2</div><div class="kpi-value" id="outChi2">0.43</div></div>
          <div class="kpi"><div class="kpi-label">Regression Rate</div><div class="kpi-value" id="outRegRate">8.0%</div></div>
          <div class="kpi"><div class="kpi-label">Promotion Verdict</div><div class="kpi-value" id="outGate">BLOCK (2)</div></div>
        </div>
      </div>
    </section>

    <section id="inspector" class="glass-card">
      <h2>Interactive Slice Flip &amp; Judge Bias Inspector</h2>
      <div class="tabs">
        <button class="filter-pill active" data-filter="all" type="button">All Slices (4)</button>
        <button class="filter-pill" data-filter="regressed" type="button">Regressed Only</button>
        <button class="filter-pill" data-filter="improved" type="button">Improved Only</button>
      </div>
      <table id="sliceTable">
        <thead><tr><th>Slice</th><th>Baseline</th><th>Candidate</th><th>Net Delta</th><th>Flips (+/-)</th><th>Judge Bias</th></tr></thead>
        <tbody>{slice_rows}</tbody>
      </table>
    </section>

    <section id="claims" class="glass-card">
      <h2>Verified Experimental Claims</h2>
      <div class="tabs">
        <button class="tab-btn active" data-tab="c1" type="button">Claim 1: Noise Floor</button>
        <button class="tab-btn" data-tab="c2" type="button">Claim 2: Judge Bias</button>
        <button class="tab-btn" data-tab="c3" type="button">Claim 3: Power Frontier</button>
      </div>
      <div id="c1" class="tab-panel active">
        <p>Candidate accuracy rises from <strong>{m['baseline_acc_pct']:.1f}%</strong> to <strong>{m['candidate_acc_pct']:.1f}%</strong> (+{m['net_delta_pct']:.1f}%), yet 95% CI spans <strong>[{m['ci95_low_pct']:+.2f}%, {m['ci95_high_pct']:+.2f}%]</strong> with McNemar chi2 = <strong>{m['mcnemar_stat']:.2f}</strong> (&lt; 3.84 critical value) and <strong>{m['regressions']}</strong> regressions ({m['regression_rate_pct']:.1f}%).</p>
      </div>
      <div id="c2" class="tab-panel">
        <p>Automated LLM-as-a-Judge evaluation agrees with human gold labels on <strong>{m['judge_agreement_pct']:.1f}%</strong> of items but systematically inflates candidate pass rates by <strong>+{m['judge_inflation_pct']:.1f}%</strong>, concentrated in <code>policy_compliance</code>.</p>
      </div>
      <div id="c3" class="tab-panel">
        <p>Detecting a real 2.0% prompt improvement at 80% statistical power requires <strong>{m['n_for_2pct_mde']}</strong> paired items, whereas a 5.0% jump requires <strong>{m['n_for_5pct_mde']}</strong> items.</p>
        <table><thead><tr><th>Minimum Detectable Effect (MDE)</th><th>Required Eval Size (80% Power)</th></tr></thead><tbody>{power_rows}</tbody></table>
      </div>
    </section>

    <section id="adrs" class="glass-card">
      <h2>Architecture &amp; Decision Records</h2>
      <img class="evidence" src="{asset_prefix}evidence/eval_noise_gate_overview.png" alt="Eval noise gate overview chart" />
      <details><summary>ADR-001: Paired McNemar Test With Yates Continuity Correction</summary><p>Uses Yates-corrected paired McNemar chi-square with zero-discordance guard to eliminate small-sample false promotions.</p></details>
      <details><summary>ADR-002: Slice-Level Regression Asymmetry Cap</summary><p>Blocks releases when pass-&gt;fail regressions exceed 5.0% globally or any individual slice regresses by more than 5.0%.</p></details>
      <details><summary>ADR-003: Audit LLM-as-a-Judge Inflation Against Human Gold Labels</summary><p>Triggers JUDGE_DRIFT_DETECTED whenever automated grader pass rate exceeds human gold accuracy by more than 4.0%.</p></details>
    </section>
  </main>
  <footer>Built by Navyasri Amand &middot; Deterministic Python 3.12 + SQLite GenAI Eval Gate</footer>
  <script>
    const toggle = document.getElementById("themeToggle");
    toggle.addEventListener("click", () => {{
      document.body.classList.toggle("dark-glass");
      toggle.textContent = document.body.classList.contains("dark-glass") ? "Light Glass" : "Dark Glass";
    }});
    document.getElementById("copyCli").addEventListener("click", (e) => {{
      navigator.clipboard.writeText(document.getElementById("cliCmd").textContent);
      e.target.textContent = "Copied!";
      setTimeout(() => (e.target.textContent = "Copy CLI"), 1400);
    }});
    document.querySelectorAll(".tab-btn").forEach((btn) => {{
      btn.addEventListener("click", () => {{
        document.querySelectorAll(".tab-btn").forEach((b) => b.classList.remove("active"));
        document.querySelectorAll(".tab-panel").forEach((p) => p.classList.remove("active"));
        btn.classList.add("active");
        document.getElementById(btn.dataset.tab).classList.add("active");
      }});
    }});
    document.querySelectorAll(".filter-pill").forEach((pill) => {{
      pill.addEventListener("click", () => {{
        document.querySelectorAll(".filter-pill").forEach((p) => p.classList.remove("active"));
        pill.classList.add("active");
        const f = pill.dataset.filter;
        document.querySelectorAll("#sliceTable tbody tr").forEach((tr) => {{
          tr.style.display = (f === "all" || tr.dataset.status === f) ? "" : "none";
        }});
      }});
    }});
    function updateSim() {{
      const n = Number(document.getElementById("slN").value);
      const imp = Number(document.getElementById("slImp").value);
      const reg = Number(document.getElementById("slReg").value);
      document.getElementById("valN").textContent = n;
      document.getElementById("valImp").textContent = imp;
      document.getElementById("valReg").textContent = reg;
      const delta = ((imp - reg) / n) * 100;
      const disc = imp + reg;
      const chi2 = disc === 0 ? 0 : Math.pow(Math.max(0, Math.abs(imp - reg) - 1), 2) / disc;
      const regRate = (reg / n) * 100;
      const pass = chi2 >= 3.8415 && delta > 0 && regRate <= 5.0;
      document.getElementById("outDelta").textContent = (delta >= 0 ? "+" : "") + delta.toFixed(1) + "%";
      document.getElementById("outChi2").textContent = chi2.toFixed(2);
      document.getElementById("outRegRate").textContent = regRate.toFixed(1) + "%";
      document.getElementById("outGate").textContent = pass ? "PROMOTE (0)" : "BLOCK (2)";
      const tot = Math.max(1, disc);
      document.getElementById("barImp").style.width = ((imp / tot) * 100).toFixed(0) + "%";
      document.getElementById("barReg").style.width = ((reg / tot) * 100).toFixed(0) + "%";
    }}
    ["slN", "slImp", "slReg"].forEach((id) => document.getElementById(id).addEventListener("input", updateSim));
    updateSim();
  </script>
</body>
</html>
"""


def main() -> None:
    m = json.loads((ROOT / "docs" / "metrics.json").read_text(encoding="utf-8"))
    (ROOT / "styles.css").write_text(
        CSS.replace("__BG_URL__", "docs/bg-prismatic-crystal.jpg"), encoding="utf-8"
    )
    (ROOT / "index.html").write_text(build_html(m, "docs/"), encoding="utf-8")
    (ROOT / "docs" / "styles.css").write_text(
        CSS.replace("__BG_URL__", "bg-prismatic-crystal.jpg"), encoding="utf-8"
    )
    (ROOT / "docs" / "index.html").write_text(build_html(m, ""), encoding="utf-8")
    print("Built dual interactive glassmorphic GitHub Pages (/ and docs/).")


if __name__ == "__main__":
    main()
