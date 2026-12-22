# Where Is Emergency Care Losing Patients? (`healthcare-breakdown`)

An observational, audit-first longitudinal study of public U.S. hospital-level CMS Outpatient Quality Reporting (OQR) emergency department proxies from CY 2014 through CY 2025: **`OP-18b`** (median time from ED arrival to ED departure for discharged patients—a throughput / length-of-ED-stay measure, *not* a wait time) and **`OP-22`** (percentage of ED patients who left without being seen, LWBS), linked to CMS Hospital General Information and USDA ERS rural-urban classifications (RUCA 2020 & RUCC 2023).

## Key Findings

- **Strong, Nonlinear Within-Hospital Co-Movement**: Across $38{,}587$ paired hospital-years ($4{,}465$ hospitals) in 11 strictly non-overlapping annual periods (CY 2014–2024), every **+10-minute increase in `OP-18b`** associates with **+0.247 pp higher `OP-22`** (95% CI: 0.227–0.266, $t=25.3$) in two-way fixed effects (`+0.267`–`+0.273` pp in balanced panels; Poisson QMLE IRR = `1.067`). The slope nearly triples from `+0.111` pp/10 min below 120 min to `+0.314` pp/10 min in the 180–210 min crowding band, and holds across 17 robustness checks including leave-one-state-out (`0.242`–`0.253`).
- **Balanced vs. Unbalanced Panel Selection & Post-2022 Decoupling**: Reporting expansion among smaller rural hospitals masked pre-pandemic `OP-18b` lengthening (`149.8 -> 152.7 min`, 2014–2018 in the balanced cohort vs. apparent decline in unbalanced data). After surging in CY 2022 (`178.6 min`, `2.89%` balanced; ~`4.07M` LWBS visits nationwide), national `OP-22` recovered roughly two-thirds by CY 2024 (`2.04%` balanced; `2.95M` visits) while `OP-18b` remained near peak (`174.9 min` unweighted, `179.9 min` sample-weighted; `156.9 min` unbalanced in standalone CY 2025).
- **Extreme Concentration of Persistent Deterioration**: Among $3{,}461$ hospitals observed across pre-pandemic ($E_0$: 2018–19), surge ($E_1$: 2021–22), and post-surge ($E_2$: 2023–24) eras, **27.3% ($n=945$, 95% CI: 25.9%–28.8%)** exhibited *Persistent Joint Deterioration* (`+44.6 min`, `+2.21 pp`)—yet these 27.3% accounted for **50.2% (1.58M of 3.15M)** of post-surge annual LWBS visits (**Gini = 0.788** for net excess LWBS growth; top 10% of hospitals = **61.4%**).
- **Widespread Indicator Disagreement & Recovery**: **36.4%** of hospitals showed indicator disagreement—led by **27.9% ($n=965$)** in *Throughput-Only Worsening* (`+32.5 min`, `−0.23 pp`) and **8.5%** in *LWBS-Only*—while **13.3%** achieved *Surge & Recovery* and **23.1%** stayed *Stable / Improved*.
- **Where Deterioration Concentrates**: Persistent joint deterioration is strongly elevated in Acute Care vs. Critical Access hospitals (`31.7%` vs. `10.0%`, aOR = `3.18`), Medium–Very High vs. Low ED volume (`32.1%–36.0%` vs. `15.5%`, aOR = `2.10–2.52`), volume-contracting hospitals (`35.0%` when ED visits fell $>10\%$ vs. `21.0%` when visits rose $>10\%$), and the Northeast/New England corridor (`MA 67.9%`, `ME 48.0%`, `MD 47.2%` vs. `SD 3.9%`, `ID 4.0%`, `FL 12.3%`; state-clustering permutation $p = 0.0005$).

*All findings describe observational associations among public facility-reported process proxies and do not establish causality, patient harm, or system-wide failure.*

## Full Documentation

- **[REPORT.md](REPORT.md)**: Full research report (feasibility audit, methodology, results with uncertainty, alternative explanations, robustness, and limitations).
- **[DATA_MANIFEST.md](DATA_MANIFEST.md)**: Complete file inventory with public download URLs, SHA-256 checksums, actual measurement windows, and inclusion/exclusion rules.
- **[planning.md](planning.md)**, **[literature_review.md](literature_review.md)**, **[resources.md](resources.md)**: Pre-registered plan, literature synthesis, and resource catalog.

## Repository Structure

```text
├── REPORT.md                   # Primary research report
├── DATA_MANIFEST.md            # Public source URLs, SHA-256 checksums, measurement periods
├── planning.md                 # Motivation, direction budget, and pre-registered thresholds
├── src/
│   ├── 01_feasibility_audit.py # Checksums, dates, footnotes, denominators, concordance
│   ├── 02_build_panel_and_d1.py# Non-overlapping panel, churn, bootstrap trends, variance & D1
│   ├── 03_trajectories_concentration_robustness.py # D2, D3, alt explanations, robustness & LOSO
│   └── 04_generate_figures.py  # Reproducible publication figures (JSON -> PDF + 300 DPI PNG)
├── scripts/                    # CPU-only Slurm batch scripts (01..04) + submit helper
├── results/                    # Derived CSV/JSON summary tables (audit, panel, trends, d1-d3, robustness)
├── figures/                    # Final PDF/PNG figures and structured JSON inputs (figures/data/)
└── datasets/                   # Git-ignored raw downloads + download instructions (datasets/README.md)
```

## Reproducing the Analysis (CPU-Only)

1. Download public CMS and USDA ERS datasets into `datasets/` following [`datasets/README.md`](datasets/README.md) and verify SHA-256 checksums against [`DATA_MANIFEST.md`](DATA_MANIFEST.md).
2. Create the isolated Python environment:
   ```bash
   uv venv .venv && source .venv/bin/activate
   uv sync --project .
   ```
3. Run the four pipeline stages sequentially (via Slurm `scripts/run_slurm_job.sh` or directly with `.venv/bin/python` on a compute node):
   ```bash
   .venv/bin/python src/01_feasibility_audit.py
   .venv/bin/python src/02_build_panel_and_d1.py
   .venv/bin/python src/03_trajectories_concentration_robustness.py
   .venv/bin/python src/04_generate_figures.py
   ```
