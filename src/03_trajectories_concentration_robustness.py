#!/usr/bin/env python3
"""
03_trajectories_concentration_robustness.py
Executes:
  - Direction D2: Multi-era hospital trajectory typology (pre-registered thresholds,
    threshold & period sensitivity, missing-data/exit bounds, unsupervised KMeans/GMM
    validation, Markov top-quintile/decile persistence & rank stability)
  - Direction D3: Structural & spatial concentration (Lorenz/Gini of LWBS & excess LWBS,
    subgroup concentration across EDV/RUCA/RUCC/Ownership/Hospital Type/Region/Division,
    multivariable state-clustered logistic regression, state concentration & permutation tests)
  - Alternative Explanations empirical tests (ED volume shifts, OP-18c psychiatric case-mix
    proxy, regression to the mean / Oldham's test, exit/waiver selection audit, triage decoupling)
  - Full Robustness Battery (balanced/unbalanced, excluding small denominators, excluding
    footnotes 2/3, winsorising 1/99 & 2.5/97.5, excluding COVID periods, excluding 2024 +1Q
    offset, stable hospital attributes, Acute vs CAH, and Leave-One-State-Out across all states)

Terminology guardrail: OP-18b is a throughput / length-of-ED-stay measure for discharged patients,
never a wait time.
"""

from __future__ import annotations

import json
import warnings
from pathlib import Path

import numpy as np
import pandas as pd
import statsmodels.api as sm
from linearmodels.panel import PanelOLS
from scipy import stats
from sklearn.cluster import KMeans
from sklearn.metrics import adjusted_rand_score, normalized_mutual_info_score, silhouette_score
from sklearn.mixture import GaussianMixture
from sklearn.preprocessing import StandardScaler

warnings.filterwarnings("ignore", category=FutureWarning)
warnings.filterwarnings("ignore", category=UserWarning)

SEED = 42
np.random.seed(SEED)

WORKSPACE = Path(".").resolve()
PANEL_PATH = WORKSPACE / "datasets" / "derived" / "panel_2014_2024.parquet"

OUT_D2 = WORKSPACE / "results" / "d2"
OUT_D3 = WORKSPACE / "results" / "d3"
OUT_ROB = WORKSPACE / "results" / "robustness"
for d in [OUT_D2, OUT_D3, OUT_ROB]:
    d.mkdir(parents=True, exist_ok=True)


def wilson_ci(k: int, n: int, z: float = 1.959964) -> tuple[float, float]:
    if n <= 0:
        return (np.nan, np.nan)
    p = k / n
    denom = 1.0 + z * z / n
    center = (p + z * z / (2.0 * n)) / denom
    half = (z * np.sqrt((p * (1.0 - p) + z * z / (4.0 * n)) / n)) / denom
    return (max(0.0, center - half), min(1.0, center + half))


def gini_coefficient(x: np.ndarray) -> float:
    arr = np.asarray(x, dtype=float)
    arr = arr[np.isfinite(arr) & (arr >= 0)]
    if len(arr) == 0 or arr.sum() == 0:
        return np.nan
    arr = np.sort(arr)
    n = len(arr)
    idx = np.arange(1, n + 1)
    return float((2.0 * np.sum(idx * arr)) / (n * np.sum(arr)) - (n + 1.0) / n)


def build_era_table(panel: pd.DataFrame, e0_years=(2018, 2019), e1_years=(2021, 2022), e2_years=(2023, 2024)) -> pd.DataFrame:
    paired = panel[panel["op18b"].notna() & panel["op22"].notna()].copy()

    def agg_era(years, suffix):
        sub = paired[paired["year"].isin(years)]
        g = sub.groupby("ccn").agg(
            op18b=("op18b", "mean"),
            op22=("op22", "mean"),
            op18b_sample=("op18b_sample", "mean"),
            op22_sample=("op22_sample", "mean"),
            op18c=("op18c", "mean"),
            lwbs_est=("lwbs_est_patients", "mean"),
            n_yrs=("year", "nunique"),
        )
        g.columns = [f"{c}_{suffix}" for c in g.columns]
        return g

    e0 = agg_era(e0_years, "e0")
    e1 = agg_era(e1_years, "e1")
    e2 = agg_era(e2_years, "e2")

    # Static hospital metadata from panel
    ctx_cols = [
        "ccn", "facility_name", "state", "census_region", "census_division",
        "hospital_type_group", "ownership_group", "edv_baseline",
        "ruca_tier", "primary_ruca", "rucc_metro", "rucc_2023",
        "emergency_services", "stable_attributes", "in_bal_11", "in_bal_9nc", "in_bal_6mod",
    ]
    ctx = panel.sort_values(["ccn", "year"]).groupby("ccn", as_index=False).last()[ctx_cols]

    # Also track EDV in e0 and e2 for volume-change alternative explanation
    edv_e0 = paired[paired["year"].isin(e0_years)].sort_values(["ccn", "year"]).groupby("ccn")["edv_tier"].last().rename("edv_e0")
    edv_e2 = paired[paired["year"].isin(e2_years)].sort_values(["ccn", "year"]).groupby("ccn")["edv_tier"].last().rename("edv_e2")

    df = ctx.merge(e0, on="ccn", how="left").merge(e1, on="ccn", how="left").merge(e2, on="ccn", how="left")
    df = df.merge(edv_e0, on="ccn", how="left").merge(edv_e2, on="ccn", how="left")

    df["d10_18b"] = df["op18b_e1"] - df["op18b_e0"]
    df["d20_18b"] = df["op18b_e2"] - df["op18b_e0"]
    df["d21_18b"] = df["op18b_e2"] - df["op18b_e1"]
    df["d10_22"] = df["op22_e1"] - df["op22_e0"]
    df["d20_22"] = df["op22_e2"] - df["op22_e0"]
    df["d21_22"] = df["op22_e2"] - df["op22_e1"]
    df["d20_18c"] = df["op18c_e2"] - df["op18c_e0"]
    df["pct_change_ed_vol"] = 100.0 * (df["op22_sample_e2"] - df["op22_sample_e0"]) / df["op22_sample_e0"]
    df["has_all_3_eras"] = df["op18b_e0"].notna() & df["op18b_e1"].notna() & df["op18b_e2"].notna()
    df["has_e0"] = df["op18b_e0"].notna()
    return df


def classify_trajectories(df: pd.DataFrame, t18: float = 15.0, t22: float = 1.0, relative_18_pct: float | None = None) -> pd.Series:
    """
    Pre-registered mutually exclusive 5-group trajectory classification on hospitals with all 3 eras:
      1. Persistent Joint Deterioration: d20_18b >= t18 AND d20_22 >= t22
      2. Disagreement: Throughput-Only Worsening: d20_18b >= t18 AND d20_22 < t22
      3. Disagreement: LWBS-Only Worsening: d20_22 >= t22 AND d20_18b < t18
      4. Surge & Recovery: Not in 1-3 (both below deterioration threshold at E2), AND surged at E1 (d10_18b >= t18 OR d10_22 >= t22)
      5. Stable / Improved: Not in 1-4 (neither surged at E1 nor deteriorated at E2)
    """
    if relative_18_pct is not None:
        w20_18 = (100.0 * df["d20_18b"] / df["op18b_e0"]) >= relative_18_pct
        w10_18 = (100.0 * df["d10_18b"] / df["op18b_e0"]) >= relative_18_pct
    else:
        w20_18 = df["d20_18b"] >= t18
        w10_18 = df["d10_18b"] >= t18

    w20_22 = df["d20_22"] >= t22
    w10_22 = df["d10_22"] >= t22

    out = pd.Series("Unclassified", index=df.index, dtype="object")
    valid = df["has_all_3_eras"].fillna(False)

    out[valid & w20_18 & w20_22] = "Persistent Joint Deterioration"
    out[valid & w20_18 & (~w20_22)] = "Disagreement: Throughput-Only"
    out[valid & (~w20_18) & w20_22] = "Disagreement: LWBS-Only"
    out[valid & (~w20_18) & (~w20_22) & (w10_18 | w10_22)] = "Surge & Recovery"
    out[valid & (~w20_18) & (~w20_22) & (~(w10_18 | w10_22))] = "Stable / Improved"
    return out


def run_d2_trajectories(panel: pd.DataFrame) -> pd.DataFrame:
    print("[1/4] Running Direction D2 trajectory classification, sensitivity, missing-data bounds, clustering & Markov persistence...")
    era = build_era_table(panel, e0_years=(2018, 2019), e1_years=(2021, 2022), e2_years=(2023, 2024))
    era["traj_primary"] = classify_trajectories(era, t18=15.0, t22=1.0)
    # Strict opposite-sign disagreement flags
    era["strict_opp_thru_up_lwbs_down"] = era["has_all_3_eras"] & (era["d20_18b"] >= 15.0) & (era["d20_22"] <= -1.0)
    era["strict_opp_lwbs_up_thru_down"] = era["has_all_3_eras"] & (era["d20_22"] >= 1.0) & (era["d20_18b"] <= -15.0)
    era["sustained_joint_e1_and_e2"] = era["has_all_3_eras"] & (era["d10_18b"] >= 15.0) & (era["d10_22"] >= 1.0) & (era["d20_18b"] >= 15.0) & (era["d20_22"] >= 1.0)
    era["strict_joint_surge_recovery"] = (era["traj_primary"] == "Surge & Recovery") & (era["d10_18b"] >= 15.0) & (era["d10_22"] >= 1.0)

    # Save classified hospital-level table to git-ignored derived dir for figure scripts
    era.to_parquet(WORKSPACE / "datasets" / "derived" / "hospital_trajectories.parquet", index=False)

    cls = era[era["has_all_3_eras"]].copy()
    n_cls = len(cls)

    # Primary typology summary with bootstrap 95% CIs
    rng = np.random.default_rng(SEED)
    groups = [
        "Persistent Joint Deterioration",
        "Disagreement: Throughput-Only",
        "Disagreement: LWBS-Only",
        "Surge & Recovery",
        "Stable / Improved",
    ]
    labels_arr = cls["traj_primary"].values
    n_boot = 1000
    boot_shares = {g: [] for g in groups}
    for _ in range(n_boot):
        draw = labels_arr[rng.integers(0, n_cls, size=n_cls)]
        for g in groups:
            boot_shares[g].append(100.0 * np.mean(draw == g))

    prim_rows = []
    for g in groups:
        sub = cls[cls["traj_primary"] == g]
        k = len(sub)
        lo_w, hi_w = wilson_ci(k, n_cls)
        prim_rows.append({
            "trajectory_group": g,
            "n_hospitals": k,
            "share_pct": round(100.0 * k / n_cls, 2),
            "boot_ci95_lo": round(float(np.percentile(boot_shares[g], 2.5)), 2),
            "boot_ci95_hi": round(float(np.percentile(boot_shares[g], 97.5)), 2),
            "wilson_ci95_lo": round(100.0 * lo_w, 2),
            "wilson_ci95_hi": round(100.0 * hi_w, 2),
            "mean_op18b_e0": round(float(sub["op18b_e0"].mean()), 1),
            "mean_op18b_e1": round(float(sub["op18b_e1"].mean()), 1),
            "mean_op18b_e2": round(float(sub["op18b_e2"].mean()), 1),
            "mean_d20_18b": round(float(sub["d20_18b"].mean()), 1),
            "mean_op22_e0": round(float(sub["op22_e0"].mean()), 2),
            "mean_op22_e1": round(float(sub["op22_e1"].mean()), 2),
            "mean_op22_e2": round(float(sub["op22_e2"].mean()), 2),
            "mean_d20_22": round(float(sub["d20_22"].mean()), 2),
            "median_ed_visits_e2": round(float(sub["op22_sample_e2"].median()), 0),
            "total_lwbs_visits_e2": round(float(sub["lwbs_est_e2"].sum()), 0),
        })
    prim_df = pd.DataFrame(prim_rows)
    prim_df.to_csv(OUT_D2 / "trajectory_groups_primary.csv", index=False)

    # Sub-typology diagnostics (strict opposite-sign, sustained joint, strict joint surge-recovery)
    sub_diag = pd.DataFrame([
        {"diagnostic": "Sustained Joint Deterioration (both worsened in E1 AND E2)", "n": int(cls["sustained_joint_e1_and_e2"].sum()), "pct_of_classified": round(100.0 * cls["sustained_joint_e1_and_e2"].mean(), 2)},
        {"diagnostic": "Late-Onset Joint Deterioration (not joint in E1, joint in E2)", "n": int(((cls["traj_primary"] == "Persistent Joint Deterioration") & (~cls["sustained_joint_e1_and_e2"])).sum()), "pct_of_classified": round(100.0 * ((cls["traj_primary"] == "Persistent Joint Deterioration") & (~cls["sustained_joint_e1_and_e2"])).mean(), 2)},
        {"diagnostic": "Strict Joint Surge & Full Recovery (both >= thresh at E1, both < thresh at E2)", "n": int(cls["strict_joint_surge_recovery"].sum()), "pct_of_classified": round(100.0 * cls["strict_joint_surge_recovery"].mean(), 2)},
        {"diagnostic": "Strict Opposite-Sign Disagreement: OP-18b >= +15m AND OP-22 <= -1.0pp", "n": int(cls["strict_opp_thru_up_lwbs_down"].sum()), "pct_of_classified": round(100.0 * cls["strict_opp_thru_up_lwbs_down"].mean(), 2)},
        {"diagnostic": "Strict Opposite-Sign Disagreement: OP-22 >= +1.0pp AND OP-18b <= -15m", "n": int(cls["strict_opp_lwbs_up_thru_down"].sum()), "pct_of_classified": round(100.0 * cls["strict_opp_lwbs_up_thru_down"].mean(), 2)},
        {"diagnostic": "Total Indicator Disagreement (Throughput-Only + LWBS-Only)", "n": int(cls["traj_primary"].isin(["Disagreement: Throughput-Only", "Disagreement: LWBS-Only"]).sum()), "pct_of_classified": round(100.0 * cls["traj_primary"].isin(["Disagreement: Throughput-Only", "Disagreement: LWBS-Only"]).mean(), 2)},
    ])
    sub_diag.to_csv(OUT_D2 / "trajectory_subdiagnostics.csv", index=False)

    # Sensitivity across thresholds & alternative baseline definitions
    sens_rows = []
    sd_18 = float(cls["d20_18b"].std())
    sd_22 = float(cls["d20_22"].std())

    specs = [
        ("Primary: >=+15m & >=+1.0pp (E0=2018-19)", era, 15.0, 1.0, None),
        ("Stricter: >=+25m & >=+2.0pp", era, 25.0, 2.0, None),
        ("Relaxed: >=+10m & >=+0.5pp", era, 10.0, 0.5, None),
        (f"Standardized: >=+0.5 SD (+{0.5*sd_18:.1f}m & +{0.5*sd_22:.2f}pp)", era, 0.5 * sd_18, 0.5 * sd_22, None),
        ("Relative: >=+10% OP-18b & >=+1.0pp OP-22", era, 15.0, 1.0, 10.0),
        ("Balanced 11-yr Cohort Only (Primary Thresh)", era[era["in_bal_11"]], 15.0, 1.0, None),
        ("Balanced 9-yr Non-COVID Cohort Only (Primary Thresh)", era[era["in_bal_9nc"]], 15.0, 1.0, None),
        ("Alt Baseline E0=2017-18 Waiver-Free (Primary Thresh)", build_era_table(panel, (2017, 2018), (2021, 2022), (2023, 2024)), 15.0, 1.0, None),
        ("Alt Baseline E0=2018 Single-Year (Primary Thresh)", build_era_table(panel, (2018,), (2021, 2022), (2023, 2024)), 15.0, 1.0, None),
        ("Alt Baseline E0=2019 Single-Year (Primary Thresh)", build_era_table(panel, (2019,), (2021, 2022), (2023, 2024)), 15.0, 1.0, None),
        ("Alt Post-Surge E2=2023 Only (Exact CY, no +1Q offset)", build_era_table(panel, (2018, 2019), (2021, 2022), (2023,)), 15.0, 1.0, None),
    ]
    for sname, df_s, t18, t22, rel18 in specs:
        lab = classify_trajectories(df_s, t18=t18, t22=t22, relative_18_pct=rel18)
        sub_s = lab[df_s["has_all_3_eras"]]
        n_s = len(sub_s)
        row = {"specification": sname, "n_classified": n_s}
        for g in groups:
            row[g] = round(100.0 * (sub_s == g).mean(), 2) if n_s else np.nan
        sens_rows.append(row)
    pd.DataFrame(sens_rows).to_csv(OUT_D2 / "trajectory_sensitivity.csv", index=False)

    # Missing-Data Sensitivity & Manski Bounds (all hospitals observed in E0)
    e0_all = era[era["has_e0"]].copy()
    n_e0_all = len(e0_all)
    # Check whether missing hospitals in E2 were still listed in CMS 2023/2024 files or completely exited
    ccns_listed_e2 = set(panel[panel["year"].isin([2023, 2024])]["ccn"].unique())
    e0_all["missing_status"] = "Classified (All 3 Eras)"
    miss_mask = ~e0_all["has_all_3_eras"]
    e0_all.loc[miss_mask & e0_all["ccn"].isin(ccns_listed_e2), "missing_status"] = "Unclassified: Listed in E2 but Suppressed/Missing"
    e0_all.loc[miss_mask & (~e0_all["ccn"].isin(ccns_listed_e2)), "missing_status"] = "Unclassified: Exited CMS TEC File by E2"

    n_unclass = int(miss_mask.sum())
    miss_bounds = []
    for g in groups:
        k_obs = int((e0_all["traj_primary"] == g).sum())
        miss_bounds.append({
            "trajectory_group": g,
            "n_observed_in_group": k_obs,
            "n_e0_cohort_total": n_e0_all,
            "n_unclassified_from_e0": n_unclass,
            "complete_case_share_pct": round(100.0 * k_obs / n_cls, 2),
            "manski_lower_bound_pct": round(100.0 * k_obs / n_e0_all, 2),
            "manski_upper_bound_pct": round(100.0 * (k_obs + n_unclass) / n_e0_all, 2),
        })
    pd.DataFrame(miss_bounds).to_csv(OUT_D2 / "trajectory_missing_data_bounds.csv", index=False)

    # Compare baseline profile of Classified vs Suppressed vs Exited
    miss_prof = (
        e0_all.groupby("missing_status")
        .agg(
            n_hospitals=("ccn", "size"),
            mean_op18b_e0=("op18b_e0", "mean"),
            mean_op22_e0=("op22_e0", "mean"),
            median_sample_e0=("op22_sample_e0", "median"),
            pct_cah=("hospital_type_group", lambda s: 100.0 * (s == "Critical Access").mean()),
            pct_rural_ruca7_10=("ruca_tier", lambda s: 100.0 * s.isin(["Small Town (RUCA 7-9)", "Isolated Rural (RUCA 10)"]).mean()),
            pct_for_profit=("ownership_group", lambda s: 100.0 * (s == "Proprietary / For-Profit").mean()),
            pct_low_edv=("edv_baseline", lambda s: 100.0 * (s == "low").mean()),
        )
        .reset_index()
    )
    miss_prof.to_csv(OUT_D2 / "missing_vs_classified_baseline_profile.csv", index=False)

    # Unsupervised Clustering Cross-Check (K-Means K=5 & GMM K=5 on change vectors)
    feats = ["d10_18b", "d20_18b", "d10_22", "d20_22"]
    X_std = StandardScaler().fit_transform(cls[feats].values)
    km = KMeans(n_clusters=5, random_state=SEED, n_init=25).fit(X_std)
    gmm = GaussianMixture(n_components=5, covariance_type="full", random_state=SEED, n_init=10).fit(X_std)
    gmm_lab = gmm.predict(X_std)

    ari_km = adjusted_rand_score(cls["traj_primary"], km.labels_)
    nmi_km = normalized_mutual_info_score(cls["traj_primary"], km.labels_)
    sil_km = silhouette_score(X_std, km.labels_)
    ari_gmm = adjusted_rand_score(cls["traj_primary"], gmm_lab)
    nmi_gmm = normalized_mutual_info_score(cls["traj_primary"], gmm_lab)

    cls_tmp = cls.copy()
    cls_tmp["km_cluster"] = km.labels_
    km_prof = (
        cls_tmp.groupby("km_cluster")
        .agg(
            n=("ccn", "size"),
            mean_d10_18b=("d10_18b", "mean"),
            mean_d20_18b=("d20_18b", "mean"),
            mean_d10_22=("d10_22", "mean"),
            mean_d20_22=("d20_22", "mean"),
            top_prereg_group=("traj_primary", lambda s: s.value_counts().index[0]),
            top_prereg_purity_pct=("traj_primary", lambda s: round(100.0 * s.value_counts().iloc[0] / len(s), 1)),
        )
        .reset_index()
    )
    km_prof["kmeans_ari_vs_prereg"] = round(ari_km, 4)
    km_prof["kmeans_nmi_vs_prereg"] = round(nmi_km, 4)
    km_prof["kmeans_silhouette"] = round(sil_km, 4)
    km_prof["gmm_ari_vs_prereg"] = round(ari_gmm, 4)
    km_prof["gmm_nmi_vs_prereg"] = round(nmi_gmm, 4)
    km_prof.to_csv(OUT_D2 / "unsupervised_clustering_validation.csv", index=False)

    # Markov Persistence & Rank Stability (Top Quintile & Top Decile across E0 -> E1 -> E2)
    markov_rows = []
    for m in ["op18b", "op22"]:
        for a, b, lab in [("e0", "e1", "Pre (E0) -> Surge (E1)"), ("e1", "e2", "Surge (E1) -> Post (E2)"), ("e0", "e2", "Pre (E0) -> Post (E2)")]:
            va, vb = cls[f"{m}_{a}"], cls[f"{m}_{b}"]
            rho, p_rho = stats.spearmanr(va, vb)
            r_p, _ = stats.pearsonr(va, vb)
            q80_a, q80_b = va.quantile(0.80), vb.quantile(0.80)
            q90_a, q90_b = va.quantile(0.90), vb.quantile(0.90)
            in_top20_a = va >= q80_a
            in_top20_b = vb >= q80_b
            in_top10_a = va >= q90_a
            in_top10_b = vb >= q90_b
            p_stay_q20 = float(in_top20_b[in_top20_a].mean())
            p_stay_q10 = float(in_top10_b[in_top10_a].mean())
            markov_rows.append({
                "measure": m,
                "transition": lab,
                "n_hospitals": n_cls,
                "spearman_rho": round(float(rho), 4),
                "pearson_r": round(float(r_p), 4),
                "p_value": float(p_rho),
                "top20_threshold_from": round(float(q80_a), 2),
                "top20_threshold_to": round(float(q80_b), 2),
                "prob_remain_top20_pct": round(100.0 * p_stay_q20, 2),
                "lift_over_random_top20": round(p_stay_q20 / 0.20, 2),
                "top10_threshold_from": round(float(q90_a), 2),
                "top10_threshold_to": round(float(q90_b), 2),
                "prob_remain_top10_pct": round(100.0 * p_stay_q10, 2),
                "lift_over_random_top10": round(p_stay_q10 / 0.10, 2),
            })
    pd.DataFrame(markov_rows).to_csv(OUT_D2 / "markov_persistence.csv", index=False)

    print("\n=== PRIMARY TRAJECTORY GROUPS (E0=2018-19 -> E1=2021-22 -> E2=2023-24) ===")
    print(prim_df[["trajectory_group", "n_hospitals", "share_pct", "boot_ci95_lo", "boot_ci95_hi", "mean_d20_18b", "mean_d20_22"]].to_string(index=False))
    print("\n=== MARKOV PERSISTENCE ===")
    print(pd.DataFrame(markov_rows)[["measure", "transition", "spearman_rho", "prob_remain_top20_pct", "prob_remain_top10_pct"]].to_string(index=False))
    return era


def run_d3_concentration(era: pd.DataFrame):
    print("\n[2/4] Running Direction D3 structural & spatial concentration, Lorenz/Gini, multivariable logit & permutation tests...")
    cls = era[era["has_all_3_eras"]].copy()
    cls["is_pjd"] = (cls["traj_primary"] == "Persistent Joint Deterioration").astype(int)
    cls["is_thru_only"] = (cls["traj_primary"] == "Disagreement: Throughput-Only").astype(int)
    cls["is_lwbs_only"] = (cls["traj_primary"] == "Disagreement: LWBS-Only").astype(int)
    cls["is_rec"] = (cls["traj_primary"] == "Surge & Recovery").astype(int)
    cls["is_stable"] = (cls["traj_primary"] == "Stable / Improved").astype(int)

    # 1. Lorenz / Gini Concentration
    cls["pos_d20_18b"] = np.maximum(0.0, cls["d20_18b"])
    cls["pos_d20_22"] = np.maximum(0.0, cls["d20_22"])
    cls["excess_lwbs_e2_vs_e0"] = np.maximum(0.0, cls["lwbs_est_e2"] - cls["lwbs_est_e0"])

    conc_rows = []
    for metric_name, col in [
        ("Post-Surge Annual Estimated LWBS Visits (E2)", "lwbs_est_e2"),
        ("Post-Surge Annual Total ED Visits Denominator (E2)", "op22_sample_e2"),
        ("Excess LWBS Visits Increase (max(0, E2 - E0))", "excess_lwbs_e2_vs_e0"),
        ("Positive OP-22 Deterioration (max(0, d20_22), pp)", "pos_d20_22"),
        ("Positive OP-18b Deterioration (max(0, d20_18b), min)", "pos_d20_18b"),
    ]:
        vals = cls[col].dropna().values
        vals_sorted = np.sort(vals)[::-1]
        tot = vals_sorted.sum()
        n = len(vals_sorted)
        top1 = 100.0 * vals_sorted[:max(1, int(0.01 * n))].sum() / tot
        top5 = 100.0 * vals_sorted[:max(1, int(0.05 * n))].sum() / tot
        top10 = 100.0 * vals_sorted[:max(1, int(0.10 * n))].sum() / tot
        top20 = 100.0 * vals_sorted[:max(1, int(0.20 * n))].sum() / tot
        g_val = gini_coefficient(vals)
        # Bootstrap 95% CI for Gini & top10
        rng = np.random.default_rng(SEED)
        b_g, b_t10 = [], []
        for _ in range(500):
            d = vals[rng.integers(0, n, size=n)]
            b_g.append(gini_coefficient(d))
            ds = np.sort(d)[::-1]
            b_t10.append(100.0 * ds[:max(1, int(0.10 * n))].sum() / ds.sum())
        conc_rows.append({
            "metric": metric_name,
            "n_hospitals": n,
            "total_sum": round(float(tot), 1),
            "gini": round(g_val, 4),
            "gini_ci95_lo": round(float(np.percentile(b_g, 2.5)), 4),
            "gini_ci95_hi": round(float(np.percentile(b_g, 97.5)), 4),
            "top1_pct_share": round(top1, 2),
            "top5_pct_share": round(top5, 2),
            "top10_pct_share": round(top10, 2),
            "top10_ci95_lo": round(float(np.percentile(b_t10, 2.5)), 2),
            "top10_ci95_hi": round(float(np.percentile(b_t10, 97.5)), 2),
            "top20_pct_share": round(top20, 2),
        })
    pd.DataFrame(conc_rows).to_csv(OUT_D3 / "concentration_lorenz_gini.csv", index=False)

    # Save exact Lorenz curve coordinates (101 decile/percentile points) for plotting
    lorenz_pts = []
    for label, col in [
        ("lwbs_e2", "lwbs_est_e2"),
        ("ed_visits_e2", "op22_sample_e2"),
        ("excess_lwbs", "excess_lwbs_e2_vs_e0"),
        ("pos_d20_22", "pos_d20_22"),
        ("pos_d20_18b", "pos_d20_18b"),
    ]:
        v = np.sort(cls[col].dropna().values)
        cum_y = np.concatenate([[0.0], np.cumsum(v) / v.sum()])
        cum_x = np.linspace(0.0, 1.0, len(cum_y))
        grid_x = np.linspace(0.0, 1.0, 101)
        grid_y = np.interp(grid_x, cum_x, cum_y)
        for gx, gy in zip(grid_x, grid_y):
            lorenz_pts.append({"metric": label, "cum_hosp_share": round(float(gx), 4), "cum_value_share": round(float(gy), 4)})
    pd.DataFrame(lorenz_pts).to_csv(OUT_D3 / "lorenz_curve_points.csv", index=False)

    # 2. Subgroup Concentration Table with Wilson CIs, Risk Ratios, and Chi-Square Tests
    sub_dims = [
        ("edv_baseline", ["low", "medium", "high", "very high"], "low"),
        ("ruca_tier", ["Isolated Rural (RUCA 10)", "Small Town (RUCA 7-9)", "Micropolitan / Large Town (RUCA 4-6)", "Urban Core (RUCA 1-3)"], "Isolated Rural (RUCA 10)"),
        ("rucc_metro", ["Non-Metro (RUCC 4-9)", "Metro (RUCC 1-3)"], "Non-Metro (RUCC 4-9)"),
        ("ownership_group", ["Voluntary Non-Profit", "Proprietary / For-Profit", "Government / Public"], "Voluntary Non-Profit"),
        ("hospital_type_group", ["Critical Access", "Acute Care"], "Critical Access"),
        ("census_region", ["Midwest", "South", "West", "Northeast"], "Midwest"),
        ("census_division", ["West North Central", "East North Central", "West South Central", "East South Central", "South Atlantic", "Mountain", "Pacific", "Middle Atlantic", "New England"], "West North Central"),
    ]
    sub_rows = []
    for dim, order, ref in sub_dims:
        sub_dim = cls[cls[dim].isin(order)].copy()
        ct = pd.crosstab(sub_dim[dim], sub_dim["traj_primary"])
        chi2, p_chi2, _, _ = stats.chi2_contingency(ct)
        ref_pjd = float(sub_dim.loc[sub_dim[dim] == ref, "is_pjd"].mean())

        for val in order:
            g = sub_dim[sub_dim[dim] == val]
            n = len(g)
            if n == 0:
                continue
            k_pjd = int(g["is_pjd"].sum())
            lo, hi = wilson_ci(k_pjd, n)
            k_thru = int(g["is_thru_only"].sum())
            k_lwbs = int(g["is_lwbs_only"].sum())
            k_rec = int(g["is_rec"].sum())
            k_st = int(g["is_stable"].sum())
            rr = (k_pjd / n) / ref_pjd if ref_pjd > 0 else np.nan
            sub_rows.append({
                "dimension": dim,
                "subgroup": val,
                "n_hospitals": n,
                "pjd_n": k_pjd,
                "pjd_pct": round(100.0 * k_pjd / n, 2),
                "pjd_ci95_lo": round(100.0 * lo, 2),
                "pjd_ci95_hi": round(100.0 * hi, 2),
                "pjd_rr_vs_ref": round(rr, 2) if np.isfinite(rr) else np.nan,
                "thru_only_pct": round(100.0 * k_thru / n, 2),
                "lwbs_only_pct": round(100.0 * k_lwbs / n, 2),
                "surge_recovery_pct": round(100.0 * k_rec / n, 2),
                "stable_improved_pct": round(100.0 * k_st / n, 2),
                "mean_d20_18b": round(float(g["d20_18b"].mean()), 1),
                "se_d20_18b": round(float(g["d20_18b"].std(ddof=1) / np.sqrt(n)), 2),
                "mean_d20_22": round(float(g["d20_22"].mean()), 2),
                "se_d20_22": round(float(g["d20_22"].std(ddof=1) / np.sqrt(n)), 3),
                "dim_chi2": round(float(chi2), 2),
                "dim_chi2_p": float(p_chi2),
            })
    sub_df = pd.DataFrame(sub_rows)
    sub_df.to_csv(OUT_D3 / "subgroup_trajectory_concentration.csv", index=False)

    # 3. Multivariable Logistic Regression (State-Clustered SEs) predicting PJD and Throughput-Only Disagreement
    mlog = cls[
        cls["edv_baseline"].isin(["low", "medium", "high", "very high"])
        & cls["ruca_tier"].isin(["Urban Core (RUCA 1-3)", "Micropolitan / Large Town (RUCA 4-6)", "Small Town (RUCA 7-9)", "Isolated Rural (RUCA 10)"])
        & cls["ownership_group"].isin(["Voluntary Non-Profit", "Proprietary / For-Profit", "Government / Public"])
        & cls["hospital_type_group"].isin(["Acute Care", "Critical Access"])
        & cls["census_region"].isin(["Northeast", "Midwest", "South", "West"])
    ].copy()

    mlog["edv_cat"] = pd.Categorical(mlog["edv_baseline"], categories=["low", "medium", "high", "very high"])
    mlog["ruca_cat"] = pd.Categorical(mlog["ruca_tier"], categories=["Isolated Rural (RUCA 10)", "Small Town (RUCA 7-9)", "Micropolitan / Large Town (RUCA 4-6)", "Urban Core (RUCA 1-3)"])
    mlog["own_cat"] = pd.Categorical(mlog["ownership_group"], categories=["Voluntary Non-Profit", "Proprietary / For-Profit", "Government / Public"])
    mlog["ht_cat"] = pd.Categorical(mlog["hospital_type_group"], categories=["Critical Access", "Acute Care"])
    mlog["reg_cat"] = pd.Categorical(mlog["census_region"], categories=["Midwest", "South", "West", "Northeast"])
    mlog["op18b_e0_10m"] = mlog["op18b_e0"] / 10.0

    X_cat = pd.get_dummies(mlog[["edv_cat", "ruca_cat", "own_cat", "ht_cat", "reg_cat"]], drop_first=True, dtype=float)
    X_cat["op18b_e0_10m"] = mlog["op18b_e0_10m"].values
    X_cat["op22_e0"] = mlog["op22_e0"].values
    X_cat = sm.add_constant(X_cat)

    or_rows = []
    for outcome_name, y_col in [
        ("Persistent Joint Deterioration", "is_pjd"),
        ("Disagreement: Throughput-Only", "is_thru_only"),
        ("Disagreement: LWBS-Only", "is_lwbs_only"),
        ("Surge & Recovery", "is_rec"),
    ]:
        mod = sm.Logit(mlog[y_col].values, X_cat).fit(disp=False, cov_type="cluster", cov_kwds={"groups": mlog["state"].values})
        for term in X_cat.columns:
            if term == "const":
                continue
            b, se, pv = float(mod.params[term]), float(mod.bse[term]), float(mod.pvalues[term])
            or_rows.append({
                "outcome": outcome_name,
                "n_obs": int(mod.nobs),
                "pseudo_r2": round(float(mod.prsquared), 4),
                "term": term,
                "log_odds": round(b, 4),
                "se_state_cluster": round(se, 4),
                "odds_ratio": round(float(np.exp(b)), 3),
                "or_ci95_lo": round(float(np.exp(b - 1.96 * se)), 3),
                "or_ci95_hi": round(float(np.exp(b + 1.96 * se)), 3),
                "p_value": pv,
            })
    pd.DataFrame(or_rows).to_csv(OUT_D3 / "multivariable_deterioration_or.csv", index=False)

    # 4. State-Level Concentration Table & Spatial Permutation Test (B=2000)
    st_rows = []
    for st, g in cls.groupby("state"):
        n = len(g)
        k_pjd = int(g["is_pjd"].sum())
        lo, hi = wilson_ci(k_pjd, n)
        st_rows.append({
            "state": st,
            "census_region": g["census_region"].iloc[0],
            "n_hospitals": n,
            "pjd_n": k_pjd,
            "pjd_pct": round(100.0 * k_pjd / n, 2),
            "pjd_ci95_lo": round(100.0 * lo, 2),
            "pjd_ci95_hi": round(100.0 * hi, 2),
            "thru_only_pct": round(100.0 * g["is_thru_only"].mean(), 2),
            "lwbs_only_pct": round(100.0 * g["is_lwbs_only"].mean(), 2),
            "surge_rec_pct": round(100.0 * g["is_rec"].mean(), 2),
            "stable_pct": round(100.0 * g["is_stable"].mean(), 2),
            "mean_op18b_e0": round(float(g["op18b_e0"].mean()), 1),
            "mean_op18b_e2": round(float(g["op18b_e2"].mean()), 1),
            "mean_d20_18b": round(float(g["d20_18b"].mean()), 1),
            "mean_op22_e0": round(float(g["op22_e0"].mean()), 2),
            "mean_op22_e2": round(float(g["op22_e2"].mean()), 2),
            "mean_d20_22": round(float(g["d20_22"].mean()), 2),
            "total_lwbs_e2": round(float(g["lwbs_est_e2"].sum()), 0),
        })
    st_df = pd.DataFrame(st_rows).sort_values("pjd_pct", ascending=False)
    st_df.to_csv(OUT_D3 / "state_concentration.csv", index=False)

    # Permutation test for non-uniform spatial clustering across states (B=2000)
    rng = np.random.default_rng(SEED + 55)
    st_valid = cls[cls["state"].isin(st_df[st_df["n_hospitals"] >= 10]["state"])].copy()
    state_codes = pd.Categorical(st_valid["state"]).codes
    n_st = int(state_codes.max() + 1)
    counts_st = np.bincount(state_codes)

    def between_state_f_stat(y_vec, codes):
        grand = y_vec.mean()
        sums = np.bincount(codes, weights=y_vec, minlength=n_st)
        means = sums / counts_st
        ss_between = float(np.sum(counts_st * (means - grand) ** 2))
        ss_within = float(np.sum((y_vec - means[codes]) ** 2))
        return (ss_between / (n_st - 1)) / (ss_within / (len(y_vec) - n_st))

    perm_results = {}
    for label, col in [("pjd_indicator", "is_pjd"), ("d20_18b", "d20_18b"), ("d20_22", "d20_22")]:
        y_v = st_valid[col].values.astype(float)
        obs_f = between_state_f_stat(y_v, state_codes)
        null_f = np.empty(2000)
        for b in range(2000):
            perm_codes = rng.permutation(state_codes)
            null_f[b] = between_state_f_stat(y_v, perm_codes)
        p_perm = float((np.sum(null_f >= obs_f) + 1) / (len(null_f) + 1))
        # Also compute between-state R^2 (eta^2)
        grand = y_v.mean()
        means = np.bincount(state_codes, weights=y_v, minlength=n_st) / counts_st
        eta2 = float(np.sum(counts_st * (means - grand) ** 2) / np.sum((y_v - grand) ** 2))
        perm_results[label] = {
            "n_hospitals": int(len(y_v)),
            "n_states_ge10": n_st,
            "observed_f_stat": round(obs_f, 3),
            "null_f_mean": round(float(null_f.mean()), 3),
            "null_f_p99": round(float(np.percentile(null_f, 99)), 3),
            "eta_squared_state_share": round(eta2, 4),
            "permutation_p_value": p_perm,
        }
    with open(OUT_D3 / "spatial_permutation_test.json", "w") as f:
        json.dump(perm_results, f, indent=2)

    print("\n=== LORENZ / GINI CONCENTRATION ===")
    print(pd.DataFrame(conc_rows)[["metric", "gini", "top10_pct_share", "top20_pct_share"]].to_string(index=False))
    print("\n=== TOP 10 STATES (n>=15) BY PERSISTENT JOINT DETERIORATION ===")
    print(st_df[st_df["n_hospitals"] >= 15].head(10)[["state", "n_hospitals", "pjd_pct", "pjd_ci95_lo", "pjd_ci95_hi", "mean_d20_18b", "mean_d20_22"]].to_string(index=False))
    print("\n=== BOTTOM 10 STATES (n>=15) BY PERSISTENT JOINT DETERIORATION ===")
    print(st_df[st_df["n_hospitals"] >= 15].tail(10)[["state", "n_hospitals", "pjd_pct", "pjd_ci95_lo", "pjd_ci95_hi", "mean_d20_18b", "mean_d20_22"]].to_string(index=False))


def run_alternative_explanations(panel: pd.DataFrame, era: pd.DataFrame):
    print("\n[3/4] Testing alternative explanations (ED volume shifts, OP-18c psychiatric case-mix, RTM/Oldham, waiver/exit selection, triage decoupling)...")
    cls = era[era["has_all_3_eras"]].copy()
    cls["is_pjd"] = (cls["traj_primary"] == "Persistent Joint Deterioration").astype(int)
    alt_rows = []

    # 1. ED Volume Change (E0 -> E2)
    cls["vol_change_cat"] = pd.cut(
        cls["pct_change_ed_vol"],
        bins=[-np.inf, -10.0, 10.0, np.inf],
        labels=["Volume Decreased (<-10%)", "Volume Stable (-10% to +10%)", "Volume Increased (>+10%)"],
    )
    for cat, g in cls.groupby("vol_change_cat", observed=False):
        n = len(g)
        k = int(g["is_pjd"].sum())
        lo, hi = wilson_ci(k, n)
        alt_rows.append({
            "alternative_explanation": "ED Volume Change (OP-22 Sample E0->E2)",
            "group_or_test": str(cat),
            "n_hospitals": n,
            "metric_1_name": "PJD % (95% CI)",
            "metric_1_val": f"{100.0*k/n:.1f}% ({100*lo:.1f}-{100*hi:.1f}%)",
            "metric_2_name": "Mean d20_18b (min)",
            "metric_2_val": f"{g['d20_18b'].mean():.1f}",
            "metric_3_name": "Mean d20_22 (pp)",
            "metric_3_val": f"{g['d20_22'].mean():.2f}",
        })

    # EDV tier shift (e0 -> e2)
    tier_ord = {"low": 1, "medium": 2, "high": 3, "very high": 4}
    cls["edv_diff"] = cls["edv_e2"].map(tier_ord) - cls["edv_e0"].map(tier_ord)
    cls["edv_shift"] = np.where(cls["edv_diff"] > 0, "EDV Tier Upgraded", np.where(cls["edv_diff"] < 0, "EDV Tier Downgraded", "EDV Tier Unchanged"))
    for cat, g in cls.dropna(subset=["edv_diff"]).groupby("edv_shift"):
        n = len(g)
        k = int(g["is_pjd"].sum())
        lo, hi = wilson_ci(k, n)
        alt_rows.append({
            "alternative_explanation": "CMS EDV Tier Shift (E0->E2)",
            "group_or_test": str(cat),
            "n_hospitals": n,
            "metric_1_name": "PJD % (95% CI)",
            "metric_1_val": f"{100.0*k/n:.1f}% ({100*lo:.1f}-{100*hi:.1f}%)",
            "metric_2_name": "Mean d20_18b (min)",
            "metric_2_val": f"{g['d20_18b'].mean():.1f}",
            "metric_3_name": "Mean d20_22 (pp)",
            "metric_3_val": f"{g['d20_22'].mean():.2f}",
        })

    # 2. Psychiatric Case-Mix Proxy (OP-18c) in TWFE
    p_18c = panel.dropna(subset=["op18b", "op22", "op18c"]).copy().set_index(["ccn", "year"])
    m_base_c = PanelOLS(p_18c["op22"], p_18c[["op18b"]], entity_effects=True, time_effects=True).fit(cov_type="clustered", cluster_entity=True)
    m_ctrl_c = PanelOLS(p_18c["op22"], p_18c[["op18b", "op18c"]], entity_effects=True, time_effects=True).fit(cov_type="clustered", cluster_entity=True)
    alt_rows.append({
        "alternative_explanation": "Psychiatric Case-Mix Proxy (OP-18c Control in TWFE)",
        "group_or_test": "Same OP-18c-reporting sample: Without vs With OP-18c",
        "n_hospitals": int(m_ctrl_c.entity_info.total),
        "metric_1_name": "Beta OP-18b (no OP-18c) /10m",
        "metric_1_val": f"{m_base_c.params['op18b']*10:.4f}",
        "metric_2_name": "Beta OP-18b (+OP-18c) /10m",
        "metric_2_val": f"{m_ctrl_c.params['op18b']*10:.4f}",
        "metric_3_name": "Beta OP-18c /10m (p)",
        "metric_3_val": f"{m_ctrl_c.params['op18c']*10:.4f} (p={m_ctrl_c.pvalues['op18c']:.2e})",
    })

    # 3. Regression to the Mean (RTM) & Oldham's Test
    for m, dcol in [("op18b", "d20_18b"), ("op22", "d20_22")]:
        r_bl, p_bl = stats.pearsonr(cls[f"{m}_e0"], cls[dcol])
        avg_val = 0.5 * (cls[f"{m}_e0"] + cls[f"{m}_e2"])
        r_old, p_old = stats.pearsonr(avg_val, cls[dcol])
        alt_rows.append({
            "alternative_explanation": "Regression to the Mean (RTM) vs True Divergence",
            "group_or_test": f"{m.upper()}: corr(E0, d20) vs Oldham corr(mean(E0,E2), d20)",
            "n_hospitals": len(cls),
            "metric_1_name": "corr(E0, d20)",
            "metric_1_val": f"{r_bl:.3f} (p={p_bl:.2e})",
            "metric_2_name": "Oldham corr(avg, d20)",
            "metric_2_val": f"{r_old:.3f} (p={p_old:.2e})",
            "metric_3_name": "SD(E0) -> SD(E2)",
            "metric_3_val": f"{cls[f'{m}_e0'].std():.2f} -> {cls[f'{m}_e2'].std():.2f}",
        })

    # 4. 2019 COVID ECE Waiver Selection Audit
    y18 = panel[(panel["year"] == 2018) & panel["op18b"].notna() & panel["op22"].notna()].copy()
    y19_reporters = set(panel[(panel["year"] == 2019) & panel["op22"].notna()]["ccn"])
    y18["reported_2019_op22"] = y18["ccn"].isin(y19_reporters)
    for flag, lab in [(True, "Reported CY 2019 OP-22"), (False, "Waived/Missing CY 2019 OP-22")]:
        g = y18[y18["reported_2019_op22"] == flag]
        alt_rows.append({
            "alternative_explanation": "COVID-19 2019 OP-22 Waiver Selection (vs CY 2018 baseline)",
            "group_or_test": lab,
            "n_hospitals": len(g),
            "metric_1_name": "CY 2018 OP-18b mean (min)",
            "metric_1_val": f"{g['op18b'].mean():.1f}",
            "metric_2_name": "CY 2018 OP-22 mean (%)",
            "metric_2_val": f"{g['op22'].mean():.2f}",
            "metric_3_name": "% Critical Access / % Low EDV",
            "metric_3_val": f"{100*(g['hospital_type_group']=='Critical Access').mean():.1f}% / {100*(g['edv_baseline']=='low').mean():.1f}%",
        })

    # 5. Triage / Front-End Decoupling Signature (Throughput-Only vs PJD baseline & ownership/EDV profile)
    for gname in ["Disagreement: Throughput-Only", "Persistent Joint Deterioration", "Disagreement: LWBS-Only"]:
        g = cls[cls["traj_primary"] == gname]
        alt_rows.append({
            "alternative_explanation": "Triage/MSE Decoupling Profile (Disagreement vs Joint)",
            "group_or_test": gname,
            "n_hospitals": len(g),
            "metric_1_name": "Baseline E0 OP-18b / OP-22",
            "metric_1_val": f"{g['op18b_e0'].mean():.1f}m / {g['op22_e0'].mean():.2f}%",
            "metric_2_name": "% For-Profit / % Non-Profit",
            "metric_2_val": f"{100*(g['ownership_group']=='Proprietary / For-Profit').mean():.1f}% / {100*(g['ownership_group']=='Voluntary Non-Profit').mean():.1f}%",
            "metric_3_name": "% High+VHigh EDV",
            "metric_3_val": f"{100*g['edv_baseline'].isin(['high', 'very high']).mean():.1f}%",
        })

    alt_df = pd.DataFrame(alt_rows)
    alt_df.to_csv(OUT_ROB / "alternative_explanations.csv", index=False)
    print(alt_df[["alternative_explanation", "group_or_test", "n_hospitals", "metric_1_val", "metric_2_val"]].to_string(index=False))


def run_twfe_slope(df: pd.DataFrame, x_col="op18b", y_col="op22") -> dict:
    sub = df.dropna(subset=[x_col, y_col]).copy().set_index(["ccn", "year"])
    res = PanelOLS(sub[y_col], sub[[x_col]], entity_effects=True, time_effects=True).fit(cov_type="clustered", cluster_entity=True)
    b, se = float(res.params[x_col]), float(res.std_errors[x_col])
    return {
        "n_obs": int(res.nobs),
        "n_hospitals": int(res.entity_info.total),
        "beta_per_10min": round(b * 10.0, 4),
        "ci95_lo": round((b - 1.96 * se) * 10.0, 4),
        "ci95_hi": round((b + 1.96 * se) * 10.0, 4),
        "t_stat": round(float(res.tstats[x_col]), 2),
        "p_value": float(res.pvalues[x_col]),
        "r2_within": round(float(res.rsquared_within), 4),
    }


def winsorise_by_year(df: pd.DataFrame, lo_q: float, hi_q: float) -> pd.DataFrame:
    out = df.copy()
    for col in ["op18b", "op22"]:
        lo = out.groupby("year")[col].transform(lambda s: s.quantile(lo_q))
        hi = out.groupby("year")[col].transform(lambda s: s.quantile(hi_q))
        out[col] = out[col].clip(lower=lo, upper=hi)
    return out


def run_robustness_battery(panel: pd.DataFrame, era: pd.DataFrame):
    print("\n[4/4] Running full robustness battery & Leave-One-State-Out (LOSO)...")
    paired = panel[panel["op18b"].notna() & panel["op22"].notna()].copy()
    non_covid_yrs = [2014, 2015, 2016, 2017, 2018, 2021, 2022, 2023, 2024]

    rob_specs = [
        ("1. Primary Unbalanced Panel (11 non-overlapping periods, 2014-2024)", paired),
        ("2. Strict 11-Year Balanced Panel (2014-2024)", paired[paired["in_bal_11"]]),
        ("3. 9-Year Non-COVID-Waiver Balanced Panel (2014-18, 2021-24)", paired[paired["in_bal_9nc"] & paired["year"].isin(non_covid_yrs)]),
        ("4. Exclude Small Denominators (OP-18b Sample>=100 & OP-22 Sample>=5,000)", paired[(paired["op18b_sample"] >= 100) & (paired["op22_sample"] >= 5000)]),
        ("5. Exclude Low-Volume EDs (EDV != low)", paired[paired["edv_baseline"].isin(["medium", "high", "very high"])]),
        ("6. Exclude Footnote-2 (Sample) & Footnote-3 (Shorter Period) Records", paired[~(paired["op18b_fn"].str.contains(r"\b[23]\b", regex=True, na=False) | paired["op22_fn"].str.contains(r"\b[23]\b", regex=True, na=False))]),
        ("7. Winsorised at 1st / 99th Percentiles (by year)", winsorise_by_year(paired, 0.01, 0.99)),
        ("8. Winsorised at 2.5th / 97.5th Percentiles (by year)", winsorise_by_year(paired, 0.025, 0.975)),
        ("9. Exclude CY 2020 Only (H2-2020 ECE series break)", paired[paired["year"] != 2020]),
        ("10. Exclude COVID-Disrupted Years (drop 2019 & 2020)", paired[paired["year"].isin(non_covid_yrs)]),
        ("11. Pre-COVID Era Only (CY 2014-2018)", paired[paired["year"].isin([2014, 2015, 2016, 2017, 2018])]),
        ("12. Post-COVID Era Only (CY 2021-2024)", paired[paired["year"].isin([2021, 2022, 2023, 2024])]),
        ("13. Exact Calendar Years Only (drop 2024 +1Q OP-18b offset; CY 2014-2023)", paired[paired["year"] <= 2023]),
        ("14. Stable Hospital Attributes Only (no state/ownership/type changes)", paired[paired["stable_attributes"]]),
        ("15. Acute Care Hospitals Only", paired[paired["hospital_type_group"] == "Acute Care"]),
        ("16. Critical Access Hospitals Only", paired[paired["hospital_type_group"] == "Critical Access"]),
    ]

    rob_rows = []
    for name, sub in rob_specs:
        r = run_twfe_slope(sub)
        r["specification"] = name
        rob_rows.append(r)

    # Leave-One-State-Out (LOSO) across all states/territories with >= 5 hospitals
    cls = era[era["has_all_3_eras"]].copy()
    states_list = sorted(paired["state"].dropna().unique().tolist())
    loso_rows = []
    for st in states_list:
        if st == "Unknown":
            continue
        sub_p = paired[paired["state"] != st]
        r_st = run_twfe_slope(sub_p)
        sub_c = cls[cls["state"] != st]
        pjd_pct = round(100.0 * (sub_c["traj_primary"] == "Persistent Joint Deterioration").mean(), 2)
        loso_rows.append({
            "omitted_state": st,
            "n_hospitals_omitted": int(paired[paired["state"] == st]["ccn"].nunique()),
            "twfe_beta_per_10min": r_st["beta_per_10min"],
            "twfe_ci95_lo": r_st["ci95_lo"],
            "twfe_ci95_hi": r_st["ci95_hi"],
            "pjd_share_pct": pjd_pct,
        })
    loso_df = pd.DataFrame(loso_rows)
    loso_df.to_csv(OUT_ROB / "leave_one_state_out.csv", index=False)

    # Add LOSO range summary row to main robustness table
    rob_rows.append({
        "specification": f"17. Leave-One-State-Out Range (across {len(loso_df)} states/territories)",
        "n_obs": int(len(paired)),
        "n_hospitals": int(paired["ccn"].nunique()),
        "beta_per_10min": round(float(loso_df["twfe_beta_per_10min"].mean()), 4),
        "ci95_lo": float(loso_df["twfe_beta_per_10min"].min()),
        "ci95_hi": float(loso_df["twfe_beta_per_10min"].max()),
        "t_stat": np.nan,
        "p_value": np.nan,
        "r2_within": np.nan,
    })

    rob_df = pd.DataFrame(rob_rows)[["specification", "n_obs", "n_hospitals", "beta_per_10min", "ci95_lo", "ci95_hi", "t_stat", "p_value", "r2_within"]]
    rob_df.to_csv(OUT_ROB / "robustness_twfe_battery.csv", index=False)

    print("\n=== ROBUSTNESS BATTERY (TWFE BETA PER +10 MIN OP-18b) ===")
    print(rob_df[["specification", "n_hospitals", "beta_per_10min", "ci95_lo", "ci95_hi", "t_stat"]].to_string(index=False))
    print(f"\nLOSO PJD share range: {loso_df['pjd_share_pct'].min():.2f}% to {loso_df['pjd_share_pct'].max():.2f}%")


def main():
    panel = pd.read_parquet(PANEL_PATH)
    era = run_d2_trajectories(panel)
    run_d3_concentration(era)
    run_alternative_explanations(panel, era)
    run_robustness_battery(panel, era)
    print("\n[DONE] D2 trajectories, D3 concentration, alternative explanations, and full robustness battery complete.")


if __name__ == "__main__":
    main()
