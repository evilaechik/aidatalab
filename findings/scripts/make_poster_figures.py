#!/usr/bin/env python3
"""Create static Matplotlib figures for the project poster.

The figures deliberately use the repeated-validation and policy-screen outputs
rather than converting predictive importance into a causal incentive ranking.
"""

from __future__ import annotations

from pathlib import Path
import json
import subprocess
from urllib.parse import urlencode

import matplotlib.pyplot as plt
from matplotlib.colors import BoundaryNorm, ListedColormap
from matplotlib.patches import Patch
import numpy as np
import pandas as pd


ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "findings" / "deliverables" / "figures"
RAW = ROOT / "findings" / "raw_inputs"

NAVY = "#003B70"
BLUE = "#2C7FB8"
TEAL = "#0F766E"
ORANGE = "#D97706"
RED = "#B42318"
GRAY = "#6B7280"
LIGHT_GRAY = "#E5E7EB"


def save(figure: plt.Figure, name: str) -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    figure.savefig(OUT / f"{name}.png", dpi=220, bbox_inches="tight", facecolor="white")
    figure.savefig(OUT / f"{name}.svg", bbox_inches="tight", facecolor="white")
    plt.close(figure)


def validation_performance() -> None:
    data = pd.read_csv(ROOT / "expanded_approach/calibration_analysis/reports/repeated_comparison.csv")
    selected = data.loc[
        data["method"].isin(["EMP50", "OLD50_RAW", "FULL_RAW"])
        & data["population"].eq("original_49")
    ].copy()
    order = ["EMP50", "OLD50_RAW", "FULL_RAW"]
    labels = {
        "EMP50": "Employment\nbaseline",
        "OLD50_RAW": "Original R1\n(50 metros)",
        "FULL_RAW": "Expanded R1\n(100 metros)",
    }
    selected["order"] = selected["method"].map({value: index for index, value in enumerate(order)})
    selected = selected.sort_values("order")
    positions = np.arange(len(selected))
    errors = np.array([selected["mae"] - selected["mae_min"], selected["mae_max"] - selected["mae"]])

    figure, axis = plt.subplots(figsize=(9.6, 6.0))
    bars = axis.bar(positions, selected["mae"], color=[GRAY, BLUE, TEAL], width=0.64)
    axis.errorbar(positions, selected["mae"], yerr=errors, fmt="none", ecolor="#374151", capsize=5, linewidth=1.3)
    for position, row in enumerate(selected.itertuples(index=False)):
        axis.text(position, row.mae + 0.12, f"{row.mae:.3f}", ha="center", va="bottom", fontsize=11, fontweight="bold")
    axis.set_xticks(positions, [labels[value] for value in selected["method"]])
    axis.set_ylabel("Mean held-out count MAE\n(HQ points per metro; lower is better)")
    axis.set_ylim(0, selected["mae_max"].max() + 0.75)
    axis.grid(axis="y", color=LIGHT_GRAY, linewidth=0.9)
    axis.set_axisbelow(True)
    axis.spines[["top", "right"]].set_visible(False)
    figure.suptitle("Expanded comparison geography improves held-out accuracy", x=0.125, ha="left", fontsize=16, fontweight="bold", color=NAVY)
    figure.text(
        0.125,
        0.90,
        "Six whole-metro validation partitions on the same original 49 metros. Whiskers show the range across partitions, not confidence intervals.",
        fontsize=9.5,
        color=GRAY,
    )
    figure.text(0.125, 0.02, "Expanded R1 reduces average held-out MAE from 3.551 to 3.072: a 13.5% reduction.", fontsize=10.5, color=NAVY, fontweight="bold")
    figure.tight_layout(rect=(0, 0.07, 1, 0.86))
    save(figure, "01_repeated_validation_performance")


def atlanta_benchmark() -> None:
    assessment = pd.read_csv(ROOT / "expanded_approach/reports/atlanta_assessment.csv")
    row = assessment.loc[assessment["method"].eq("EXPANDED_100")].iloc[0]
    stability = pd.read_csv(ROOT / "expanded_approach/calibration_analysis/reports/atlanta_refit_stability.csv")
    stability = stability.loc[
        stability["method"].eq("FULL_RAW") & stability["partition"].ne("region_block"), "expected"
    ]

    figure, axis = plt.subplots(figsize=(8.8, 5.9))
    heights = [row.expected, row.observed]
    positions = np.arange(2)
    bars = axis.bar(positions, heights, color=[NAVY, ORANGE], width=0.56, zorder=2)
    axis.errorbar(
        0,
        row.expected,
        yerr=[[row.expected - row.band90_lower], [row.band90_upper - row.expected]],
        fmt="none",
        ecolor=GRAY,
        capsize=8,
        linewidth=2.2,
        zorder=3,
        label="Historical empirical error envelope",
    )
    for bar, value in zip(bars, heights):
        axis.text(bar.get_x() + bar.get_width() / 2, value + 0.45, f"{value:.2f}" if value != row.observed else str(int(value)), ha="center", fontsize=13, fontweight="bold")
    axis.text(0, row.band90_upper + 0.65, f"Error envelope: {row.band90_lower:.1f}–{row.band90_upper:.1f}", ha="center", fontsize=9.5, color=GRAY)
    axis.text(0, row.band90_lower - 1.15, f"30 refit expectations: {stability.min():.2f}–{stability.max():.2f}", ha="center", fontsize=9.3, color=BLUE)
    axis.set_xticks(positions, ["Final model\nexpected", "Atlanta\nobserved"])
    axis.set_ylabel("Publisher-selected Fortune 2025 HQ points")
    axis.set_ylim(0, row.band90_upper + 2.5)
    axis.spines[["top", "right"]].set_visible(False)
    axis.grid(axis="y", color=LIGHT_GRAY, linewidth=0.9)
    axis.set_axisbelow(True)
    figure.suptitle("Atlanta is above the model expectation, but not outside model error", x=0.125, ha="left", fontsize=16, fontweight="bold", color=NAVY)
    figure.text(
        0.125,
        0.90,
        "Observed 15 HQ points versus 10.96 expected. The model does not establish an overall Atlanta HQ shortage or policy success.",
        fontsize=9.5,
        color=GRAY,
    )
    axis.legend(loc="upper right", frameon=False, fontsize=9)
    figure.tight_layout(rect=(0, 0, 1, 0.86))
    save(figure, "02_atlanta_benchmark_interpretation")


def sector_screen() -> None:
    sectors = pd.read_csv(ROOT / "expanded_approach/sector_validation/reports/atlanta_sector_assessment.csv")
    focus = ["Technology", "Health Care", "Transportation"]
    sectors = sectors.set_index("company_broad_industry").loc[focus].reset_index()
    positions = np.arange(len(sectors))

    figure, axis = plt.subplots(figsize=(10.2, 6.1))
    for position, row in enumerate(sectors.itertuples(index=False)):
        axis.hlines(position, row.empirical_lower95, row.empirical_upper95, color=LIGHT_GRAY, linewidth=14, zorder=1)
        axis.scatter(row.expected, position, s=100, color=NAVY, edgecolor="white", linewidth=1.2, zorder=2)
        axis.scatter(row.observed, position, s=110, color=ORANGE, edgecolor="white", linewidth=1.2, zorder=3)
        axis.text(row.expected, position + 0.16, f"Expected {row.expected:.2f}", ha="center", fontsize=9, color=NAVY)
        axis.text(row.observed, position - 0.20, f"Observed {int(row.observed)}", ha="center", fontsize=9, color=ORANGE)
    axis.set_yticks(positions, sectors["company_broad_industry"])
    axis.invert_yaxis()
    axis.set_xlim(0, max(sectors[["empirical_upper95", "observed"]].max()) + 0.7)
    axis.set_xlabel("Selected Fortune HQ points in Atlanta MSA")
    axis.grid(axis="x", color=LIGHT_GRAY, linewidth=0.9)
    axis.set_axisbelow(True)
    axis.spines[["top", "right"]].set_visible(False)
    figure.suptitle("Sector patterns are research leads—not validated recruitment gaps", x=0.125, ha="left", fontsize=16, fontweight="bold", color=NAVY)
    figure.text(
        0.125,
        0.90,
        "Gray bands are each sector’s empirical held-out error envelope. Technology and Health Care shortfalls remain within error; Transportation is a retention-research lead.",
        fontsize=9.2,
        color=GRAY,
    )
    figure.text(0.125, 0.02, "No Atlanta sector passed the study’s predeclared negative-gap screening gates.", fontsize=10.5, color=NAVY, fontweight="bold")
    figure.tight_layout(rect=(0, 0.07, 1, 0.86))
    save(figure, "03_sector_screening_context")


def incentive_status() -> None:
    table = pd.read_csv(ROOT / "incentive_weighting/tables/incentive_direction_recommendations.csv")
    counts = table["recommendation_status"].value_counts()
    order = ["Conditional direction", "Insufficient evidence", "Ineligible/currently unavailable", "External reference"]
    labels = ["Conditional\ndirection", "Insufficient\nevidence", "Ineligible /\nunavailable", "External\nreference"]
    values = [counts.get(value, 0) for value in order]
    colors = [BLUE, ORANGE, RED, GRAY]

    figure, axis = plt.subplots(figsize=(9.6, 6.0))
    positions = np.arange(len(values))
    bars = axis.bar(positions, values, color=colors, width=0.65)
    for bar, value in zip(bars, values):
        axis.text(bar.get_x() + bar.get_width() / 2, value + 0.35, str(value), ha="center", fontsize=14, fontweight="bold")
    axis.set_xticks(positions, labels)
    axis.set_ylabel("Program-to-factor pathways")
    axis.set_ylim(0, max(values) + 3)
    axis.grid(axis="y", color=LIGHT_GRAY, linewidth=0.9)
    axis.set_axisbelow(True)
    axis.spines[["top", "right"]].set_visible(False)
    figure.suptitle("The policy screen identifies directions to investigate, not a subsidy ranking", x=0.125, ha="left", fontsize=16, fontweight="bold", color=NAVY)
    figure.text(
        0.125,
        0.90,
        "23 pathways connect named programs to exact measured factors, eligibility, mechanism, cost/horizon, and evidence quality.",
        fontsize=9.5,
        color=GRAY,
    )
    figure.text(0.125, 0.02, "0 pathways earned “Supported direction”: local causal effect sizes and comparable cost-effectiveness evidence are still missing.", fontsize=10.1, color=NAVY, fontweight="bold")
    figure.tight_layout(rect=(0, 0.07, 1, 0.86))
    save(figure, "04_incentive_evidence_status")


def census_centroids(cbsas: pd.Series) -> pd.DataFrame:
    """Retrieve display-only MSA interior points from the official Census map service.

    The model values are wholly local. This external request provides geometry
    only; a cached response lives in an ignored raw_inputs folder.
    """
    cache = RAW / "cbsa_centroids_tigerweb.json"
    wanted = {str(int(value)).zfill(5) for value in cbsas}
    cached: dict[str, dict[str, float]] = {}
    if cache.exists():
        cached = json.loads(cache.read_text())
    missing = sorted(wanted - set(cached))
    if missing:
        where = "GEOID IN (" + ",".join(f"'{value}'" for value in missing) + ")"
        params = urlencode({
            "where": where,
            "outFields": "GEOID,NAME,INTPTLAT,INTPTLON",
            "returnGeometry": "false",
            "f": "json",
        })
        url = "https://tigerweb.geo.census.gov/arcgis/rest/services/TIGERweb/CBSA/MapServer/3/query?" + params
        # The system curl trust store is used because the bundled Python may
        # not inherit the macOS certificate chain in every environment.
        response = subprocess.run(
            ["curl", "--fail", "--location", "--silent", "--show-error", "--max-time", "30", url],
            check=True,
            capture_output=True,
            text=True,
        )
        payload = json.loads(response.stdout)
        for feature in payload.get("features", []):
            attributes = feature["attributes"]
            cached[str(attributes["GEOID"]).zfill(5)] = {
                "name": attributes["NAME"],
                "lat": float(attributes["INTPTLAT"]),
                "lon": float(attributes["INTPTLON"]),
            }
        RAW.mkdir(parents=True, exist_ok=True)
        cache.write_text(json.dumps(cached, indent=2, sort_keys=True))
    rows = [{"cbsa": int(code), **cached[code]} for code in sorted(wanted) if code in cached]
    return pd.DataFrame(rows)


def contiguous_state_outlines() -> list[dict]:
    """Get low-detail Census state outlines for the map background only."""
    cache = RAW / "contiguous_state_outlines_tigerweb.geojson"
    if cache.exists():
        return json.loads(cache.read_text())["features"]
    state_codes = [
        "01", "04", "05", "06", "08", "09", "10", "11", "12", "13", "16", "17", "18", "19", "20", "21", "22", "23", "24", "25", "26", "27", "28", "29", "30", "31", "32", "33", "34", "35", "36", "37", "38", "39", "40", "41", "42", "44", "45", "46", "47", "48", "49", "50", "51", "53", "54", "55", "56",
    ]
    features: list[dict] = []
    for code in state_codes:
        params = urlencode({
            "where": f"STATE='{code}'",
            "outFields": "STUSAB,NAME,STATE",
            "returnGeometry": "true",
            "f": "geojson",
        })
        url = "https://tigerweb.geo.census.gov/arcgis/rest/services/TIGERweb/State_County/MapServer/8/query?" + params
        response = subprocess.run(
            ["curl", "--fail", "--location", "--silent", "--show-error", "--max-time", "30", url],
            check=True,
            capture_output=True,
            text=True,
        )
        features.extend(json.loads(response.stdout).get("features", []))
    RAW.mkdir(parents=True, exist_ok=True)
    cache.write_text(json.dumps({"type": "FeatureCollection", "features": features}))
    return features


def draw_state_outlines(axis: plt.Axes) -> None:
    """Draw GeoJSON Polygon / MultiPolygon boundaries without GIS dependencies."""
    for feature in contiguous_state_outlines():
        geometry = feature.get("geometry") or {}
        if geometry.get("type") == "Polygon":
            polygons = [geometry["coordinates"]]
        elif geometry.get("type") == "MultiPolygon":
            polygons = geometry["coordinates"]
        else:
            continue
        for polygon in polygons:
            for ring in polygon:
                points = np.asarray(ring)
                axis.fill(points[:, 0], points[:, 1], color="white", zorder=0)
                axis.plot(points[:, 0], points[:, 1], color="#94A3B8", linewidth=0.55, zorder=1)


def metro_prediction_map() -> None:
    """Plot display centroids of expected HQ counts across the metro cohort."""
    predictions = pd.read_csv(ROOT / "expanded_approach/reports/oof_metro_predictions.csv")
    predictions = predictions.loc[predictions["method"].eq("EXPANDED_100")].copy()
    atlanta = pd.read_csv(ROOT / "expanded_approach/reports/atlanta_assessment.csv")
    atlanta = atlanta.loc[atlanta["method"].eq("EXPANDED_100")].copy()
    atlanta = atlanta.rename(columns={"expected": "expected", "observed": "observed"})
    atlanta = atlanta[["cbsa", "expected", "observed"]]
    combined = pd.concat([predictions[["cbsa", "expected", "observed"]], atlanta], ignore_index=True)
    combined = combined.drop_duplicates("cbsa", keep="last")
    macro = pd.read_csv(ROOT / "expanded_approach/tables/expanded_metro_inputs.csv")
    combined = combined.merge(macro[["cbsa", "log_msa_private_employment"]], on="cbsa", how="left")
    combined = combined.merge(census_centroids(combined["cbsa"]), on="cbsa", how="left")
    contiguous = combined.loc[combined["lon"].between(-130, -65) & combined["lat"].between(24, 50)].copy()
    atl = contiguous.loc[contiguous["cbsa"].eq(12060)].iloc[0]

    figure, axis = plt.subplots(figsize=(12.0, 6.6))
    figure.patch.set_facecolor("white")
    axis.set_facecolor("#F8FAFC")
    draw_state_outlines(axis)
    # Raw HQ counts are highly right-skewed. The stepped scale deliberately
    # resolves the low end the user asked to inspect (0–0.35 and 0.35–0.50)
    # while retaining the highest-density headquarters metros in upper bins.
    color_bins = np.array([0, 0.35, 0.50, 1, 3, 5, 10, 20, 65])
    cmap = ListedColormap(plt.get_cmap("viridis")(np.linspace(0.05, 0.98, len(color_bins) - 1)))
    norm = BoundaryNorm(color_bins, cmap.N, clip=True)
    scatter = axis.scatter(
        contiguous["lon"],
        contiguous["lat"],
        c=contiguous["expected"],
        s=22 + 11 * contiguous["observed"],
        cmap=cmap,
        norm=norm,
        alpha=0.84,
        edgecolor="white",
        linewidth=0.6,
    )
    axis.scatter(atl["lon"], atl["lat"], s=170, facecolor="none", edgecolor=ORANGE, linewidth=2.6, zorder=3)
    axis.annotate("Atlanta", xy=(atl["lon"], atl["lat"]), xytext=(7, 8), textcoords="offset points", fontsize=10, fontweight="bold", color=ORANGE)
    labels = {"New York-Newark-Jersey City": 35620, "Los Angeles-Long Beach-Anaheim": 31080, "Chicago-Naperville-Elgin": 16980, "Dallas-Fort Worth-Arlington": 19100}
    for label, cbsa in labels.items():
        row = contiguous.loc[contiguous["cbsa"].eq(cbsa)]
        if not row.empty:
            point = row.iloc[0]
            axis.annotate(label.split("-")[0], xy=(point["lon"], point["lat"]), xytext=(5, 5), textcoords="offset points", fontsize=8.5, color=GRAY)
    axis.set_xlim(-126, -66)
    axis.set_ylim(24, 50)
    axis.set_xticks([])
    axis.set_yticks([])
    for spine in axis.spines.values():
        spine.set_visible(False)
    colorbar = figure.colorbar(scatter, ax=axis, pad=0.012, fraction=0.035, boundaries=color_bins, ticks=color_bins[:-1])
    colorbar.set_label("Expected selected Fortune HQ points (stepped color bins)", fontsize=9.5)
    colorbar.ax.set_yticklabels(["0", "0.35", "0.50", "1", "3", "5", "10", "20+"])
    figure.suptitle("Where the model expects corporate HQ concentration", x=0.125, ha="left", fontsize=16, fontweight="bold", color=NAVY)
    figure.text(0.125, 0.90, "Each circle is a metro. Color = raw expected HQ points; area = raw observed HQ points. The color scale is compressed to distinguish small predictions. Atlanta is the final holdout assessment.", fontsize=9.3, color=GRAY)
    figure.text(0.125, 0.02, "Borders and display-only MSA interior points: U.S. Census TIGERweb. Hawaii is omitted from the contiguous-U.S. view; this is a prediction map, not a causal opportunity map.", fontsize=8.8, color=GRAY)
    figure.tight_layout(rect=(0, 0.07, 1, 0.86))
    save(figure, "05_us_metro_prediction_map")


def residual_violin() -> None:
    """Show why the original and added metro cohorts should not be pooled."""
    predictions = pd.read_csv(ROOT / "expanded_approach/reports/oof_metro_predictions.csv")
    predictions = predictions.loc[predictions["method"].eq("EXPANDED_100")].copy()
    predictions["residual"] = predictions["expected"] - predictions["observed"]
    groups = [predictions.loc[predictions["cohort"].eq(value), "residual"].to_numpy() for value in ["original", "added"]]
    figure, axis = plt.subplots(figsize=(9.4, 6.1))
    violin = axis.violinplot(groups, showmeans=False, showmedians=True, showextrema=False)
    for body, color in zip(violin["bodies"], [BLUE, ORANGE]):
        body.set_facecolor(color)
        body.set_edgecolor("white")
        body.set_alpha(0.78)
    violin["cmedians"].set_color(NAVY)
    violin["cmedians"].set_linewidth(2)
    rng = np.random.default_rng(20261130)
    for position, values in enumerate(groups, start=1):
        jitter = rng.uniform(-0.08, 0.08, len(values))
        axis.scatter(np.full(len(values), position) + jitter, values, s=20, color=NAVY, alpha=0.48, edgecolor="white", linewidth=0.3)
        axis.text(position, np.median(values) + 0.35, f"median {np.median(values):.2f}", ha="center", fontsize=10, fontweight="bold", color=NAVY)
    axis.axhline(0, color=GRAY, linewidth=1.2, linestyle="--")
    axis.set_xticks([1, 2], ["Original 49\ncomparison metros", "Added 50\ncomparison metros"])
    axis.set_ylabel("Out-of-fold residual: expected minus observed HQ points")
    axis.spines[["top", "right"]].set_visible(False)
    axis.grid(axis="y", color=LIGHT_GRAY, linewidth=0.9)
    axis.set_axisbelow(True)
    figure.suptitle("The added metros are not interchangeable with the original comparison set", x=0.125, ha="left", fontsize=16, fontweight="bold", color=NAVY)
    figure.text(0.125, 0.90, "Positive residuals mean model overprediction. The added cohort contains many zero-HQ metros, so pooled accuracy is not the headline comparison.", fontsize=9.4, color=GRAY)
    figure.tight_layout(rect=(0, 0, 1, 0.86))
    save(figure, "06_prediction_residual_violin")


def policy_evidence_matrix() -> None:
    """Render the evidence-rubric matrix without inventing a causal ranking."""
    table = pd.read_csv(ROOT / "incentive_weighting/tables/incentive_direction_recommendations.csv")
    table = table.loc[table["pathway_id"].str.startswith("L")].copy()
    dimensions = ["authority", "metric_fit", "reach", "additionality", "delivery", "cost_capacity", "timing_persistence", "transferability"]
    labels = ["Authority", "Metric\nfit", "Reach", "Additionality", "Delivery", "Cost /\ncapacity", "Timing /\npersistence", "Transferability"]
    score_map = {"U": -1, "0": 0, "1": 1, "2": 2, "3": 3}
    grid = table[dimensions].fillna("U").astype(str).replace(score_map).to_numpy(dtype=float)
    display = table[dimensions].fillna("U").astype(str).to_numpy()
    colors = ["#D1D5DB", "#FEE2E2", "#FDE68A", "#86EFAC", "#0F766E"]
    cmap = ListedColormap(colors)
    figure, axis = plt.subplots(figsize=(12.6, 8.4))
    image = axis.imshow(grid, cmap=cmap, vmin=-1, vmax=3, aspect="auto")
    for row in range(grid.shape[0]):
        for column in range(grid.shape[1]):
            value = display[row, column]
            text_color = "white" if value == "3" else "#111827"
            axis.text(column, row, value, ha="center", va="center", fontsize=9, color=text_color, fontweight="bold")
    names = table["pathway_id"] + "  " + table["program"].str.replace("Middle Wage EOF: ", "", regex=False)
    axis.set_yticks(np.arange(len(table)), names, fontsize=8.8)
    axis.set_xticks(np.arange(len(dimensions)), labels, fontsize=9.5)
    axis.xaxis.tick_top()
    axis.tick_params(length=0)
    for edge, spine in axis.spines.items():
        spine.set_visible(False)
    axis.set_xticks(np.arange(-0.5, len(dimensions), 1), minor=True)
    axis.set_yticks(np.arange(-0.5, len(table), 1), minor=True)
    axis.grid(which="minor", color="white", linewidth=1.5)
    legend = [
        Patch(facecolor=colors[0], label="U: unknown"),
        Patch(facecolor=colors[1], label="0: fails / unavailable"),
        Patch(facecolor=colors[2], label="1: limited"),
        Patch(facecolor=colors[3], label="2: partial"),
        Patch(facecolor=colors[4], label="3: strong documented fit"),
    ]
    axis.legend(handles=legend, ncol=5, bbox_to_anchor=(0, -0.08), loc="upper left", frameon=False, fontsize=8.4)
    figure.suptitle("Policy evidence matrix: why the screen does not create a subsidy ranking", x=0.125, ha="left", fontsize=16, fontweight="bold", color=NAVY)
    figure.text(0.125, 0.925, "Local program-to-factor pathways only. Each cell describes evidence conditions, not a causal success probability or a funding recommendation.", fontsize=9.3, color=GRAY)
    figure.tight_layout(rect=(0, 0.06, 1, 0.89))
    save(figure, "07_policy_evidence_matrix")


def main() -> None:
    validation_performance()
    atlanta_benchmark()
    sector_screen()
    incentive_status()
    metro_prediction_map()
    residual_violin()
    policy_evidence_matrix()
    print(f"Wrote 7 poster figures to {OUT}")


if __name__ == "__main__":
    main()
