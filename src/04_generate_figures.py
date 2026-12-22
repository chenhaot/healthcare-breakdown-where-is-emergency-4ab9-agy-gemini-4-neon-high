#!/usr/bin/env python3
"""
04_generate_figures.py
Generates 6 publication-ready scientific figures following the fixed style guidelines:
  - Structured JSON specs saved to figures/data/fig0X_*.json
  - Okabe-Ito colorblind-safe palette + grayscale-safe line styles/markers/hatches
  - Full 4-sided box frames (#222222, lw=1.2), subtle dashed gridlines behind data
  - Large readable sans-serif typography, no in-figure titles (captions explain figures)
  - Dual export: vector PDF (fonttype 42) + 300 DPI PNG in figures/

Terminology guardrail: OP-18b is always labeled as a discharged ED throughput /
arrival-to-departure time measure (minutes), never a wait time.
"""

from __future__ import annotations

import json
from pathlib import Path

import matplotlib as mpl
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

WORKSPACE = Path(".").resolve()
RES = WORKSPACE / "results"
FIG_DIR = WORKSPACE / "figures"
DATA_DIR = FIG_DIR / "data"
FIG_DIR.mkdir(parents=True, exist_ok=True)
DATA_DIR.mkdir(parents=True, exist_ok=True)

# Okabe-Ito colorblind-safe palette
OI = {
    "blue": "#0072B2",
    "vermilion": "#D55E00",
    "green": "#009E73",
    "purple": "#CC79A7",
    "amber": "#E69F00",
    "sky": "#56B4E9",
    "dark": "#4D4D4D",
    "black": "#111111",
}


def configure_style():
    mpl.rcParams.update({
        "font.family": "sans-serif",
        "font.sans-serif": ["Helvetica Neue", "Helvetica", "Arial", "DejaVu Sans"],
        "font.size": 14,
        "axes.labelsize": 16,
        "axes.titlesize": 16,
        "xtick.labelsize": 13.5,
        "ytick.labelsize": 13.5,
        "legend.fontsize": 13,
        "axes.edgecolor": "#222222",
        "axes.linewidth": 1.2,
        "axes.facecolor": "white",
        "figure.facecolor": "white",
        "text.color": "#111111",
        "axes.labelcolor": "#111111",
        "xtick.color": "#111111",
        "ytick.color": "#111111",
        "pdf.fonttype": 42,
        "ps.fonttype": 42,
    })


def style_axes(ax, grid_axis="both"):
    for spine in ["top", "right", "bottom", "left"]:
        ax.spines[spine].set_visible(True)
        ax.spines[spine].set_color("#222222")
        ax.spines[spine].set_linewidth(1.2)
    ax.set_axisbelow(True)
    ax.grid(True, axis=grid_axis, linestyle="--", linewidth=0.7, alpha=0.35, color="#999999")


def save_fig(fig, stem: str):
    fig.savefig(FIG_DIR / f"{stem}.pdf", bbox_inches="tight", pad_inches=0.08)
    fig.savefig(FIG_DIR / f"{stem}.png", dpi=300, bbox_inches="tight", pad_inches=0.08)
    plt.close(fig)
    print(f"  Saved figures/{stem}.pdf and .png")


def dump_json(obj: dict, stem: str):
    with open(DATA_DIR / f"{stem}.json", "w") as f:
        json.dump(obj, f, indent=2)


# ---------------------------------------------------------------------------
# Figure 1: National Trends — Balanced vs Unbalanced Panels (OP-18b & OP-22)
# ---------------------------------------------------------------------------
def make_fig01():
    nat = pd.read_csv(RES / "trends" / "national_trends_balanced_vs_unbalanced.csv")
    u_all = nat[nat["panel"] == "unbalanced_all_reporters"].sort_values("year")
    b11 = nat[nat["panel"] == "balanced_11yr"].sort_values("year")
    b9 = nat[nat["panel"] == "balanced_9yr_noncovid"].sort_values("year")
    u25 = nat[nat["panel"] == "unbalanced_all_reporters_2025_op18b_only"]

    spec = {
        "_source": "results/trends/national_trends_balanced_vs_unbalanced.csv",
        "panel_a_op18b": {
            "unbalanced_mean": {"x": u_all["year"].tolist(), "y": u_all["op18b_mean"].tolist(), "lo": u_all["op18b_mean_ci_lo"].tolist(), "hi": u_all["op18b_mean_ci_hi"].tolist()},
            "balanced_11yr_mean": {"x": b11["year"].tolist(), "y": b11["op18b_mean"].tolist(), "lo": b11["op18b_mean_ci_lo"].tolist(), "hi": b11["op18b_mean_ci_hi"].tolist()},
            "balanced_9yr_wmean": {"x": b9["year"].tolist(), "y": b9["op18b_wmean"].tolist(), "lo": b9["op18b_wmean_ci_lo"].tolist(), "hi": b9["op18b_wmean_ci_hi"].tolist()},
            "cy2025_standalone": {"x": u25["year"].tolist(), "y": u25["op18b_mean"].tolist(), "lo": u25["op18b_mean_ci_lo"].tolist(), "hi": u25["op18b_mean_ci_hi"].tolist()},
        },
        "panel_b_op22": {
            "unbalanced_mean": {"x": u_all["year"].tolist(), "y": u_all["op22_mean"].tolist(), "lo": u_all["op22_mean_ci_lo"].tolist(), "hi": u_all["op22_mean_ci_hi"].tolist()},
            "balanced_11yr_mean": {"x": b11["year"].tolist(), "y": b11["op22_mean"].tolist(), "lo": b11["op22_mean_ci_lo"].tolist(), "hi": b11["op22_mean_ci_hi"].tolist()},
            "balanced_9yr_wmean": {"x": b9["year"].tolist(), "y": b9["op22_wmean"].tolist(), "lo": b9["op22_wmean_ci_lo"].tolist(), "hi": b9["op22_wmean_ci_hi"].tolist()},
        },
    }
    dump_json(spec, "fig01_national_trends")

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14.0, 5.4))
    plt.subplots_adjust(wspace=0.22, top=0.82)

    # Panel A: OP-18b
    pa = spec["panel_a_op18b"]
    ax1.axvspan(2019.5, 2020.5, color="#CCCCCC", alpha=0.35, zorder=0, label="COVID-19 ECE break (H2 2020 / 2019 waiver)")
    for key, label, col, ls, mk in [
        ("balanced_11yr_mean", "Strict 11-yr balanced (n=1,961)", OI["blue"], "-", "o"),
        ("unbalanced_mean", "Unbalanced all reporters (n=3,334–4,081)", OI["vermilion"], "--", "s"),
    ]:
        d = pa[key]
        ax1.plot(d["x"], d["y"], color=col, linestyle=ls, marker=mk, linewidth=2.5, markersize=8.5,
                 markeredgecolor="white", markeredgewidth=0.9, label=label, zorder=3)
        ax1.fill_between(d["x"], d["lo"], d["hi"], color=col, alpha=0.20, linewidth=0, zorder=2)

    # Plot 9-yr non-COVID sample-weighted balanced series split cleanly into 2014-2018 & 2021-2024 (no bridge across excluded years)
    d9 = pa["balanced_9yr_wmean"]
    for seg_idx, (x_s, y_s, lo_s, hi_s) in enumerate([
        (d9["x"][:5], d9["y"][:5], d9["lo"][:5], d9["hi"][:5]),
        (d9["x"][5:], d9["y"][5:], d9["lo"][5:], d9["hi"][5:]),
    ]):
        lbl = "9-yr non-COVID balanced, weighted (n=2,588)" if seg_idx == 0 else None
        ax1.plot(x_s, y_s, color=OI["green"], linestyle="-.", marker="^", linewidth=2.5, markersize=8.5,
                 markeredgecolor="white", markeredgewidth=0.9, label=lbl, zorder=3)
        ax1.fill_between(x_s, lo_s, hi_s, color=OI["green"], alpha=0.20, linewidth=0, zorder=2)

    # Standalone CY 2025 OP-18b point
    c25 = pa["cy2025_standalone"]
    ax1.errorbar(c25["x"], c25["y"],
                 yerr=[[c25["y"][0] - c25["lo"][0]], [c25["hi"][0] - c25["y"][0]]],
                 fmt="D", color=OI["dark"], markersize=8.5, markeredgecolor="white", markeredgewidth=0.9,
                 capsize=4, elinewidth=1.4, label="CY 2025 OP-18b standalone (n=4,077)", zorder=4)

    style_axes(ax1, "both")
    ax1.set_xlabel("Measurement Calendar Year")
    ax1.set_ylabel("OP-18b Discharged ED Throughput (min)")
    ax1.set_xticks(range(2014, 2026, 2))
    ax1.set_xlim(2013.6, 2025.5)
    ax1.set_ylim(134, 196)
    ax1.text(0.02, 0.96, "(a)", transform=ax1.transAxes, fontsize=16, fontweight="bold", va="top")

    # Panel B: OP-22
    pb = spec["panel_b_op22"]
    ax2.axvspan(2018.6, 2020.4, color="#CCCCCC", alpha=0.35, zorder=0)
    for key, col, ls, mk in [
        ("balanced_11yr_mean", OI["blue"], "-", "o"),
        ("unbalanced_mean", OI["vermilion"], "--", "s"),
    ]:
        d = pb[key]
        ax2.plot(d["x"], d["y"], color=col, linestyle=ls, marker=mk, linewidth=2.5, markersize=8.5,
                 markeredgecolor="white", markeredgewidth=0.9, zorder=3)
        ax2.fill_between(d["x"], d["lo"], d["hi"], color=col, alpha=0.20, linewidth=0, zorder=2)

    d9b = pb["balanced_9yr_wmean"]
    for x_s, y_s, lo_s, hi_s in [
        (d9b["x"][:5], d9b["y"][:5], d9b["lo"][:5], d9b["hi"][:5]),
        (d9b["x"][5:], d9b["y"][5:], d9b["lo"][5:], d9b["hi"][5:]),
    ]:
        ax2.plot(x_s, y_s, color=OI["green"], linestyle="-.", marker="^", linewidth=2.5, markersize=8.5,
                 markeredgecolor="white", markeredgewidth=0.9, zorder=3)
        ax2.fill_between(x_s, lo_s, hi_s, color=OI["green"], alpha=0.20, linewidth=0, zorder=2)

    style_axes(ax2, "both")
    ax2.set_xlabel("Measurement Calendar Year")
    ax2.set_ylabel("OP-22 Left Without Being Seen (%)")
    ax2.set_xticks(range(2014, 2025, 2))
    ax2.set_xlim(2013.6, 2024.5)
    ax2.set_ylim(1.15, 3.55)
    ax2.text(0.02, 0.96, "(b)", transform=ax2.transAxes, fontsize=16, fontweight="bold", va="top")

    # Single shared legend cleanly above both panels (zero data overlap)
    handles, labels = ax1.get_legend_handles_labels()
    fig.legend(handles, labels, loc="upper center", bbox_to_anchor=(0.5, 1.02), ncol=3,
               frameon=True, facecolor="white", edgecolor="#CCCCCC", framealpha=0.96, fontsize=11.5)

    save_fig(fig, "fig01_national_trends_balanced_vs_unbalanced")


# ---------------------------------------------------------------------------
# Figure 2: Variance Decomposition & Nonlinear Crowding-Threshold Spline TWFE
# ---------------------------------------------------------------------------
def make_fig02():
    vd = pd.read_csv(RES / "d1" / "variance_decomposition.csv")
    sp = pd.read_csv(RES / "d1" / "nonlinear_spline_twfe.csv")
    cm = pd.read_csv(RES / "d1" / "comovement_models.csv")

    vd_sub = vd[vd["panel"].isin(["unbalanced_paired_11yr", "balanced_9yr_noncovid"])].copy()
    spec = {
        "_source": ["results/d1/variance_decomposition.csv", "results/d1/nonlinear_spline_twfe.csv"],
        "variance_decomposition": vd_sub.to_dict(orient="records"),
        "spline_twfe": sp.to_dict(orient="records"),
        "linear_twfe_unbal": float(cm[(cm["panel"] == "unbalanced_paired_11yr") & (cm["model"].str.contains("Unweighted"))]["beta_per_10min"].iloc[0]),
        "linear_twfe_bal9": float(cm[(cm["panel"] == "balanced_9yr_noncovid") & (cm["model"].str.contains("Unweighted"))]["beta_per_10min"].iloc[0]),
    }
    dump_json(spec, "fig02_variance_and_nonlinear")

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13.8, 5.1))
    plt.subplots_adjust(wspace=0.27)

    # Panel A: Stacked Horizontal Bar Chart (Mixed-Effects Variance Shares)
    labels_y = [
        "OP-18b\n(Unbalanced)",
        "OP-18b\n(Balanced 9-yr)",
        "OP-22\n(Unbalanced)",
        "OP-22\n(Balanced 9-yr)",
    ]
    rows_ord = [
        vd_sub[(vd_sub["measure"] == "op18b") & (vd_sub["panel"] == "unbalanced_paired_11yr")].iloc[0],
        vd_sub[(vd_sub["measure"] == "op18b") & (vd_sub["panel"] == "balanced_9yr_noncovid")].iloc[0],
        vd_sub[(vd_sub["measure"] == "op22") & (vd_sub["panel"] == "unbalanced_paired_11yr")].iloc[0],
        vd_sub[(vd_sub["measure"] == "op22") & (vd_sub["panel"] == "balanced_9yr_noncovid")].iloc[0],
    ]
    c_state = np.array([r["ml_state_icc"] * 100 for r in rows_ord])
    c_hosp = np.array([r["ml_hospital_within_state_share"] * 100 for r in rows_ord])
    c_per = np.array([r["ml_period_fe_share"] * 100 for r in rows_ord])
    c_res = np.array([r["ml_within_residual_share"] * 100 for r in rows_ord])

    y_pos = np.arange(len(labels_y))
    h = 0.56
    b1 = ax1.barh(y_pos, c_state, height=h, color=OI["blue"], edgecolor="#222222", linewidth=1.1, hatch="///", label="State (between-state)")
    b2 = ax1.barh(y_pos, c_hosp, left=c_state, height=h, color=OI["sky"], edgecolor="#222222", linewidth=1.1, hatch="", label="Hospital (within-state)")
    b3 = ax1.barh(y_pos, c_per, left=c_state + c_hosp, height=h, color=OI["amber"], edgecolor="#222222", linewidth=1.1, hatch="xxx", label="Common period (year FE)")
    b4 = ax1.barh(y_pos, c_res, left=c_state + c_hosp + c_per, height=h, color=OI["vermilion"], edgecolor="#222222", linewidth=1.1, hatch="...", label="Within-hospital residual")

    for i in range(len(labels_y)):
        if c_state[i] >= 8:
            ax1.text(c_state[i] / 2, y_pos[i], f"{c_state[i]:.0f}%", ha="center", va="center", color="white", fontweight="bold", fontsize=12.5)
        ax1.text(c_state[i] + c_hosp[i] / 2, y_pos[i], f"{c_hosp[i]:.0f}%", ha="center", va="center", color="#111111", fontweight="bold", fontsize=12.5)
        ax1.text(c_state[i] + c_hosp[i] + c_per[i] + c_res[i] / 2, y_pos[i], f"{c_res[i]:.0f}%", ha="center", va="center", color="white", fontweight="bold", fontsize=12.5)

    style_axes(ax1, "x")
    ax1.set_yticks(y_pos)
    ax1.set_yticklabels(labels_y)
    ax1.invert_yaxis()
    ax1.set_xlim(0, 100)
    ax1.set_xlabel("Share of Total Variance (%)")
    ax1.text(-0.16, 1.06, "(a)", transform=ax1.transAxes, fontsize=16, fontweight="bold", va="bottom")
    ax1.legend(loc="lower center", bbox_to_anchor=(0.50, 1.04), ncol=2, frameon=True, facecolor="white", edgecolor="#CCCCCC", fontsize=11.0)

    # Panel B: Piecewise Spline TWFE Slope across OP-18b Throughput Regimes
    bins = ["< 120 min", "120-150 min", "150-180 min", "180-210 min", ">= 210 min"]
    x_idx = np.arange(len(bins))
    sp_u = sp[sp["panel"] == "unbalanced_paired_11yr"].set_index("op18b_bin").loc[bins]
    sp_b = sp[sp["panel"] == "balanced_9yr_noncovid"].set_index("op18b_bin").loc[bins]

    ax2.axhline(spec["linear_twfe_unbal"], color=OI["dark"], linestyle=":", linewidth=1.8, label=f"Linear TWFE avg ({spec['linear_twfe_unbal']:.2f} pp/10m)")
    ax2.errorbar(x_idx - 0.12, sp_u["slope_per_10min"],
                 yerr=[sp_u["slope_per_10min"] - sp_u["ci95_lo_per_10min"], sp_u["ci95_hi_per_10min"] - sp_u["slope_per_10min"]],
                 color=OI["blue"], linestyle="-", marker="o", linewidth=2.4, markersize=9,
                 markeredgecolor="white", markeredgewidth=0.9, capsize=4, elinewidth=1.4, label="Unbalanced 11-yr TWFE (95% CI)")
    ax2.errorbar(x_idx + 0.12, sp_b["slope_per_10min"],
                 yerr=[sp_b["slope_per_10min"] - sp_b["ci95_lo_per_10min"], sp_b["ci95_hi_per_10min"] - sp_b["slope_per_10min"]],
                 color=OI["vermilion"], linestyle="--", marker="s", linewidth=2.4, markersize=8.5,
                 markeredgecolor="white", markeredgewidth=0.9, capsize=4, elinewidth=1.4, label="Balanced 9-yr TWFE (95% CI)")

    style_axes(ax2, "both")
    ax2.set_xticks(x_idx)
    ax2.set_xticklabels(["<120", "120–150", "150–180", "180–210", "≥210"])
    ax2.set_xlabel("OP-18b Discharged ED Throughput Regime (min)")
    ax2.set_ylabel("Within-Hospital Slope (pp OP-22 per +10 min)")
    ax2.set_ylim(0.02, 0.44)
    ax2.text(0.03, 0.96, "(b)", transform=ax2.transAxes, fontsize=16, fontweight="bold", va="top")
    ax2.legend(loc="lower center", bbox_to_anchor=(0.50, 1.04), ncol=1, frameon=True, facecolor="white", edgecolor="#CCCCCC", fontsize=11.0)

    save_fig(fig, "fig02_variance_decomp_and_nonlinear_slope")


# ---------------------------------------------------------------------------
# Figure 3: Joint Trajectory 2D Change Space & Threshold Sensitivity
# ---------------------------------------------------------------------------
def make_fig03():
    era = pd.read_parquet(WORKSPACE / "datasets" / "derived" / "hospital_trajectories.parquet")
    cls = era[era["has_all_3_eras"]].copy()
    prim = pd.read_csv(RES / "d2" / "trajectory_groups_primary.csv")
    sens = pd.read_csv(RES / "d2" / "trajectory_sensitivity.csv")

    groups_order = [
        "Persistent Joint Deterioration",
        "Disagreement: Throughput-Only",
        "Disagreement: LWBS-Only",
        "Surge & Recovery",
        "Stable / Improved",
    ]
    g_style = {
        "Persistent Joint Deterioration": (OI["vermilion"], "o", "///"),
        "Disagreement: Throughput-Only": (OI["amber"], "^", "\\\\\\"),
        "Disagreement: LWBS-Only": (OI["purple"], "D", "xxx"),
        "Surge & Recovery": (OI["green"], "s", "..."),
        "Stable / Improved": (OI["blue"], "v", ""),
    }

    # Save exact JSON summary (points clipped only for visualization bounds noted in caption)
    spec = {
        "_source": ["datasets/derived/hospital_trajectories.parquet", "results/d2/trajectory_groups_primary.csv", "results/d2/trajectory_sensitivity.csv"],
        "n_classified": int(len(cls)),
        "primary_summary": prim.to_dict(orient="records"),
        "sensitivity": sens.to_dict(orient="records"),
        "scatter_points": {
            g: {
                "d20_18b": cls.loc[cls["traj_primary"] == g, "d20_18b"].round(2).tolist(),
                "d20_22": cls.loc[cls["traj_primary"] == g, "d20_22"].round(2).tolist(),
            }
            for g in groups_order
        },
    }
    dump_json(spec, "fig03_trajectory_typology")

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(15.0, 5.8), gridspec_kw={"width_ratios": [1.05, 1.0]})
    plt.subplots_adjust(wspace=0.44, top=0.80)

    # Panel A: 2D Change Scatter (E0 -> E2)
    for g in ["Stable / Improved", "Surge & Recovery", "Disagreement: Throughput-Only", "Disagreement: LWBS-Only", "Persistent Joint Deterioration"]:
        col, mk, _ = g_style[g]
        d = spec["scatter_points"][g]
        x = np.clip(d["d20_18b"], -75, 115)
        y = np.clip(d["d20_22"], -5.5, 9.5)
        ax1.scatter(x, y, c=col, marker=mk, s=24, alpha=0.52, edgecolors="none", rasterized=True)

    ax1.axvline(15.0, color="#111111", linestyle="--", linewidth=1.6, zorder=5)
    ax1.axhline(1.0, color="#111111", linestyle="--", linewidth=1.6, zorder=5)
    ax1.axvline(0.0, color="#888888", linestyle=":", linewidth=1.0, zorder=2)
    ax1.axhline(0.0, color="#888888", linestyle=":", linewidth=1.0, zorder=2)

    style_axes(ax1, "both")
    ax1.set_xlim(-78, 118)
    ax1.set_ylim(-5.8, 9.8)
    ax1.set_xlabel("Change in OP-18b Throughput, E₀→E₂ (min)")
    ax1.set_ylabel("Change in OP-22 LWBS, E₀→E₂ (pp)")
    ax1.text(0.02, 0.96, "(a)", transform=ax1.transAxes, fontsize=16, fontweight="bold", va="top")

    # Panel B: Sensitivity Stacked Bar Chart across Threshold & Baseline Specs
    keep_idx = [0, 1, 2, 3, 6, 7]
    sens_sub = sens.iloc[keep_idx].copy()
    short_specs = [
        "Primary\n(≥+15m, ≥+1pp)",
        "Stricter\n(≥+25m, ≥+2pp)",
        "Relaxed\n(≥+10m, ≥+0.5pp)",
        "Standardized\n(≥+0.5 SD)",
        "Balanced 9-yr\n(Primary)",
        "Waiver-Free E₀\n(2017–18)",
    ]
    y_pos = np.arange(len(short_specs))
    left = np.zeros(len(short_specs))
    for g in groups_order:
        col, _, hatch = g_style[g]
        vals = sens_sub[g].values
        sh = prim.loc[prim["trajectory_group"] == g, "share_pct"].iloc[0]
        ax2.barh(y_pos, vals, left=left, height=0.60, color=col, edgecolor="#222222", linewidth=1.0, hatch=hatch,
                 label=g.replace("Disagreement: ", "Disagree: ") + f" ({sh:.1f}%)")
        for i, v in enumerate(vals):
            if v >= 11:
                txt_col = "white" if g in {"Persistent Joint Deterioration", "Stable / Improved", "Surge & Recovery"} else "#111111"
                ax2.text(left[i] + v / 2, y_pos[i], f"{v:.0f}%", ha="center", va="center", color=txt_col, fontsize=11.5, fontweight="bold")
        left += vals

    style_axes(ax2, "x")
    ax2.set_yticks(y_pos)
    ax2.set_yticklabels(short_specs, fontsize=11.5)
    ax2.invert_yaxis()
    ax2.set_xlim(0, 100)
    ax2.set_xlabel("Share of Classified Hospitals (%)")
    ax2.text(-0.22, 1.02, "(b)", transform=ax2.transAxes, fontsize=16, fontweight="bold", va="bottom")

    handles, labels = ax2.get_legend_handles_labels()
    fig.legend(handles, labels, loc="upper center", bbox_to_anchor=(0.50, 1.00), ncol=3,
               frameon=True, facecolor="white", edgecolor="#CCCCCC", framealpha=0.96, fontsize=11.5)

    save_fig(fig, "fig03_trajectory_typology_scatter_and_shares")


# ---------------------------------------------------------------------------
# Figure 4: Structural & Community Subgroup Concentration Forest Plot
# ---------------------------------------------------------------------------
def make_fig04():
    sub = pd.read_csv(RES / "d3" / "subgroup_trajectory_concentration.csv")
    prim = pd.read_csv(RES / "d2" / "trajectory_groups_primary.csv")
    nat_pjd = float(prim.loc[prim["trajectory_group"] == "Persistent Joint Deterioration", "share_pct"].iloc[0])
    nat_thru = float(prim.loc[prim["trajectory_group"] == "Disagreement: Throughput-Only", "share_pct"].iloc[0])

    keep_dims = ["edv_baseline", "ruca_tier", "ownership_group", "hospital_type_group", "census_region"]
    sub_f = sub[sub["dimension"].isin(keep_dims)].copy()

    pretty_map = {
        "low": "EDV: Low (<20k visits)",
        "medium": "EDV: Medium (20k–40k)",
        "high": "EDV: High (40k–60k)",
        "very high": "EDV: Very High (≥60k)",
        "Isolated Rural (RUCA 10)": "RUCA: Isolated Rural (10)",
        "Small Town (RUCA 7-9)": "RUCA: Small Town (7–9)",
        "Micropolitan / Large Town (RUCA 4-6)": "RUCA: Micropolitan (4–6)",
        "Urban Core (RUCA 1-3)": "RUCA: Urban Core (1–3)",
        "Voluntary Non-Profit": "Own: Voluntary Non-Profit",
        "Proprietary / For-Profit": "Own: For-Profit / Proprietary",
        "Government / Public": "Own: Government / Public",
        "Critical Access": "Type: Critical Access (CAH)",
        "Acute Care": "Type: Acute Care Hospital",
        "Midwest": "Region: Midwest",
        "South": "Region: South",
        "West": "Region: West",
        "Northeast": "Region: Northeast",
    }
    sub_f["label"] = sub_f["subgroup"].map(pretty_map).fillna(sub_f["subgroup"])

    spec = {
        "_source": "results/d3/subgroup_trajectory_concentration.csv",
        "national_pjd_pct": nat_pjd,
        "national_thru_only_pct": nat_thru,
        "rows": sub_f[["dimension", "subgroup", "label", "n_hospitals", "pjd_pct", "pjd_ci95_lo", "pjd_ci95_hi", "thru_only_pct", "surge_recovery_pct", "stable_improved_pct"]].to_dict(orient="records"),
    }
    dump_json(spec, "fig04_subgroup_concentration")

    fig, ax = plt.subplots(figsize=(10.5, 7.8))
    rows = spec["rows"]
    y_coords = []
    curr_y = 0.0
    prev_dim = None
    sep_ys = []
    for r in rows:
        if prev_dim is not None and r["dimension"] != prev_dim:
            sep_ys.append(curr_y - 0.15)
            curr_y += 0.65
        y_coords.append(curr_y)
        curr_y += 1.0
        prev_dim = r["dimension"]

    y_arr = np.array(y_coords)
    pjd = np.array([r["pjd_pct"] for r in rows])
    lo = np.array([r["pjd_ci95_lo"] for r in rows])
    hi = np.array([r["pjd_ci95_hi"] for r in rows])
    thru = np.array([r["thru_only_pct"] for r in rows])
    labels = [f"{r['label']} (n={r['n_hospitals']:,})" for r in rows]

    for sy in sep_ys:
        ax.axhline(sy, color="#CCCCCC", linestyle="-", linewidth=0.9, zorder=1)

    ax.axvline(nat_pjd, color=OI["vermilion"], linestyle="--", linewidth=1.6, alpha=0.85, label=f"National Persistent Joint Det. ({nat_pjd:.1f}%)")
    ax.axvline(nat_thru, color=OI["blue"], linestyle=":", linewidth=1.6, alpha=0.85, label=f"National Throughput-Only Disagree ({nat_thru:.1f}%)")

    ax.errorbar(pjd, y_arr - 0.13, xerr=[pjd - lo, hi - pjd], fmt="o", color=OI["vermilion"],
                markersize=8.5, markeredgecolor="white", markeredgewidth=0.8, capsize=3.5, elinewidth=1.6,
                label="Persistent Joint Deterioration % (95% Wilson CI)", zorder=4)
    ax.scatter(thru, y_arr + 0.17, color=OI["blue"], marker="^", s=65, edgecolors="white", linewidths=0.7,
               label="Disagreement: Throughput-Only %", zorder=4)

    style_axes(ax, "x")
    ax.set_yticks(y_arr)
    ax.set_yticklabels(labels, fontsize=12.5)
    ax.invert_yaxis()
    ax.set_xlim(0, 52)
    ax.set_xlabel("Share of Hospitals in Trajectory Group (%)")
    ax.legend(loc="lower center", bbox_to_anchor=(0.50, 1.01), ncol=2, frameon=True, facecolor="white", edgecolor="#CCCCCC", framealpha=0.96, fontsize=11.5)

    save_fig(fig, "fig04_subgroup_concentration_forest")


# ---------------------------------------------------------------------------
# Figure 5: Lorenz Concentration Curves & State-Level Concentration
# ---------------------------------------------------------------------------
def make_fig05():
    lor = pd.read_csv(RES / "d3" / "lorenz_curve_points.csv")
    gini = pd.read_csv(RES / "d3" / "concentration_lorenz_gini.csv")
    st = pd.read_csv(RES / "d3" / "state_concentration.csv")
    with open(RES / "d3" / "spatial_permutation_test.json") as f:
        perm = json.load(f)

    st15 = st[st["n_hospitals"] >= 15].sort_values("pjd_pct", ascending=False).copy()
    top12 = st15.head(12)
    bot8 = st15.tail(8)
    st_show = pd.concat([top12, bot8], ignore_index=True)

    spec = {
        "_source": ["results/d3/lorenz_curve_points.csv", "results/d3/concentration_lorenz_gini.csv", "results/d3/state_concentration.csv"],
        "gini_table": gini.to_dict(orient="records"),
        "lorenz": {m: lor[lor["metric"] == m][["cum_hosp_share", "cum_value_share"]].to_dict(orient="list") for m in lor["metric"].unique()},
        "states_top12_bot8": st_show.to_dict(orient="records"),
        "permutation_test": perm,
    }
    dump_json(spec, "fig05_lorenz_and_states")

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14.4, 6.0), gridspec_kw={"width_ratios": [1.0, 1.08]})
    plt.subplots_adjust(wspace=0.34)

    # Panel A: Lorenz Curves
    ax1.plot([0, 100], [0, 100], color=OI["dark"], linestyle=":", linewidth=1.6, label="Perfect equality (Gini = 0.00)")
    curve_defs = [
        ("excess_lwbs", "Excess LWBS increase E₂−E₀", OI["vermilion"], "-", "Excess LWBS"),
        ("lwbs_e2", "Post-surge LWBS visits (E₂)", OI["blue"], "--", "Post-Surge Annual Estimated LWBS"),
        ("pos_d20_22", "Positive ΔOP-22 (pp)", OI["purple"], "-.", "Positive OP-22"),
        ("ed_visits_e2", "Total ED visits denominator (E₂)", OI["green"], "-", "Total ED Visits"),
    ]
    for key, short_name, col, ls, match_str in curve_defs:
        pts = spec["lorenz"][key]
        g_row = gini[gini["metric"].str.contains(match_str, regex=False)].iloc[0]
        lbl = f"{short_name}\n(Gini={g_row['gini']:.2f}, Top 10%={g_row['top10_pct_share']:.0f}%)"
        ax1.plot(np.array(pts["cum_hosp_share"]) * 100, np.array(pts["cum_value_share"]) * 100,
                 color=col, linestyle=ls, linewidth=2.6, label=lbl)

    style_axes(ax1, "both")
    ax1.set_xlim(0, 100)
    ax1.set_ylim(0, 100)
    ax1.set_xlabel("Cumulative Share of Hospitals (%)")
    ax1.set_ylabel("Cumulative Share of Metric (%)")
    ax1.text(0.02, 0.97, "(a)", transform=ax1.transAxes, fontsize=16, fontweight="bold", va="top")
    ax1.legend(loc="upper left", bbox_to_anchor=(0.01, 0.90), frameon=True, facecolor="white", edgecolor="#CCCCCC", framealpha=0.94, fontsize=10.5)

    # Panel B: Top 12 & Bottom 8 States (n >= 15)
    y_st = np.arange(len(st_show), dtype=float)
    y_st = np.where(y_st >= 12, y_st + 1.3, y_st)
    pjd = st_show["pjd_pct"].values
    lo = st_show["pjd_ci95_lo"].values
    hi = st_show["pjd_ci95_hi"].values
    cols = [OI["vermilion"] if i < 12 else OI["blue"] for i in range(len(st_show))]
    mks = ["o" if i < 12 else "s" for i in range(len(st_show))]

    for i in range(len(st_show)):
        ax2.errorbar(pjd[i], y_st[i], xerr=[[pjd[i] - lo[i]], [hi[i] - pjd[i]]],
                     fmt=mks[i], color=cols[i], markersize=7.5, markeredgecolor="white", markeredgewidth=0.7,
                     capsize=3, elinewidth=1.4)

    ax2.axhline(12.15, color="#888888", linestyle="--", linewidth=1.1)
    ax2.text(84, 11.95, "Top 12 states (highest PJD)", ha="right", va="bottom", fontsize=11, color=OI["vermilion"], fontweight="bold")
    ax2.text(84, 12.35, "Bottom 8 states (lowest PJD)", ha="right", va="top", fontsize=11, color=OI["blue"], fontweight="bold")

    style_axes(ax2, "x")
    ax2.set_yticks(y_st)
    ax2.set_yticklabels([f"{r.state} (n={int(r.n_hospitals)})" for _, r in st_show.iterrows()], fontsize=11.5)
    ax2.invert_yaxis()
    ax2.set_xlim(0, 86)
    ax2.set_xlabel("Persistent Joint Deterioration (%, 95% CI)")
    ax2.text(0.02, 1.02, f"(b)  State clustering permutation p = {perm['pjd_indicator']['permutation_p_value']:.4f} (η² = {perm['pjd_indicator']['eta_squared_state_share']:.3f})",
             transform=ax2.transAxes, fontsize=12.5, fontweight="bold", va="bottom")

    save_fig(fig, "fig05_lorenz_and_state_concentration")


# ---------------------------------------------------------------------------
# Figure 6: Robustness Forest Plot & Dynamic Lead/Lag Timing Verification
# ---------------------------------------------------------------------------
def make_fig06():
    rob = pd.read_csv(RES / "robustness" / "robustness_twfe_battery.csv")
    ll = pd.read_csv(RES / "d1" / "lead_lag_twfe.csv")
    cm = pd.read_csv(RES / "d1" / "comovement_models.csv")

    short_rob = [
        "Primary Unbalanced (11-yr)",
        "Strict 11-yr Balanced",
        "9-yr Non-COVID Balanced",
        "Exclude Small Denominators",
        "Exclude Low-Volume EDs",
        "Exclude Footnote 2 & 3",
        "Winsorised 1st / 99th",
        "Winsorised 2.5th / 97.5th",
        "Exclude CY 2020 (H2 break)",
        "Exclude 2019 & 2020",
        "Pre-COVID Only (2014–18)",
        "Post-COVID Only (2021–24)",
        "Exact CY Only (2014–23)",
        "Stable Hospital Attributes",
        "Acute Care Hospitals Only",
        "Critical Access Only",
        "Leave-One-State-Out Range",
    ]
    rob["short_label"] = short_rob[:len(rob)]

    # Timing alignment comparison rows
    u_twfe = cm[(cm["panel"] == "unbalanced_paired_11yr") & (cm["model"] == "TWFE (Hospital + Year FE, Unweighted)")].iloc[0]
    u_naive = cm[(cm["panel"] == "unbalanced_paired_11yr") & (cm["model"].str.contains("Naive Same-Release"))].iloc[0]
    u_wls = cm[(cm["panel"] == "unbalanced_paired_11yr") & (cm["model"].str.contains("Denominator-Weighted"))].iloc[0]
    u_fd = cm[(cm["panel"] == "unbalanced_paired_11yr") & (cm["model"].str.contains("First-Differences"))].iloc[0]

    spec = {
        "_source": ["results/robustness/robustness_twfe_battery.csv", "results/d1/lead_lag_twfe.csv", "results/d1/comovement_models.csv"],
        "robustness": rob.to_dict(orient="records"),
        "lead_lag": ll.to_dict(orient="records"),
        "estimator_compare": [
            {"label": "Contemporaneous TWFE (Primary)", "beta": float(u_twfe["beta_per_10min"]), "lo": float(u_twfe["ci95_lo_per_10min"]), "hi": float(u_twfe["ci95_hi_per_10min"])},
            {"label": "Denominator-Weighted TWFE", "beta": float(u_wls["beta_per_10min"]), "lo": float(u_wls["ci95_lo_per_10min"]), "hi": float(u_wls["ci95_hi_per_10min"])},
            {"label": "Naive Same-Release (Misaligned)", "beta": float(u_naive["beta_per_10min"]), "lo": float(u_naive["ci95_lo_per_10min"]), "hi": float(u_naive["ci95_hi_per_10min"])},
            {"label": "First-Differences (ΔYear)", "beta": float(u_fd["beta_per_10min"]), "lo": float(u_fd["ci95_lo_per_10min"]), "hi": float(u_fd["ci95_hi_per_10min"])},
        ],
    }
    dump_json(spec, "fig06_robustness_and_leadlag")

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14.4, 6.4), gridspec_kw={"width_ratios": [1.22, 0.92]})
    plt.subplots_adjust(wspace=0.28)

    # Panel A: Robustness Forest Plot
    y_r = np.arange(len(rob))
    prim_b = float(rob.iloc[0]["beta_per_10min"])
    ax1.axvline(prim_b, color=OI["blue"], linestyle="--", linewidth=1.5, alpha=0.8)
    ax1.axvline(0.0, color="#666666", linestyle=":", linewidth=1.2)

    for i, r in rob.iterrows():
        b, lo, hi = r["beta_per_10min"], r["ci95_lo"], r["ci95_hi"]
        if i == 0:
            col, mk = OI["blue"], "D"
        elif i == len(rob) - 1:
            col, mk = OI["green"], "s"
        elif "Critical Access" in r["short_label"] or "Pre-COVID" in r["short_label"]:
            col, mk = OI["amber"], "^"
        else:
            col, mk = OI["vermilion"], "o"
        ax1.errorbar(b, i, xerr=[[b - lo], [hi - b]], fmt=mk, color=col, markersize=7.5,
                     markeredgecolor="white", markeredgewidth=0.7, capsize=3.5, elinewidth=1.5)

    style_axes(ax1, "x")
    ax1.set_yticks(y_r)
    ax1.set_yticklabels(rob["short_label"], fontsize=11.5)
    ax1.invert_yaxis()
    ax1.set_xlim(0.0, 0.36)
    ax1.set_xlabel("Within-Hospital TWFE Slope (pp OP-22 per +10 min OP-18b)")
    ax1.text(0.02, 1.02, "(a)", transform=ax1.transAxes, fontsize=16, fontweight="bold", va="bottom")

    # Panel B: Dynamic Lead/Lag TWFE + Alignment Comparison
    ll_labels = ["OP-18b (t−1)\nPrior Year Lag", "OP-18b (t)\nContemporaneous", "OP-18b (t+1)\nNext Year Lead"]
    x_ll = np.arange(3)
    b_ll = ll["beta_per_10min"].values
    lo_ll = ll["ci95_lo_per_10min"].values
    hi_ll = ll["ci95_hi_per_10min"].values
    cols_ll = [OI["dark"], OI["blue"], OI["vermilion"]]
    hatches_ll = ["...", "///", "xxx"]

    bars = ax2.bar(x_ll, b_ll, width=0.56, color=cols_ll, edgecolor="#222222", linewidth=1.2)
    for bar, h in zip(bars, hatches_ll):
        bar.set_hatch(h)
    ax2.errorbar(x_ll, b_ll, yerr=[b_ll - lo_ll, hi_ll - b_ll], fmt="none", ecolor="#111111", capsize=5, elinewidth=1.6)
    ax2.axhline(0.0, color="#222222", linewidth=1.0)

    for i, (b, hi) in enumerate(zip(b_ll, hi_ll)):
        ax2.text(i, hi + 0.012, f"{b:+.3f}", ha="center", va="bottom", fontsize=13, fontweight="bold")

    style_axes(ax2, "y")
    ax2.set_xticks(x_ll)
    ax2.set_xticklabels(ll_labels, fontsize=12)
    ax2.set_ylabel("Simultaneous TWFE Slope (pp OP-22 per +10 min)")
    ax2.set_ylim(-0.03, 0.31)
    ax2.text(0.02, 1.02, "(b)", transform=ax2.transAxes, fontsize=16, fontweight="bold", va="bottom")

    save_fig(fig, "fig06_robustness_and_leadlag")


def main():
    configure_style()
    print("Generating 6 publication-ready scientific figures (JSON + PDF + PNG)...")
    make_fig01()
    make_fig02()
    make_fig03()
    make_fig04()
    make_fig05()
    make_fig06()
    print("[DONE] All 6 figures generated cleanly.")


if __name__ == "__main__":
    main()
