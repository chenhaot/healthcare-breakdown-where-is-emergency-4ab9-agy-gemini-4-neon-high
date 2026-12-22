# Data Manifest: *Where Is Emergency Care Losing Patients?* (`healthcare-breakdown`)

All source files used in this study are **public, aggregate, de-identified U.S. government datasets** (or open public-domain compilations thereof) requiring no account, Data Use Agreement (DUA), credentials, or payment. Raw downloads live under the git-ignored `datasets/` directory; this manifest records exact filenames, download URLs, SHA-256 checksums, release dates, actual measurement periods stated in the files, row counts, and inclusion/exclusion decisions so every raw file can be independently re-downloaded and verified.

---

## 1. File Inventory & Cryptographic Checksums (All 26 Source Files)

| Relative Path | Source / Vintage | Release Date | Size (MB) | Rows × Cols | SHA-256 Checksum | Download URL |
|---|---|---|---:|---:|---|---|
| `datasets/cms_current/Timely_and_Effective_Care-Hospital.csv` | CMS PDC (`yv7e-xc69`) | 2026-10 | 39.131 | 161,313 × 16 | `a8d33196b55dc32f6d8bbb7b00d0efee479ecfb733dd873b14208a660e59948e` | `https://data.cms.gov/provider-data/api/1/datastore/query/yv7e-xc69/0/download?format=csv` |
| `datasets/cms_current/Hospital_General_Information.csv` | CMS PDC (`xubh-q36u`) | 2026-10 | 1.493 | 5,435 × 38 | `6238d626c87f0134c307fce3f886e2bebcff6ab4b3417a7590fc8e80c80628e2` | `https://data.cms.gov/provider-data/api/1/datastore/query/xubh-q36u/0/download?format=csv` |
| `datasets/cms_current/Footnote_Crosswalk.csv` | CMS PDC (`y9us-9xdf`) | 2026-10 | 0.003 | 32 × 2 | `89f84ebfafcdabb9b5583993d04ac8c67115adfc6fb30dd69a562607c315ebf2` | `https://data.cms.gov/provider-data/api/1/datastore/query/y9us-9xdf/0/download?format=csv` |
| `datasets/cms_current/REH_Timely_and_Effective_Care-Hospital.csv` | CMS PDC (`97xg-v3wv`) | 2026-10 | 0.070 | 196 × 16 | `3c8b48ff810c396a0511da93ac290deff8d978abef042839963a3311d4daaa7a` | `https://data.cms.gov/provider-data/api/1/datastore/query/97xg-v3wv/0/download?format=csv` |
| `datasets/cms_current/Timely_and_Effective_Care-State.csv` | CMS PDC (`apyc-v239`) | 2026-10 | 0.463 | 2,408 × 8 | `906de5af0971943253a690a52b9358f518c1fe6241c55711c417ba0f4f0aa875` | `https://data.cms.gov/provider-data/api/1/datastore/query/apyc-v239/0/download?format=csv` |
| `datasets/cms_current/Timely_and_Effective_Care-National.csv` | CMS PDC (`isrn-hqyy`) | 2026-10 | 0.015 | 57 × 8 | `bfefa018238c2f713b07523df5a313dbc24302c482ea2d1bdb40d43159d78181` | `https://data.cms.gov/provider-data/api/1/datastore/query/isrn-hqyy/0/download?format=csv` |
| `datasets/cms_archived/Timely_and_Effective_Care-Hospital_2026_08.csv` | CMS Archive Snapshot | 2026-08 | 32.569 | 138,084 × 16 | `1e5a1ca803c2b09468fe3ae3fe60fef3e910f5f5300630a24791c88a1abff516` | `https://data.cms.gov/provider-data/archived-data/hospitals` (2026-08 snapshot) |
| `datasets/cms_archived/Timely_and_Effective_Care-Hospital_2026_02.csv` | CMS Archive Snapshot | 2026-02 | 32.169 | 138,129 × 16 | `80349ffa99c0085039f96b73060a0b5a4bcd792035b749b6aa3dda8c1c3d874e` | `https://data.cms.gov/provider-data/archived-data/hospitals` (2026-02 snapshot) |
| `datasets/cms_archived/Timely_and_Effective_Care-Hospital_2025_07.csv` | CMS Archive Snapshot | 2025-07 | 26.409 | 117,933 × 16 | `cd314dfd3cb13c2a5bf385c3e74666637dfe2f003324c6cb8b2dab17ae70b551` | `https://data.cms.gov/provider-data/archived-data/hospitals` (2025-07 snapshot) |
| `datasets/cms_archived/releases/Timely_and_Effective_Care-Hospital_2024_10.csv` | CMS Archive Snapshot | 2024-10 | 26.529 | 118,520 × 16 | `c2d6badaaf258955ebf2f5b8483be597e347d9659b85695ecac553c92e3faf12` | `https://data.cms.gov/provider-data/archived-data/hospitals` (`hospitals_10_2024.zip`) |
| `datasets/cms_archived/releases/Timely_and_Effective_Care-Hospital_2024_07.csv` | CMS Archive Snapshot | 2024-07 | 23.642 | 105,455 × 16 | `897bef634df795c0a0359ce8c0cab3ba80a594e204ccb591fba8b5a752fbf3d2` | `https://data.cms.gov/provider-data/archived-data/hospitals` (`hospitals_07_2024.zip`) |
| `datasets/cms_archived/releases/Timely_and_Effective_Care-Hospital_2023_11.csv` | CMS Archive Snapshot | 2023-11 | 26.121 | 115,698 × 16 | `9b9410b318712dd96230c68574545ca0912bcd7ae6b8904c9225a32f8ba25377` | `https://data.cms.gov/provider-data/archived-data/hospitals` (`hospitals_11_2023.zip`) |
| `datasets/cms_archived/releases/Timely_and_Effective_Care-Hospital_2021_10.csv` | CMS Archive Snapshot | 2021-10 | 17.294 | 80,207 × 16 | `d671eda14879971836326e7242134c31e046149c262141f71813911c1f963169` | `https://data.cms.gov/provider-data/archived-data/hospitals` (`hospitals_10_2021.zip`) |
| `datasets/cms_archived/releases/Timely_and_Effective_Care-Hospital_2019_10.csv` | CMS Archive Snapshot | 2019-10 | 21.204 | 90,383 × 16 | `88e1d509e36c91f31d3e2279f9e3c125e28ede818cc7b11c607a9aa989d67502` | `https://data.cms.gov/provider-data/archived-data/hospitals` (`hospitals_10_2019.zip`) |
| `datasets/cms_archived/releases/Hospital_General_Information_2024_10.csv` | CMS Archive HGI | 2024-10 | 1.400 | 5,394 × 39 | `05c1cc7f7578822bdebcbccde6e5e730b1f5b7000d559f258c3eba6438246879` | `https://data.cms.gov/provider-data/archived-data/hospitals` (`hospitals_10_2024.zip`) |
| `datasets/cms_archived/releases/Hospital_General_Information_2024_07.csv` | CMS Archive HGI | 2024-07 | 1.398 | 5,398 × 39 | `2ffecbd3c5669996f837720c8b33392ac69d7ae5c38a68d7a5918b45cf0d06fa` | `https://data.cms.gov/provider-data/archived-data/hospitals` (`hospitals_07_2024.zip`) |
| `datasets/cms_archived/releases/Hospital_General_Information_2023_11.csv` | CMS Archive HGI | 2023-11 | 1.394 | 5,439 × 39 | `9ce17532ad65fd2cfb32dd3c51f246d45fc715f9b9601d0d7dd9e8f657a34f7d` | `https://data.cms.gov/provider-data/archived-data/hospitals` (`hospitals_11_2023.zip`) |
| `datasets/cms_archived/releases/Hospital_General_Information_2021_10.csv` | CMS Archive HGI | 2021-10 | 1.332 | 5,325 × 38 | `1888ea44d235fed046d0793b97e634bb669aa24c5a15b26c0c21eccae0fdd5af` | `https://data.cms.gov/provider-data/archived-data/hospitals` (`hospitals_10_2021.zip`) |
| `datasets/cms_archived/releases/Hospital_General_Information_2019_10.csv` | CMS Archive HGI | 2019-10 | 1.694 | 5,344 × 28 | `ab9dcd62b538513c1479ee1c1c83934f84ae2005ae8ff3f4659a2c0dadc2099f` | `https://data.cms.gov/provider-data/archived-data/hospitals` (`hospitals_10_2019.zip`) |
| `datasets/cms_archived/klocey_Timely_and_Effective_Care_2014_2023.pkl.gz` | Rush/Locey CMS Archive (41 releases) | 2014-07..2023-10 | 9.258 | 182,846 × 156 | `b76f3672c13ee88ecb038c4a99d468af567b18e64ccb6749ad062a527f3cfe0a` | `https://github.com/klocey/hospitals-data-archive` |
| `datasets/cms_archived/klocey_Hospital_Info_2014_2023.pkl.gz` | Rush/Locey CMS HGI Archive | 2014-07..2023-10 | 2.870 | 231,358 × 7 | `70dcca1837a944d166258aa522eb70f5bc95beb4b1dd4c0e417fdaf76eae5edc` | `https://github.com/klocey/hospitals-data-archive` |
| `datasets/cms_archived/klocey_Timely_and_Effective_Care_measure_dates.csv` | Rush/Locey CMS Date Table | 2014-07..2023-10 | 2.785 | 22,040 × 6 | `a04b2d24e5913d9a32fbfbf8b2e84f798986e1dd9cf1b87bfc4caa19a60f96d3` | `https://github.com/klocey/hospitals-data-archive` |
| `datasets/usda_ers/ruca_2020_zip.csv` | USDA ERS RUCA 2020 (ZIP) | 2025 | 1.693 | 41,146 × 6 | `b7fce586b30bc89aee4219cd06cf319c35186773250297b0a83efdedfd79b095` | `https://www.ers.usda.gov/media/5444/2020-rural-urban-commuting-area-codes-zip-codes.csv?v=74433` |
| `datasets/usda_ers/ruca_2010_zip.csv` | USDA ERS RUCA 2010 (ZIP) | 2019 | 1.491 | 41,164 × 5 | `7beac2abad5070bb9a8bc62ab0798aff7767e51dfc77331263709a1b3ec6bc32` | `https://www.ers.usda.gov/media/5440/2010-rural-urban-commuting-area-codes-zip-code-file.csv?v=79700` |
| `datasets/usda_ers/rucc_2023.csv` | USDA ERS RUCC 2023 (County) | 2024 | 0.600 | 9,703 × 5 | `ec455ee2a8bc5fc8e070575ea5bee7dce46fc6037f8c3449cbf56e8b45331fa7` | `https://www.ers.usda.gov/media/5768/2023-rural-urban-continuum-codes.csv?v=93806` |
| `datasets/usda_ers/rucc_2013.xls` | USDA ERS RUCC 2013 (County) | 2013 | 0.401 | 3,234 × 6 | `142dbbcf4a01f7237708ee4738c75ac4f975d49dbce36b6da240b02d5e9cd8ae` | `https://www.ers.usda.gov/media/5769/2013-rural-urban-continuum-codes.xls?v=82005` |

*Concordance Verification*: On the two overlapping releases present in both the curated `klocey` archive and unmodified raw CMS CSVs (`2019-10` and `2021-10`), numeric concordance was **100.0000%** (`max_abs_diff = 0.0` across all 4,066 `OP-18b` and 3,769 `OP-22` hospitals in `2019-10`, and all 3,944 `OP-18b` and 2,921 `OP-22` hospitals in `2021-10`; see `results/audit/klocey_vs_raw_consistency.csv`).

---

## 2. Retained Non-Overlapping Analysis Periods (11 Periods, CY 2014–2024)

CMS updates `OP-22` once per year (full calendar year, published ~12–15 months after year-end), whereas `OP-18b` updates quarterly on a rolling 4-quarter window (~1 year ahead of `OP-22` in the same file). We therefore constructed an **11-period strictly non-overlapping panel** (`2014–2024`) with **zero overlapping measurement days** between consecutive periods for either `OP-18b` or `OP-22`:

| Period | `OP-18b` Source Vintage | `OP-18b` Actual Measurement Window | `OP-22` Source Vintage | `OP-22` Actual Measurement Window | Series-Break / Audit Notes |
|---:|---|---|---|---|---|
| **2014** | `klocey 2015-10` | `2014-01-01` to `2014-12-31` | `klocey 2016-08` | `2014-01-01` to `2014-12-31` | Full calendar year (both measures) |
| **2015** | `klocey 2016-11` | `2015-01-01` to `2015-12-31` | `klocey 2016-12` | `2015-01-01` to `2015-12-31` | Full calendar year |
| **2016** | `klocey 2017-10` | `2016-01-01` to `2016-12-31` | `klocey 2018-01` | `2016-01-01` to `2016-12-31` | Full calendar year |
| **2017** | `klocey 2018-10` | `2017-01-01` to `2017-12-31` | `raw 2019_10` | `2017-01-01` to `2017-12-31` | Full calendar year; raw `OP-22` footnotes & `EDV` |
| **2018** | `raw 2019_10` | `2018-01-01` to `2018-12-31` | `klocey 2020-01` | `2018-01-01` to `2018-12-31` | Full calendar year; raw `OP-18b` footnotes |
| **2019\*** | `klocey 2020-10` | `2019-01-01` to `2019-12-31` | `raw 2021_10` | `2019-01-01` to `2019-12-31` | **COVID-19 ECE Waiver Impact**: CY 2019 `OP-22` submission fell in May 2020; valid reporters dropped from 3,752 to 2,921 (`35.1%` Footnote 5) |
| **2020\*** | `raw 2021_10` | **`2020-07-01` to `2020-12-31`** (H2 only) | `klocey 2022-01` | `2020-01-01` to `2020-12-31` | **SERIES BREAK (COVID-19 Q1–Q2 2020 ECE)**: `OP-18b` covers 6 months only (`Sample` median halved from 377 to 185); excluded in non-COVID robustness checks |
| **2021** | `klocey 2022-10` | `2021-01-01` to `2021-12-31` | `raw 2023_11` | `2021-01-01` to `2021-12-31` | Full calendar year; raw `OP-22` footnotes & `EDV` |
| **2022** | `raw 2023_11` | `2022-01-01` to `2022-12-31` | `raw 2024_07` | `2022-01-01` to `2022-12-31` | Full calendar year; raw footnotes & `EDV` for both |
| **2023** | `raw 2024_10` | `2023-01-01` to `2023-12-31` | `raw 2025_07` | `2023-01-01` to `2023-12-31` | Full calendar year; raw footnotes & `EDV` for both |
| **2024\*** | `raw 2026_02` | **`2024-04-01` to `2025-03-31`** | `raw 2026_02` | `2024-01-01` to `2024-12-31` | Zero overlap with CY 2023 (`OP-18b` starts 3 months after CY 2023 ends); +1Q offset relative to CY 2024 `OP-22` — tested in exact-CY sensitivity (`2014–2023`) |

---

## 3. Dropped Vintages & Exclusion Reasons

| Dropped Vintage(s) | Measure(s) Affected | Actual Measurement Window(s) | Exact Reason for Exclusion from Non-Overlapping Panel |
|---|---|---|---|
| `klocey 2014-07`, `2014-10`, `2014-12`, `2015-01`, `2015-04`, `2015-05` | `OP-18b`, `OP-22` | `OP-18b`: `2012-10..2013-09`, `2013-04..2014-03`, `2013-07..2014-06`; `OP-22`: CY 2012 | `2014-12` `OP-18b` (`2013-04-01..2014-03-31`) overlaps Q1 2014 with CY 2014 (`2015-10`); `2014-07`/`2014-10` pair CY 2012 `OP-22` with Q4 2012–Q3 2013 `OP-18b`. Dropped so panel starts cleanly at CY 2014 with zero overlap. |
| All non-October quarterly `klocey` releases (`2015-07`, `2015-12`, `2016-05`, `2016-08`, `2016-12`, `2017-04`, `2017-07`, `2018-01`, `2018-05`, `2018-07`, `2019-03`, `2019-04`, `2019-07`, `2020-01`, `2020-04`, `2020-07`, `2021-01..2021-07`, `2022-01..2022-07`, `2023-01..2023-10`) for `OP-18b` | `OP-18b` | Rolling 4-quarter windows (e.g., Q2–Q1, Q3–Q2, Q4–Q3) and frozen COVID releases (`2021-01..04`) | Rolling 4-quarter windows overlap 1–3 quarters with adjacent annual periods; `2021-01`, `2021-03`, `2021-04` repeated CY 2019 `OP-18b` unchanged during COVID freeze. |
| Repeated quarterly snapshots of annual `OP-22` (e.g., `2015-10..2016-05`, `2016-11`, `2017-04..10`, `2018-05..10`, `2019-03..07`, `2020-04..10`, `2021-01..07`, `2022-04..10`, `2023-01..10`, `2024_10`, `2026_08`, `2026_10`) | `OP-22` | Identical calendar-year `OP-22` carried forward unchanged across 2–4 consecutive quarterly releases | Exact duplicates of the same underlying annual `OP-22` measurement (`changed = 0` across matched hospitals). Retaining them would double-count identical observations. |
| `raw 2024_07` (`OP-18b`) | `OP-18b` | `2022-10-01` to `2023-09-30` | Overlaps Q4 2022 with CY 2022 (`2023_11`) and Q1–Q3 2023 with CY 2023 (`2024_10`). File retained *only* for its CY 2022 `OP-22` & `EDV`. |
| `raw 2025_07` (`OP-18b`) | `OP-18b` | `2023-10-01` to `2024-09-30` | Overlaps Q4 2023 with CY 2023 (`2024_10`). File retained *only* for its CY 2023 `OP-22` & `EDV`. |
| `raw 2026_08` (`OP-18b`, `OP-22`) | `OP-18b`, `OP-22` | `OP-18b`: `2024-10-01..2025-09-30`; `OP-22`: CY 2024 | `OP-18b` overlaps Q4 2024–Q1 2025 with `2026_02`; `OP-22` duplicates `2026_02` CY 2024. |
| `raw 2026_10_current` (`OP-18b`, `OP-22`) | `OP-18b`, `OP-22` | `OP-18b`: `2025-01-01..2025-12-31`; `OP-22`: CY 2024 | CY 2025 `OP-18b` overlaps Q1 2025 with `2026_02` (`2024-04..2025-03`) and has no published CY 2025 `OP-22` yet. Reported **separately** as a descriptive standalone CY 2025 `OP-18b` update only. |
| `REH_Timely_and_Effective_Care-Hospital.csv` | `REH_OP_18a/b/c/d` | `2025-01-01` to `2025-12-31` ($n=49$ REHs, 42 numeric `REH_OP_18b`) | Separate CMS Rural Emergency Hospital Quality Reporting (REHQR) program created post-2023; REHs do not report `OP-22`. Audited and reported as a program-split driver of acute/CAH exits. |

---

## 4. Measure Continuity, Program Changes & Label Audit

- **`OP-18b`**: Present in every vintage from 2014 through 2026. In `2026_02`, CMS began publishing companion strata `OP-18a` (all discharged ED patients including psychiatric and transfers) and `OP-18d` (transfer patients) alongside `OP-18b` and `OP-18c`. In `2026_08`, CMS updated the display label of `OP-18b` to explicitly add *"excluding patients transferred to another facility or psychiatric care/mental health patients"*, clarifying the long-standing stratum B definition without changing the underlying series (national median remained 148–149 min and mean 157.5–156.9 min continuously across `2026_02`, `2026_08`, and `2026_10`).
- **`OP-22`**: Present in every vintage with identical Measure Name (*"Left before being seen"*) and annual calendar-year scope. Integer-rounded to whole percentage points (`0, 1, 2, ...`).
- **Retired Admitted-Patient Measures (`ED-1b`, `ED-2b`)**: Present in `2019_10` (CY 2018) and removed from `Timely and Effective Care` by `2021_10`; therefore cannot be analyzed longitudinally post-2020.
- **Rural Emergency Hospitals (REH)**: 49 hospitals appear in `REH_Timely_and_Effective_Care-Hospital.csv` by Oct 2026 (reporting `REH_OP_18a–d` only, no `OP-22`), reflecting the new federal REH designation rather than physical closure of emergency services.
