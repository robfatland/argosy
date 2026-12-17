"""make_site_map.py -- small locator map for the poster title band.

RCA region off Oregon: land, continental shelf, slope and deep ocean shaded from ETOPO1 bathymetry
(NOAA NGDC, 1 arc-minute, fetched from the CoastWatch ERDDAP `etopo180` dataset; no credentials),
with stars at the three shallow profilers.

Output: ~/argosy/poster/figs/site_map.png  (5 x 3.4 in at 300 dpi)
Usage:  python ~/argosy/poster/make_site_map.py
"""
import io
import urllib.request
from pathlib import Path

import matplotlib
matplotlib.use("Agg")  # headless; must precede pyplot import
import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap, BoundaryNorm
from matplotlib.patches import Patch
import numpy as np
import pandas as pd

LAT = (43.6, 46.6)
LON = (-131.0, -123.4)
URL = ("https://coastwatch.pfeg.noaa.gov/erddap/griddap/etopo180.csv?"
       f"altitude%5B({LAT[0]}):1:({LAT[1]})%5D%5B({LON[0]}):1:({LON[1]})%5D")

# Sites: name, lat, lon (Umbrella.md; Slope Base from plume/fetch_sst.py)
SITES = [("Oregon\nOffshore", 44.37415, -124.95648, (-0.15, -0.38)),
         ("Slope Base", 44.53, -125.39, (-0.12, 0.26)),
         ("Axial Base", 45.83049, -129.75326, (0.15, 0.24))]

OUT = Path(__file__).resolve().parent / "figs" / "site_map.png"


def fetch():
    req = urllib.request.Request(URL, headers={"User-Agent": "Mozilla/5.0 (compatible; argosy-poster/1.0)"})
    with urllib.request.urlopen(req, timeout=300) as r:
        text = r.read().decode("utf-8")
    df = pd.read_csv(io.StringIO(text), skiprows=[1])          # row 2 holds units
    grid = df.pivot(index="latitude", columns="longitude", values="altitude").sort_index()
    return grid.columns.values, grid.index.values, grid.values


def main():
    lon, lat, alt = fetch()
    # classes: deep (< -2000), slope (-2000..-200), shelf (-200..0), land (>= 0)
    bounds = [-1e5, -2000, -200, 0, 1e5]
    cmap = ListedColormap(["#1f4e8c", "#6fa8d6", "#bfe3f2", "#ddd3bc"])
    norm = BoundaryNorm(bounds, cmap.N)

    fig, ax = plt.subplots(figsize=(5, 3.4))
    ax.pcolormesh(lon, lat, alt, cmap=cmap, norm=norm, shading="auto", rasterized=True)
    ax.contour(lon, lat, alt, levels=[0], colors="#4a4a4a", linewidths=0.6)
    for name, la, lo, (dx, dy) in SITES:
        ax.plot(lo, la, marker="*", ms=20, mfc="#ffd23f", mec="black", mew=0.8, zorder=5)
        ax.text(lo + dx, la + dy, name, fontsize=15, fontweight="bold", color="white",
                ha="left" if dx >= 0 else "right", va="center", linespacing=0.95, zorder=6,
                bbox=dict(boxstyle="round,pad=0.15", fc=(0, 0, 0, 0.35), ec="none"))
    ax.text(-123.75, 45.3, "Oregon", fontsize=13, rotation=90, ha="center", va="center", color="#4a4a4a")
    ax.set_xlim(*LON)
    ax.set_ylim(*LAT)
    ax.set_aspect(1 / np.cos(np.deg2rad(np.mean(LAT))))       # equal km in x and y
    ax.tick_params(labelsize=11)
    ax.set_xticks([-130, -128, -126, -124])
    ax.set_xticklabels(["130W", "128W", "126W", "124W"])
    ax.set_yticks([44, 45, 46])
    ax.set_yticklabels(["44N", "45N", "46N"])
    ax.legend(handles=[Patch(color="#bfe3f2", label="shelf (< 200 m)"),
                       Patch(color="#6fa8d6", label="slope (200-2000 m)"),
                       Patch(color="#1f4e8c", label="deep (> 2000 m)")],
              loc="lower left", fontsize=10.5, framealpha=0.85)
    fig.tight_layout(pad=0.2)
    fig.savefig(OUT, dpi=300)
    print("written:", OUT)


if __name__ == "__main__":
    main()
