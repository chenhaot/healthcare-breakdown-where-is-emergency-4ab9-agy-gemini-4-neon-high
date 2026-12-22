# Resources Catalog

## Summary
This document catalogs all academic papers, datasets, and code repositories gathered for **"Healthcare breakdown: Where is emergency care losing patients?"** All user-specified datasets (CMS Timely and Effective Care current and archived, CMS Hospital General Information, and USDA ERS RUCA & RUCC codes) have been downloaded, verified, and audited for longitudinal measurement-window alignment and linkage quality.

---

## Papers
Total open-access PDFs downloaded: **12** (plus **8** additional seminal/recent peer-reviewed papers reviewed in full via official NCBI PubMed / Europe PMC full-text XML and abstract APIs, including Janke et al. 2022a/b in *JAMA Network Open*, Hsia et al. 2011, Chang et al. 2017, Allen et al. 2022, Muir et al. 2024, McNaughton et al. 2024, and Kilaru et al. 2023).

| Title | Authors | Year | File | Key Info |
|---|---|---|---|---|
| Emergency department crowding in the modern era: a systematic review (2018–2025) | Oskvarek et al. | 2026 | `papers/oskvarek_2026_ed_crowding_systematic_review.pdf` | PRISMA review of 226 modern-era ED crowding studies |
| Emergency department crowding: A systematic review of causes, consequences and solutions | Morley et al. | 2018 | `papers/morley_2018_ed_crowding_systematic_review.pdf` | Seminal (1,800+ cites) input–throughput–output synthesis |
| Overcrowding in Emergency Department: Causes, Consequences, and Solutions | Sartini et al. | 2022 | `papers/sartini_2022_ed_crowding_narrative_review.pdf` | Pandemic-era ED crowding & LWBS mechanisms (269 cites) |
| Reduced Functional Bed Capacity Due to Inpatient Boarding Is Associated with Increased Rates of LWBS | Berlyand et al. | 2025 | `papers/berlyand_2025_boarding_functional_capacity_lwbs.pdf` | Quantifies +0.05 pp LWBS per +1 min discharged LOS ($p<0.001$) |
| Modeling Hospital-Level Associations Between ED Volume Classification and LWBS Rates: 2024 CMS Data | Hazazi et al. | 2026 | `papers/cms_2024_ed_volume_lwbs_modeling.pdf` | 2024 CMS `OP-22` × `EDV` descriptive baseline ($n=3{,}821$) |
| ED Utilization and Uncompleted Care Episodes: Patient Volume and Departures Before Assessment | Al-Anazi et al. | 2026 | `papers/cms_2026_ed_utilization_uncompleted_care.pdf` | Companion CMS `OP-22`/`EDV` descriptive analysis |
| Emergency Department Patients Who Leave Before Treatment Is Complete | Smalley et al. | 2021 | `papers/smalley_2021_lwbs_before_treatment_complete.pdf` | 626,548 visits; EDBA/OP-22 definitions; 33.5% 30-day return |
| Impact of Global Budget Revenue Policy on ED Efficiency in the State of Maryland | Ren et al. | 2019 | `papers/ren_2019_maryland_gbr_ed_efficiency.pdf` | CMS Hospital Compare longitudinal mixed-effects panel benchmark |
| Patients Who Leave the ED Without Being Seen and Their Follow-Up Behavior | Li et al. | 2019 | `papers/li_2019_lwbs_followup_behavior.pdf` | Follow-up utilization & clinical risk of LWBS patients |
| Association of ED Length of Stay and Crowding for Patients with STEMI | Ward et al. | 2015 | `papers/ward_2015_ed_los_crowding_stemi.pdf` | Early CMS Hospital Compare `OP-18b`/`ED-1b` linkage study |
| Modeling Emergency Department Crowding: Restoring Balance Between Demand and Supply | Ansah et al. | 2021 | `papers/ansah_2021_modeling_ed_crowding.pdf` | Systems dynamics explanation of nonlinear crowding thresholds |
| The Role of Telehealth in Sepsis Care in Rural Emergency Departments | Mohr et al. | 2025 | `papers/mohr_2025_rural_ed_sepsis_telehealth.pdf` | Rural/CAH emergency department structural constraints |

See `papers/README.md` for detailed descriptions and `literature_review.md` for full synthesis (including PubMed/Europe PMC reviewed papers).

---

## Datasets
Total dataset collections downloaded: **4** (all user-specified datasets + complete zero-gap multi-year historical archive spanning CY 2013–2025).

| Name | Source | Size | Coverage / Scope | Location | Notes |
|---|---|---|---|---|---|
| CMS Timely and Effective Care — Hospital (Current) | CMS PDC API (`yv7e-xc69`, Oct 2026) | 40 MB (161,313 rows, 4,655 hospitals) | `OP_18b` CY 2025; `OP_22` & `EDV` CY 2024 | `datasets/cms_current/` | Includes State, National, REH, and `Footnote_Crosswalk.csv` |
| CMS Timely and Effective Care — Historical Archives | Rush/Locey Archive (2014–2023) + CMS Archive Releases (2019–2026) | ~230 MB total across 41 quarterly releases + 8 raw CSV releases | **Zero-gap CY 2013–2024** (`OP_18b` + `OP_22`) + CY 2025 `OP_18b` | `datasets/cms_archived/` | Includes exact `2019_10`, `2021_10`, `2023_11`, `2024_07`, `2024_10`, `2025_07`, `2026_02`, `2026_08` raw CSVs + `klocey` 2014–2023 panel |
| CMS Hospital General Information (Current & Archived) | CMS PDC API (`xubh-q36u`) + Archived 2014–2024 releases | 1.5 MB current (5,435 hospitals) + historical snapshots | Ownership, Hospital Type, Emergency Services, State, County, ZIP, Star Rating | `datasets/cms_current/` & `datasets/cms_archived/` | 6-char zero-padded `Facility ID` join key |
| USDA ERS RUCA (2020 & 2010 ZIP) & RUCC (2023 & 2013 County) | USDA ERS (`ers.usda.gov`) | 4.3 MB total (41,146 ZIPs; 3,235 counties) | ZIP-level 10-tier RUCA & County-level 9-tier RUCC + 2020 population | `datasets/usda_ers/` | **99.98% match rate** (5,434/5,435) between CMS HGI and RUCA 2020 ZIP |

See `datasets/README.md` for full download instructions, schemas, measurement-window alignment rules, and loading code.

---

## Code Repositories
Total repositories cloned: **3**

| Name | URL | Purpose | Location | Notes |
|---|---|---|---|---|
| `hospitals-data-archive` | https://github.com/klocey/hospitals-data-archive | Python harmonization of 2014–2023 CMS Hospital Compare archives | `code/hospitals-data-archive/` | Contains notebooks for `Timely_and_Effective_Care` & `Hospital_Info` schema reconciliation |
| `cms-care-compare-scorecard` | https://github.com/AbhayJuloori/hospital-quality-scorecard-cms-care-compare | Python/DuckDB multi-release CMS Care Compare ingestion & footnote auditing | `code/cms-care-compare-scorecard/` | Clean CMS suppression/footnote classification rules (`reported`, `suppressed`, `not_available`) |
| `asacarny-hospital-compare` | https://github.com/asacarny/hospital-compare | Academic health-economics CMS Hospital Compare harmonization reference | `code/asacarny-hospital-compare/` | Reference conventions for CCN formatting and longitudinal panel linkage |

See `code/README.md` for detailed descriptions.

---

## Resource Gathering Notes

### Search Strategy
- **Literature**: Tried `paper-finder` first (local service unavailable at `localhost:8000`); executed systematic fallback across OpenAlex, NCBI PubMed E-utilities, and Europe PMC REST APIs targeting CMS Hospital Compare/Care Compare, `OP-18b`, `OP-22`, LWBS, ED crowding, boarding, and rural/urban/ownership disparities.
- **Datasets**: Discovered live CMS Provider Data Catalog dataset IDs (`yv7e-xc69`, `xubh-q36u`, `y9us-9xdf`, `97xg-v3wv`) via the official DKAN Metastore API and downloaded unmodified CSVs via the Datastore CSV API. Discovered historical 2014–2023 curated archives via Rush University Medical Center's `klocey/hospitals-data-archive` and bridged 2019–2026 raw unmodified CMS archives (`hospitals_YYYY-MM-DD.zip` and `Timely_and_Effective_Care-Hospital.csv`) via Internet Archive snapshots to achieve zero-gap calendar-year coverage from CY 2013 through CY 2025.

### Challenges Encountered & Workarounds
1. **CMS `/sites/default/files/` direct static downloads returned HTTP 403** from this host, while the official CMS Datastore CSV API (`/api/1/datastore/query/<id>/0/download?format=csv`) returned HTTP 200 cleanly, and archived 2019–2026 CMS releases were cleanly retrieved via Internet Archive (`web.archive.org`) raw (`id_`) snapshots.
2. **NCBI PMC PDF endpoints blocked automated downloads (403/404)** for several publisher-hosted papers (e.g., *JAMA Network Open*, *Annals of Emergency Medicine*). Workaround: Downloaded 12 full verified open-access PDFs from eScholarship (*WestJEM*), *PLOS ONE*, *CEEM*, *MDPI*, and *Acta Innovations*, and extracted full structured text/abstracts via the official Europe PMC `fullTextXML` and PubMed E-utilities APIs for Janke et al. (2022a/b), Kilaru et al. (2023), McNaughton et al. (2024), Hsia et al. (2011), Chang et al. (2017), Allen et al. (2022), and Muir et al. (2024).
3. **CMS `OP-18b` vs `OP-22` Release Lag Mismatch (Critical Data Audit Finding)**: Every single CMS release CSV reports `OP-22` for an annual calendar window ~1 year behind the `OP-18b` window in the same file (e.g., the `2024-10` release has CY 2022 `OP-22` alongside CY 2023 `OP-18b`). Documented exact calendar-year alignment rules in `datasets/README.md` so the experiment runner aligns contemporaneous measurement years (`OP-18b(t)` with `OP-22(t)`) and runs lead/lag sensitivity checks.

---

## Recommendations for Experiment Design
1. **Primary Dataset**: Harmonized CY 2013–2024/2025 hospital-year panel built from `datasets/cms_archived/` + `datasets/cms_current/`, merged with `Hospital_General_Information.csv`, `EDV`, `USDA ERS RUCA 2020 (ZIP)`, and `USDA ERS RUCC 2023 (County)`. (Strict balanced panel exceeds 2,700–3,070 hospitals across multi-era waves; ~3,700–3,850 hospitals per year in unbalanced panel.)
2. **Retained Top-3 Research Directions** (see `planning.md`):
   - **D1**: Within-hospital longitudinal co-movement (`OP-18b` vs `OP-22`) via Two-Way Fixed Effects, First-Differences, nonlinear threshold/quantile models, and calendar-year alignment / weighting / integer-rounding robustness.
   - **D2**: Multi-era trajectory typology (Persistent Joint Deterioration, Surge & Recovery, Throughput-Only Disagreement, LWBS-Only Disagreement, Stable/Improved), unsupervised clustering cross-check, and Markov persistence matrices.
   - **D3**: Structural and spatial concentration (Lorenz/Gini of excess LWBS volume, state/RUCC/hospital multilevel variance decomposition, multivariable subgroup profiling across EDV, RUCA/RUCC, ownership, hospital type, and region/state, plus missingness/suppression audit).
3. **Python Environment**: Ready in `.venv` (`pyproject.toml`) with `pandas`, `numpy`, `scipy`, `statsmodels`, `linearmodels`, `scikit-learn`, `matplotlib`, `seaborn`, `pyarrow`, `openpyxl`, `xlrd`.
