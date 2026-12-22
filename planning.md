# Research Plan & Pre-Registered Analysis Specification
**Working Title**: *Where is emergency care losing patients?* (`healthcare-breakdown`)

---

## Phase 0: Motivation & Novelty Assessment

### Why This Research Matters
Public debate frequently invokes crowded emergency departments (EDs) as visible evidence that the U.S. healthcare system is "breaking down." Yet empirical monitoring relies either on proprietary EHR benchmarking networks with limited hospital coverage or on single-year public cross-sections that cannot separate enduring structural deterioration from transient pandemic shocks, hospital reporting churn, or local operational decoupling. By systematically auditing and analyzing more than a decade of public, hospital-level CMS Outpatient Quality Reporting (OQR) archives (`OP-18b` and `OP-22`), this study provides transparent, reproducible evidence on whether and where declining ED throughput coincides with rising patient departures before evaluation, benefiting health services researchers, state/federal policymakers, hospital operations leaders, and the public.

### Gap in Existing Work
As synthesized in `literature_review.md`:
1. **Incomplete longitudinal national coverage**: Janke et al. (2022a, 2022b) documented the 2017–2021 LWBS surge using voluntary Epic EHR peers lacking hospital/community covariates and ending in Dec 2021; Hazazi et al. (2026) examined a single 2024 CMS cross-section of `OP-22` alone; Allen et al. (2022) and Ren et al. (2019) stopped prior to the COVID-19 shock.
2. **Unexamined within-hospital longitudinal co-movement vs. indicator disagreement**: Prior CMS studies predominantly report cross-sectional correlations or single-indicator trends. None have separated between-hospital, within-hospital, and period variation across pre-pandemic, pandemic-surge, and post-surge windows, nor quantified the prevalence and structural profile of *indicator disagreement* (hospitals where discharged ED throughput length of stay worsens while LWBS remains flat or improves, or vice versa).
3. **CMS measurement-window and reporting-hygiene pitfalls**: Consecutive CMS Care Compare releases use rolling 4-quarter windows for `OP-18b` and annual calendar windows (lagged ~1 year relative to `OP-18b` in the same file) for `OP-22`, alongside non-trivial suppression footnotes, sample-size differences, and COVID-19 reporting exceptions (Q1–Q2 2020). Unaudited pooling conflates overlapping windows, release lags, and hospital churn.

### Our Novel Contribution
We deliver the first end-to-end, audit-first, non-overlapping longitudinal analysis of U.S. CMS `OP-18b` (discharged ED arrival-to-departure median length of stay; explicitly a throughput measure, *not* a wait time) and `OP-22` (Left Without Being Seen percentage) spanning CY 2013–2025 across ~3,700–4,100 hospitals per period. Specifically, we:
1. Perform a complete **vintage-level feasibility audit** (URLs, SHA-256 checksums, actual measurement windows, measure definition/program continuity, denominators, explicit footnote-coded missingness, and CCN entry/exit churn) before modeling.
2. Separate **between-hospital, within-hospital, and period variance** and estimate within-hospital `OP-18b`–`OP-22` associations (linear, nonlinear/threshold, and denominator-weighted) comparing balanced and unbalanced panels side by side.
3. Classify hospitals into pre-registered **multi-era trajectory groups** (*Persistent Joint Deterioration*, *Surge & Recovery*, *Disagreement — Throughput-Only*, *Disagreement — LWBS-Only*, and *Stable / Improved*) with explicit threshold and missing-data sensitivity analyses, then quantify **structural and spatial concentration** across ED volume, USDA RUCA/RUCC rurality, ownership, hospital type, Census region, and state.

### Experiment Justification
- **Experiment 1 (Feasibility Audit, Data Manifest & Site-Churn Accounting)**: Essential prerequisite to guarantee strictly non-overlapping measurement windows, verify whether `OP-18b` and `OP-22` have definition breaks or COVID-19 reporting gaps, document exact denominator availability, tabulate suppression/missingness by vintage and footnote code, and quantify CCN churn.
- **Experiment 2 (National/Subgroup Trends & Balanced vs. Unbalanced Panel Comparison)**: Tests how national and subgroup trajectories evolve over pre-pandemic, surge, and post-surge periods with hospital-clustered/bootstrap uncertainty, and directly diagnoses composition/selection bias from hospital churn and suppression.
- **Experiment 3 (Variance Decomposition & Within-Hospital Co-Movement — Direction D1)**: Tests H1 (within-hospital co-movement) by separating between-hospital, within-hospital, and period components (TWFE and mixed-effects models), checking nonlinearity/crowding thresholds, integer-rate/Poisson-QMLE models, denominator weighting, and alignment sensitivity.
- **Experiment 4 (Multi-Era Trajectory Classification & Persistence — Direction D2)**: Tests H3 (measurable recovery and indicator disagreement) using pre-registered domain thresholds, standardized sensitivity thresholds, missing-data reclassification bounds, unsupervised clustering cross-validation, and Markov top-quintile/decile persistence matrices.
- **Experiment 5 (Structural & Spatial Concentration — Direction D3)**: Tests H2 (concentration in identifiable hospital and community groups) via Lorenz/Gini concentration metrics, multilevel variance decomposition (state/RUCC/hospital ICCs), subgroup risk ratios/shares with bootstrap CIs across EDV, RUCA/RUCC, ownership, hospital type, region, and state, plus permutation tests against uniform spread.
- **Experiment 6 (Alternative Explanations & Robustness Battery)**: Explicitly evaluates non-causal and artifactual explanations (ED volume shifts, measure-specification/reporting breaks, regression to the mean, selective reporting/suppression, hospital closures/mergers/CCN churn, COVID-era disruption, and triage/registration decoupling) and executes leave-one-state-out, winsorization, small-denominator exclusion, non-COVID restriction, stable-CCN restriction, and alternative-period-definition sensitivity checks.

---

## Phase 1: Detailed Research Plan

### Research Question
In public, hospital-level CMS Outpatient Quality Reporting data, do US hospitals whose emergency-department (ED) throughput worsens over time (a rising `OP-18b` median time from ED arrival to ED departure for discharged ED patients—a throughput/length-of-ED-stay indicator, **not** a wait time) also show a rising share of patients who leave without being seen (`OP-22`)? Where does persistent joint deterioration concentrate across hospital and community characteristics, where do hospitals recover, and where do the two indicators disagree?

### Hypothesis Decomposition
- **H1 (Within-Hospital Co-Movement)**: Within the same hospital over non-overlapping measurement periods (after removing hospital fixed effects and national period fixed effects), increases in `OP-18b` (discharged ED throughput minutes) are positively associated with increases in `OP-22` (LWBS percentage), with steeper slopes at higher baseline crowding levels.
- **H2 (Structural & Spatial Concentration)**: Persistent joint deterioration and high LWBS volume are unevenly concentrated in identifiable hospital and community strata (high/very high ED volume, urban/metro cores, safety-net/public or large acute care facilities, and specific states/regions) rather than distributed uniformly across U.S. hospitals.
- **H3 (Recovery & Indicator Disagreement)**: Alongside persistent joint deterioration, measurable shares of U.S. hospitals exhibit post-surge recovery (2021–2022 surge followed by 2023–2024 improvement) or indicator disagreement (worsening `OP-18b` with stable/improving `OP-22`, or rising `OP-22` with stable/improving `OP-18b`).
- **Observational Scope Limit**: All hypotheses test associations among facility-reported public process proxies; none test causal mechanisms, clinical patient harm, or system-wide failure.

### Direction Budget (Top 3 Retained; 3 Pruned)

| Rank | Research Direction | Lit. Evidence (1–5) | Hypothesis Relevance (1–5) | Expected Info Gain (1–5) | Implementation Feasibility (1–5) | Total (/20) | Decision |
|---|---|---:|---:|---:|---:|---:|---|
| **1** | **D1: Longitudinal Within-Hospital Co-Movement, Nonlinearity & Timing Alignment (`OP-18b` vs `OP-22`)** | 5.0 | 5.0 | 5.0 | 5.0 | **20.0** | **KEEP (Top 3)** |
| **2** | **D2: Joint Trajectory Typology, Persistence, Recovery & Indicator Disagreement Decomposition** | 4.5 | 5.0 | 5.0 | 5.0 | **19.5** | **KEEP (Top 3)** |
| **3** | **D3: Structural & Spatial Concentration of Joint Deterioration (ED Volume, RUCA/RUCC, Ownership, Type, State/Region)** | 5.0 | 5.0 | 4.5 | 5.0 | **19.5** | **KEEP (Top 3)** |
| 4 | D4: Cross-Domain CMS Composite Prediction (Star Ratings, HRRP, HCAHPS) | 4.0 | 2.0 | 2.5 | 4.0 | 12.5 | **PRUNE** |
| 5 | D5: Patient-Level Acuity / Boarding Mediation & Clinical Outcomes | 5.0 | 2.5 | 3.5 | 1.0 | 12.0 | **PRUNE** |
| 6 | D6: Causal Policy Identification (Medicaid Expansion, Staffing Mandates) | 4.0 | 1.5 | 2.5 | 3.0 | 11.0 | **PRUNE** |

*Pruning rationale*: D4 shifts off-hypothesis; D5 is infeasible with public aggregate CMS data (`ED-1b`/`ED-2b` discontinued after 2020 and no patient-level data permitted); D6 conflicts with the observational/descriptive scope.

---

### Proposed Methodology & Pre-Registered Protocols

#### 1. Feasibility Audit & Non-Overlapping Panel Construction
- **Inventory**: Catalog every archive file in `datasets/cms_archived/` (both the 41-release `klocey` 2014–2023 curated archive and the 8 unmodified 2019–2026 raw CSV snapshots) plus `datasets/cms_current/` and `datasets/usda_ers/` with file name, download URL, SHA-256 checksum, release date, row count, and exact `Start Date` / `End Date` per measure.
- **Non-Overlapping Period Rule**: Retain **strictly non-overlapping measurement periods** (calendar years CY 2013 through CY 2024 for paired `OP-18b` + `OP-22`, with CY 2025 `OP-18b` tracked as single-measure extension where applicable; verify exact date boundaries of every release during audit and drop overlapping rolling-window releases with explicit justification in `DATA_MANIFEST.md`).
  - *COVID-19 Exception Handling*: Audit CY 2020 carefully! CMS granted an Extraordinary Circumstances Exception (ECE) waiving Q1–Q2 2020 OQR submission (`01/01/2020–06/30/2020`). Verify exact `Start Date`/`End Date` for CY 2020 `OP-18b` (e.g., H2 2020 `07/01/2020–12/31/2020`) and whether CY 2020 `OP-22` exists or was skipped/reduced. Treat partial-year or definition-shifted windows transparently as series breaks and test exclusion in robustness checks.
- **Denominator & Footnote Audit**:
  - Extract `Sample` (denominator) for both `OP-18b` and `OP-22`, plus `EDV` (Low/Medium/High/Very High) wherever present in raw CSV releases; document explicitly where curated historical files lack `Sample` or `Footnote` columns.
  - Classify every cell using `Footnote_Crosswalk.csv` (numeric valid, numeric with Footnote 2 sample-based, numeric with Footnote 3 shorter period, suppressed Footnote 1 too few cases, Footnote 4 suppressed by CMS, Footnote 5 not available, Footnote 7 no cases, Footnote 12 not applicable, missing/not listed). Never impute suppressed cells silently.
- **Site Churn Accounting**: Using 6-digit zero-padded CCN (`Facility ID`), track total listed hospitals, hospitals with emergency services, reporting hospitals per measure, entering CCNs, exiting CCNs, and persistent CCNs across every adjacent non-overlapping period.

#### 2. National & Subgroup Trends (Balanced vs. Unbalanced Panels)
- Define two primary analysis panels (plus era-specific panels):
  - **Unbalanced Panel**: All hospitals reporting a valid numeric score in a given non-overlapping period (separately for `OP-18b`, `OP-22`, and paired `OP-18b`+`OP-22`).
  - **Strict Balanced Panel**: Hospitals with valid paired numeric `OP-18b` and `OP-22` in *every* retained non-overlapping period of the primary multi-year window (e.g., all retained full-year paired periods from CY 2014–2024 excluding any universally missing COVID year, plus a core 2018–2024 modern balanced panel where raw `Sample`, `Footnote`, and `EDV` are complete).
- Compute means, medians, IQRs, 90th/95th percentiles, and denominator-weighted means where `Sample` is available, with **hospital-clustered bootstrap 95% CIs** ($B = 1{,}000$ hospital-cluster resamples, fixed seed `42`). Compare balanced vs. unbalanced trajectories side by side to isolate selection from churn and suppression.

#### 3. Variance Decomposition & Within-Hospital Co-Movement (D1)
- **Variance Decomposition**:
  - Decompose total variance of `OP-18b` and `OP-22` into **between-hospital**, **period (year)**, and **within-hospital (residual)** shares using (a) two-way fixed-effects ANOVA / $R^2$ decomposition and (b) linear mixed-effects / hierarchical random-intercept models (`Hospital` nested in `State` + `Year` random/fixed effects) to obtain ICCs at State, Hospital-within-State, and Period levels.
- **Within-Hospital Co-Movement Models** (baseline vs. proposed):
  - *Baseline 1 (Pooled Cross-Sectional OLS)*: $\text{OP-22}_{it} = \alpha + \beta \text{OP-18b}_{it} + \varepsilon_{it}$ (hospital-clustered SEs).
  - *Baseline 2 (Year-FE Only)*: adds $\gamma_t$.
  - *Primary Model (Two-Way Fixed Effects, TWFE)*: $\text{OP-22}_{it} = \alpha_i + \gamma_t + \beta \text{OP-18b}_{it} + \varepsilon_{it}$ (hospital-clustered SEs, plus two-way hospital & state-year clustered SE check).
  - *First-Differences (FD)*: $\Delta \text{OP-22}_{it} = \delta_t + \beta_{\text{FD}} \Delta \text{OP-18b}_{it} + u_{it}$.
  - *Era Long-Differences*: $\Delta_{2018\text{–}19 \to 2021\text{–}22}$ and $\Delta_{2018\text{–}19 \to 2023\text{–}24}$.
  - *Nonlinearity & Distributional Models*: Piecewise linear splines (knots at 120, 150, 180, 210 min), baseline `OP-18b` quartile interactions, Poisson Quasi-MLE (exponential conditional mean with hospital & year FE / Mundlak CRE to respect non-negative integer `OP-22` counts), and quantile regressions (50th, 75th, 90th).
  - *Benchmarking*: Compare estimated national within-hospital slope (pp per +10 min or +1 min `OP-18b`) directly against Berlyand et al.'s (2025) 3-ED daily benchmark (+0.05 pp per +1 min discharged LOS).

#### 4. Pre-Registered Trajectory Classification & Sensitivity (D2)
- Define three multi-year eras from non-overlapping calendar years (verified during audit):
  - **Pre-Pandemic Baseline ($E_0$)**: Mean of CY 2018 and CY 2019 (or CY 2018 if CY 2019 `OP-22` is affected by the COVID waiver—explicitly audited and tested both ways!).
  - **Pandemic Surge ($E_1$)**: Mean of CY 2021 and CY 2022.
  - **Post-Surge Recent ($E_2$)**: Mean of CY 2023 and CY 2024.
- Define change from baseline to surge ($\Delta_{10}^{\text{18b}} = E_1 - E_0$, $\Delta_{10}^{\text{22}}$) and baseline to post-surge ($\Delta_{20}^{\text{18b}} = E_2 - E_0$, $\Delta_{20}^{\text{22}}$), plus surge-to-post recovery ($\Delta_{21} = E_2 - E_1$).
- **Pre-Registered Primary Thresholds** (clinically interpretable, respecting integer `OP-22` granularity):
  - Material throughput worsening (`OP-18b`): $\Delta^{\text{18b}} \ge +15$ minutes (approx. $\sim 10\%$ of median ED discharged LOS); material improvement: $\le -15$ minutes.
  - Material LWBS worsening (`OP-22`): $\Delta^{\text{22}} \ge +1.0$ percentage point (minimum non-zero integer increment on CMS scale, roughly +50% to +70% of pre-pandemic mean); material improvement: $\le -1.0$ pp.
- **Pre-Registered Mutually Exclusive 5-Group Trajectory Typology** (comparing $E_0 \to E_1 \to E_2$):
  1. **Persistent Joint Deterioration**: Both indicators worsened at $E_2$ relative to $E_0$ ($\Delta_{20}^{\text{18b}} \ge +15$ min AND $\Delta_{20}^{\text{22}} \ge +1.0$ pp) — or remained persistently elevated from $E_1$ through $E_2$.
  2. **Surge & Recovery**: Worsened during surge $E_1$ on at least one indicator (primary: both worsened at $E_1$, or either worsened strongly and subsequently improved by $\Delta_{21}^{\text{18b}} \le -10$ min or $\Delta_{21}^{\text{22}} \le -1.0$ pp so that $E_2$ is no longer in joint deterioration; we will state exact crisp boolean hierarchy in code and report both strict joint-surge recovery and partial recovery).
  3. **Disagreement — Throughput-Only Worsening**: $\Delta_{20}^{\text{18b}} \ge +15$ min AND $\Delta_{20}^{\text{22}} < +1.0$ pp (including stable or improved `OP-22`, with sub-breakdown for strictly improved $\Delta_{20}^{\text{22}} \le -1.0$ pp).
  4. **Disagreement — LWBS-Only Worsening**: $\Delta_{20}^{\text{22}} \ge +1.0$ pp AND $\Delta_{20}^{\text{18b}} < +15$ min (with sub-breakdown for strictly improved $\Delta_{20}^{\text{18b}} \le -15$ min).
  5. **Stable / Joint Improvement**: Neither indicator shows material net worsening at $E_2$ ($\Delta_{20}^{\text{18b}} < +15$ min AND $\Delta_{20}^{\text{22}} < +1.0$ pp) and not classified as Surge & Recovery.
- **Pre-Registered Sensitivity Checks on Trajectory Classification**:
  - *Stricter thresholds*: $\ge +25$ min & $\ge +2.0$ pp.
  - *Relaxed thresholds*: $\ge +10$ min & $\ge +0.5$ pp (possible via 2-year era averages).
  - *Relative/standardized thresholds*: $\ge +0.5$ SD of baseline-to-post change (or $\ge +10\%$ relative increase in `OP-18b` and $\ge +50\%$ relative / $+1$ pp in `OP-22`).
  - *Strict opposite-sign disagreement audit*: Explicitly count hospitals with strict opposing signs ($\Delta^{\text{18b}} \ge +15$ min AND $\Delta^{\text{22}} \le -1.0$ pp, or $\Delta^{\text{22}} \ge +1.0$ pp AND $\Delta^{\text{18b}} \le -15$ min).
  - *Missing-Data Sensitivity*: Track all hospitals present in $E_0$ (including those missing/suppressed/exited in $E_1$ or $E_2$) as an explicit 6th category (*Unclassified / Incomplete Reporting or Exit*) and report Lee/Manski-style best-case vs. worst-case bounds on trajectory group shares!
  - *Unsupervised Cross-Check*: Fit K-Means ($K=5$) and Gaussian Mixture Models (GMM) on standardized $(E_0, E_1, E_2)$ trajectories of `OP-18b` and `OP-22` and report Adjusted Rand Index (ARI) and contingency alignment with the pre-registered typology.
  - *Markov Persistence*: Compute transition matrices and rank correlations (Spearman $\rho$) for top-quintile and top-decile `OP-18b` and `OP-22` hospitals from $E_0 \to E_1 \to E_2$.

#### 5. Structural & Spatial Concentration (D3)
- **Public Context Variables**: CMS `Hospital General Information` (Hospital Type, Hospital Ownership, Emergency Services, State), CMS `EDV` (Low, Medium, High, Very High), USDA ERS `RUCA 2020` (ZIP-level 4-tier: Urban Core 1–3, Suburban/Large Town 4–6, Small Town 7–9, Isolated Rural 10), USDA ERS `RUCC 2023` (County-level Metro 1–3 vs Non-Metro 4–9), and U.S. Census Region & Division.
- **Concentration Metrics**:
  - Subgroup counts, shares, and risk ratios of each trajectory group with bootstrap 95% CIs (and exact Clopper-Pearson/Wilson CIs for proportions), plus chi-square / Fisher tests and multivariable multinomial / binary logistic regression (predicting Persistent Joint Deterioration vs. other trajectories) with state-clustered SEs.
  - Lorenz curves and Gini coefficients for hospital-level `OP-22` deterioration and denominator-reconstructed excess LWBS patient counts ($\text{Sample}_{it} \times \text{OP-22}_{it} / 100$), compared to a uniform-spread permutation null ($B = 2{,}000$ permutations).
  - State concentration table (top/bottom states by Persistent Joint Deterioration share and mean changes, filtering states with $n \ge 15$ hospitals for rate stability while reporting all states/territories in derived CSVs) + permutation test for spatial/state clustering ($p$-value of observed state-level variance / Moran-style regional F-statistic).

#### 6. Alternative Explanations & Robustness Suite
- **Alternative Explanations Tested/Discussed**:
  1. *Changes in ED volume / case mix*: Test whether hospitals whose `EDV` tier increased vs. stayed stable vs. decreased account for `OP-18b`/`OP-22` shifts; compare `OP-18b` (non-psychiatric discharged) vs. `OP-18c` (psychiatric/mental health discharged) as a behavioral-health case-mix proxy.
  2. *Changes in measure specification or reporting*: Audit exact Measure Names, Measure IDs, and Footnote codes across every release (2014–2026); flag any breaks explicitly.
  3. *Regression to the mean (RTM)*: Test correlation between baseline ($E_0$) level and subsequent change ($\Delta_{20}$) and evaluate Oldham's method (correlation of change with average $(E_0 + E_2)/2$) plus conditional baseline controls.
  4. *Selective reporting / suppression*: Compare baseline characteristics (type, ownership, rurality, EDV, baseline scores) of complete-case hospitals vs. suppressed/missing/exiting hospitals.
  5. *Hospital closures, mergers, and CCN churn*: Compare unbalanced vs. balanced panel trends and inspect pre-exit `OP-18b`/`OP-22` levels of exiting CCNs vs. continuing CCNs.
  6. *COVID-era disruption*: Compare full-series estimates with estimates excluding CY 2020 and CY 2021–2022 surge periods.
  7. *Triage / registration practice changes (provider-in-triage, rapid MSE)*: Empirically characterize the *Throughput-Only Disagreement* group (`OP-18b` rising while `OP-22` flat/falling) as the observable signature consistent with (though not proving) front-end evaluation decoupling.
- **Robustness Checks**:
  1. Alternative period definitions (single-year 2019 vs 2024; 2018 vs 2024; release-aligned vs measurement-aligned; lead/lag $\pm 1$ year).
  2. Excluding small denominators (`OP-18b` Sample $< 100$, `OP-22` Sample $< 5{,}000$ or Low-volume EDs; excluding CMS Footnote 2 sample-based scores and Footnote 3 shorter-period scores).
  3. Winsorising extreme values at 1st/99th percentiles (and 2.5th/97.5th).
  4. Excluding COVID periods (dropping CY 2020 and testing pre-COVID CY 2013–2019 vs post-COVID CY 2021–2024 separately).
  5. Restricting to hospitals with stable identifiers (consistent CCN, Hospital Type, Ownership, and State across all years).
  6. Leave-one-state-out (LOSO) sensitivity across all 50 states + DC/PR for the headline TWFE slope and Persistent Joint Deterioration share.

---

### Compute & Repository Hygiene
- **Compute**: Strictly **CPU-only** Slurm batch jobs on DSI (`--account=general_group`, `--partition=general` or `dev` for smoke test; NO GPU requests). All data auditing, panel construction, statistical modeling, bootstrapping, and figure rendering run via `sbatch --chdir="$PWD"`, with job bundles in `dsi-slurm-artifacts/<JOB_ID>/`.
- **Repository Hygiene**: Keep all raw downloads inside git-ignored `datasets/`; commit only scripts (`src/`, `scripts/`), derived summary CSVs (`results/`), figures (`figures/`), `DATA_MANIFEST.md`, `REPORT.md`, `README.md`, `planning.md`, `literature_review.md`, `resources.md`. Zero credentials, tokens, `.env`, absolute local paths, or Slurm/agent logs committed.

### Timeline & Milestones
- Phase 0–1 (Planning): 10 min (completed).
- Phase 2 (Feasibility Audit, Checksums, Manifest, Churn): 20 min (Slurm smoke + audit job).
- Phase 3–4 (Panel Construction, D1–D3 Modeling & Robustness): 40 min (Slurm CPU batch jobs).
- Phase 5 (Scientific Figures & Visual Verification): 20 min (Slurm figure job + visual inspection of every PNG).
- Phase 6 (Final Documentation, Validation & Hygiene Audit): 25 min (`DATA_MANIFEST.md`, `REPORT.md`, `README.md`, `STATE.md`, grep/reproducibility checks).

### Potential Challenges & Mitigations
- *Curated archive vs. raw CSV schema differences*: `klocey` 2014–2023 pickle may lack `Sample` or `Footnote` columns for pre-2019 years. Mitigation: Audit exact columns of `klocey` vs. the 8 raw unmodified 2019–2026 CMS CSVs (`2019_10` through `2026_10`); report exact denominator & footnote availability by vintage, and run full denominator-weighted and footnote-stratified analyses on the complete raw-CSV vintages while also checking if additional historical official CMS archives can be inspected or if pre-2019 `klocey` already suffices cleanly.
- *Integer rounding in `OP-22`*: CMS rounds `OP-22` to whole percentage points (0, 1, 2, ...). Mitigation: Use Poisson QMLE, multi-year era averaging, denominator-weighted rates, and threshold sensitivity tests.
- *COVID-19 Q1–Q2 2020 ECE gap*: Explicitly audit exact dates and sample counts in CY 2019 and CY 2020; never silently bridge across partial-year windows.

### Success Criteria
1. Every analyzed period is a verified, strictly non-overlapping CMS measurement period documented in `DATA_MANIFEST.md` with URLs, checksums, release dates, and actual start/end dates.
2. `OP-18b` is NEVER referred to as a "wait time" anywhere in code, figures, or reports.
3. Denominators, footnotes/suppression, missingness, and CCN churn are explicitly tabulated by period and measure.
4. Balanced and unbalanced panel results are reported and compared side by side.
5. Bootstrap or cluster-robust 95% uncertainty intervals accompany all headline estimates.
6. Between-hospital, within-hospital, and period variation are explicitly decomposed.
7. Pre-registered trajectory groups, threshold sensitivity, missing-data bounds, subgroup concentration, alternative explanations, and full robustness checks (including LOSO) are all executed and reported.
8. Strict observational phrasing throughout; zero causal or system-wide-failure claims; clean public-safe repository hygiene.
