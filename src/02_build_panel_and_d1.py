#!/usr/bin/env python3
"""
02_build_panel_and_d1.py
Builds the strictly non-overlapping CY 2014-2024 hospital-year panel (plus CY 2025 OP-18b update),
computes site churn, missingness/footnote summaries, denominator distributions,
national & subgroup trends with hospital-clustered bootstrap 95% CIs (balanced vs unbalanced),
variance decomposition (TWFE & hierarchical mixed-effects), and Direction D1 within-hospital
co-movement models (OLS, TWFE, WLS, FD, Long-Diff, Poisson-QMLE CRE, Splines, Quantile, Alignment).

Terminology guardrail: OP-18b is a throughput / length-of-ED-stay measure for discharged patients,
never a wait time.
"""

from __future__ import annotations

import json
import os
import sys
import warnings
from pathlib import Path

import numpy as np
import pandas as pd
import statsmodels.api as sm
import statsmodels.formula.api as smf
from linearmodels.panel import PanelOLS
from scipy import stats

warnings.filterwarnings("ignore", category=FutureWarning)
warnings.filterwarnings("ignore", category=UserWarning)

SEED = 42
np.random.seed(SEED)

WORKSPACE = Path(".").resolve()
DATASETS_DIR = WORKSPACE / "datasets"
DERIVED_DIR = DATASETS_DIR / "derived"
DERIVED_DIR.mkdir(parents=True, exist_ok=True)

OUT_PANEL = WORKSPACE / "results" / "panel"
OUT_TRENDS = WORKSPACE / "results" / "trends"
OUT_D1 = WORKSPACE / "results" / "d1"
for d in [OUT_PANEL, OUT_TRENDS, OUT_D1]:
    d.mkdir(parents=True, exist_ok=True)

# ---------------------------------------------------------------------------
# Census Region & Division Mapping
# ---------------------------------------------------------------------------
CENSUS_REGION = {
    "CT": "Northeast", "ME": "Northeast", "MA": "Northeast", "NH": "Northeast", "RI": "Northeast", "VT": "Northeast",
    "NJ": "Northeast", "NY": "Northeast", "PA": "Northeast",
    "IL": "Midwest", "IN": "Midwest", "MI": "Midwest", "OH": "Midwest", "WI": "Midwest",
    "IA": "Midwest", "KS": "Midwest", "MN": "Midwest", "MO": "Midwest", "NE": "Midwest", "ND": "Midwest", "SD": "Midwest",
    "DE": "South", "FL": "South", "GA": "South", "MD": "South", "NC": "South", "SC": "South", "VA": "South", "DC": "South", "WV": "South",
    "AL": "South", "KY": "South", "MS": "South", "TN": "South",
    "AR": "South", "LA": "South", "OK": "South", "TX": "South",
    "AZ": "West", "CO": "West", "ID": "West", "MT": "West", "NV": "West", "NM": "West", "UT": "West", "WY": "West",
    "AK": "West", "CA": "West", "HI": "West", "OR": "West", "WA": "West",
    "PR": "Territories", "VI": "Territories", "GU": "Territories", "AS": "Territories", "MP": "Territories",
}

CENSUS_DIVISION = {
    "CT": "New England", "ME": "New England", "MA": "New England", "NH": "New England", "RI": "New England", "VT": "New England",
    "NJ": "Middle Atlantic", "NY": "Middle Atlantic", "PA": "Middle Atlantic",
    "IL": "East North Central", "IN": "East North Central", "MI": "East North Central", "OH": "East North Central", "WI": "East North Central",
    "IA": "West North Central", "KS": "West North Central", "MN": "West North Central", "MO": "West North Central", "NE": "West North Central", "ND": "West North Central", "SD": "West North Central",
    "DE": "South Atlantic", "FL": "South Atlantic", "GA": "South Atlantic", "MD": "South Atlantic", "NC": "South Atlantic", "SC": "South Atlantic", "VA": "South Atlantic", "DC": "South Atlantic", "WV": "South Atlantic",
    "AL": "East South Central", "KY": "East South Central", "MS": "East South Central", "TN": "East South Central",
    "AR": "West South Central", "LA": "West South Central", "OK": "West South Central", "TX": "West South Central",
    "AZ": "Mountain", "CO": "Mountain", "ID": "Mountain", "MT": "Mountain", "NV": "Mountain", "NM": "Mountain", "UT": "Mountain", "WY": "Mountain",
    "AK": "Pacific", "CA": "Pacific", "HI": "Pacific", "OR": "Pacific", "WA": "Pacific",
    "PR": "Territories", "VI": "Territories", "GU": "Territories", "AS": "Territories", "MP": "Territories",
}

# Strictly non-overlapping period specification verified by 01_feasibility_audit.py
# Each entry: (period_year, op18b_src_type, op18b_src_key, op18b_window, op22_src_type, op22_src_key, op22_window)
PERIOD_SPEC = [
    (2014, "klocey", "2015-10", "2014-01-01..2014-12-31", "klocey", "2016-08", "2014-01-01..2014-12-31"),
    (2015, "klocey", "2016-11", "2015-01-01..2015-12-31", "klocey", "2016-12", "2015-01-01..2015-12-31"),
    (2016, "klocey", "2017-10", "2016-01-01..2016-12-31", "klocey", "2018-01", "2016-01-01..2016-12-31"),
    (2017, "klocey", "2018-10", "2017-01-01..2017-12-31", "raw",    "2019_10", "2017-01-01..2017-12-31"),
    (2018, "raw",    "2019_10", "2018-01-01..2018-12-31", "klocey", "2020-01", "2018-01-01..2018-12-31"),
    (2019, "klocey", "2020-10", "2019-01-01..2019-12-31", "raw",    "2021_10", "2019-01-01..2019-12-31"),
    (2020, "raw",    "2021_10", "2020-07-01..2020-12-31", "klocey", "2022-01", "2020-01-01..2020-12-31"),
    (2021, "klocey", "2022-10", "2021-01-01..2021-12-31", "raw",    "2023_11", "2021-01-01..2021-12-31"),
    (2022, "raw",    "2023_11", "2022-01-01..2022-12-31", "raw",    "2024_07", "2022-01-01..2022-12-31"),
    (2023, "raw",    "2024_10", "2023-01-01..2023-12-31", "raw",    "2025_07", "2023-01-01..2023-12-31"),
    (2024, "raw",    "2026_02", "2024-04-01..2025-03-31", "raw",    "2026_02", "2024-01-01..2024-12-31"),
]

RAW_PATHS = {
    "2019_10": WORKSPACE / "datasets/cms_archived/releases/Timely_and_Effective_Care-Hospital_2019_10.csv",
    "2021_10": WORKSPACE / "datasets/cms_archived/releases/Timely_and_Effective_Care-Hospital_2021_10.csv",
    "2023_11": WORKSPACE / "datasets/cms_archived/releases/Timely_and_Effective_Care-Hospital_2023_11.csv",
    "2024_07": WORKSPACE / "datasets/cms_archived/releases/Timely_and_Effective_Care-Hospital_2024_07.csv",
    "2024_10": WORKSPACE / "datasets/cms_archived/releases/Timely_and_Effective_Care-Hospital_2024_10.csv",
    "2025_07": WORKSPACE / "datasets/cms_archived/Timely_and_Effective_Care-Hospital_2025_07.csv",
    "2026_02": WORKSPACE / "datasets/cms_archived/Timely_and_Effective_Care-Hospital_2026_02.csv",
    "2026_08": WORKSPACE / "datasets/cms_archived/Timely_and_Effective_Care-Hospital_2026_08.csv",
    "2026_10": WORKSPACE / "datasets/cms_current/Timely_and_Effective_Care-Hospital.csv",
}

HGI_PATHS = {
    2019: WORKSPACE / "datasets/cms_archived/releases/Hospital_General_Information_2019_10.csv",
    2021: WORKSPACE / "datasets/cms_archived/releases/Hospital_General_Information_2021_10.csv",
    2023: WORKSPACE / "datasets/cms_archived/releases/Hospital_General_Information_2023_11.csv",
    2024: WORKSPACE / "datasets/cms_archived/releases/Hospital_General_Information_2024_10.csv",
    2026: WORKSPACE / "datasets/cms_current/Hospital_General_Information.csv",
}


def simplify_ownership(val: str) -> str:
    if pd.isna(val) or str(val).strip() == "":
        return "Unknown"
    s = str(val).strip().lower()
    if "non-profit" in s or "nonprofit" in s:
        return "Voluntary Non-Profit"
    if "proprietary" in s or "physician" in s:
        return "Proprietary / For-Profit"
    if "government" in s or "department of defense" in s or "veterans" in s:
        return "Government / Public"
    if "tribal" in s:
        return "Tribal"
    return "Other / Unknown"


def simplify_hospital_type(val: str) -> str:
    if pd.isna(val) or str(val).strip() == "":
        return "Unknown"
    s = str(val).strip().lower()
    if "critical access" in s:
        return "Critical Access"
    if "rural emergency" in s:
        return "Rural Emergency"
    if "acute care" in s:
        return "Acute Care"
    if "children" in s:
        return "Children's"
    if "psychiatric" in s:
        return "Psychiatric"
    return "Other"


def map_ruca_tier(val: str) -> str:
    if pd.isna(val) or str(val).strip() == "":
        return "Unknown"
    try:
        code = int(float(str(val).strip()))
    except ValueError:
        return "Unknown"
    if code in {1, 2, 3}:
        return "Urban Core (RUCA 1-3)"
    if code in {4, 5, 6}:
        return "Micropolitan / Large Town (RUCA 4-6)"
    if code in {7, 8, 9}:
        return "Small Town (RUCA 7-9)"
    if code == 10:
        return "Isolated Rural (RUCA 10)"
    return "Unknown"


def map_volume_from_sample(sample_val: float) -> str:
    if pd.isna(sample_val):
        return "Unknown"
    if sample_val < 20000:
        return "low"
    if sample_val < 40000:
        return "medium"
    if sample_val < 60000:
        return "high"
    return "very high"


def load_raw_measure(raw_cache: dict, key: str, measure_id: str) -> pd.DataFrame:
    if key not in raw_cache:
        df = pd.read_csv(RAW_PATHS[key], dtype=str, encoding="latin1")
        df.columns = [c.strip() for c in df.columns]
        id_col = "Facility ID" if "Facility ID" in df.columns else "Provider ID"
        df["ccn"] = df[id_col].str.strip().str.zfill(6)
        raw_cache[key] = df
    df = raw_cache[key]
    sub = df[df["Measure ID"].str.strip() == measure_id].copy()
    sub = sub.drop_duplicates(subset=["ccn"])
    if measure_id == "EDV":
        sub["edv_raw"] = sub["Score"].fillna("").str.strip().str.lower()
        sub.loc[~sub["edv_raw"].isin(["low", "medium", "high", "very high"]), "edv_raw"] = np.nan
        return sub[["ccn", "edv_raw"]].copy()
    sub["score"] = pd.to_numeric(sub["Score"], errors="coerce")
    sub["sample"] = pd.to_numeric(sub["Sample"], errors="coerce")
    sub["footnote"] = sub["Footnote"].fillna("").str.strip()
    return sub[["ccn", "score", "sample", "footnote"]].copy()


def build_panel():
    print("[1/5] Loading klocey historical archive and raw CMS snapshots...")
    k_tec = pd.read_pickle(DATASETS_DIR / "cms_archived" / "klocey_Timely_and_Effective_Care_2014_2023.pkl.gz")
    k_tec["release_ym"] = k_tec["file_year"].astype(str).str.strip() + "-" + k_tec["file_month"].astype(str).str.strip().str.zfill(2)
    k_tec["ccn"] = k_tec["Facility ID"].astype(str).str.strip().str.zfill(6)

    c18b_s = [c for c in k_tec.columns if "OP_18b" in c and "Score" in c][0]
    c18b_n = [c for c in k_tec.columns if "OP_18b" in c and "Sample" in c][0]
    c22_s = [c for c in k_tec.columns if "OP_22" in c and "Score" in c][0]
    c22_n = [c for c in k_tec.columns if "OP_22" in c and "Sample" in c][0]
    c18c_s = [c for c in k_tec.columns if "OP_18c" in c and "Score" in c][0]

    raw_cache = {}
    frames = []
    churn_rows = []
    missing_rows = []
    denom_rows = []

    prev_listed = None
    prev_paired = None

    for year, s18_t, s18_k, w18, s22_t, s22_k, w22 in PERIOD_SPEC:
        # OP_18b extraction
        if s18_t == "klocey":
            g = k_tec[k_tec["release_ym"] == s18_k].drop_duplicates(subset=["ccn"]).copy()
            d18 = pd.DataFrame({
                "ccn": g["ccn"].values,
                "op18b": pd.to_numeric(g[c18b_s], errors="coerce").values,
                "op18b_sample": pd.to_numeric(g[c18b_n], errors="coerce").values,
                "op18b_fn": "",
                "op18c": pd.to_numeric(g[c18c_s], errors="coerce").values,
            })
        else:
            r18 = load_raw_measure(raw_cache, s18_k, "OP_18b")
            r18c = load_raw_measure(raw_cache, s18_k, "OP_18c").rename(columns={"score": "op18c"})[["ccn", "op18c"]]
            d18 = r18.rename(columns={"score": "op18b", "sample": "op18b_sample", "footnote": "op18b_fn"})
            d18 = d18.merge(r18c, on="ccn", how="left")

        # OP_22 extraction
        if s22_t == "klocey":
            g = k_tec[k_tec["release_ym"] == s22_k].drop_duplicates(subset=["ccn"]).copy()
            d22 = pd.DataFrame({
                "ccn": g["ccn"].values,
                "op22": pd.to_numeric(g[c22_s], errors="coerce").values,
                "op22_sample": pd.to_numeric(g[c22_n], errors="coerce").values,
                "op22_fn": "",
                "edv_raw": np.nan,
            })
        else:
            r22 = load_raw_measure(raw_cache, s22_k, "OP_22")
            redv = load_raw_measure(raw_cache, s22_k, "EDV")
            d22 = r22.rename(columns={"score": "op22", "sample": "op22_sample", "footnote": "op22_fn"})
            d22 = d22.merge(redv, on="ccn", how="left")

        # Also extract naive same-release OP_18b from OP_22's release for timing-alignment sensitivity
        if s22_t == "klocey":
            g2 = k_tec[k_tec["release_ym"] == s22_k].drop_duplicates(subset=["ccn"]).copy()
            d_naive = pd.DataFrame({"ccn": g2["ccn"].values, "op18b_same_release": pd.to_numeric(g2[c18b_s], errors="coerce").values})
        else:
            rn = load_raw_measure(raw_cache, s22_k, "OP_18b").rename(columns={"score": "op18b_same_release"})[["ccn", "op18b_same_release"]]
            d_naive = rn

        merged = d18.merge(d22, on="ccn", how="outer").merge(d_naive, on="ccn", how="left")
        merged["year"] = year
        merged["op18b_source"] = f"{s18_t}:{s18_k}"
        merged["op22_source"] = f"{s22_t}:{s22_k}"
        merged["op18b_window"] = w18
        merged["op22_window"] = w22
        merged["edv_derived"] = merged["op22_sample"].apply(map_volume_from_sample)
        merged["edv_tier"] = merged["edv_raw"].where(merged["edv_raw"].notna(), merged["edv_derived"])
        merged["lwbs_est_patients"] = (merged["op22"] / 100.0) * merged["op22_sample"]
        frames.append(merged)

        # Site churn accounting
        curr_listed = set(merged["ccn"])
        curr_18b = set(merged.loc[merged["op18b"].notna(), "ccn"])
        curr_22 = set(merged.loc[merged["op22"].notna(), "ccn"])
        curr_paired = curr_18b & curr_22

        churn_rows.append({
            "year": year,
            "op18b_window": w18,
            "op22_window": w22,
            "n_listed_ccns": len(curr_listed),
            "n_valid_op18b": len(curr_18b),
            "n_valid_op22": len(curr_22),
            "n_valid_paired": len(curr_paired),
            "listed_entering": len(curr_listed - prev_listed) if prev_listed is not None else 0,
            "listed_exiting": len(prev_listed - curr_listed) if prev_listed is not None else 0,
            "listed_continuing": len(curr_listed & prev_listed) if prev_listed is not None else len(curr_listed),
            "paired_entering": len(curr_paired - prev_paired) if prev_paired is not None else 0,
            "paired_exiting": len(prev_paired - curr_paired) if prev_paired is not None else 0,
            "paired_continuing": len(curr_paired & prev_paired) if prev_paired is not None else len(curr_paired),
        })
        prev_listed = curr_listed
        prev_paired = curr_paired

        # Period-level missingness & denominators
        for mname, col, scol, fncol, src in [
            ("OP_18b", "op18b", "op18b_sample", "op18b_fn", f"{s18_t}:{s18_k}"),
            ("OP_22", "op22", "op22_sample", "op22_fn", f"{s22_t}:{s22_k}"),
        ]:
            valid = merged[col].notna()
            s_valid = merged.loc[valid, scol].dropna()
            has_fn = src.startswith("raw:")
            fn_counts = merged[fncol].fillna("").value_counts().to_dict() if has_fn else {}
            missing_rows.append({
                "year": year,
                "measure_id": mname,
                "source": src,
                "measurement_window": w18 if mname == "OP_18b" else w22,
                "n_listed": len(merged),
                "n_valid": int(valid.sum()),
                "n_missing_or_suppressed": int((~valid).sum()),
                "pct_valid": round(100.0 * valid.mean(), 2),
                "pct_missing": round(100.0 * (~valid).mean(), 2),
                "has_footnote_detail": has_fn,
                "n_fn_clean_valid": int((valid & (merged[fncol] == "")).sum()) if has_fn else np.nan,
                "n_fn_2_sample": int((valid & merged[fncol].str.contains(r"\b2\b", regex=True, na=False)).sum()) if has_fn else np.nan,
                "n_fn_3_shorter": int((valid & merged[fncol].str.contains(r"\b3\b", regex=True, na=False)).sum()) if has_fn else np.nan,
                "n_fn_5_not_avail": int(((~valid) & merged[fncol].str.contains(r"\b5\b", regex=True, na=False)).sum()) if has_fn else np.nan,
                "n_fn_19_non_iqr_oqr": int(((~valid) & merged[fncol].str.contains(r"\b19\b", regex=True, na=False)).sum()) if has_fn else np.nan,
                "n_fn_1_too_few": int(((~valid) & merged[fncol].str.contains(r"\b1\b", regex=True, na=False)).sum()) if has_fn else np.nan,
                "n_fn_7_no_cases": int(((~valid) & merged[fncol].str.contains(r"\b7\b", regex=True, na=False)).sum()) if has_fn else np.nan,
            })
            denom_rows.append({
                "year": year,
                "measure_id": mname,
                "source": src,
                "measurement_window": w18 if mname == "OP_18b" else w22,
                "n_valid_score": int(valid.sum()),
                "n_with_sample": int(len(s_valid)),
                "pct_with_sample": round(100.0 * len(s_valid) / valid.sum(), 2) if valid.sum() else 0.0,
                "sample_min": float(s_valid.min()) if len(s_valid) else np.nan,
                "sample_p10": float(s_valid.quantile(0.10)) if len(s_valid) else np.nan,
                "sample_median": float(s_valid.median()) if len(s_valid) else np.nan,
                "sample_mean": round(float(s_valid.mean()), 1) if len(s_valid) else np.nan,
                "sample_p90": float(s_valid.quantile(0.90)) if len(s_valid) else np.nan,
                "sample_max": float(s_valid.max()) if len(s_valid) else np.nan,
                "sample_sum": float(s_valid.sum()) if len(s_valid) else np.nan,
            })

    # Add CY 2025 OP_18b-only denominator record for completeness (NOT merged into paired panel!)
    r25 = load_raw_measure(raw_cache, "2026_10", "OP_18b")
    s25 = r25.loc[r25["score"].notna(), "sample"].dropna()
    denom_rows.append({
        "year": 2025,
        "measure_id": "OP_18b_update_only",
        "source": "raw:2026_10",
        "measurement_window": "2025-01-01..2025-12-31",
        "n_valid_score": int(r25["score"].notna().sum()),
        "n_with_sample": int(len(s25)),
        "pct_with_sample": round(100.0 * len(s25) / r25["score"].notna().sum(), 2),
        "sample_min": float(s25.min()),
        "sample_p10": float(s25.quantile(0.10)),
        "sample_median": float(s25.median()),
        "sample_mean": round(float(s25.mean()), 1),
        "sample_p90": float(s25.quantile(0.90)),
        "sample_max": float(s25.max()),
        "sample_sum": float(s25.sum()),
    })

    panel = pd.concat(frames, ignore_index=True)

    # Validate EDV vs OP_22 sample cutoffs on all raw-CSV periods where both exist
    edv_check = panel.dropna(subset=["edv_raw", "op22_sample"]).copy()
    edv_check["match"] = edv_check["edv_raw"] == edv_check["edv_derived"]
    edv_val = (
        edv_check.groupby(["edv_raw", "edv_derived"]).size().reset_index(name="n_obs")
    )
    edv_val["overall_exact_match_pct"] = round(100.0 * edv_check["match"].mean(), 2)
    edv_val.to_csv(OUT_PANEL / "edv_sample_validation.csv", index=False)
    print(f"  EDV official vs OP-22 Sample-derived exact match: {100.0 * edv_check['match'].mean():.2f}% (n={len(edv_check):,})")

    # -----------------------------------------------------------------------
    # Attach Hospital Characteristics (Time-Varying + Static Context + RUCA/RUCC)
    # -----------------------------------------------------------------------
    print("[2/5] Linking CMS Hospital General Information & USDA ERS RUCA/RUCC...")
    k_hi = pd.read_pickle(DATASETS_DIR / "cms_archived" / "klocey_Hospital_Info_2014_2023.pkl.gz")
    k_hi["ccn"] = k_hi["Facility ID"].astype(str).str.strip().str.zfill(6)
    k_hi["year"] = pd.to_numeric(k_hi["file_year"], errors="coerce").astype("Int64")
    k_hi["month"] = pd.to_numeric(k_hi["file_month"], errors="coerce").astype("Int64")
    # Latest release per hospital-year in klocey HI
    k_hi_yr = (
        k_hi.sort_values(["ccn", "year", "month"])
        .groupby(["ccn", "year"], as_index=False)
        .last()[["ccn", "year", "Facility Name", "State", "Hospital Ownership", "Hospital Type"]]
    )

    # Load all raw HGI snapshots to build a comprehensive hospital static directory + 2024 attributes
    hgi_list = []
    for y_snap, p in HGI_PATHS.items():
        h = pd.read_csv(p, dtype=str, encoding="latin1")
        h.columns = [c.strip() for c in h.columns]
        id_c = "Facility ID" if "Facility ID" in h.columns else "Provider ID"
        cnty_c = "County/Parish" if "County/Parish" in h.columns else "County Name"
        em_c = [c for c in h.columns if "Emergency" in c][0]
        h_std = pd.DataFrame({
            "ccn": h[id_c].str.strip().str.zfill(6),
            "snap_year": y_snap,
            "facility_name_hgi": h["Facility Name"].str.strip(),
            "state_hgi": h["State"].str.strip(),
            "zip5": h["ZIP Code"].str.strip().str.zfill(5).str[:5],
            "county_name": h[cnty_c].fillna("").str.strip().str.upper(),
            "hospital_type_hgi": h["Hospital Type"].fillna("").str.strip(),
            "ownership_hgi": h["Hospital Ownership"].fillna("").str.strip(),
            "emergency_services": h[em_c].fillna("").str.strip(),
        })
        hgi_list.append(h_std)
    hgi_all = pd.concat(hgi_list, ignore_index=True)

    # Most recent HGI record per CCN (prefers 2026 -> 2024 -> 2023 -> 2021 -> 2019)
    hgi_latest = hgi_all.sort_values(["ccn", "snap_year"]).groupby("ccn", as_index=False).last()
    # Also detect whether ownership, type, or state ever changed across HGI/klocey history
    k_hi_all_attrs = pd.concat([
        k_hi_yr.rename(columns={"State": "st", "Hospital Ownership": "own", "Hospital Type": "ht"})[["ccn", "st", "own", "ht"]],
        hgi_all.rename(columns={"state_hgi": "st", "ownership_hgi": "own", "hospital_type_hgi": "ht"})[["ccn", "st", "own", "ht"]],
    ], ignore_index=True)
    k_hi_all_attrs["own_simple"] = k_hi_all_attrs["own"].apply(simplify_ownership)
    k_hi_all_attrs["ht_simple"] = k_hi_all_attrs["ht"].apply(simplify_hospital_type)
    stability = (
        k_hi_all_attrs.groupby("ccn")
        .agg(
            n_states=("st", lambda s: s.dropna().nunique()),
            n_own_simple=("own_simple", lambda s: s[s != "Unknown"].nunique()),
            n_ht_simple=("ht_simple", lambda s: s[s != "Unknown"].nunique()),
        )
        .reset_index()
    )
    stability["stable_attributes"] = (
        (stability["n_states"] <= 1) & (stability["n_own_simple"] <= 1) & (stability["n_ht_simple"] <= 1)
    )

    # USDA ERS RUCA 2020 (ZIP-level)
    ruca = pd.read_csv(DATASETS_DIR / "usda_ers" / "ruca_2020_zip.csv", dtype=str, encoding="latin1")
    ruca["zip5"] = ruca["ZIPCode"].str.strip().str.zfill(5)
    ruca["primary_ruca"] = pd.to_numeric(ruca["PrimaryRUCA"], errors="coerce")
    ruca["ruca_tier"] = ruca["PrimaryRUCA"].apply(map_ruca_tier)
    ruca = ruca.drop_duplicates(subset=["zip5"])[["zip5", "primary_ruca", "ruca_tier"]]

    # USDA ERS RUCC 2023 (County-level, matched on State + normalized county name)
    rucc_long = pd.read_csv(DATASETS_DIR / "usda_ers" / "rucc_2023.csv", dtype=str, encoding="latin1")
    rucc_w = rucc_long.pivot(index=["FIPS", "State", "County_Name"], columns="Attribute", values="Value").reset_index()
    rucc_w["rucc_2023"] = pd.to_numeric(rucc_w["RUCC_2023"], errors="coerce")
    rucc_w["pop_2020"] = pd.to_numeric(rucc_w["Population_2020"], errors="coerce")
    rucc_w["rucc_metro"] = np.where(rucc_w["rucc_2023"] <= 3, "Metro (RUCC 1-3)", "Non-Metro (RUCC 4-9)")

    def norm_county(s: pd.Series) -> pd.Series:
        return (
            s.fillna("").str.upper()
            .str.replace(r"\b(COUNTY|PARISH|BOROUGH|CENSUS AREA|MUNICIPALITY|CITY AND BOROUGH|MUNICIPIO)\b", "", regex=True)
            .str.replace(r"[^A-Z0-9]", "", regex=True)
            .str.strip()
        )

    rucc_w["cnty_key"] = norm_county(rucc_w["County_Name"])
    rucc_w["state_key"] = rucc_w["State"].str.strip().str.upper()
    rucc_dedup = rucc_w.sort_values("pop_2020", ascending=False).drop_duplicates(subset=["state_key", "cnty_key"])

    hgi_latest["cnty_key"] = norm_county(hgi_latest["county_name"])
    hgi_latest["state_key"] = hgi_latest["state_hgi"].str.strip().str.upper()
    hgi_ctx = (
        hgi_latest
        .merge(ruca, on="zip5", how="left")
        .merge(rucc_dedup[["state_key", "cnty_key", "FIPS", "rucc_2023", "rucc_metro", "pop_2020"]], on=["state_key", "cnty_key"], how="left")
        .merge(stability[["ccn", "stable_attributes", "n_own_simple", "n_ht_simple"]], on="ccn", how="left")
    )

    # Time-varying year-matched hospital info (fallback to latest HGI)
    panel = panel.merge(
        k_hi_yr.rename(columns={
            "Facility Name": "facility_name_yr",
            "State": "state_yr",
            "Hospital Ownership": "ownership_yr",
            "Hospital Type": "hospital_type_yr",
        }),
        on=["ccn", "year"],
        how="left",
    ).merge(hgi_ctx, on="ccn", how="left")

    panel["state"] = panel["state_hgi"].fillna(panel["state_yr"]).fillna("Unknown")
    panel["facility_name"] = panel["facility_name_hgi"].fillna(panel["facility_name_yr"]).fillna("")
    panel["ownership_raw"] = panel["ownership_yr"].fillna(panel["ownership_hgi"])
    panel["hospital_type_raw"] = panel["hospital_type_yr"].fillna(panel["hospital_type_hgi"])
    panel["ownership_group"] = panel["ownership_hgi"].fillna(panel["ownership_yr"]).apply(simplify_ownership)
    panel["hospital_type_group"] = panel["hospital_type_hgi"].fillna(panel["hospital_type_yr"]).apply(simplify_hospital_type)
    panel["census_region"] = panel["state"].map(CENSUS_REGION).fillna("Other")
    panel["census_division"] = panel["state"].map(CENSUS_DIVISION).fillna("Other")
    panel["ruca_tier"] = panel["ruca_tier"].fillna("Unknown")
    panel["rucc_metro"] = panel["rucc_metro"].fillna("Unknown")
    panel["stable_attributes"] = panel["stable_attributes"].fillna(False)

    # Static modal/baseline EDV tier per hospital (preferring 2018-2024 valid mode, or pre-pandemic 2017-2018)
    valid_edv = panel[panel["edv_tier"].isin(["low", "medium", "high", "very high"])].copy()
    edv_base = (
        valid_edv[valid_edv["year"].isin([2017, 2018])]
        .sort_values(["ccn", "year"])
        .groupby("ccn")["edv_tier"].last()
    )
    edv_any = (
        valid_edv.sort_values(["ccn", "year"])
        .groupby("ccn")["edv_tier"].last()
    )
    panel["edv_baseline"] = panel["ccn"].map(edv_base).fillna(panel["ccn"].map(edv_any)).fillna("Unknown")

    # Define balanced-panel membership flags
    paired = panel[panel["op18b"].notna() & panel["op22"].notna()].copy()
    yr_counts_all = paired.groupby("ccn")["year"].nunique()
    ccn_bal_11 = set(yr_counts_all[yr_counts_all == 11].index)

    non_covid_yrs = [2014, 2015, 2016, 2017, 2018, 2021, 2022, 2023, 2024]
    yr_counts_nc = paired[paired["year"].isin(non_covid_yrs)].groupby("ccn")["year"].nunique()
    ccn_bal_9nc = set(yr_counts_nc[yr_counts_nc == len(non_covid_yrs)].index)

    core_modern_yrs = [2017, 2018, 2021, 2022, 2023, 2024]
    yr_counts_cm = paired[paired["year"].isin(core_modern_yrs)].groupby("ccn")["year"].nunique()
    ccn_bal_6mod = set(yr_counts_cm[yr_counts_cm == len(core_modern_yrs)].index)

    panel["in_bal_11"] = panel["ccn"].isin(ccn_bal_11)
    panel["in_bal_9nc"] = panel["ccn"].isin(ccn_bal_9nc)
    panel["in_bal_6mod"] = panel["ccn"].isin(ccn_bal_6mod)
    paired = panel[panel["op18b"].notna() & panel["op22"].notna()].copy()

    # Save panel parquet to git-ignored datasets/derived/
    panel.to_parquet(DERIVED_DIR / "panel_2014_2024.parquet", index=False)

    # Save audit tables to results/panel/
    pd.DataFrame(churn_rows).to_csv(OUT_PANEL / "site_churn_by_period.csv", index=False)
    pd.DataFrame(missing_rows).to_csv(OUT_PANEL / "missingness_by_period_and_measure.csv", index=False)
    pd.DataFrame(denom_rows).to_csv(OUT_PANEL / "denominators_by_period.csv", index=False)

    panel_sizes = pd.DataFrame([
        {"panel_name": "Unbalanced (all 11 non-overlapping periods 2014-2024, paired)", "n_hospitals": int(paired["ccn"].nunique()), "n_hospital_years": int(len(paired)), "n_periods": 11},
        {"panel_name": "Strict 11-year Balanced (paired in all 11 periods 2014-2024)", "n_hospitals": len(ccn_bal_11), "n_hospital_years": len(ccn_bal_11) * 11, "n_periods": 11},
        {"panel_name": "9-year Non-COVID-Waiver Balanced (2014-2018, 2021-2024)", "n_hospitals": len(ccn_bal_9nc), "n_hospital_years": len(ccn_bal_9nc) * 9, "n_periods": 9},
        {"panel_name": "6-year Modern Balanced (2017-2018, 2021-2024)", "n_hospitals": len(ccn_bal_6mod), "n_hospital_years": len(ccn_bal_6mod) * 6, "n_periods": 6},
        {"panel_name": "Stable-Attribute 9-year Non-COVID-Waiver Balanced", "n_hospitals": int(paired[paired["in_bal_9nc"] & paired["stable_attributes"]]["ccn"].nunique()), "n_hospital_years": int(len(paired[paired["in_bal_9nc"] & paired["stable_attributes"] & paired["year"].isin(non_covid_yrs)])), "n_periods": 9},
    ])
    panel_sizes.to_csv(OUT_PANEL / "panel_sizes_comparison.csv", index=False)
    print(panel_sizes.to_string(index=False))

    # Also save 2025 OP-18b standalone summary
    r25_scores = r25["score"].dropna().values
    r25_samps = r25.loc[r25["score"].notna(), "sample"].dropna().values
    return panel, r25


# ---------------------------------------------------------------------------
# Hospital-Clustered Bootstrap Helper
# ---------------------------------------------------------------------------
def cluster_bootstrap_trends(df: pd.DataFrame, panel_label: str, n_boot: int = 1000, seed: int = 42) -> pd.DataFrame:
    """Computes annual summary stats with hospital-clustered bootstrap 95% CIs."""
    rng = np.random.default_rng(seed)
    ccns = df["ccn"].unique()
    n_c = len(ccns)
    years = sorted(df["year"].unique())

    # Pre-index by hospital integer ID for fast vectorized cluster bootstrap
    ccn_to_idx = {c: i for i, c in enumerate(ccns)}
    df = df.copy()
    df["h_idx"] = df["ccn"].map(ccn_to_idx)

    # Pre-build year x hospital arrays
    n_y = len(years)
    y_to_pos = {y: i for i, y in enumerate(years)}
    mat_18b = np.full((n_c, n_y), np.nan)
    mat_18b_w = np.full((n_c, n_y), np.nan)
    mat_22 = np.full((n_c, n_y), np.nan)
    mat_22_w = np.full((n_c, n_y), np.nan)

    h_pos = df["h_idx"].values
    t_pos = df["year"].map(y_to_pos).values
    mat_18b[h_pos, t_pos] = df["op18b"].values
    mat_18b_w[h_pos, t_pos] = df["op18b_sample"].values
    mat_22[h_pos, t_pos] = df["op22"].values
    mat_22_w[h_pos, t_pos] = df["op22_sample"].values

    # Bootstrap cluster draws
    boot_18b_mean = np.empty((n_boot, n_y))
    boot_18b_med = np.empty((n_boot, n_y))
    boot_18b_wmean = np.empty((n_boot, n_y))
    boot_22_mean = np.empty((n_boot, n_y))
    boot_22_med = np.empty((n_boot, n_y))
    boot_22_wmean = np.empty((n_boot, n_y))

    for b in range(n_boot):
        idx = rng.integers(0, n_c, size=n_c)
        x18 = mat_18b[idx]
        w18 = mat_18b_w[idx]
        x22 = mat_22[idx]
        w22 = mat_22_w[idx]

        boot_18b_mean[b] = np.nanmean(x18, axis=0)
        boot_18b_med[b] = np.nanmedian(x18, axis=0)
        m18 = np.isfinite(x18) & np.isfinite(w18) & (w18 > 0)
        boot_18b_wmean[b] = np.where(m18, x18 * w18, 0.0).sum(axis=0) / np.where(m18, w18, 0.0).sum(axis=0)

        boot_22_mean[b] = np.nanmean(x22, axis=0)
        boot_22_med[b] = np.nanmedian(x22, axis=0)
        m22 = np.isfinite(x22) & np.isfinite(w22) & (w22 > 0)
        boot_22_wmean[b] = np.where(m22, x22 * w22, 0.0).sum(axis=0) / np.where(m22, w22, 0.0).sum(axis=0)

    rows = []
    for yi, y in enumerate(years):
        x18 = mat_18b[:, yi]
        w18 = mat_18b_w[:, yi]
        x22 = mat_22[:, yi]
        w22 = mat_22_w[:, yi]
        v18 = x18[np.isfinite(x18)]
        v22 = x22[np.isfinite(x22)]
        m18 = np.isfinite(x18) & np.isfinite(w18) & (w18 > 0)
        m22 = np.isfinite(x22) & np.isfinite(w22) & (w22 > 0)
        wmean18 = float((x18[m18] * w18[m18]).sum() / w18[m18].sum()) if m18.any() else np.nan
        wmean22 = float((x22[m22] * w22[m22]).sum() / w22[m22].sum()) if m22.any() else np.nan
        est_lwbs_total = float(((x22[m22] / 100.0) * w22[m22]).sum()) if m22.any() else np.nan

        rows.append({
            "panel": panel_label,
            "year": y,
            "n_op18b": int(len(v18)),
            "op18b_mean": round(float(np.mean(v18)), 2),
            "op18b_mean_ci_lo": round(float(np.percentile(boot_18b_mean[:, yi], 2.5)), 2),
            "op18b_mean_ci_hi": round(float(np.percentile(boot_18b_mean[:, yi], 97.5)), 2),
            "op18b_median": round(float(np.median(v18)), 2),
            "op18b_median_ci_lo": round(float(np.percentile(boot_18b_med[:, yi], 2.5)), 2),
            "op18b_median_ci_hi": round(float(np.percentile(boot_18b_med[:, yi], 97.5)), 2),
            "op18b_p25": round(float(np.percentile(v18, 25)), 2),
            "op18b_p75": round(float(np.percentile(v18, 75)), 2),
            "op18b_p90": round(float(np.percentile(v18, 90)), 2),
            "op18b_p95": round(float(np.percentile(v18, 95)), 2),
            "op18b_wmean": round(wmean18, 2),
            "op18b_wmean_ci_lo": round(float(np.percentile(boot_18b_wmean[:, yi], 2.5)), 2),
            "op18b_wmean_ci_hi": round(float(np.percentile(boot_18b_wmean[:, yi], 97.5)), 2),
            "n_op22": int(len(v22)),
            "op22_mean": round(float(np.mean(v22)), 3),
            "op22_mean_ci_lo": round(float(np.percentile(boot_22_mean[:, yi], 2.5)), 3),
            "op22_mean_ci_hi": round(float(np.percentile(boot_22_mean[:, yi], 97.5)), 3),
            "op22_median": round(float(np.median(v22)), 3),
            "op22_median_ci_lo": round(float(np.percentile(boot_22_med[:, yi], 2.5)), 3),
            "op22_median_ci_hi": round(float(np.percentile(boot_22_med[:, yi], 97.5)), 3),
            "op22_p25": round(float(np.percentile(v22, 25)), 3),
            "op22_p75": round(float(np.percentile(v22, 75)), 3),
            "op22_p90": round(float(np.percentile(v22, 90)), 3),
            "op22_p95": round(float(np.percentile(v22, 95)), 3),
            "op22_wmean": round(wmean22, 3),
            "op22_wmean_ci_lo": round(float(np.percentile(boot_22_wmean[:, yi], 2.5)), 3),
            "op22_wmean_ci_hi": round(float(np.percentile(boot_22_wmean[:, yi], 97.5)), 3),
            "op22_total_sample_visits": float(w22[m22].sum()) if m22.any() else np.nan,
            "op22_est_lwbs_visits": round(est_lwbs_total, 0) if np.isfinite(est_lwbs_total) else np.nan,
        })
    return pd.DataFrame(rows)


def compute_trends(panel: pd.DataFrame, r25: pd.DataFrame):
    print("[3/5] Computing national and subgroup trends with hospital-clustered bootstrap CIs...")
    paired = panel[panel["op18b"].notna() & panel["op22"].notna()].copy()
    non_covid_yrs = [2014, 2015, 2016, 2017, 2018, 2021, 2022, 2023, 2024]

    t_unbal_all = cluster_bootstrap_trends(panel, "unbalanced_all_reporters", n_boot=1000, seed=SEED)
    t_unbal_paired = cluster_bootstrap_trends(paired, "unbalanced_paired", n_boot=1000, seed=SEED + 1)
    t_bal_11 = cluster_bootstrap_trends(paired[paired["in_bal_11"]], "balanced_11yr", n_boot=1000, seed=SEED + 2)
    t_bal_9nc = cluster_bootstrap_trends(paired[paired["in_bal_9nc"] & paired["year"].isin(non_covid_yrs)], "balanced_9yr_noncovid", n_boot=1000, seed=SEED + 3)

    # Add CY 2025 OP-18b standalone row (bootstrap across hospitals)
    rng = np.random.default_rng(SEED + 99)
    r25v = r25.dropna(subset=["score"]).copy()
    x25 = r25v["score"].values
    w25 = r25v["sample"].values
    b_m, b_med, b_wm = [], [], []
    for _ in range(1000):
        ix = rng.integers(0, len(x25), size=len(x25))
        b_m.append(np.mean(x25[ix]))
        b_med.append(np.median(x25[ix]))
        m = np.isfinite(w25[ix]) & (w25[ix] > 0)
        b_wm.append((x25[ix][m] * w25[ix][m]).sum() / w25[ix][m].sum())
    m0 = np.isfinite(w25) & (w25 > 0)
    row25 = pd.DataFrame([{
        "panel": "unbalanced_all_reporters_2025_op18b_only",
        "year": 2025,
        "n_op18b": int(len(x25)),
        "op18b_mean": round(float(np.mean(x25)), 2),
        "op18b_mean_ci_lo": round(float(np.percentile(b_m, 2.5)), 2),
        "op18b_mean_ci_hi": round(float(np.percentile(b_m, 97.5)), 2),
        "op18b_median": round(float(np.median(x25)), 2),
        "op18b_median_ci_lo": round(float(np.percentile(b_med, 2.5)), 2),
        "op18b_median_ci_hi": round(float(np.percentile(b_med, 97.5)), 2),
        "op18b_p25": round(float(np.percentile(x25, 25)), 2),
        "op18b_p75": round(float(np.percentile(x25, 75)), 2),
        "op18b_p90": round(float(np.percentile(x25, 90)), 2),
        "op18b_p95": round(float(np.percentile(x25, 95)), 2),
        "op18b_wmean": round(float((x25[m0] * w25[m0]).sum() / w25[m0].sum()), 2),
        "op18b_wmean_ci_lo": round(float(np.percentile(b_wm, 2.5)), 2),
        "op18b_wmean_ci_hi": round(float(np.percentile(b_wm, 97.5)), 2),
        "n_op22": 0,
    }])

    nat = pd.concat([t_unbal_all, t_unbal_paired, t_bal_11, t_bal_9nc, row25], ignore_index=True)
    nat.to_csv(OUT_TRENDS / "national_trends_balanced_vs_unbalanced.csv", index=False)

    # Subgroup trends (unbalanced paired + balanced 9yr non-COVID)
    sub_specs = [
        ("edv_baseline", ["low", "medium", "high", "very high"]),
        ("ruca_tier", ["Urban Core (RUCA 1-3)", "Micropolitan / Large Town (RUCA 4-6)", "Small Town (RUCA 7-9)", "Isolated Rural (RUCA 10)"]),
        ("rucc_metro", ["Metro (RUCC 1-3)", "Non-Metro (RUCC 4-9)"]),
        ("ownership_group", ["Voluntary Non-Profit", "Proprietary / For-Profit", "Government / Public"]),
        ("hospital_type_group", ["Acute Care", "Critical Access"]),
        ("census_region", ["Northeast", "Midwest", "South", "West"]),
    ]
    sub_frames = []
    for dim, vals in sub_specs:
        for v in vals:
            for pname, base_df in [
                ("unbalanced_paired", paired),
                ("balanced_9yr_noncovid", paired[paired["in_bal_9nc"] & paired["year"].isin(non_covid_yrs)]),
            ]:
                sub = base_df[base_df[dim] == v]
                if sub["ccn"].nunique() < 20:
                    continue
                res = cluster_bootstrap_trends(sub, pname, n_boot=400, seed=SEED + 10)
                res["dimension"] = dim
                res["subgroup"] = v
                sub_frames.append(res)
    sub_all = pd.concat(sub_frames, ignore_index=True)
    sub_all.to_csv(OUT_TRENDS / "subgroup_trends.csv", index=False)
    print(f"  Saved national trends ({len(nat)} rows) and subgroup trends ({len(sub_all)} rows).")


# ---------------------------------------------------------------------------
# Variance Decomposition & Direction D1 Within-Hospital Co-Movement
# ---------------------------------------------------------------------------
def run_variance_decomposition(panel: pd.DataFrame):
    print("[4/5] Running variance decomposition (TWFE R^2 & multilevel mixed-effects)...")
    paired = panel[panel["op18b"].notna() & panel["op22"].notna()].copy()
    non_covid_yrs = [2014, 2015, 2016, 2017, 2018, 2021, 2022, 2023, 2024]

    vd_rows = []
    for pname, sub in [
        ("unbalanced_paired_11yr", paired),
        ("balanced_11yr", paired[paired["in_bal_11"]]),
        ("balanced_9yr_noncovid", paired[paired["in_bal_9nc"] & paired["year"].isin(non_covid_yrs)]),
    ]:
        for col in ["op18b", "op22"]:
            y = sub[col].values
            tss = float(np.sum((y - y.mean()) ** 2))
            # Between-hospital (Hospital FE only)
            h_means = sub.groupby("ccn")[col].transform("mean").values
            r2_hosp = float(1.0 - np.sum((y - h_means) ** 2) / tss)
            # Period FE only
            t_means = sub.groupby("year")[col].transform("mean").values
            r2_year = float(1.0 - np.sum((y - t_means) ** 2) / tss)
            # Joint TWFE via iterative demeaning (exact for unbalanced panels!)
            s_tmp = sub[["ccn", "year", col]].copy()
            resid = s_tmp[col].astype(float).values.copy()
            for _ in range(30):
                s_tmp["r"] = resid
                resid = resid - s_tmp.groupby("ccn")["r"].transform("mean").values
                s_tmp["r"] = resid
                resid = resid - s_tmp.groupby("year")["r"].transform("mean").values
            rss_twfe = float(np.sum(resid ** 2))
            r2_twfe = float(1.0 - rss_twfe / tss)
            incremental_year_within = r2_twfe - r2_hosp
            within_residual_share = 1.0 - r2_twfe

            # Also state-level between share
            st_means = sub.groupby("state")[col].transform("mean").values
            r2_state = float(1.0 - np.sum((y - st_means) ** 2) / tss)

            # Multilevel mixed-effects (nested: State -> Hospital, plus Year fixed effects)
            # Fit variance components on clean subset with state
            sub_ml = sub[sub["state"] != "Unknown"].copy()
            sub_ml["year_str"] = sub_ml["year"].astype(str)
            try:
                vc = {"ccn": "0 + C(ccn)"}
                # Use hierarchical 3-level approximation: State random intercept + Hospital-within-State variance via exact ANOVA/REML
                # Direct MixedLM with hospital random intercept + state FE and Year FE, plus separate state-only random intercept
                m_h = smf.mixedlm(f"{col} ~ C(year_str)", data=sub_ml, groups=sub_ml["ccn"]).fit(reml=True)
                var_hosp_re = float(m_h.cov_re.iloc[0, 0])
                var_resid_re = float(m_h.scale)
                # Decompose hospital random-effect BLUPs into State vs Hospital-within-State
                blups = pd.DataFrame({
                    "ccn": list(m_h.random_effects.keys()),
                    "u_h": [float(v.iloc[0]) for v in m_h.random_effects.values()],
                }).merge(sub_ml[["ccn", "state"]].drop_duplicates(), on="ccn", how="left")
                m_st = smf.mixedlm("u_h ~ 1", data=blups, groups=blups["state"]).fit(reml=True)
                var_state_re = float(m_st.cov_re.iloc[0, 0])
                var_hosp_within_state_re = float(m_st.scale)
                # Period fixed-effect variance across observations
                fe_pred = m_h.fe_params.iloc[0] + np.zeros(len(sub_ml))
                for yr_s in sorted(sub_ml["year_str"].unique())[1:]:
                    k = f"C(year_str)[T.{yr_s}]"
                    if k in m_h.fe_params:
                        fe_pred += np.where(sub_ml["year_str"].values == yr_s, m_h.fe_params[k], 0.0)
                var_period_fe = float(np.var(fe_pred, ddof=1))
                tot_v = var_state_re + var_hosp_within_state_re + var_period_fe + var_resid_re
                icc_state = var_state_re / tot_v
                icc_hosp_total = (var_state_re + var_hosp_within_state_re) / tot_v
                share_hosp_within_state = var_hosp_within_state_re / tot_v
                share_period_ml = var_period_fe / tot_v
                share_resid_ml = var_resid_re / tot_v
            except Exception as e:
                print(f"  [WARN] MixedLM failed for {pname}/{col}: {e}")
                icc_state = icc_hosp_total = share_hosp_within_state = share_period_ml = share_resid_ml = np.nan

            vd_rows.append({
                "panel": pname,
                "measure": col,
                "n_obs": int(len(sub)),
                "n_hospitals": int(sub["ccn"].nunique()),
                "total_variance": round(float(np.var(y, ddof=1)), 3),
                "total_sd": round(float(np.std(y, ddof=1)), 3),
                "r2_state_only": round(r2_state, 4),
                "r2_hospital_only_between": round(r2_hosp, 4),
                "r2_period_only": round(r2_year, 4),
                "r2_twfe_joint": round(r2_twfe, 4),
                "incremental_period_share": round(incremental_year_within, 4),
                "within_hospital_residual_share": round(within_residual_share, 4),
                "ml_state_icc": round(icc_state, 4) if np.isfinite(icc_state) else np.nan,
                "ml_hospital_within_state_share": round(share_hosp_within_state, 4) if np.isfinite(share_hosp_within_state) else np.nan,
                "ml_hospital_total_icc": round(icc_hosp_total, 4) if np.isfinite(icc_hosp_total) else np.nan,
                "ml_period_fe_share": round(share_period_ml, 4) if np.isfinite(share_period_ml) else np.nan,
                "ml_within_residual_share": round(share_resid_ml, 4) if np.isfinite(share_resid_ml) else np.nan,
            })

    vd_df = pd.DataFrame(vd_rows)
    vd_df.to_csv(OUT_D1 / "variance_decomposition.csv", index=False)
    print(vd_df[["panel", "measure", "r2_hospital_only_between", "incremental_period_share", "within_hospital_residual_share", "ml_state_icc"]].to_string(index=False))


def fit_panel_ols_row(df: pd.DataFrame, model_name: str, panel_label: str, entity_fe: bool, time_fe: bool, weights_col: str | None = None, x_col: str = "op18b") -> dict:
    sub = df.dropna(subset=["op22", x_col]).copy()
    if weights_col:
        sub = sub[sub[weights_col].notna() & (sub[weights_col] > 0)].copy()
    sub = sub.set_index(["ccn", "year"])
    exog = sm.add_constant(sub[[x_col]]) if not (entity_fe or time_fe) else sub[[x_col]]
    w = sub[weights_col] if weights_col else None
    mod = PanelOLS(sub["op22"], exog, entity_effects=entity_fe, time_effects=time_fe, weights=w, drop_absorbed=True)
    res = mod.fit(cov_type="clustered", cluster_entity=True)
    beta = float(res.params[x_col])
    se = float(res.std_errors[x_col])
    pval = float(res.pvalues[x_col])
    ci_lo, ci_hi = beta - 1.96 * se, beta + 1.96 * se

    # Also compute state-clustered SE via OLS on demeaned or entity-state mapping (using linearmodels clusters)
    try:
        st_codes = pd.Categorical(sub["state"]).codes
        st_df = pd.DataFrame({"state_id": st_codes}, index=sub.index)
        res_st = mod.fit(cov_type="clustered", clusters=st_df)
        se_state = float(res_st.std_errors[x_col])
    except Exception:
        se_state = np.nan

    return {
        "panel": panel_label,
        "model": model_name,
        "x_var": x_col,
        "weighted": bool(weights_col),
        "n_obs": int(res.nobs),
        "n_hospitals": int(res.entity_info.total),
        "beta_per_1min": round(beta, 5),
        "se_hosp_cluster": round(se, 5),
        "se_state_cluster": round(se_state, 5) if np.isfinite(se_state) else np.nan,
        "beta_per_10min": round(beta * 10.0, 4),
        "ci95_lo_per_10min": round(ci_lo * 10.0, 4),
        "ci95_hi_per_10min": round(ci_hi * 10.0, 4),
        "beta_per_30min": round(beta * 30.0, 3),
        "t_stat": round(float(res.tstats[x_col]), 2),
        "p_value": pval,
        "r2_within": round(float(res.rsquared_within), 4),
        "r2_overall": round(float(res.rsquared_overall), 4),
    }


def run_d1_comovement(panel: pd.DataFrame):
    print("[5/5] Estimating Direction D1 within-hospital co-movement models...")
    paired = panel[panel["op18b"].notna() & panel["op22"].notna()].copy()
    non_covid_yrs = [2014, 2015, 2016, 2017, 2018, 2021, 2022, 2023, 2024]

    models_rows = []

    for pname, sub in [
        ("unbalanced_paired_11yr", paired),
        ("balanced_11yr", paired[paired["in_bal_11"]]),
        ("balanced_9yr_noncovid", paired[paired["in_bal_9nc"] & paired["year"].isin(non_covid_yrs)]),
    ]:
        # 1. Pooled OLS
        models_rows.append(fit_panel_ols_row(sub, "Pooled Cross-Sectional OLS", pname, False, False))
        # 2. Year FE only
        models_rows.append(fit_panel_ols_row(sub, "Year FE Only", pname, False, True))
        # 3. Primary TWFE (unweighted)
        models_rows.append(fit_panel_ols_row(sub, "TWFE (Hospital + Year FE, Unweighted)", pname, True, True))
        # 4. TWFE (OP-22 Sample Denominator-Weighted)
        models_rows.append(fit_panel_ols_row(sub, "TWFE (OP-22 Denominator-Weighted)", pname, True, True, weights_col="op22_sample"))
        # 5. Naive same-release alignment check
        if sub["op18b_same_release"].notna().sum() > 500:
            models_rows.append(fit_panel_ols_row(sub, "TWFE Naive Same-Release OP-18b (Misaligned Check)", pname, True, True, x_col="op18b_same_release"))

        # 6. First-Differences (year-to-year consecutive changes)
        s_fd = sub.sort_values(["ccn", "year"]).copy()
        s_fd["d_year"] = s_fd.groupby("ccn")["year"].diff()
        s_fd["d_op22"] = s_fd.groupby("ccn")["op22"].diff()
        s_fd["d_op18b"] = s_fd.groupby("ccn")["op18b"].diff()
        s_fd = s_fd[s_fd["d_year"] == 1].dropna(subset=["d_op22", "d_op18b"])
        if len(s_fd) > 100:
            X_fd = pd.get_dummies(s_fd["year"].astype(str), drop_first=True, dtype=float)
            X_fd.insert(0, "d_op18b", s_fd["d_op18b"].values)
            X_fd = sm.add_constant(X_fd)
            res_fd = sm.OLS(s_fd["d_op22"].values, X_fd).fit(cov_type="cluster", cov_kwds={"groups": s_fd["ccn"].values})
            b = float(res_fd.params["d_op18b"])
            se = float(res_fd.bse["d_op18b"])
            models_rows.append({
                "panel": pname,
                "model": "First-Differences (Consecutive Year Changes + Year FE)",
                "x_var": "d_op18b",
                "weighted": False,
                "n_obs": int(res_fd.nobs),
                "n_hospitals": int(s_fd["ccn"].nunique()),
                "beta_per_1min": round(b, 5),
                "se_hosp_cluster": round(se, 5),
                "se_state_cluster": np.nan,
                "beta_per_10min": round(b * 10.0, 4),
                "ci95_lo_per_10min": round((b - 1.96 * se) * 10.0, 4),
                "ci95_hi_per_10min": round((b + 1.96 * se) * 10.0, 4),
                "beta_per_30min": round(b * 30.0, 3),
                "t_stat": round(float(res_fd.tvalues["d_op18b"]), 2),
                "p_value": float(res_fd.pvalues["d_op18b"]),
                "r2_within": round(float(res_fd.rsquared), 4),
                "r2_overall": round(float(res_fd.rsquared), 4),
            })

        # 7. Poisson Quasi-MLE (Mundlak CRE with hospital means + year FE + log(Sample) exposure offset!)
        s_p = sub.dropna(subset=["op22", "op18b", "op22_sample"]).copy()
        s_p = s_p[s_p["op22_sample"] > 0].copy()
        s_p["lwbs_count"] = np.round((s_p["op22"] / 100.0) * s_p["op22_sample"])
        s_p["op18b_hmean"] = s_p.groupby("ccn")["op18b"].transform("mean")
        s_p["op18b_within"] = s_p["op18b"] - s_p["op18b_hmean"]
        s_p["year_str"] = s_p["year"].astype(str)
        X_p = pd.get_dummies(s_p["year_str"], drop_first=True, dtype=float)
        X_p.insert(0, "op18b_hmean", s_p["op18b_hmean"].values)
        X_p.insert(0, "op18b_within", s_p["op18b_within"].values)
        X_p = sm.add_constant(X_p)
        glm_p = sm.GLM(
            s_p["lwbs_count"].values,
            X_p,
            family=sm.families.Poisson(),
            offset=np.log(s_p["op22_sample"].values),
        ).fit(cov_type="cluster", cov_kwds={"groups": s_p["ccn"].values})
        b_log = float(glm_p.params["op18b_within"])
        se_log = float(glm_p.bse["op18b_within"])
        # Convert semi-elasticity to average marginal effect in percentage points at sample mean OP-22
        mean_rate = float(s_p["op22"].mean())
        ame_1min = b_log * mean_rate
        ame_se = se_log * mean_rate
        models_rows.append({
            "panel": pname,
            "model": f"Poisson QMLE (Mundlak CRE + Sample Offset; IRR/10m={np.exp(b_log*10):.4f})",
            "x_var": "op18b_within",
            "weighted": True,
            "n_obs": int(glm_p.nobs),
            "n_hospitals": int(s_p["ccn"].nunique()),
            "beta_per_1min": round(ame_1min, 5),
            "se_hosp_cluster": round(ame_se, 5),
            "se_state_cluster": np.nan,
            "beta_per_10min": round(ame_1min * 10.0, 4),
            "ci95_lo_per_10min": round((ame_1min - 1.96 * ame_se) * 10.0, 4),
            "ci95_hi_per_10min": round((ame_1min + 1.96 * ame_se) * 10.0, 4),
            "beta_per_30min": round(ame_1min * 30.0, 3),
            "t_stat": round(float(glm_p.tvalues["op18b_within"]), 2),
            "p_value": float(glm_p.pvalues["op18b_within"]),
            "r2_within": np.nan,
            "r2_overall": np.nan,
        })

    # 8. Era Long-Differences (Pre-pandemic 2017-2018 -> Surge 2021-2022, and -> Post-Surge 2023-2024)
    era_e0 = paired[paired["year"].isin([2017, 2018])].groupby("ccn")[["op18b", "op22", "op22_sample"]].mean().add_suffix("_e0")
    era_e1 = paired[paired["year"].isin([2021, 2022])].groupby("ccn")[["op18b", "op22", "op22_sample"]].mean().add_suffix("_e1")
    era_e2 = paired[paired["year"].isin([2023, 2024])].groupby("ccn")[["op18b", "op22", "op22_sample"]].mean().add_suffix("_e2")
    era_df = era_e0.join(era_e1, how="inner").join(era_e2, how="inner").reset_index()
    for label, x_d, y_d in [
        ("Era Long-Diff: Pre (2017-18) -> Surge (2021-22)", era_df["op18b_e1"] - era_df["op18b_e0"], era_df["op22_e1"] - era_df["op22_e0"]),
        ("Era Long-Diff: Pre (2017-18) -> Post (2023-24)", era_df["op18b_e2"] - era_df["op18b_e0"], era_df["op22_e2"] - era_df["op22_e0"]),
        ("Era Long-Diff: Surge (2021-22) -> Post (2023-24)", era_df["op18b_e2"] - era_df["op18b_e1"], era_df["op22_e2"] - era_df["op22_e1"]),
    ]:
        res_ld = sm.OLS(y_d.values, sm.add_constant(x_d.values)).fit(cov_type="HC3")
        b = float(res_ld.params[1])
        se = float(res_ld.bse[1])
        r_p, _ = stats.pearsonr(x_d, y_d)
        r_s, _ = stats.spearmanr(x_d, y_d)
        models_rows.append({
            "panel": f"era_cohort_n{len(era_df)}",
            "model": f"{label} (r={r_p:.3f}, rho={r_s:.3f})",
            "x_var": "delta_op18b",
            "weighted": False,
            "n_obs": int(len(era_df)),
            "n_hospitals": int(len(era_df)),
            "beta_per_1min": round(b, 5),
            "se_hosp_cluster": round(se, 5),
            "se_state_cluster": np.nan,
            "beta_per_10min": round(b * 10.0, 4),
            "ci95_lo_per_10min": round((b - 1.96 * se) * 10.0, 4),
            "ci95_hi_per_10min": round((b + 1.96 * se) * 10.0, 4),
            "beta_per_30min": round(b * 30.0, 3),
            "t_stat": round(float(res_ld.tvalues[1]), 2),
            "p_value": float(res_ld.pvalues[1]),
            "r2_within": round(float(res_ld.rsquared), 4),
            "r2_overall": round(float(res_ld.rsquared), 4),
        })

    # 9. Lead/Lag Dynamic TWFE (test whether OP-18b(t) dominates OP-18b(t-1) and OP-18b(t+1))
    s_ll = paired.sort_values(["ccn", "year"]).copy()
    s_ll["op18b_lag1"] = s_ll.groupby("ccn")["op18b"].shift(1)
    s_ll["op18b_lead1"] = s_ll.groupby("ccn")["op18b"].shift(-1)
    s_ll["y_lag"] = s_ll.groupby("ccn")["year"].shift(1)
    s_ll["y_lead"] = s_ll.groupby("ccn")["year"].shift(-1)
    s_ll = s_ll[(s_ll["year"] - s_ll["y_lag"] == 1) & (s_ll["y_lead"] - s_ll["year"] == 1)].dropna(subset=["op22", "op18b", "op18b_lag1", "op18b_lead1"])
    s_ll_idx = s_ll.set_index(["ccn", "year"])
    res_ll = PanelOLS(s_ll_idx["op22"], s_ll_idx[["op18b_lag1", "op18b", "op18b_lead1"]], entity_effects=True, time_effects=True).fit(cov_type="clustered", cluster_entity=True)
    lead_lag_rows = []
    for k in ["op18b_lag1", "op18b", "op18b_lead1"]:
        b, se = float(res_ll.params[k]), float(res_ll.std_errors[k])
        lead_lag_rows.append({
            "term": k,
            "n_obs": int(res_ll.nobs),
            "n_hospitals": int(res_ll.entity_info.total),
            "beta_per_10min": round(b * 10.0, 4),
            "ci95_lo_per_10min": round((b - 1.96 * se) * 10.0, 4),
            "ci95_hi_per_10min": round((b + 1.96 * se) * 10.0, 4),
            "t_stat": round(float(res_ll.tstats[k]), 2),
            "p_value": float(res_ll.pvalues[k]),
        })
    pd.DataFrame(lead_lag_rows).to_csv(OUT_D1 / "lead_lag_twfe.csv", index=False)

    # 10. Nonlinearity / Crowding-Threshold Piecewise Spline TWFE (knots: 120, 150, 180, 210 min)
    spline_rows = []
    for pname, sub in [("unbalanced_paired_11yr", paired), ("balanced_9yr_noncovid", paired[paired["in_bal_9nc"] & paired["year"].isin(non_covid_yrs)])]:
        sp = sub.copy()
        knots = [120.0, 150.0, 180.0, 210.0]
        # Construct exact piecewise-linear segment durations so each coefficient IS the slope in that interval!
        sp["seg_lt120"] = np.minimum(sp["op18b"], 120.0)
        sp["seg_120_150"] = np.clip(sp["op18b"] - 120.0, 0.0, 30.0)
        sp["seg_150_180"] = np.clip(sp["op18b"] - 150.0, 0.0, 30.0)
        sp["seg_180_210"] = np.clip(sp["op18b"] - 180.0, 0.0, 30.0)
        sp["seg_ge210"] = np.maximum(sp["op18b"] - 210.0, 0.0)
        segs = ["seg_lt120", "seg_120_150", "seg_150_180", "seg_180_210", "seg_ge210"]
        labels = ["< 120 min", "120-150 min", "150-180 min", "180-210 min", ">= 210 min"]
        sp_idx = sp.set_index(["ccn", "year"])
        res_sp = PanelOLS(sp_idx["op22"], sp_idx[segs], entity_effects=True, time_effects=True).fit(cov_type="clustered", cluster_entity=True)
        for s_col, lab in zip(segs, labels):
            b, se = float(res_sp.params[s_col]), float(res_sp.std_errors[s_col])
            # Count obs in each bin
            if lab == "< 120 min":
                n_bin = int((sp["op18b"] < 120).sum())
            elif lab == "120-150 min":
                n_bin = int(((sp["op18b"] >= 120) & (sp["op18b"] < 150)).sum())
            elif lab == "150-180 min":
                n_bin = int(((sp["op18b"] >= 150) & (sp["op18b"] < 180)).sum())
            elif lab == "180-210 min":
                n_bin = int(((sp["op18b"] >= 180) & (sp["op18b"] < 210)).sum())
            else:
                n_bin = int((sp["op18b"] >= 210).sum())
            spline_rows.append({
                "panel": pname,
                "op18b_bin": lab,
                "n_obs_in_bin": n_bin,
                "slope_per_10min": round(b * 10.0, 4),
                "se_per_10min": round(se * 10.0, 4),
                "ci95_lo_per_10min": round((b - 1.96 * se) * 10.0, 4),
                "ci95_hi_per_10min": round((b + 1.96 * se) * 10.0, 4),
                "t_stat": round(float(res_sp.tstats[s_col]), 2),
                "p_value": float(res_sp.pvalues[s_col]),
            })
    pd.DataFrame(spline_rows).to_csv(OUT_D1 / "nonlinear_spline_twfe.csv", index=False)

    # 11. Quantile Regressions (within-demeaned & pooled across q50, q75, q90)
    q_rows = []
    # Within-hospital demeaned (hospital & year) for quantile slope heterogeneity
    s_q = paired.copy()
    s_q["op22_dm"] = s_q["op22"] - s_q.groupby("ccn")["op22"].transform("mean")
    s_q["op18b_dm"] = s_q["op18b"] - s_q.groupby("ccn")["op18b"].transform("mean")
    for q in [0.50, 0.75, 0.90]:
        # Pooled with Year FE
        mod_qp = smf.quantreg("op22 ~ op18b + C(year)", data=s_q).fit(q=q, max_iter=2000)
        b_p, se_p = float(mod_qp.params["op18b"]), float(mod_qp.bse["op18b"])
        q_rows.append({
            "spec": "pooled_with_year_fe",
            "quantile": q,
            "n_obs": int(len(s_q)),
            "beta_per_10min": round(b_p * 10.0, 4),
            "ci95_lo_per_10min": round((b_p - 1.96 * se_p) * 10.0, 4),
            "ci95_hi_per_10min": round((b_p + 1.96 * se_p) * 10.0, 4),
        })
        # Hospital-demeaned with Year FE
        mod_qw = smf.quantreg("op22_dm ~ op18b_dm + C(year)", data=s_q).fit(q=q, max_iter=2000)
        b_w, se_w = float(mod_qw.params["op18b_dm"]), float(mod_qw.bse["op18b_dm"])
        q_rows.append({
            "spec": "within_hospital_demeaned_year_fe",
            "quantile": q,
            "n_obs": int(len(s_q)),
            "beta_per_10min": round(b_w * 10.0, 4),
            "ci95_lo_per_10min": round((b_w - 1.96 * se_w) * 10.0, 4),
            "ci95_hi_per_10min": round((b_w + 1.96 * se_w) * 10.0, 4),
        })
    pd.DataFrame(q_rows).to_csv(OUT_D1 / "quantile_regressions.csv", index=False)

    # 12. Subgroup TWFE Slopes
    sub_twfe_rows = []
    sub_specs = [
        ("edv_baseline", ["low", "medium", "high", "very high"]),
        ("ruca_tier", ["Urban Core (RUCA 1-3)", "Micropolitan / Large Town (RUCA 4-6)", "Small Town (RUCA 7-9)", "Isolated Rural (RUCA 10)"]),
        ("rucc_metro", ["Metro (RUCC 1-3)", "Non-Metro (RUCC 4-9)"]),
        ("ownership_group", ["Voluntary Non-Profit", "Proprietary / For-Profit", "Government / Public"]),
        ("hospital_type_group", ["Acute Care", "Critical Access"]),
        ("census_region", ["Northeast", "Midwest", "South", "West"]),
    ]
    for dim, vals in sub_specs:
        for v in vals:
            sub_g = paired[paired[dim] == v]
            if sub_g["ccn"].nunique() < 25:
                continue
            r = fit_panel_ols_row(sub_g, f"TWFE:{dim}={v}", "unbalanced_paired_11yr", True, True)
            r["dimension"] = dim
            r["subgroup"] = v
            sub_twfe_rows.append(r)
    pd.DataFrame(sub_twfe_rows).to_csv(OUT_D1 / "subgroup_twfe_slopes.csv", index=False)

    df_mod = pd.DataFrame(models_rows)
    df_mod.to_csv(OUT_D1 / "comovement_models.csv", index=False)
    print("\n=== HEADLINE CO-MOVEMENT MODELS ===")
    print(df_mod[["panel", "model", "n_obs", "beta_per_10min", "ci95_lo_per_10min", "ci95_hi_per_10min", "t_stat"]].to_string(index=False))
    print("\n=== NONLINEAR SPLINE TWFE ===")
    print(pd.DataFrame(spline_rows).to_string(index=False))
    print("\n=== LEAD/LAG TWFE ===")
    print(pd.DataFrame(lead_lag_rows).to_string(index=False))


def main():
    panel, r25 = build_panel()
    compute_trends(panel, r25)
    run_variance_decomposition(panel)
    run_d1_comovement(panel)
    print("\n[DONE] Panel construction, trends, variance decomposition, and D1 models complete.")


if __name__ == "__main__":
    main()
