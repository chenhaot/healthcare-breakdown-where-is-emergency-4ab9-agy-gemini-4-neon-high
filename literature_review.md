# Literature Review: Emergency Department Throughput (`OP-18b`), Left Without Being Seen (`OP-22`), and Structural Concentration of Acute Care Strain

## 1. Research Area Overview

Emergency department (ED) crowding has evolved from an episodic operational bottleneck into a persistent national healthcare access challenge in the United States. Foundational frameworks organize crowding along an **input–throughput–output** model (Morley et al., 2018; Oskvarek et al., 2026; Kelen et al., 2021): input reflects arrival volume and limited ambulatory/primary care alternatives; throughput reflects internal ED evaluation, diagnostics, and staffing; and output reflects downstream inpatient bed availability and boarding. Kelen et al. (2021, *NEJM Catalyst*) framed ED crowding as "the canary in the health care system," arguing that prolonged waiting times and patient abandonment signal broader institutional and regional capacity stress rather than purely intradepartmental inefficiency.

In U.S. federal public reporting, the Centers for Medicare & Medicaid Services (CMS) **Hospital Outpatient Quality Reporting (OQR)** program—published via Care Compare / Provider Data Catalog (`Timely and Effective Care - Hospital`)—tracks two widely used hospital-level proxies of ED throughput and access loss:
- **`OP-18b`**: Median time (in minutes) from ED arrival to ED departure for discharged ED patients (excluding psychiatric/mental health visits, captured separately in `OP-18c`, and transfer visits, `OP-18d`).
- **`OP-22`**: Percentage of ED patients who leave without being seen (LWBS) before a qualified medical screening examination (MSE).

Empirical studies using both proprietary EHR benchmarks (Janke et al., 2022a, 2022b; Berlyand et al., 2025) and public CMS Hospital Compare archives (Hsia et al., 2011; Chang et al., 2017; Allen et al., 2022; Muir et al., 2024; Hazazi et al., 2026) document a sharp post-2020 deterioration in ED throughput and LWBS rates, alongside stark cross-hospital dispersion. However, prior literature has overwhelmingly relied on either (a) non-public convenience/EHR samples lacking comprehensive hospital and community attributes (e.g., Epic peer-benchmarking cohorts in Janke et al., 2022a), (b) single-year cross-sectional CMS snapshots (Hazazi et al., 2026; Mullins & Pines, 2014), or (c) single-policy evaluations (Ren et al., 2019; Allen et al., 2022). Critically, there is no multi-year, nationally comprehensive observational analysis testing **within-hospital longitudinal co-movement between `OP-18b` and `OP-22` through the 2021–2025 post-pandemic era**, quantifying **how strongly joint deterioration concentrates in persistent hospital/community strata**, and explicitly measuring **recovery and indicator disagreement** (hospitals where `OP-18b` worsens while `OP-22` improves, or vice versa).

---

## 2. Key Papers

### A. National Trends in LWBS, Boarding, and Crowding (Post-2020 Era)

#### 1. Monthly Rates of Patients Who Left Before Accessing Care in US Emergency Departments, 2017–2021
- **Authors**: Alexander T. Janke, Edward R. Melnick, Arjun K. Venkatesh
- **Year**: 2022 | **Source**: *JAMA Network Open*, 5(9):e2233708 (PMC9526078; reviewed via official Europe PMC full-text XML)
- **Key Contribution**: Landmark national documentation of pandemic-era LWBS surge and extreme right-tail divergence across U.S. hospitals.
- **Methodology**: Descriptive longitudinal cross-sectional series (monthly, 2017–2021) reporting hospital medians, IQRs, and 95th percentiles.
- **Datasets Used**: Voluntary Epic Systems EHR peer benchmarking dataset (growing from 365 hospitals in Jan 2017 to 1,769 hospitals in Dec 2021).
- **Results**: Median hospital LWBS nearly doubled from **1.1% (IQR 0.5%–2.5%) in 2017 to 2.1% (IQR 0.6%–4.6%) by late 2021**. At the 95th percentile (worst-performing hospitals), LWBS surged from **4.3% (2017) and 4.4% (Jan 2020) to 10.0% by Dec 2021**.
- **Limitations & Relevance**: Authors explicitly note they could **not** examine hospital characteristics (ownership, rural/urban, volume, state) or control for changing panel composition over time, and data end in Dec 2021. Our CMS panel directly addresses all three gaps through 2024–2025 across ~3,800+ hospitals.

#### 2. Hospital Occupancy and Emergency Department Boarding During the COVID-19 Pandemic
- **Authors**: Alexander T. Janke, Edward R. Melnick, Arjun K. Venkatesh
- **Year**: 2022 | **Source**: *JAMA Network Open*, 5(9):e2233964 (PMC9526134; reviewed via Europe PMC full-text XML)
- **Key Contribution**: Linked hospital-level inpatient occupancy thresholds to extreme ED boarding nationwide (2020–2021).
- **Results**: When inpatient occupancy exceeded 85%, ED boarding exceeded The Joint Commission's 4-hour standard in nearly 89% of hospital-months.
- **Relevance**: Supports nonlinear threshold modeling (testing whether `OP-22` rises steeply once `OP-18b` crosses high-crowding thresholds).

#### 3. Boarding in US Academic Emergency Departments During the COVID-19 Pandemic
- **Authors**: Austin S. Kilaru, James J. Scheulen, Cathi A. Harbertson, et al.
- **Year**: 2023 | **Source**: *Annals of Emergency Medicine*, 81(4):435–440 (PMC9851166; reviewed via Europe PMC full-text XML)
- **Methodology**: Multivariable linear panel regression with **individual ED fixed effects** and cluster-robust standard errors across 43 academic EDs (2019–2021).
- **Results**: After an initial early-2020 dip, boarding surged >40% above pre-pandemic levels by late 2021 while discharged volume remained slightly below baseline.
- **Relevance**: Establishes hospital fixed-effects panel regression with ED-clustered standard errors as the standard econometric design for within-hospital longitudinal crowding trends.

#### 4. Emergency Department Crowding in the Modern Era: A Systematic Review (2018–2025)
- **Authors**: Jonathan J. Oskvarek, Andrew Leubitz, Nishad Rahman, Bryan Sure, Jesse M. Pines
- **Year**: 2026 | **Source**: *Clinical and Experimental Emergency Medicine*, 13(2):119–139 (`papers/oskvarek_2026_ed_crowding_systematic_review.pdf`)
- **Methodology**: PRISMA systematic review of 226 empirical studies (2018–Jan 2025; 42% U.S.) appraised with SIGN quality criteria.
- **Results**: While U.S. ED timeliness improved from 2006–2016, crowding worsened sharply thereafter and especially post-2020; adverse effects include higher LWBS, delayed care, and mortality. Notes operational fixes like provider-in-triage can decouple LWBS from overall discharged LOS—providing a direct substantive mechanism for **indicator disagreement** (`OP-18b` rising while `OP-22` falls, or vice versa).

#### 5. Emergency Department Crowding: A Systematic Review of Causes, Consequences and Solutions
- **Authors**: Claire Morley, Maria Unwin, Gregory M. Peterson, Jim Stankovich, Leigh Kinsman
- **Year**: 2018 | **Source**: *PLOS ONE*, 13(8):e0203316 (`papers/morley_2018_ed_crowding_systematic_review.pdf`; 1,800+ citations)
- **Key Contribution**: Foundational synthesis of the input–throughput–output crowding model and downstream consequences (including LWBS as a core safety/access proxy).

### B. Studies Using Public CMS Hospital Compare / Care Compare ED Metrics (`OP-18b`, `OP-22`, `EDV`)

#### 6. Modeling Hospital-Level Associations Between Emergency Department Volume Classification and Leaving-Without-Being-Seen Rates: An Analysis of 2024 CMS Data
- **Authors**: Aishah Hazazi, Hend Saad Alareefi, et al.
- **Year**: 2026 | **Source**: *Acta Innovations*, No. 63: 3s-1635–1643 (`papers/cms_2024_ed_volume_lwbs_modeling.pdf`)
- **Methodology**: Cross-sectional secondary analysis of 2024 CMS Care Compare `OP-22` and `EDV` (3,821 analyzable hospitals out of 4,658 matched records; retains CMS Footnote 2 sample-based scores; compares unweighted facility medians/IQRs against denominator-weighted reconstructions).
- **Results**: Median `OP-22` was **1.0% (IQR 0%–1%)** in Low-volume EDs ($n=1{,}652$) vs **2.0% (IQR 1%–3%)** in Medium ($n=914$), High ($n=552$), and Very High ($n=703$) EDs; denominator-weighted rates rose monotonically from **1.42% (Low) to 2.30% (Very High)**.
- **Relevance**: Directly informs our CMS data-hygiene protocol (footnote filtering, unweighted vs denominator-weighted reconstructions, and explicit observational discipline), while leaving longitudinal change, `OP-18b` co-movement, geographic/ownership concentration, recovery, and disagreement unaddressed.

#### 7. The Impact of Medicaid Expansion on Emergency Department Wait Times
- **Authors**: Lindsay Allen, Colleen T. Gian, Kosali Simon
- **Year**: 2022 | **Source**: *Health Services Research*, 57(2):294–302 (PMC8928037; reviewed via PubMed abstract)
- **Methodology**: Multi-year longitudinal panel of CMS Hospital Compare `OP-18b` and `OP-22` (2012–2017) with hospital and year fixed effects.
- **Relevance**: Demonstrates feasibility and panel conventions for harmonizing archived CMS `Timely and Effective Care` releases across multiple years.

#### 8. Associations of Emergency Department Length of Stay With Publicly Reported Quality-of-Care Measures
- **Authors**: Anna Marie Chang, Amber Lin, Rongwei Fu, et al.
- **Year**: 2017 | **Source**: *Academic Emergency Medicine*, 24(2):246–250 (PMC5303159; reviewed via PubMed abstract)
- **Methodology**: Hospital-level cross-sectional regression using CMS Hospital Compare ED throughput (`OP-18b`, `ED-1b`, `ED-2b`) and publicly reported hospital quality metrics.
- **Relevance**: Shows strong cross-sectional covariation between ED length of stay and broader ED timeliness/LWBS measures, while motivating longitudinal within-hospital verification.

#### 9. Impact of Global Budget Revenue Policy on Emergency Department Efficiency in the State of Maryland
- **Authors**: Ai Ren, Bruce Golden, Frank Alt, et al.
- **Year**: 2019 | **Source**: *Western Journal of Emergency Medicine*, 20(6):885–892 (`papers/ren_2019_maryland_gbr_ed_efficiency.pdf`)
- **Methodology**: Longitudinal mixed-effects panel model (state fixed effects, hospital random effects) on 2012–2016 CMS Hospital Compare ED length of stay (`ED1b`).
- **Results**: Found large, statistically significant state-level fixed effects (up to >100 minutes difference across neighboring states) and positive hospital-size gradients—supporting our state/region variance decomposition.

#### 10. Left Without Being Seen: Nurse Work Environment and Timely Outcomes in New York and Illinois Emergency Departments
- **Authors**: K. Jane Muir, Matthew D. McHugh, Raina M. Merchant, et al.
- **Year**: 2024 | **Source**: *Journal of Emergency Nursing*, 50(5) (PMC11186975; reviewed via PubMed abstract)
- **Methodology**: Cross-sectional linkage of CMS `OP-18b` and `OP-22` with nurse work environment surveys across 215 EDs in NY and IL.
- **Relevance**: Confirms `OP-18b` and `OP-22` as paired institutional indicators of ED timeliness and patient loss.

### C. Operational Mechanisms, Hospital Determinants, and Clinical Stakes of LWBS

#### 11. Hospital Determinants of Emergency Department Left Without Being Seen Rates
- **Authors**: Renee Y. Hsia, Steven M. Asch, Robert E. Weiss, et al.
- **Year**: 2011 | **Source**: *Annals of Emergency Medicine*, 58(1):24–32 (PMC3126631; reviewed via PubMed abstract)
- **Key Contribution**: Seminal study showing LWBS rates vary dramatically across hospitals (0% to >20%) and are concentrated in high-volume, metropolitan, safety-net/public, teaching, and high-uninsured facilities.
- **Relevance**: Establishes the core hospital/community stratification dimensions (volume, rural/urban, ownership, safety-net/public status) that our study extends longitudinally through 2024–2025.

#### 12. Reduced Functional Bed Capacity Due to Inpatient Boarding Is Associated with Increased Rates of Left Without Being Seen
- **Authors**: Yosef Berlyand, Timmy Lin, Taylor D. Marquis, et al.
- **Year**: 2025 | **Source**: *Western Journal of Emergency Medicine*, 26(6):1648–1655 (`papers/berlyand_2025_boarding_functional_capacity_lwbs.pdf`)
- **Methodology**: Quantile regression (daily level) and encounter-level logistic models across 373,388 visits in 3 EDs (2022–2024).
- **Results**: Longer length of stay for discharged patients was independently associated with **+0.05 percentage points in LWBS per +1 minute increase** ($p < 0.001$; i.e., ~+1.0 pp per +20 minutes), alongside +1.59 pp from low functional bed capacity due to boarding.
- **Relevance**: Provides an exact empirical benchmark effect size (~0.05 pp LWBS per +1 minute discharged LOS) against which we can compare our national hospital-level `OP-18b`–`OP-22` slope!

#### 13. Emergency Department Patients Who Leave Before Treatment Is Complete & Turbulence in the System
- **Authors**: Courtney M. Smalley et al. (2021, *WestJEM*, `papers/smalley_2021_lwbs_before_treatment_complete.pdf`) & Candace D. McNaughton et al. (2024, *JACEP Open*, PMC11655912)
- **Results**: Smalley et al. (626,548 visits across 18 EDs) found 33.5% of LBTC patients returned within 30 days (41.7% within 24 hours) and 23.2% were subsequently admitted. McNaughton et al. (2024) showed elevated post-2020 LWBS rates corresponded to higher short-term adverse clinical outcomes.
- **Relevance**: Motivates why persistent multi-year `OP-22` elevation—especially when concentrated in identifiable communities—matters clinically and for healthcare equity, without overclaiming causality from CMS aggregates.

---

## 3. Common Methodologies, Baselines, and Evaluation Metrics

- **Longitudinal Panel Econometrics**: Two-way fixed effects (hospital FE + time FE) with hospital-clustered (or state-clustered) standard errors (Kilaru et al., 2023; Allen et al., 2022); first-differences and long-differences (e.g., pre-pandemic 2019 vs surge 2021/2022 vs post-surge 2024); mixed-effects hierarchical variance decomposition (Ren et al., 2019).
- **Non-Linear & Distributional Modeling**: Quantile regression (Berlyand et al., 2025), spline/piecewise-threshold regressions (Janke et al., 2022b), and right-tail tracking (90th/95th percentiles vs medians, since CMS `OP-22` is integer-rounded and strongly right-skewed).
- **Weighting & Suppression Hygiene**: Comparing equal-weighted hospital medians/IQRs against `OP-22` sample-denominator-weighted reconstructions (Hazazi et al., 2026), explicitly auditing CMS Footnote codes (`Too Few to Report`, Footnote 1/4/5 vs valid sample-based Footnote 2), and verifying Critical Access Hospital (CAH) reporting selection.
- **Core Metrics**:
  - `OP-18b` (minutes, continuous integer; lower = better) and $\Delta \text{OP-18b}$ (minutes or % change).
  - `OP-22` (%, integer-rounded 0–100; lower = better), $\Delta \text{OP-22}$ (percentage points), and approximate affected patient-volume (`Sample * OP-22 / 100`).
  - Companion robustness indicators: `OP-18c` (psychiatric/mental health ED throughput time), `EDV` (4-tier ED volume), `ED-1b`/`ED-2b` (pre-2020 admitted patient boarding).
  - Concentration & persistence metrics: Lorenz/Gini concentration of excess LWBS, inter-era rank correlation (Spearman $\rho$), Markov top-decile/quintile persistence rates, intra-class correlation (ICC) / variance shares across state, county/RUCC, and hospital tiers.

---

## 4. Key Gaps and Opportunities

1. **Lack of National, Multi-Era (Pre-Pandemic -> Surge -> Post-Surge 2024/2025) Public-Data Synthesis**: Janke et al. (2022a) ended in Dec 2021 on a voluntary Epic subset without hospital/community attributes; Hazazi et al. (2026) analyzed only a single cross-section (2024) of `OP-22` alone. Our harmonized 2014–2026 CMS archive spans **all three eras** (pre-pandemic 2013–2019, surge 2021–2022, post-surge 2023–2025) across ~3,800 U.S. hospitals per year.
2. **Untested Joint Co-Movement vs. Disagreement**: While cross-sectional positive correlation between ED LOS and LWBS is assumed, nobody has systematically quantified the *within-hospital* longitudinal elasticity across U.S. hospitals **or** mapped the exact prevalence and hospital/community profile of **recovery** and **indicator disagreement** (e.g., hospitals implementing provider-in-triage/rapid MSE that cut `OP-22` while `OP-18b` keeps worsening, vs. hospitals where `OP-22` jumps despite flat `OP-18b`).
3. **Measurement-Window Alignment Pitfall in CMS Archives**: Our empirical data audit revealed that CMS updates `OP-22` annually (calendar year, published with ~12–15 month lag) whereas `OP-18b` updates quarterly on a rolling 4-quarter window. Properly aligning `OP-18b` and `OP-22` by underlying measurement calendar year—and testing sensitivity to release-aligned vs measurement-aligned panels—represents a major methodological contribution over naive CMS analyses.
4. **Fine-Grained Geographic & Structural Concentration**: Combining CMS `Hospital General Information` (ownership, acute care vs CAH, state) and `EDV` with **USDA ERS 2020 ZIP-level RUCA** (99.98% match rate) and **2023 County-level RUCC** enables high-resolution mapping of where emergency care is persistently losing patients versus recovering.

---

## 5. Recommendations for Experimental Design

- **Primary Dataset**: Harmonized hospital-year panel constructed from `datasets/cms_archived/` (2014–2023 `klocey` archive + 2019–2025 official CMS archive releases) and `datasets/cms_current/` (Oct 2026 release), linked via zero-padded 6-digit `Facility ID` to `Hospital_General_Information.csv`, `EDV`, `USDA ERS RUCA 2020 (ZIP)`, and `USDA ERS RUCC 2023 (County)`.
- **Recommended Baselines & Statistical Models**:
  1. Pooled cross-sectional OLS / Spearman vs. **Two-Way Fixed Effects (TWFE)** (hospital + year FE, state- & hospital-clustered SEs) and **First-Difference / Long-Difference** regressions, plus nonlinear spline / quantile / Poisson-quasi-MLE models (to handle integer `OP-22` and zero-inflation).
  2. Deterministic interpretable 2×2 / 5-state **Joint Trajectory Typology** (Persistent Joint Deterioration, Surge-then-Recovery, Throughput-Only Worsening, LWBS-Only Worsening, Stable/Improved) cross-checked against unsupervised GMM/k-means trajectory clustering and Markov transition matrices.
  3. **Concentration & Multilevel Variance Decomposition** (Lorenz/Gini of hospital LWBS and excess LWBS volume, state/RUCC/hospital ICCs, multinomial logistic regression across EDV, RUCA/RUCC, ownership, hospital type, and Census region, plus permutation tests for spatial/state concentration).
- **Methodological Guardrails**:
  - Maintain strict observational/descriptive framing (no causal claims or system-wide failure extrapolations).
  - Always align `OP-18b` and `OP-22` by measurement period (`Start Date` / `End Date`), deduplicate repeated annual `OP-22` snapshots, exclude suppressed/unavailable cells (never coerce to zero), report both unweighted hospital-level and `OP-22` sample-weighted estimates, and audit missingness (especially CAHs and 2021 COVID reporting pause).
