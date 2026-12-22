# Cloned Code Repositories

This directory contains open-source reference repositories for ingesting, harmonizing, and auditing historical and current CMS Hospital Compare / Care Compare datasets.

## 1. `hospitals-data-archive` (`klocey/hospitals-data-archive`)
- **URL**: https://github.com/klocey/hospitals-data-archive
- **Author**: Kenneth J. Locey, PhD (Center for Quality, Safety & Value Analytics, Rush University Medical Center)
- **Location**: `code/hospitals-data-archive/`
- **Purpose**: End-to-end Python curation pipeline that harmonizes CMS Hospital Compare / Care Compare historical archive flat files across schema, column-name, and filename changes from 2014 through October 2023 (41 quarterly releases).
- **Key files**:
  - `jupyter_notebooks/Timely_and_Effective_Care_facility.ipynb`: Harmonization logic for `Timely and Effective Care` measures (`OP_18b`, `OP_18c`, `OP_22`, `ED_1b`, `ED_2b`), including handling changing column headers across 2014–2023 archives.
  - `jupyter_notebooks/Hospital_Info.ipynb`: Longitudinal harmonization of `Hospital General Information` (ownership, hospital type, state).
  - `measure_dates/Timely_and_Effective_Care_df.csv`: Mapping of each quarterly CMS release (`file_year`, `file_month`) to its exact underlying measurement window (`Start Date`, `End Date`).
  - `dataframes/partial_dataframes/Timely_and_Effective_Care_df.pkl.gz`: Pre-curated 2014–2023 longitudinal dataset (copied to `datasets/cms_archived/klocey_Timely_and_Effective_Care_2014_2023.pkl.gz` for clean data separation).
- **How to reuse**: Use the measure-date reconciliation patterns and facility-ID harmonization conventions to merge the 2014–2023 historical series with our 2019–2026 raw CMS releases in `datasets/cms_archived/` and `datasets/cms_current/`.

## 2. `cms-care-compare-scorecard` (`AbhayJuloori/hospital-quality-scorecard-cms-care-compare`)
- **URL**: https://github.com/AbhayJuloori/hospital-quality-scorecard-cms-care-compare
- **Location**: `code/cms-care-compare-scorecard/`
- **Purpose**: Modern Python + DuckDB multi-release CMS Care Compare ingestion, data-quality validation, suppression/footnote auditing, and hospital peer-benchmarking pipeline (covering 2024–2026 releases).
- **Key files**:
  - `src/hqs/config.py` and `src/hqs/ingest.py`: Documents the modern CMS Provider Data Catalog dataset IDs (`yv7e-xc69`, `xubh-q36u`, `y9us-9xdf`) and official archive ZIP naming (`hospitals_YYYY-MM-DD.zip`).
  - `sql/01_core.sql` and `src/hqs/checks.py`: Clean taxonomy for CMS cell status (`reported`, `reported_footnoted`, `suppressed`, `not_available`, `missing`, `categorical`) and explicit rules ensuring suppressed cells (`Too Few to Report`, Footnotes 1/4/5) are never coerced to zero.
- **How to reuse**: Adopt its CMS footnote/suppression classification and zero-padded 6-character `Facility ID` validation checks when constructing our longitudinal `OP-18b` + `OP-22` analytic panel.

## 3. `asacarny-hospital-compare` (`asacarny/hospital-compare`)
- **URL**: https://github.com/asacarny/hospital-compare
- **Author**: Adam Sacarny, PhD (Columbia University Mailman School of Public Health)
- **Location**: `code/asacarny-hospital-compare/`
- **Purpose**: Academic health-economics reference code (Stata) for longitudinal harmonization of CMS Hospital Compare process-of-care and hospital identifier tables (2004–2016).
- **Key files**:
  - `process.do` and `SOURCE.md`: Documents CMS Provider ID (CCN) formatting conventions, non-numeric score flags, and historical changes in Hospital Compare schema.
- **How to reuse**: Reference for academic econometric conventions when linking CCNs over long multi-year panels and documenting reporting-period lags.
