"""
xeno_sst_batch.py -- run xeno_sst.run() for every site-year and tabulate the skill scores.

Uses the label-free series ("all" profiles, top deeper than 15 m dropped) everywhere so
the three sites are scored the same way. Skips a site whose inputs are missing.

Inputs per site (built by plume/ scripts, run with ARGOSY_SITE=<site>):
    ~/ooi/<site>/metadata/features/surface_extract_<sitename>.csv   (plume/surface_extract.py)
    ~/ooi/<site>/metadata/external/satellite_sst_<sitename>.csv     (plume/fetch_sst.py)

Outputs:
    ~/ooi/<site>/metadata/features/xeno_sst_<site>_<year>_daily_nolabels.csv  (per site-year)
    ~/ooi/<site>/metadata/features/xeno_sst_<site>_summary.csv                (scores per year)
    printed site x year table of SS_clim

Usage:
    python ~/argosy/xeno/xeno_sst_batch.py                    # sb oo ab, 2015-2025
    python ~/argosy/xeno/xeno_sst_batch.py --sites sb --years 2016 2024
"""
import argparse
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import xeno_sst as xs


def main():
    ap = argparse.ArgumentParser(description="Skill of SP surface temperature vs CRW SST, all site-years")
    ap.add_argument("--sites", nargs="+", default=["sb", "oo", "ab"])
    ap.add_argument("--years", nargs=2, type=int, default=[2015, 2025], metavar=("FIRST", "LAST"))
    a = ap.parse_args()

    allrows = []
    for site in a.sites:
        missing = [p for p in (xs.surface_csv(site), xs.sst_csv(site)) if not p.exists()]
        if missing:
            print(f"### {site}: skipped, missing {', '.join(str(p) for p in missing)}")
            continue
        rows = []
        for year in range(a.years[0], a.years[1] + 1):
            rows += xs.run(site, year, ignore_labels=True, make_chart=False)
        if rows:
            df = pd.DataFrame(rows)
            out = xs.op.metadata_dir(site, "features") / f"xeno_sst_{site}_summary.csv"
            df.to_csv(out, index=False, float_format="%.4f")
            print(f"Summary -> {out}")
            allrows += rows

    if not allrows:
        return
    df = pd.DataFrame(allrows)
    print("\nSS_clim (skill vs CRW climatology), label-free, top > "
          f"{xs.DEEP_TOP_M:g} m dropped; days in parentheses")
    cell = df.apply(lambda r: f"{r.ss_clim:+.2f} ({r.n_rows})", axis=1)
    print(df.assign(cell=cell).pivot(index="year", columns="site", values="cell")
          .reindex(columns=[s for s in a.sites if s in df.site.values]).fillna("-").to_string())
    print("\nMedian SS_clim by site:", df.groupby("site")["ss_clim"].median().round(2).to_dict())


if __name__ == "__main__":
    main()
