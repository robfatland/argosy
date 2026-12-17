"""
xeno_sst.py -- xeno-coincidence setup: shallow-profiler (SP) surface temperature vs CRW SST.

Slope Base, one year (default 2024), temperature only.

SP surface temperature = temp_mean of the 10 shallowest valid points of each profile
(from plume/surface_extract.py; no depth filtering). Each profile is tagged with its
human MLD label class (temperature sensor, science labels):

    mld      -- MLD picked as a depth       (higher confidence the top is mixed)
    no_mld   -- labeled "No MLD"            (lower confidence: slanted/stratified top)
    no_data  -- labeled unavailable (xud)   (excluded from the table)
    unlabeled-- no label for this profile   (excluded from the table)

The mld and no_mld classes are kept as two separate SP temperature series so each can be
scored against satellite SST on its own.

Daily mode (default): one row per (UTC date, class). sp_temp = mean of that day's profile
values; sp_temp_std = std across those profiles (ddof=1, NaN when n=1); sp_within_std =
mean of the per-profile std of the 10 points.
Per-profile mode (--per-profile): one row per profile; sp_temp_std = within-profile std.

CRW SST is one analysed value per day (stamped 12:00 UTC), matched on UTC date.

Deep tops: by default every PROFILE whose shallowest depth exceeds DEEP_TOP_M is dropped before
daily averaging (simple cut; depth-based weighting is the backup idea). --keep-deep-tops keeps
them; then a row is flagged deep_top when its (median) shallowest depth exceeds DEEP_TOP_M, and
flagged rows are drawn as hollow markers.

Skill (mean-squared-error skill score, SS = 1 - MSE_sp / MSE_baseline; 1 = perfect,
0 = no better than the baseline, < 0 = worse):
    climatology baseline -- predict SST with the CRW day-of-year climatology built from all
                            OTHER years (31-day circular smoothing). Asks: does SP follow the
                            day-to-day departures of SST from its normal seasonal cycle?
    shuffled baseline    -- pair each SP value with SST from a random matched day of the same
                            year (exact expectation over all pairings, no random draw). Weak
                            baseline: beats only a series that ignores time entirely.
The chart shows a running climatology skill (first series: MLD, or "all" with --ignore-labels; centred RUN_WINDOW, at least
RUN_MIN_DAYS days) as a fixed colour band along the top of each panel (colours: SKILL_BANDS).

Outputs:
    ~/ooi/sb/metadata/features/xeno_sst_sb_<year>_{daily|profile}.csv
    ~/ooi/sb/visualizations/xeno_sst_sb_<year>.png   (square, sub-ranges collapse the summer gap)

Usage:
    python ~/argosy/xeno/xeno_sst.py                 # 2024, daily table + chart
    python ~/argosy/xeno/xeno_sst.py --per-profile   # per-profile table (chart still daily)
    python ~/argosy/xeno/xeno_sst.py --site oo --year 2022 --no-chart   # oo/ab: labels ignored automatically
    python ~/argosy/xeno/xeno_sst.py --year 2023 --ignore-labels
        # no MLD labels: every profile in one series "all"; outputs get a _nolabels suffix
"""
import argparse
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")  # headless; must precede pyplot import
import matplotlib.dates as mdates
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

sys.path.insert(0, str(Path("~/argosy").expanduser()))
import ooipaths as op

# Long site names used in the plume/ input filenames (surface_extract.py, fetch_sst.py).
SITE_NAMES = {"sb": "slopebase", "oo": "oregonoffshore", "ab": "axialbase"}
LABELLED_SITES = ("sb",)             # MLD science labels exist only for Slope Base


def surface_csv(site):
    return op.metadata_dir(site, "features") / f"surface_extract_{SITE_NAMES[site]}.csv"


def sst_csv(site):
    return op.metadata_dir(site, "external") / f"satellite_sst_{SITE_NAMES[site]}.csv"


def label_csv(site):
    return op.metadata_dir(site, "annotations") / f"mld_labels_{site}_science_R.csv"

CLASSES = ["mld", "no_mld"]          # the two series carried into the table
COLORS = {"mld": "#1f77b4", "no_mld": "#ff7f0e", "all": "#1f77b4"}
LABELS = {"mld": "SP, MLD present", "no_mld": "SP, No MLD", "all": "SP, all profiles"}

DEEP_TOP_M = 15.0                    # shallowest depth (m) beyond which the top is "deep"
Y_BOTTOM = 10.0                      # common temperature axis floor (C)
Y_TOP = 20.0                         # common temperature axis ceiling (C); leaves room for the band
BAND_Y0, BAND_H = 19.3, 0.6          # running-skill colour band position (in C axis units)
# CRW SST uncertainty: no per-pixel error field in CoralTemp v3.1 (ERDDAP noaacrwsstDaily).
# Use the source analysis (NOAA Geo-Polar Blended night-only SST) validation vs drifting and
# moored buoys: bias -0.03 K, std 0.4 K (global, Dec 2011; eastcoast.coastwatch.noaa.gov/cw_geopolar_sst.php).
SST_STD = 0.4
CRW_NAME = "NOAA Coral Reef Watch (CRW) CoralTemp v3.1 SST"

RUN_WINDOW = "15D"                   # running-skill window (centred)
RUN_MIN_DAYS = 5
# (upper bound, colour, label); SS below 0 is red, 0-0.5 blue, above 0.5 green
SKILL_BANDS = [(0.0, "#d62728", "SS < 0"), (0.5, "#1f4fbf", "0 <= SS < 0.5"),
               (np.inf, "#2ca02c", "SS >= 0.5")]

# Sub-ranges for the chart (month_start, month_end inclusive); the summer gap is skipped.
SUBRANGES = [(1, 2), (3, 5), (8, 10), (11, 12)]


def load_profiles(year, site, ignore_labels=False):
    """SP surface temps for one year, each tagged with its MLD label class
    (or the single class "all" when ignore_labels is set)."""
    sp = pd.read_csv(surface_csv(site), parse_dates=["timestamp"])
    sp["timestamp"] = pd.to_datetime(sp["timestamp"], utc=True)
    sp = sp[sp["timestamp"].dt.year == year].copy()
    sp["date"] = sp["timestamp"].dt.tz_convert(None).dt.normalize()
    if ignore_labels:
        sp["mld_class"] = "all"
        sp["mld_depth"] = np.nan
        return sp

    lab = pd.read_csv(label_csv(site))
    lab = lab[lab["sensor"] == "temperature"].copy()
    lab = lab.sort_values("reviewed_at").drop_duplicates("gpi", keep="last")  # latest review wins
    no_mld = lab["no_mld_recorded"].astype(str).str.lower() == "true"
    xud = lab["xud_recorded"].astype(str).str.lower() == "true"
    has_depth = pd.to_numeric(lab["mld_depth"], errors="coerce").notna()
    lab["mld_class"] = np.select([xud, no_mld, has_depth], ["no_data", "no_mld", "mld"], "no_data")
    lab["mld_depth"] = pd.to_numeric(lab["mld_depth"], errors="coerce").where(lab["mld_class"] == "mld")

    sp = sp.merge(lab[["gpi", "mld_class", "mld_depth"]], on="gpi", how="left")
    sp["mld_class"] = sp["mld_class"].fillna("unlabeled")
    return sp


def load_sst(year, site):
    """Daily CRW SST plus a day-of-year climatology built from all other years."""
    sst = pd.read_csv(sst_csv(site), parse_dates=["timestamp"])
    sst["date"] = pd.to_datetime(sst["timestamp"], utc=True).dt.tz_convert(None).dt.normalize()
    sst["doy"] = sst["date"].dt.dayofyear.clip(upper=365)
    other = sst[sst["date"].dt.year != year]
    clim = other.groupby("doy")["sst_degC"].mean().reindex(range(1, 366)).interpolate()
    wrapped = pd.concat([clim.iloc[-15:], clim, clim.iloc[:15]])        # circular smoothing
    clim = wrapped.rolling(31, center=True).mean().iloc[15:-15]
    sst["sst_clim"] = sst["doy"].map(clim)
    return sst[["date", "sst_degC", "sst_clim"]]


def daily_table(sp):
    g = sp[sp["mld_class"].isin(CLASSES)].groupby(["date", "mld_class"])
    d = g.agg(n_profiles=("temp_mean", "count"),
              sp_temp=("temp_mean", "mean"),
              sp_temp_std=("temp_mean", "std"),
              sp_within_std=("temp_std", "mean"),
              obs_depth_median=("obs_depth_m", "median"),
              mld_depth_median=("mld_depth", "median")).reset_index()
    d["deep_top"] = d["obs_depth_median"] > DEEP_TOP_M
    return d


def profile_table(sp):
    p = sp[sp["mld_class"].isin(CLASSES)].rename(
        columns={"temp_mean": "sp_temp", "temp_std": "sp_temp_std", "obs_depth_m": "obs_depth"})
    p = p[["date", "timestamp", "gpi", "mld_class", "sp_temp", "sp_temp_std",
           "n_points", "obs_depth", "mld_depth"]].copy()
    p["deep_top"] = p["obs_depth"] > DEEP_TOP_M
    return p


def add_sst(tab, sst):
    tab = tab.merge(sst, on="date", how="left")
    tab["sp_minus_sst"] = tab["sp_temp"] - tab["sst_degC"]
    return tab


def skill_scores(t):
    """Return (n, SS vs climatology, SS vs shuffled SST) for rows with SST."""
    t = t.dropna(subset=["sp_temp", "sst_degC", "sst_clim"])
    if len(t) < 2:
        return len(t), np.nan, np.nan
    sp, obs = t["sp_temp"].to_numpy(), t["sst_degC"].to_numpy()
    mse_sp = np.mean((sp - obs) ** 2)
    mse_clim = np.mean((t["sst_clim"].to_numpy() - obs) ** 2)
    mse_shuf = np.mean((sp[:, None] - obs[None, :]) ** 2)   # every SP value vs every day's SST
    return len(t), 1 - mse_sp / mse_clim, 1 - mse_sp / mse_shuf


def running_skill(daily, cls):
    """Centred running climatology skill for one series, indexed by date."""
    t = daily[daily["mld_class"] == cls].dropna(subset=["sp_temp", "sst_degC", "sst_clim"])
    t = t.set_index("date").sort_index()
    e_sp = (t["sp_temp"] - t["sst_degC"]) ** 2
    e_cl = (t["sst_clim"] - t["sst_degC"]) ** 2
    r = dict(window=RUN_WINDOW, center=True, min_periods=RUN_MIN_DAYS)
    return 1 - e_sp.rolling(**r).mean() / e_cl.rolling(**r).mean()


def summarize(sp, tab):
    """Print scores per class and return them as a list of dicts."""
    rows = []
    print("Profiles by MLD class:", sp["mld_class"].value_counts().to_dict())
    for c in CLASSES:
        t = tab[tab["mld_class"] == c].dropna(subset=["sp_minus_sst"])
        if t.empty:
            continue
        d = t["sp_minus_sst"]
        n, ss_c, ss_s = skill_scores(t)
        rows.append(dict(mld_class=c, n_rows=len(t), n_profiles=int((sp["mld_class"] == c).sum()),
                         bias=d.mean(), rmse=np.sqrt((d ** 2).mean()),
                         r=t["sp_temp"].corr(t["sst_degC"]), ss_clim=ss_c, ss_shuffle=ss_s))
        print(f"  {c:7s} rows={len(t):5d} (deep_top={int(t['deep_top'].sum())})  "
              f"bias={d.mean():+.3f} C  RMSE={np.sqrt((d ** 2).mean()):.3f} C  "
              f"r={t['sp_temp'].corr(t['sst_degC']):.3f}  "
              f"SS_clim={ss_c:+.3f}  SS_shuffle={ss_s:+.3f}")
        s = t[~t["deep_top"]]
        n2, ss_c2, ss_s2 = skill_scores(s)
        print(f"  {'':7s} without deep tops: rows={n2}  SS_clim={ss_c2:+.3f}  SS_shuffle={ss_s2:+.3f}")
    print(f"  SS = 1 - MSE_sp/MSE_baseline. deep_top = top deeper than {DEEP_TOP_M:g} m.")
    return rows


def skill_band(ax, rs):
    """Draw running skill as a fixed-height band at the top of the panel, coloured by SKILL_BANDS.
    Each day with a running-skill value gets a 1-day-wide cell; days without one stay blank."""
    rs = rs.dropna()
    if rs.empty:
        return
    x0 = mdates.date2num((rs.index - pd.Timedelta(hours=12)).to_pydatetime())
    cols = [next(c for ub, c, _ in SKILL_BANDS if v < ub) for v in rs.to_numpy()]
    ax.broken_barh([(x, 1.0) for x in x0], (BAND_Y0, BAND_H), facecolors=cols, edgecolor="none")


def chart(daily, sst, year, site, out_png):
    rs = running_skill(daily, CLASSES[0])
    fig, axes = plt.subplots(len(SUBRANGES), 1, figsize=(12, 12))
    for ax, (m0, m1) in zip(axes, SUBRANGES):
        t0 = pd.Timestamp(year, m0, 1)
        t1 = pd.Timestamp(year, m1, 1) + pd.offsets.MonthEnd(1) + pd.Timedelta(days=1)
        s = sst[(sst["date"] >= t0) & (sst["date"] < t1)]
        ax.fill_between(s["date"], s["sst_degC"] - SST_STD, s["sst_degC"] + SST_STD, color="0.55",
                        alpha=0.25, lw=0, label=f"CRW SST +/- {SST_STD:g} C (source std vs buoys)")
        ax.plot(s["date"], s["sst_clim"], color="#6a3d9a", lw=2.2, ls=(0, (6, 3)),
                label="CRW SST climatology (other years, 31-day smooth)")
        ax.plot(s["date"], s["sst_degC"], color="k", lw=1.6,
                label="CRW SST: NOAA Coral Reef Watch CoralTemp, 5 km daily, night-only blend")
        for c in CLASSES:
            d = daily[(daily["mld_class"] == c) & (daily["date"] >= t0) & (daily["date"] < t1)]
            # offset the two classes by +/- 3 h so overlapping error bars stay readable
            x = d["date"] + pd.Timedelta(hours=0 if len(CLASSES) == 1 else (-3 if c == CLASSES[0] else 3))
            for deep in (False, True):
                m = d["deep_top"] == deep
                if not m.any():                           # no empty legend entries
                    continue
                ax.errorbar(x[m], d.loc[m, "sp_temp"], yerr=d.loc[m, "sp_temp_std"], fmt="o",
                            ms=3.5 if not deep else 5, color=COLORS[c], ecolor=COLORS[c],
                            mfc="white" if deep else COLORS[c], mew=1.2, elinewidth=0.8,
                            capsize=0, alpha=0.85,
                            label=(f"{LABELS[c]} (daily mean +/- std)" if not deep
                                   else f"{LABELS[c]}, top > {DEEP_TOP_M:g} m"))
        ax.set_xlim(t0, t1)
        ax.set_ylim(Y_BOTTOM, Y_TOP)
        ax.set_ylabel("T (C)")
        ax.grid(alpha=0.3)
        ax.set_title(f"{t0:%b} - {(t1 - pd.Timedelta(days=1)):%b} {year}", fontsize=10, loc="left")

        skill_band(ax, rs[(rs.index >= t0) & (rs.index < t1)])

    # Skill-score definition in the open space of the top panel, with a connector to the band.
    a0 = axes[0]
    t0 = pd.Timestamp(year, SUBRANGES[0][0], 1)
    a0.annotate(
        r"skill score $= SS = 1 - \dfrac{MSE_{SP}}{MSE_{clim}}$" "\n"
        r"$MSE_{SP}$ = mean of $(SP - SST)^2$ over a centred 15-day window" "\n"
        r"$MSE_{clim}$ = mean of $(climatology - SST)^2$ over the same window" "\n"
        "SS = 1: perfect match.   SS = 0: no better than climatology.   SS < 0: worse",
        xy=(t0 + pd.Timedelta(days=4), BAND_Y0), xytext=(t0 + pd.Timedelta(days=2), 17.9),
        va="top", ha="left", fontsize=9, linespacing=1.6,
        bbox=dict(boxstyle="round,pad=0.4", fc="white", ec="0.5", lw=0.8),
        arrowprops=dict(arrowstyle="-", color="0.3", lw=1.2, shrinkA=0, shrinkB=0))

    h, l = [], []                                         # collect from all panels, no repeats
    for ax in axes:
        for hh, ll in zip(*ax.get_legend_handles_labels()):
            if ll not in l:
                h.append(hh); l.append(ll)
    for _, col, lab in SKILL_BANDS:
        h.append(plt.Rectangle((0, 0), 1, 1, color=col))
        l.append(f"top band: 15-day skill vs climatology ({LABELS[CLASSES[0]]}), {lab}")
    fig.legend(h, l, fontsize=7.5, loc="lower center", ncol=2, frameon=False)
    fig.suptitle(f"{op.SITE_INFO[site][0]} {year}: shallow-profiler surface temperature (top 10 points) vs {CRW_NAME}",
                 fontsize=12)
    fig.tight_layout(rect=(0, 0.085, 1, 1))
    fig.savefig(out_png, dpi=150)
    plt.close(fig)
    print(f"Chart -> {out_png}")


def run(site="sb", year=2024, ignore_labels=False, keep_deep_tops=False, per_profile=False,
        make_chart=True):
    """One site-year: write the table (and chart), return a list of score dicts."""
    global CLASSES
    if site not in LABELLED_SITES:
        ignore_labels = True                             # no MLD labels at oo / ab
    CLASSES = ["all"] if ignore_labels else ["mld", "no_mld"]
    tag = ("_nolabels" if ignore_labels else "") + ("_keepdeep" if keep_deep_tops else "")
    print(f"=== {site} {year} ===")

    sp = load_profiles(year, site, ignore_labels)
    n_all, n_drop = len(sp), 0
    if not keep_deep_tops:                               # simple per-profile cut, before averaging
        deep = sp["obs_depth_m"] > DEEP_TOP_M
        n_drop = int(deep.sum())
        print(f"Dropped {n_drop} of {n_all} profiles with top deeper than {DEEP_TOP_M:g} m")
        sp = sp[~deep]
    if sp.empty:
        print("  no profiles; skipped")
        return []
    sst = load_sst(year, site)
    daily = add_sst(daily_table(sp), sst)
    tab = add_sst(profile_table(sp), sst) if per_profile else daily

    mode = "profile" if per_profile else "daily"
    out_csv = op.metadata_dir(site, "features") / f"xeno_sst_{site}_{year}_{mode}{tag}.csv"
    tab.to_csv(out_csv, index=False, float_format="%.4f")
    print(f"Table -> {out_csv}  ({len(tab)} rows)")
    rows = summarize(sp, tab)
    for r in rows:
        r.update(site=site, year=year, n_profiles_year=n_all, n_dropped_deep=n_drop)

    if make_chart:
        out_png = op.visualizations_dir(site) / f"xeno_sst_{site}_{year}{tag}.png"
        chart(daily, sst, year, site, out_png)
    return rows


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[1])
    ap.add_argument("--site", default="sb", choices=list(SITE_NAMES))
    ap.add_argument("--year", type=int, default=2024)
    ap.add_argument("--per-profile", action="store_true", help="write one row per profile")
    ap.add_argument("--keep-deep-tops", action="store_true",
                    help=f"keep profiles whose top is deeper than {DEEP_TOP_M:g} m (default: drop them)")
    ap.add_argument("--ignore-labels", action="store_true",
                    help="skip MLD labels; score all profiles as one series (forced for oo, ab)")
    ap.add_argument("--no-chart", action="store_true")
    a = ap.parse_args()
    run(a.site, a.year, a.ignore_labels, a.keep_deep_tops, a.per_profile, not a.no_chart)


if __name__ == "__main__":
    main()