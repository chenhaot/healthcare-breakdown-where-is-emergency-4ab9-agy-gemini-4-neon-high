#!/usr/bin/env python3
"""
01_feasibility_audit.py
Comprehensive feasibility audit and data manifest generator for:
  "Where is emergency care losing patients?" (healthcare-breakdown)

Audits every CMS archive vintage, current release, REH release, Hospital General
Information snapshot, and USDA ERS RUCA/RUCC file:
  - File checksums (SHA-256), sizes, row/column counts
  - Exact measurement periods (Start Date, End Date) per vintage and measure
  - Measure presence, renaming, re-specification, program continuity, COVID-19 gap
  - Denominator (Sample) and EDV availability
  - Explicit footnote-coded missingness and suppression tables
  - Concordance between curated 2014-2023 klocey archive and raw 2019-2026 CMS CSVs
"""

from __future__ import annotations

import hashlib
import json
import os
import platform
import sys
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd

WORKSPACE = Path(".").resolve()
DATASETS_DIR = WORKSPACE / "datasets"
OUT_DIR = WORKSPACE / "results" / "audit"
OUT_DIR.mkdir(parents=True, exist_ok=True)

TARGET_MEASURES = ["OP_18b", "OP_22", "EDV", "OP_18a", "OP_18c", "OP_18d", "ED_1b", "ED_2b"]

RAW_TEC_FILES = [
    ("2019_10", "2019-10", "datasets/cms_archived/releases/Timely_and_Effective_Care-Hospital_2019_10.csv"),
    ("2021_10", "2021-10", "datasets/cms_archived/releases/Timely_and_Effective_Care-Hospital_2021_10.csv"),
    ("2023_11", "2023-11", "datasets/cms_archived/releases/Timely_and_Effective_Care-Hospital_2023_11.csv"),
    ("2024_07", "2024-07", "datasets/cms_archived/releases/Timely_and_Effective_Care-Hospital_2024_07.csv"),
    ("2024_10", "2024-10", "datasets/cms_archived/releases/Timely_and_Effective_Care-Hospital_2024_10.csv"),
    ("2025_07", "2025-07", "datasets/cms_archived/Timely_and_Effective_Care-Hospital_2025_07.csv"),
    ("2026_02", "2026-02", "datasets/cms_archived/Timely_and_Effective_Care-Hospital_2026_02.csv"),
    ("2026_08", "2026-08", "datasets/cms_archived/Timely_and_Effective_Care-Hospital_2026_08.csv"),
    ("2026_10_current", "2026-10", "datasets/cms_current/Timely_and_Effective_Care-Hospital.csv"),
]


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def inventory_all_files() -> pd.DataFrame:
    rows = []
    for sub in ["cms_current", "cms_archived", "usda_ers"]:
        base = DATASETS_DIR / sub
        if not base.exists():
            continue
        for p in sorted(base.rglob("*")):
            if p.is_file() and p.name != ".gitignore":
                rel = p.relative_to(WORKSPACE).as_posix()
                size = p.stat().st_size
                digest = sha256_file(p)
                n_rows, n_cols = None, None
                try:
                    if p.suffix == ".csv":
                        # fast row count via binary line counting minus 1
                        with open(p, "rb") as f:
                            n_rows = sum(1 for _ in f) - 1
                        df_h = pd.read_csv(p, nrows=2, dtype=str, encoding="latin1")
                        n_cols = df_h.shape[1]
                    elif p.name.endswith(".pkl.gz"):
                        df_p = pd.read_pickle(p)
                        n_rows, n_cols = df_p.shape
                    elif p.suffix == ".xls":
                        df_x = pd.read_excel(p)
                        n_rows, n_cols = df_x.shape
                except Exception as e:
                    print(f"[WARN] Could not inspect shape of {rel}: {e}", file=sys.stderr)
                rows.append({
                    "relative_path": rel,
                    "size_bytes": size,
                    "size_mb": round(size / (1024 ** 2), 3),
                    "sha256": digest,
                    "n_rows": n_rows,
                    "n_cols": n_cols,
                })
    df = pd.DataFrame(rows)
    df.to_csv(OUT_DIR / "file_inventory.csv", index=False)
    return df


def classify_cell(score_val: str, footnote_val: str, measure_id: str) -> str:
    s = "" if pd.isna(score_val) else str(score_val).strip()
    fn = "" if pd.isna(footnote_val) else str(footnote_val).strip()
    if measure_id == "EDV":
        if s.lower() in {"low", "medium", "high", "very high"}:
            return "valid_categorical"
        if s.lower() == "not available" or s == "":
            return f"unavailable_fn_{fn}" if fn else "unavailable_no_fn"
        return f"other_categorical_{s}"

    # Numeric measure
    try:
        float(s)
        is_num = True
    except ValueError:
        is_num = False

    if is_num:
        if fn == "":
            return "reported_clean"
        return f"reported_with_fn_{fn}"

    # Non-numeric
    if s.lower() in {"not available", ""}:
        return f"not_available_fn_{fn}" if fn else "not_available_no_fn"
    return f"non_numeric_{s}_fn_{fn}"


def audit_raw_csvs():
    fn_xwalk = pd.read_csv(DATASETS_DIR / "cms_current" / "Footnote_Crosswalk.csv", dtype=str)
    fn_map = dict(zip(fn_xwalk["Footnote"].str.strip(), fn_xwalk["Footnote Text"].str.strip()))

    vintage_rows = []
    missing_rows = []
    denom_rows = []
    edv_rows = []
    measure_name_rows = []

    for vintage_id, release_ym, rel_path in RAW_TEC_FILES:
        path = WORKSPACE / rel_path
        df = pd.read_csv(path, dtype=str, encoding="latin1")
        df.columns = [c.strip() for c in df.columns]

        # Standardize column names across 2019-2026 schemas
        id_col = "Facility ID" if "Facility ID" in df.columns else "Provider ID"
        df["ccn"] = df[id_col].str.strip().str.zfill(6)
        n_total_hospitals = df["ccn"].nunique()

        all_measures = sorted(df["Measure ID"].dropna().str.strip().unique().tolist())

        for mid in TARGET_MEASURES:
            sub = df[df["Measure ID"].str.strip() == mid].copy()
            if len(sub) == 0:
                vintage_rows.append({
                    "source": "raw_cms_csv",
                    "vintage_id": vintage_id,
                    "release_ym": release_ym,
                    "relative_path": rel_path,
                    "measure_id": mid,
                    "present": False,
                    "n_total_hospitals_in_file": n_total_hospitals,
                    "n_rows_measure": 0,
                    "n_unique_hospitals_measure": 0,
                    "start_dates": "",
                    "end_dates": "",
                    "measure_names": "",
                    "n_valid_numeric_or_cat": 0,
                    "n_sample_numeric": 0,
                    "pct_valid_of_measure_rows": 0.0,
                })
                continue

            sub["Score_clean"] = sub["Score"].fillna("").str.strip()
            sub["Sample_clean"] = sub["Sample"].fillna("").str.strip() if "Sample" in sub.columns else ""
            sub["Footnote_clean"] = sub["Footnote"].fillna("").str.strip() if "Footnote" in sub.columns else ""
            sub["Start Date"] = sub["Start Date"].fillna("").str.strip()
            sub["End Date"] = sub["End Date"].fillna("").str.strip()

            starts = sorted(sub["Start Date"].unique().tolist())
            ends = sorted(sub["End Date"].unique().tolist())
            mnames = sorted(sub["Measure Name"].dropna().str.strip().unique().tolist())

            for mn in mnames:
                measure_name_rows.append({
                    "vintage_id": vintage_id,
                    "release_ym": release_ym,
                    "measure_id": mid,
                    "measure_name": mn,
                    "start_dates": "; ".join(starts),
                    "end_dates": "; ".join(ends),
                })

            # Classify every cell
            sub["cell_status"] = [
                classify_cell(s, fn, mid)
                for s, fn in zip(sub["Score_clean"], sub["Footnote_clean"])
            ]
            sub["score_num"] = pd.to_numeric(sub["Score_clean"], errors="coerce")
            sub["sample_num"] = pd.to_numeric(sub["Sample_clean"], errors="coerce")

            if mid == "EDV":
                valid_mask = sub["Score_clean"].str.lower().isin({"low", "medium", "high", "very high"})
                vc_edv = sub.loc[valid_mask, "Score_clean"].str.lower().value_counts()
                for tier, cnt in vc_edv.items():
                    edv_rows.append({
                        "vintage_id": vintage_id,
                        "release_ym": release_ym,
                        "start_date": "; ".join(starts),
                        "end_date": "; ".join(ends),
                        "edv_tier": tier,
                        "n_hospitals": int(cnt),
                    })
            else:
                valid_mask = sub["score_num"].notna()

            n_valid = int(valid_mask.sum())
            n_samp = int(sub["sample_num"].notna().sum())

            vintage_rows.append({
                "source": "raw_cms_csv",
                "vintage_id": vintage_id,
                "release_ym": release_ym,
                "relative_path": rel_path,
                "measure_id": mid,
                "present": True,
                "n_total_hospitals_in_file": n_total_hospitals,
                "n_rows_measure": int(len(sub)),
                "n_unique_hospitals_measure": int(sub["ccn"].nunique()),
                "start_dates": "; ".join(starts),
                "end_dates": "; ".join(ends),
                "measure_names": " | ".join(mnames),
                "n_valid_numeric_or_cat": n_valid,
                "n_sample_numeric": n_samp,
                "pct_valid_of_measure_rows": round(100.0 * n_valid / len(sub), 2) if len(sub) else 0.0,
                "score_mean": round(float(sub.loc[valid_mask, "score_num"].mean()), 3) if mid != "EDV" and n_valid else np.nan,
                "score_median": round(float(sub.loc[valid_mask, "score_num"].median()), 3) if mid != "EDV" and n_valid else np.nan,
                "score_p90": round(float(sub.loc[valid_mask, "score_num"].quantile(0.90)), 3) if mid != "EDV" and n_valid else np.nan,
            })

            # Footnote & missingness breakdown
            grp = (
                sub.groupby(["cell_status", "Footnote_clean"], dropna=False)
                .size()
                .reset_index(name="n_hospitals")
                .sort_values("n_hospitals", ascending=False)
            )
            for _, r in grp.iterrows():
                fn_code = r["Footnote_clean"]
                # Decode compound footnotes like "2, 3"
                parts = [p.strip() for p in fn_code.split(",") if p.strip()]
                fn_text = " | ".join(fn_map.get(p, f"Unknown({p})") for p in parts) if parts else "None"
                missing_rows.append({
                    "vintage_id": vintage_id,
                    "release_ym": release_ym,
                    "measure_id": mid,
                    "start_date": "; ".join(starts),
                    "end_date": "; ".join(ends),
                    "cell_status": r["cell_status"],
                    "footnote_code": fn_code if fn_code else "NONE",
                    "footnote_text": fn_text,
                    "n_hospitals": int(r["n_hospitals"]),
                    "pct_of_measure_rows": round(100.0 * r["n_hospitals"] / len(sub), 2),
                })

            # Denominator stats
            if mid != "EDV":
                s_vals = sub["sample_num"].dropna()
                s_valid_score = sub.loc[valid_mask, "sample_num"].dropna()
                denom_rows.append({
                    "vintage_id": vintage_id,
                    "release_ym": release_ym,
                    "measure_id": mid,
                    "start_date": "; ".join(starts),
                    "end_date": "; ".join(ends),
                    "n_rows": int(len(sub)),
                    "n_valid_score": n_valid,
                    "n_sample_nonnull": int(len(s_vals)),
                    "n_sample_among_valid_score": int(len(s_valid_score)),
                    "pct_valid_with_sample": round(100.0 * len(s_valid_score) / n_valid, 2) if n_valid else 0.0,
                    "sample_min": float(s_valid_score.min()) if len(s_valid_score) else np.nan,
                    "sample_p10": float(s_valid_score.quantile(0.10)) if len(s_valid_score) else np.nan,
                    "sample_median": float(s_valid_score.median()) if len(s_valid_score) else np.nan,
                    "sample_mean": round(float(s_valid_score.mean()), 1) if len(s_valid_score) else np.nan,
                    "sample_p90": float(s_valid_score.quantile(0.90)) if len(s_valid_score) else np.nan,
                    "sample_max": float(s_valid_score.max()) if len(s_valid_score) else np.nan,
                    "sample_sum": float(s_valid_score.sum()) if len(s_valid_score) else np.nan,
                })

    pd.DataFrame(vintage_rows).to_csv(OUT_DIR / "raw_vintage_summary.csv", index=False)
    pd.DataFrame(missing_rows).to_csv(OUT_DIR / "raw_footnote_missingness.csv", index=False)
    pd.DataFrame(denom_rows).to_csv(OUT_DIR / "raw_denominators_summary.csv", index=False)
    pd.DataFrame(edv_rows).to_csv(OUT_DIR / "raw_edv_distribution.csv", index=False)
    pd.DataFrame(measure_name_rows).to_csv(OUT_DIR / "raw_measure_names.csv", index=False)

    return pd.DataFrame(vintage_rows)


def audit_klocey_archive():
    tec_path = DATASETS_DIR / "cms_archived" / "klocey_Timely_and_Effective_Care_2014_2023.pkl.gz"
    md_path = DATASETS_DIR / "cms_archived" / "klocey_Timely_and_Effective_Care_measure_dates.csv"
    hi_path = DATASETS_DIR / "cms_archived" / "klocey_Hospital_Info_2014_2023.pkl.gz"

    tec = pd.read_pickle(tec_path)
    md = pd.read_csv(md_path, dtype=str)
    hi = pd.read_pickle(hi_path)

    print("klocey TEC shape:", tec.shape)
    print("klocey TEC columns (first 40):", list(tec.columns[:40]))
    ed_cols = [c for c in tec.columns if any(k in str(c) for k in ["OP_18", "OP-18", "OP_22", "OP-22", "ED_", "EDV", "Left before", "Emergency"])]
    print("klocey ED-related columns:", ed_cols)
    print("klocey HI shape:", hi.shape)
    print("klocey HI columns:", list(hi.columns))

    # Inspect date table for ED measures
    md_ed = md[md["Measure Name"].fillna("").str.contains("OP_18b|OP_22|OP_18c|ED_1b|ED_2b|EDV|Left before|before being seen", case=False, regex=True)].copy()
    md_ed["release_ym"] = md_ed["file_year"].str.strip() + "-" + md_ed["file_month"].str.strip().str.zfill(2)
    md_ed = md_ed.sort_values(["Measure Name", "release_ym"]).drop_duplicates()
    md_ed.to_csv(OUT_DIR / "klocey_ed_measure_dates.csv", index=False)

    # Identify release columns in tec
    year_col = "file_year" if "file_year" in tec.columns else [c for c in tec.columns if "year" in c.lower()][0]
    month_col = "file_month" if "file_month" in tec.columns else [c for c in tec.columns if "month" in c.lower()][0]
    id_col = "Facility ID" if "Facility ID" in tec.columns else [c for c in tec.columns if "id" in c.lower()][0]

    tec["release_ym"] = tec[year_col].astype(str).str.strip() + "-" + tec[month_col].astype(str).str.strip().str.zfill(2)
    tec["ccn"] = tec[id_col].astype(str).str.strip().str.zfill(6)

    # Find exact OP_18b and OP_22 score/sample/footnote columns
    op18b_cols = [c for c in tec.columns if "OP_18b" in str(c)]
    op22_cols = [c for c in tec.columns if "OP_22" in str(c)]
    op18c_cols = [c for c in tec.columns if "OP_18c" in str(c)]
    ed1b_cols = [c for c in tec.columns if "ED_1b" in str(c)]
    ed2b_cols = [c for c in tec.columns if "ED_2b" in str(c)]

    klocey_meta = {
        "tec_shape": list(tec.shape),
        "hi_shape": list(hi.shape),
        "id_col": id_col,
        "year_col": year_col,
        "month_col": month_col,
        "op18b_cols": op18b_cols,
        "op22_cols": op22_cols,
        "op18c_cols": op18c_cols,
        "ed1b_cols": ed1b_cols,
        "ed2b_cols": ed2b_cols,
        "all_ed_cols": ed_cols,
        "n_releases": int(tec["release_ym"].nunique()),
        "releases": sorted(tec["release_ym"].unique().tolist()),
    }

    # Summarize every release in klocey
    rel_rows = []
    # Map release_ym -> Start/End dates for OP_18b and OP_22 from md_ed
    def lookup_dates(rel_ym: str, pattern: str):
        m = md_ed[(md_ed["release_ym"] == rel_ym) & (md_ed["Measure Name"].str.contains(pattern, case=False, regex=True))]
        if len(m) == 0:
            return "", ""
        return "; ".join(sorted(m["Start Date"].dropna().unique())), "; ".join(sorted(m["End Date"].dropna().unique()))

    # Determine primary score columns
    score_18b = [c for c in op18b_cols if "Score" in c]
    samp_18b = [c for c in op18b_cols if "Sample" in c]
    score_22 = [c for c in op22_cols if "Score" in c]
    samp_22 = [c for c in op22_cols if "Sample" in c]
    score_18c = [c for c in op18c_cols if "Score" in c]

    c18b = score_18b[0] if score_18b else (op18b_cols[0] if op18b_cols else None)
    c22 = score_22[0] if score_22 else (op22_cols[0] if op22_cols else None)
    s18b = samp_18b[0] if samp_18b else None
    s22 = samp_22[0] if samp_22 else None
    c18c = score_18c[0] if score_18c else (op18c_cols[0] if op18c_cols else None)

    for rel_ym, grp in tec.groupby("release_ym"):
        st18, en18 = lookup_dates(rel_ym, "OP_18b")
        st22, en22 = lookup_dates(rel_ym, "OP_22")
        v18 = pd.to_numeric(grp[c18b], errors="coerce") if c18b else pd.Series(dtype=float)
        v22 = pd.to_numeric(grp[c22], errors="coerce") if c22 else pd.Series(dtype=float)
        v18c = pd.to_numeric(grp[c18c], errors="coerce") if c18c else pd.Series(dtype=float)
        sv18 = pd.to_numeric(grp[s18b], errors="coerce") if s18b else pd.Series(dtype=float)
        sv22 = pd.to_numeric(grp[s22], errors="coerce") if s22 else pd.Series(dtype=float)

        rel_rows.append({
            "release_ym": rel_ym,
            "n_hospitals": int(grp["ccn"].nunique()),
            "op18b_start": st18,
            "op18b_end": en18,
            "op18b_n_valid": int(v18.notna().sum()),
            "op18b_mean": round(float(v18.mean()), 2) if v18.notna().any() else np.nan,
            "op18b_median": round(float(v18.median()), 2) if v18.notna().any() else np.nan,
            "op18b_sample_n": int(sv18.notna().sum()) if s18b else 0,
            "op22_start": st22,
            "op22_end": en22,
            "op22_n_valid": int(v22.notna().sum()),
            "op22_mean": round(float(v22.mean()), 3) if v22.notna().any() else np.nan,
            "op22_median": round(float(v22.median()), 3) if v22.notna().any() else np.nan,
            "op22_sample_n": int(sv22.notna().sum()) if s22 else 0,
            "op18c_n_valid": int(v18c.notna().sum()) if c18c else 0,
        })

    df_k = pd.DataFrame(rel_rows).sort_values("release_ym")
    df_k.to_csv(OUT_DIR / "klocey_releases_summary.csv", index=False)

    # Cross-check klocey vs raw CSVs on overlapping releases (2019-10, 2021-10)
    conc_rows = []
    for raw_vid, rel_ym, rel_path in [("2019_10", "2019-10", RAW_TEC_FILES[0][2]), ("2021_10", "2021-10", RAW_TEC_FILES[1][2])]:
        raw = pd.read_csv(WORKSPACE / rel_path, dtype=str, encoding="latin1")
        id_raw = "Facility ID" if "Facility ID" in raw.columns else "Provider ID"
        raw["ccn"] = raw[id_raw].str.strip().str.zfill(6)
        ksub = tec[tec["release_ym"] == rel_ym].copy()
        for mid, kcol in [("OP_18b", c18b), ("OP_22", c22)]:
            if kcol is None:
                continue
            rsub = raw[raw["Measure ID"].str.strip() == mid][["ccn", "Score"]].copy()
            rsub["raw_val"] = pd.to_numeric(rsub["Score"], errors="coerce")
            kpair = ksub[["ccn", kcol]].copy()
            kpair["klocey_val"] = pd.to_numeric(kpair[kcol], errors="coerce")
            m = rsub.merge(kpair, on="ccn", how="inner")
            both = m.dropna(subset=["raw_val", "klocey_val"])
            exact_match = int((both["raw_val"] == both["klocey_val"]).sum())
            max_abs_diff = float((both["raw_val"] - both["klocey_val"]).abs().max()) if len(both) else np.nan
            conc_rows.append({
                "release_ym": rel_ym,
                "measure_id": mid,
                "n_raw_valid": int(rsub["raw_val"].notna().sum()),
                "n_klocey_valid": int(kpair["klocey_val"].notna().sum()),
                "n_matched_both_valid": int(len(both)),
                "n_exact_match": exact_match,
                "pct_exact_match": round(100.0 * exact_match / len(both), 4) if len(both) else 0.0,
                "max_abs_diff": max_abs_diff,
            })
    pd.DataFrame(conc_rows).to_csv(OUT_DIR / "klocey_vs_raw_consistency.csv", index=False)

    return klocey_meta, df_k, pd.DataFrame(conc_rows)


def audit_reh_and_hgi():
    # Audit REH file (check if Rural Emergency Hospitals report OP_18b / OP_22 separately)
    reh_path = DATASETS_DIR / "cms_current" / "REH_Timely_and_Effective_Care-Hospital.csv"
    reh = pd.read_csv(reh_path, dtype=str, encoding="latin1")
    reh_summary = (
        reh.groupby(["Measure ID", "Measure Name", "Start Date", "End Date"], dropna=False)
        .agg(
            n_rows=("Score", "size"),
            n_numeric=("Score", lambda s: pd.to_numeric(s, errors="coerce").notna().sum()),
            n_hospitals=("Facility ID", "nunique"),
        )
        .reset_index()
    )
    reh_summary.to_csv(OUT_DIR / "reh_audit.csv", index=False)

    # Audit HGI snapshots
    hgi_files = [
        ("2019_10", "datasets/cms_archived/releases/Hospital_General_Information_2019_10.csv"),
        ("2021_10", "datasets/cms_archived/releases/Hospital_General_Information_2021_10.csv"),
        ("2023_11", "datasets/cms_archived/releases/Hospital_General_Information_2023_11.csv"),
        ("2024_07", "datasets/cms_archived/releases/Hospital_General_Information_2024_07.csv"),
        ("2024_10", "datasets/cms_archived/releases/Hospital_General_Information_2024_10.csv"),
        ("2026_10_current", "datasets/cms_current/Hospital_General_Information.csv"),
    ]
    hgi_rows = []
    for vid, rel in hgi_files:
        df = pd.read_csv(WORKSPACE / rel, dtype=str, encoding="latin1")
        id_c = "Facility ID" if "Facility ID" in df.columns else "Provider ID"
        em_c = [c for c in df.columns if "Emergency" in c][0]
        type_c = [c for c in df.columns if "Hospital Type" in c][0]
        own_c = [c for c in df.columns if "Ownership" in c][0]
        hgi_rows.append({
            "vintage_id": vid,
            "n_hospitals": int(df[id_c].str.strip().str.zfill(6).nunique()),
            "n_emergency_yes": int((df[em_c].str.strip().str.lower() == "yes").sum()),
            "n_acute_care": int(df[type_c].str.contains("Acute Care", case=False, na=False).sum()),
            "n_cah": int(df[type_c].str.contains("Critical Access", case=False, na=False).sum()),
            "n_reh": int(df[type_c].str.contains("Rural Emergency", case=False, na=False).sum()),
            "n_ownership_categories": int(df[own_c].nunique()),
        })
    pd.DataFrame(hgi_rows).to_csv(OUT_DIR / "hgi_snapshots_audit.csv", index=False)
    return reh_summary, pd.DataFrame(hgi_rows)


def main():
    print("=" * 80)
    print("FEASIBILITY AUDIT & DATA MANIFEST GENERATION")
    print("=" * 80)
    print(f"Python: {sys.version}")
    print(f"Platform: {platform.platform()}")
    print(f"Pandas: {pd.__version__}, NumPy: {np.__version__}")

    inv = inventory_all_files()
    print(f"Inventoried {len(inv)} data files.")

    raw_vint = audit_raw_csvs()
    print(f"Audited {len(RAW_TEC_FILES)} raw CMS CSV vintages.")

    klocey_meta, df_k, conc = audit_klocey_archive()
    print(f"Audited klocey archive: {klocey_meta['n_releases']} releases.")
    print("\nConcordance klocey vs raw CSVs:")
    print(conc.to_string(index=False))

    reh_sum, hgi_sum = audit_reh_and_hgi()
    print("\nREH measures:")
    print(reh_sum.to_string(index=False))
    print("\nHGI snapshots:")
    print(hgi_sum.to_string(index=False))

    summary = {
        "generated_utc": datetime.now(timezone.utc).isoformat(),
        "python_version": sys.version,
        "pandas_version": pd.__version__,
        "numpy_version": np.__version__,
        "n_files_inventoried": int(len(inv)),
        "klocey_meta": klocey_meta,
    }
    with open(OUT_DIR / "audit_summary.json", "w") as f:
        json.dump(summary, f, indent=2)

    print("\n[DONE] Audit outputs written to results/audit/")


if __name__ == "__main__":
    main()
