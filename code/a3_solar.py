"""
ECO346 Assignment 3 - Mapping solar power across the world
Muhammad Shakir, FA24-BED-059

Run from anywhere:  python code/a3_solar.py
Needs: pandas, geopandas, matplotlib, numpy  (pip install geopandas matplotlib)

Every file is read straight from the course GitHub repository.
All figures are saved as SVG in the figures/ folder.
All numbers asked in the assignment are printed in the console.
"""

from pathlib import Path

import geopandas as gpd
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.patches import Circle, Patch
from shapely.geometry import Polygon

# ---------------------------------------------------------------------------
# 0. Setup
# ---------------------------------------------------------------------------
BASE = "https://raw.githubusercontent.com/rafi-amiruddin/DVTE/main/data/"
FIG = Path(__file__).resolve().parent.parent / "figures"
FIG.mkdir(exist_ok=True)

REG_NO = 59                       # last three digits of FA24-BED-059
SOURCE = "Source: Our World in Data (Ember, Energy Institute)"
NO_DATA_GRAY = "#c8c8c8"
EQUAL_EARTH = "EPSG:8857"
WEB_MERCATOR = "EPSG:3857"

plt.rcParams["svg.fonttype"] = "none"   # keep text as text inside the SVG
plt.rcParams["font.family"] = "DejaVu Sans"

world = gpd.read_file(BASE + "geo/world_ne110.gpkg")           # 177 map units
solar = pd.read_csv(BASE + "external/owid_energy_solar.csv")
countries = pd.read_csv(BASE + "countries.csv")                # 217 economies
wdi = pd.read_csv(BASE + "wdi_multi.csv")


def drop_aggregates(df):
    """Remove regions and income groups: empty iso_code or iso_code starting with OWID_."""
    iso = df["iso_code"]
    is_country = iso.notna() & (iso.str.strip() != "") & ~iso.fillna("").str.startswith("OWID_")
    return df[is_country].copy()


# ---------------------------------------------------------------------------
# Question 1. Joining data to a world map
# ---------------------------------------------------------------------------
print("=" * 70)
print("QUESTION 1")
print("=" * 70)

# 1.1 Keep 2023, keep rows that have a solar share, then drop aggregates
s23 = solar[(solar["year"] == 2023) & solar["solar_share_elec"].notna()]
s23 = drop_aggregates(s23)[["iso_code", "country", "solar_share_elec"]]
print(f"1.1  Countries left after cleaning: {len(s23)}")

# 1.2 Join three times, once on each key, and count map units that get a value
match_counts = {}
for key in ["ISO_A3", "ISO_A3_EH", "ADM0_A3"]:
    joined = world.merge(s23, left_on=key, right_on="iso_code", how="left")
    match_counts[key] = int(joined["solar_share_elec"].notna().sum())
    print(f"1.2  Key {key:<10} -> {match_counts[key]} of {len(world)} map units get a value")

BEST_KEY = max(match_counts, key=match_counts.get)
print(f"     Best key: {BEST_KEY}")

# Two large countries that ISO_A3 misses but ISO_A3_EH finds
missed = world[(world["ISO_A3"] == "-99") & world["ISO_A3_EH"].isin(s23["iso_code"])]
print(f"     Countries ISO_A3 misses (code is -99): {', '.join(missed['ADMIN'])}")

# 1.3 Anti-joins with the best key
map23 = world.merge(s23, left_on=BEST_KEY, right_on="iso_code", how="left")
map23 = map23[map23["ADMIN"] != "Antarctica"].copy()

units_no_value = map23[map23["solar_share_elec"].isna()]
print(f"1.3  Map units (excluding Antarctica) with no value: {len(units_no_value)}")
for _, r in units_no_value.iterrows():
    print(f"       - {r['ADMIN']} ({r['ISO_A3_EH']})")

rows_no_unit = s23[~s23["iso_code"].isin(world[BEST_KEY])]
print(f"     Data rows with no map unit: {len(rows_no_unit)}")
print("       " + ", ".join(rows_no_unit["country"]))

# 1.4 Focus country: k-th row of countries.csv
k3 = ((REG_NO - 1) % 217) + 1
focus = countries.iloc[k3 - 1]
focus_iso = focus["iso3"]
focus_row = s23[s23["iso_code"] == focus_iso]
focus_value = focus_row["solar_share_elec"].iloc[0] if len(focus_row) else None
has_unit = focus_iso in set(world[BEST_KEY])
print(f"1.4  k = {k3} -> focus country: {focus['country']} ({focus_iso})")
print(f"     2023 solar share: {'no value' if focus_value is None else f'{focus_value:.3f} %'}")
print(f"     Has a map unit after the join: {'yes' if has_unit else 'no'}")


# ---------------------------------------------------------------------------
# Helpers for drawing classed choropleths
# ---------------------------------------------------------------------------
def globe_outline(crs, n=200):
    """Outline of the whole globe (useful frame for Equal Earth)."""
    lats = np.linspace(-90, 90, n)
    ring = [(-180, la) for la in lats] + [(180, la) for la in lats[::-1]]
    return gpd.GeoSeries([Polygon(ring)], crs="EPSG:4326").to_crs(crs)


def classed_map(ax, gdf, column, bins, labels, cmap, crs, no_data_label="No data"):
    """Draw a choropleth with fixed class breaks, gray for missing, and a legend."""
    g = gdf.to_crs(crs).copy()
    g["cls"] = pd.cut(g[column], bins=bins, labels=False, include_lowest=True)
    colors = plt.get_cmap(cmap)(np.linspace(0.12, 0.95, len(labels)))

    g[g["cls"].isna()].plot(ax=ax, color=NO_DATA_GRAY, edgecolor="white", linewidth=0.25,
                            hatch="////")
    for i, col in enumerate(colors):
        part = g[g["cls"] == i]
        if len(part):
            part.plot(ax=ax, color=col, edgecolor="white", linewidth=0.25)

    handles = [Patch(facecolor=c, edgecolor="#777", label=l) for c, l in zip(colors, labels)]
    handles.append(Patch(facecolor=NO_DATA_GRAY, edgecolor="#777", hatch="////",
                         label=no_data_label))
    ax.set_axis_off()
    return handles


SHARE_BINS = [-0.001, 1, 3, 6, 10, 20, 40]
SHARE_LABELS = ["0 to 1", "1 to 3", "3 to 6", "6 to 10", "10 to 20", "20 to 40"]
SHARE_CMAP = "YlOrRd"   # sequential: light = little solar, dark red = a lot

# 1.5 Map in Equal Earth, no Antarctica, sequential palette
fig, ax = plt.subplots(figsize=(12, 6.4))
h = classed_map(ax, map23, "solar_share_elec", SHARE_BINS, SHARE_LABELS, SHARE_CMAP, EQUAL_EARTH)
ax.legend(handles=h, title="Solar share of\nelectricity (%)", loc="lower left",
          frameon=False, fontsize=9, title_fontsize=9.5)
ax.set_title(f"Solar share of electricity generation, 2023 (%)\n{SOURCE}", fontsize=13, loc="left")
fig.text(0.01, 0.02, "Projection: Equal Earth (EPSG:8857). Antarctica not shown. "
         "Gray = no data.", fontsize=8.5, color="#444")
fig.tight_layout()
fig.savefig(FIG / "q1_solar_share_2023_equal_earth.svg")
plt.close(fig)


# ---------------------------------------------------------------------------
# Question 2. Projections change what a map says
# ---------------------------------------------------------------------------
print("=" * 70)
print("QUESTION 2")
print("=" * 70)

no_ant = world[world["ADMIN"] != "Antarctica"]
area_table = pd.DataFrame({
    "Web Mercator (%)": no_ant.to_crs(WEB_MERCATOR).area.groupby(no_ant["CONTINENT"]).sum(),
    "Equal Earth (%)": no_ant.to_crs(EQUAL_EARTH).area.groupby(no_ant["CONTINENT"]).sum(),
})
area_table = (100 * area_table / area_table.sum()).round(1)
print("2.1  Each continent's share of total area (Antarctica excluded)")
print(area_table.to_string())

# 2.2 Same map in Web Mercator beside Equal Earth
fig, axes = plt.subplots(1, 2, figsize=(16, 6.8), gridspec_kw={"width_ratios": [1, 1.25]})
classed_map(axes[0], map23, "solar_share_elec", SHARE_BINS, SHARE_LABELS, SHARE_CMAP, WEB_MERCATOR)
axes[0].set_title("Web Mercator (EPSG:3857)", fontsize=12)
h = classed_map(axes[1], map23, "solar_share_elec", SHARE_BINS, SHARE_LABELS, SHARE_CMAP, EQUAL_EARTH)
axes[1].set_title("Equal Earth (EPSG:8857)", fontsize=12)
fig.legend(handles=h, title="Solar share of electricity (%)", loc="lower center",
           ncol=7, frameon=False, fontsize=9, title_fontsize=9.5, bbox_to_anchor=(0.5, 0.03))
fig.suptitle(f"Solar share of electricity generation, 2023 (%): same data, two projections\n{SOURCE}",
             fontsize=13, x=0.01, ha="left")
fig.text(0.01, 0.005, "Left: Web Mercator (EPSG:3857). Right: Equal Earth (EPSG:8857). "
         "Antarctica not shown. Gray = no data.", fontsize=8.5, color="#444")
fig.tight_layout(rect=[0, 0.1, 1, 0.95])
fig.savefig(FIG / "q2_mercator_vs_equal_earth.svg")
plt.close(fig)


# ---------------------------------------------------------------------------
# Question 3. Mapping change (2013 to 2023)
# ---------------------------------------------------------------------------
print("=" * 70)
print("QUESTION 3")
print("=" * 70)

clean = drop_aggregates(solar[solar["solar_share_elec"].notna()])
v13 = clean[clean["year"] == 2013][["iso_code", "country", "solar_share_elec"]]
v23 = clean[clean["year"] == 2023][["iso_code", "solar_share_elec"]]
change = v13.merge(v23, on="iso_code", suffixes=("_2013", "_2023"))
change["change_pp"] = change["solar_share_elec_2023"] - change["solar_share_elec_2013"]

map_change = world.merge(change, left_on=BEST_KEY, right_on="iso_code", how="left")
map_change = map_change[map_change["ADMIN"] != "Antarctica"].copy()
on_map = map_change[map_change["change_pp"].notna()]

n_change = len(on_map)
n_fall = int((on_map["change_pp"] < 0).sum())
n_zero = int((on_map["change_pp"] == 0).sum())
n_rise = int((on_map["change_pp"] > 0).sum())
top = on_map.sort_values("change_pp", ascending=False).iloc[0]
top_all = change.sort_values("change_pp", ascending=False).iloc[0]
focus_change = change.loc[change["iso_code"] == focus_iso, "change_pp"]

print(f"3.1  Countries with a value in both years (all data rows): {len(change)}")
print(f"     Countries ON THE MAP with a change: {n_change}")
print(f"     Falls: {n_fall}   No change (exactly 0): {n_zero}   Rises: {n_rise}")
for _, r in on_map[on_map["change_pp"] < 0].iterrows():
    print(f"       fall: {r['ADMIN']} {r['change_pp']:.3f} pp")
print(f"     Largest increase on the map: {top['ADMIN']} +{top['change_pp']:.3f} pp "
      f"({top['solar_share_elec_2013']:.1f}% -> {top['solar_share_elec_2023']:.1f}%)")
print(f"     (Among all data rows, incl. ones with no map unit: {top_all['country']} "
      f"+{top_all['change_pp']:.3f} pp)")
print(f"     Focus country {focus['country']}: "
      + (f"{focus_change.iloc[0]:+.3f} pp" if len(focus_change) else "no change can be computed"))

# 3.2 Sequential palette (almost nothing falls, see README)
CHANGE_BINS = [-1, 0, 2, 5, 10, 20, 40]
CHANGE_LABELS = ["0 or below", "0 to 2", "2 to 5", "5 to 10", "10 to 20", "20 to 40"]
fig, ax = plt.subplots(figsize=(12, 6.4))
h = classed_map(ax, map_change, "change_pp", CHANGE_BINS, CHANGE_LABELS, "YlGn", EQUAL_EARTH)
ax.legend(handles=h, title="Change in solar share\n(percentage points)", loc="lower left",
          frameon=False, fontsize=9, title_fontsize=9.5)
ax.set_title("Change in solar share of electricity, 2013 to 2023 (percentage points)\n"
             f"{SOURCE}", fontsize=13, loc="left")
fig.text(0.01, 0.02, "Change = 2023 share minus 2013 share. "
         "Projection: Equal Earth (EPSG:8857). Antarctica not shown. Gray = no data.",
         fontsize=8.5, color="#444")
fig.tight_layout()
fig.savefig(FIG / "q3_solar_change_2013_2023.svg")
plt.close(fig)


# ---------------------------------------------------------------------------
# Bonus. Dorling cartogram (circle size = population 2023)
# ---------------------------------------------------------------------------
print("=" * 70)
print("BONUS")
print("=" * 70)

pop23 = wdi[wdi["year"] == 2023][["iso3", "pop"]]
dor = map23.merge(pop23, left_on=BEST_KEY, right_on="iso3", how="left")
dor = dor[dor["solar_share_elec"].notna() & dor["pop"].notna()].to_crs(EQUAL_EARTH).reset_index(drop=True)

# start each circle at the country's centre, area proportional to population
pts = dor.representative_point()
x0, y0 = pts.x.to_numpy(), pts.y.to_numpy()
land_area = dor.area.sum()
r = np.sqrt(dor["pop"].to_numpy() / np.pi)
r *= np.sqrt(0.55 * land_area / (np.pi * r ** 2).sum())   # circles cover ~55% of land area


def dorling(x0, y0, r, iterations=600, pull=0.02):
    """Push overlapping circles apart, while pulling each one back to its own country."""
    x, y = x0.copy(), y0.copy()
    for _ in range(iterations):
        dx = x[:, None] - x[None, :]
        dy = y[:, None] - y[None, :]
        dist = np.hypot(dx, dy) + 1e-6
        overlap = np.clip(r[:, None] + r[None, :] - dist, 0, None)
        np.fill_diagonal(overlap, 0)
        share = r[None, :] / (r[:, None] + r[None, :])     # small circles move more
        x += (dx / dist * overlap * share).sum(axis=1) * 0.5
        y += (dy / dist * overlap * share).sum(axis=1) * 0.5
        x += (x0 - x) * pull
        y += (y0 - y) * pull
    return x, y


x, y = dorling(x0, y0, r)
dor["cls"] = pd.cut(dor["solar_share_elec"], bins=SHARE_BINS, labels=False, include_lowest=True)
colors = plt.get_cmap(SHARE_CMAP)(np.linspace(0.12, 0.95, len(SHARE_LABELS)))

fig, ax = plt.subplots(figsize=(12, 6.8))
globe_outline(EQUAL_EARTH).plot(ax=ax, color="#f4f6f8", edgecolor="#9aa5ad", linewidth=0.6)
for i in np.argsort(-r):
    ax.add_patch(Circle((x[i], y[i]), r[i], facecolor=colors[int(dor.loc[i, "cls"])],
                        edgecolor="#555", linewidth=0.4))
    if r[i] > 0.22 * r.max():                     # label only the bigger circles
        ax.text(x[i], y[i], dor.loc[i, BEST_KEY], ha="center", va="center", fontsize=7.5)
ax.set_aspect("equal")
ax.set_axis_off()
handles = [Patch(facecolor=c, edgecolor="#777", label=l) for c, l in zip(colors, SHARE_LABELS)]
ax.legend(handles=handles, title="Solar share of\nelectricity (%)", loc="lower left",
          frameon=False, fontsize=9, title_fontsize=9.5)
ax.set_title("Solar share of electricity, 2023 (%): one circle per country, sized by population\n"
             f"{SOURCE}; population: World Bank WDI", fontsize=13, loc="left")
fig.text(0.01, 0.02, "Population year: 2023. Dorling cartogram on an "
         f"Equal Earth (EPSG:8857) base. {len(dor)} countries with both values.",
         fontsize=8.5, color="#444")
fig.tight_layout()
fig.savefig(FIG / "bonus_dorling_cartogram.svg")
plt.close(fig)

# Numbers that help explain the cartogram
pw_mean = np.average(dor["solar_share_elec"], weights=dor["pop"])
print(f"Countries in the cartogram: {len(dor)}")
print(f"Simple average solar share: {dor['solar_share_elec'].mean():.1f} %")
print(f"Population-weighted average: {pw_mean:.1f} %")
big = dor.sort_values("pop", ascending=False).head(6)
for _, rr in big.iterrows():
    print(f"  {rr['ADMIN']:<26} pop {rr['pop'] / 1e6:7.0f} m   solar {rr['solar_share_elec']:.1f} %")
print("\nAll figures saved in:", FIG)
