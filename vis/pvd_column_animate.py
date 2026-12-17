"""pvd_column_animate.py -- 3-D animation of progressive vector diagrams (PVDs) down the water column.

A 200 m vertical pole stands at the profiler site. For each ADCP depth bin, the hourly mean current
is integrated forward in time, hour by hour, to give that bin's PVD (a pseudo-trajectory: it applies
the current measured AT the site to water that has moved away, so it is Eulerian, not a true
water-following path; see EpipelagicStructure.md, "Currents"). Each frame adds one hour.

What to look for:
  - consistency: all depths drift together -> the column moves as a slab (little shear);
  - dispersion: paths fan out with depth -> vertical shear spreads the column horizontally;
  - loops: tidal / inertial oscillation (semidiurnal 12.4 h, inertial ~17 h at 44.5 N).
The grey "deformed pole" joins the current head of every depth: where the pole would be if each
level had been carried by its own current. Water is drawn as transparent; horizontal and vertical
scales differ (km vs m).

Sequence: one frame per hour while the camera pans (--azim to --azim-end); hold --hold-s seconds;
pan over --pan-s seconds down to a side view (elevation 0, looking west along the east axis, near-
orthographic), which shows the MLD discs edge-on, north left to right, as a depth history; hold; pan up over --pan-s seconds to map view (looking straight down,
north up, east right); hold again. Outputs are also copied to --copy-to (default ~/D) if it exists.
The PNG is the last propagation frame (before the hold and pan).

MLD discs (--mld-discs): for every profile in the window with an MLD label, a semi-transparent
horizontal disc appears at the pole, at the profile's mean MLD (temperature, salinity, DO science
labels; "No MLD"/unavailable labels ignored), in the hour the profile was taken. It then drifts with
the PVD at that depth (the current interpolated to the MLD). Radius = |current at the MLD| at
emission x the time to the next profile (previous gap for the last one): roughly how far the water at
the MLD moves between profiles. Approximate by design. Output name gets an "_mld" suffix.

Input: hourly NetCDF(s) with u, v (m/s) on (time, depth), as written by the ADCP hourly step
(e.g. ~/ooi/sb/analysis/currents/adcptd_hourly_20241001.nc). Several files are concatenated in time.

Usage:
  python ~/argosy/vis/pvd_column_animate.py                       # all adcptd_hourly_*.nc at sb
  python ~/argosy/vis/pvd_column_animate.py --src <file.nc> --azim 45 --elev 25 --fps 6
Output: ~/ooi/<site>/visualizations/pvd_column_<site>_<start>_<end>.mp4 (+ a final-frame .png)
"""
import argparse
import glob
import os
import shutil
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation
import numpy as np
import pandas as pd
import xarray as xr
from mpl_toolkits.mplot3d.art3d import Poly3DCollection

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import ooipaths as op  # noqa: E402


def load(paths, t0=None, hours=None):
    """Open the hourly files that overlap [t0, t0 + hours) and join them in time. Files with a
    different depth grid (e.g. another deployment) are interpolated onto the first file's grid,
    so depth bins from different files are never mixed into a union with gaps."""
    sets = []
    for p in sorted(paths):
        d = xr.open_dataset(p).sortby("depth")
        if t0 is not None:
            t1 = t0 + np.timedelta64(hours, "h")
            if not ((d["time"].values >= t0) & (d["time"].values < t1)).any():
                continue
        sets.append(d)
    if not sets:
        raise SystemExit("no hourly current file overlaps the requested window")
    z0 = sets[0]["depth"].values
    sets = [d if np.array_equal(d["depth"].values, z0) else d.interp(depth=z0) for d in sets]
    return xr.concat(sets, dim="time").sortby("time")


MLD_SENSORS = ("temperature", "salinity", "dissolvedoxygen")
SIDE_FOCAL = 8.0      # focal length in the side view (1 = default perspective; large -> orthographic)


def mld_discs(site, t, z, u, v, x, y):
    """One dict per labelled profile in the window: emission hour, depth, radius, drift track."""
    p = op.metadata_dir(site, "annotations") / f"mld_labels_{site}_science_R.csv"
    lab = pd.read_csv(p)
    lab = lab[lab["sensor"].isin(MLD_SENSORS)]
    lab = lab.sort_values("reviewed_at").drop_duplicates(["gpi", "sensor"], keep="last")
    flag = lambda c: lab[c].astype(str).str.lower() == "true"
    lab = lab.assign(mld_depth=pd.to_numeric(lab["mld_depth"], errors="coerce"))
    lab = lab[~flag("no_mld_recorded") & ~flag("xud_recorded") & lab["mld_depth"].notna()]
    lab = lab.assign(ts=pd.to_datetime(lab["timestamp"], format="ISO8601"))   # mixed s / ns precision
    g = (lab.groupby("gpi").agg(ts=("ts", "min"), mld=("mld_depth", "mean"), n=("sensor", "count"))
         .sort_values("ts"))
    nt = x.shape[0]
    hrs = (g["ts"].values.astype("datetime64[ns]") - t[0]) / np.timedelta64(1, "h")
    keep = (hrs >= 0) & (hrs <= nt - 1)
    g, hrs = g[keep], hrs[keep]
    if g.empty:
        return []
    gaps = np.diff(hrs)
    spacing = np.append(gaps, gaps[-1] if len(gaps) else 2.5)      # hours to the next profile
    discs = []
    for (gpi, row), h, dth in zip(g.iterrows(), hrs, spacing):
        ke = int(min(round(h), nt - 1))
        ui = min(ke, u.shape[0] - 1)                                 # the hour starting at emission
        um, vm = np.interp(row.mld, z, u[ui]), np.interp(row.mld, z, v[ui])
        speed = float(np.hypot(um, vm))
        xm = np.array([np.interp(row.mld, z, x[k]) for k in range(nt)])
        ym = np.array([np.interp(row.mld, z, y[k]) for k in range(nt)])
        discs.append(dict(gpi=gpi, ts=row.ts, ke=ke, z=float(row.mld), n=int(row.n), speed=speed,
                          dt_h=float(dth), r=speed * dth * 3600.0 / 1000.0,
                          cx=xm - xm[ke], cy=ym - ym[ke]))
    return discs


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--site", default="sb")
    ap.add_argument("--src", nargs="*", default=None, help="hourly NetCDF file(s) with u, v (time, depth)")
    ap.add_argument("--elev", type=float, default=25.0, help="camera elevation (deg)")
    ap.add_argument("--azim", type=float, default=45.0, help="start azimuth (matplotlib deg: 45 = from the northeast)")
    ap.add_argument("--azim-end", type=float, default=20.0,
                    help="end azimuth; 20 = 70 deg east of north (east-northeast). Pans linearly; 70 = north-northeast")
    ap.add_argument("--start", default=None, help="window start (UTC, e.g. 2024-01-01); default first hour")
    ap.add_argument("--hours", type=int, default=48, help="window length in hours")
    ap.add_argument("--site-name", default="Slope Base")
    ap.add_argument("--fps", type=int, default=6)
    ap.add_argument("--hold-s", type=float, default=5.0, help="hold after the PVDs finish, and again at map view (s)")
    ap.add_argument("--pan-s", type=float, default=3.0, help="duration of each camera pan (s)")
    ap.add_argument("--copy-to", default="~/D", help="also copy the mp4 + png here if the folder exists ('' = off)")
    ap.add_argument("--zmax", type=float, default=200.0)
    ap.add_argument("--out", default=None)
    ap.add_argument("--origin", choices=["south", "auto"], default="south",
                    help="south: pole centred E-W near the southern edge (northward flow); "
                         "auto: box centred on the paths")
    ap.add_argument("--mld-discs", action="store_true",
                    help="add a drifting disc per profile at its mean MLD (T, S, DO labels)")
    args = ap.parse_args()

    paths = args.src or glob.glob(os.path.join(op.analysis_dir("currents", site=args.site), "adcptd_hourly_*.nc"))
    if not paths:
        raise SystemExit("No hourly current files found; pass --src.")
    t0 = np.datetime64(args.start) if args.start else None
    ds = load(paths, t0, args.hours)
    if t0 is None:
        t0 = ds["time"].values[0]
    ds = ds.sel(time=slice(t0, t0 + np.timedelta64(args.hours, "h") - np.timedelta64(1, "s")))
    if ds.sizes["time"] == 0:
        raise SystemExit("no hourly data in the requested window")
    t = ds["time"].values
    z = ds["depth"].values.astype(float)
    u = ds["u"].values.astype(float)          # (time, depth), m/s, east
    v = ds["v"].values.astype(float)          # north
    n_nan = int(np.isnan(u).sum())
    u, v = np.nan_to_num(u), np.nan_to_num(v)  # a missing hour = no displacement that hour
    dt = 3600.0
    # PVD positions in km at the END of each hour; prepend the origin.
    x = np.vstack([np.zeros(len(z)), np.cumsum(u * dt, axis=0) / 1000.0])
    y = np.vstack([np.zeros(len(z)), np.cumsum(v * dt, axis=0) / 1000.0])
    nt = x.shape[0]

    discs = mld_discs(args.site, t, z, u, v, x, y) if args.mld_discs else []
    if args.mld_discs:
        print(f"MLD discs: {len(discs)} profiles with an MLD in the window")
        print("  gpi    time (UTC)        MLD (m)  n  speed (m/s)  gap (h)  radius (km)")
        for d in discs:
            print(f"  {d['gpi']}  {str(d['ts'])[:16]}  {d['z']:6.1f}  {d['n']}  {d['speed']:8.3f}"
                  f"  {d['dt_h']:7.2f}  {d['r']:8.2f}")
    # Extents use only positions after each disc appears (cx/cy before emission are never drawn).
    ex_x = [x.min(), x.max()] + [f(d["cx"][d["ke"]:]) + s * d["r"] for d in discs for f, s in ((np.min, -1), (np.max, 1))]
    ex_y = [y.min(), y.max()] + [f(d["cy"][d["ke"]:]) + s * d["r"] for d in discs for f, s in ((np.min, -1), (np.max, 1))]

    # Square horizontal box that fits every path; the pole sits wherever the origin falls, so the
    # box is biased toward the direction the water went (more room for the paths).
    if args.origin == "south":
        # Pole centred east-west and near the southern edge: room for a mostly northward drift.
        w = max(abs(min(ex_x)), abs(max(ex_x)))               # half-width needed east-west
        s, n = max(0.0, -min(ex_y)), max(0.0, max(ex_y))      # room needed south / north of the pole
        side = max(2 * w, n + s, 1.0) * 1.1
        margin = max(0.06 * side, s + 0.03 * side)
        side = max(side, (n + margin) * 1.03)
        xl, yl = (-side / 2, side / 2), (-margin, side - margin)
        lim = side / 2
    else:
        cx, cy = 0.5 * (min(ex_x) + max(ex_x)), 0.5 * (min(ex_y) + max(ex_y))
        half = 0.55 * max(max(ex_x) - min(ex_x), max(ex_y) - min(ex_y), 1.0)
        xl, yl = (cx - half, cx + half), (cy - half, cy + half)
        lim = half
    colors = [tuple(c) for c in plt.cm.viridis(np.linspace(0, 0.95, len(z)))]  # tuples: mplot3d scatter rejects array colors

    fig = plt.figure(figsize=(9, 9))
    ax = fig.add_subplot(111, projection="3d")
    ax.view_init(elev=args.elev, azim=args.azim)
    ax.set_box_aspect((1, 1, 1.25))

    def setup():
        ax.cla()
        ax.set_xlim(*xl)
        ax.set_ylim(*yl)
        ax.set_zlim(args.zmax, 0)
        ax.set_xlabel("east (km)")
        ax.set_ylabel("north (km)")
        ax.set_zlabel("depth (m)")
        ax.plot([0, 0], [0, 0], [0, args.zmax], color="black", lw=2.5)          # the pole
        ax.plot(list(xl), [0, 0], [0, 0], color="grey", lw=0.4, ls=":")        # surface E-W through the pole
        ax.plot([0, 0], list(yl), [0, 0], color="grey", lw=0.4, ls=":")        # surface N-S through the pole

    n_hold = int(round(args.hold_s * args.fps))
    n_pan = max(1, int(round(args.pan_s * args.fps)))

    def view_for(f):
        """Camera (elev, azim, focal length) for animation frame f: propagation pan, hold, pan down to
        the side view, hold, pan up to map view (looking straight down, north up, east right), hold.
        Side view: elevation 0, looking west along the east axis (line of sight in the depth-east
        plane), so north runs left to right and the drifting discs read as a time series. The focal
        length ramps up to SIDE_FOCAL there (near-orthographic: discs edge-on, no top/bottom faces)."""
        ease = lambda i: 0.5 - 0.5 * np.cos(np.pi * (i + 1) / n_pan)
        if f < nt:
            return args.elev, args.azim + (args.azim_end - args.azim) * f / max(nt - 1, 1), 1.0
        f -= nt
        if f < n_hold:
            return args.elev, args.azim_end, 1.0
        f -= n_hold
        if f < n_pan:                                            # oblique -> side view
            s = ease(f)
            return args.elev * (1.0 - s), args.azim_end * (1.0 - s), 1.0 + (SIDE_FOCAL - 1.0) * s
        f -= n_pan
        if f < n_hold:
            return 0.0, 0.0, SIDE_FOCAL
        f -= n_hold
        if f < n_pan:                                            # side view -> map view
            s = ease(f)
            return 90.0 * s, -90.0 * s, SIDE_FOCAL + (1.0 - SIDE_FOCAL) * s
        return 90.0, -90.0, 1.0

    def frame(f):
        k = min(f, nt - 1)
        setup()
        for j, c in enumerate(colors):
            ax.plot(x[: k + 1, j], y[: k + 1, j], np.full(k + 1, z[j]), color=c, lw=1.0)
            ax.scatter([x[k, j]], [y[k, j]], [z[j]], color=c, s=10)
        ax.plot(x[k], y[k], z, color="grey", lw=1.2, alpha=0.8)                 # deformed pole
        th = np.linspace(0, 2 * np.pi, 49)
        for d in discs:                                                         # MLD discs, drifting
            if k < d["ke"]:
                continue
            px = d["cx"][k] + d["r"] * np.cos(th)
            py = d["cy"][k] + d["r"] * np.sin(th)
            ax.add_collection3d(Poly3DCollection([list(zip(px, py, np.full_like(px, d["z"])))],
                                                 facecolors=[(1.0, 0.55, 0.1, 0.18)],
                                                 edgecolors=[(0.85, 0.35, 0.0, 0.7)], linewidths=0.7))
        el, az, fl = view_for(f)
        ax.view_init(el, az)
        try:
            ax.set_proj_type("persp", focal_length=fl)
        except TypeError:                                # matplotlib < 3.6: no focal length
            pass
        ax.set_title(title, fontsize=12)
        return []

    d0 = np.datetime64(t[0], "D").astype(object)
    title = (f"PVD(z) {args.site_name} {d0.day}-{d0.strftime('%b').upper()}-{d0.year} "
             f"{nt - 1} h ({(nt - 1) / 24:.1f} days)")
    print(title)
    print(" hour  mean displacement (km)  spread across depths (km, rms about the mean)")
    for kk in range(0, nt, 6):
        mx, my = x[kk].mean(), y[kk].mean()
        print(f" {kk:4d}  {np.hypot(mx, my):8.2f}               {np.sqrt(np.mean((x[kk] - mx) ** 2 + (y[kk] - my) ** 2)):8.2f}")
    vis = op.visualizations_dir(args.site)
    tag = f"{str(t[0])[:10].replace('-', '')}_{str(t[-1])[:10].replace('-', '')}"
    out = Path(args.out) if args.out else Path(vis) / f"pvd_column_{args.site}_{tag}{'_mld' if discs else ''}.mp4"
    out.parent.mkdir(parents=True, exist_ok=True)
    anim = FuncAnimation(fig, frame, frames=nt + 3 * n_hold + 2 * n_pan, blit=False)
    anim.save(str(out), writer="ffmpeg", fps=args.fps, dpi=110)
    frame(nt - 1)
    fig.savefig(out.with_suffix(".png"), dpi=110)
    print(f"hours: {nt - 1}; depth bins: {len(z)} ({z.min():.0f}-{z.max():.0f} m); "
          f"missing (u) values filled as no motion: {n_nan}")
    print(f"final displacement range across depths: {np.hypot(x[-1], y[-1]).min():.1f}-"
          f"{np.hypot(x[-1], y[-1]).max():.1f} km; axis half-width {lim:.1f} km")
    print("written:", out, "and", out.with_suffix(".png"))
    if args.copy_to:
        dest = Path(args.copy_to).expanduser()
        if dest.is_dir():
            for src in (out, out.with_suffix(".png")):
                shutil.copy2(src, dest / src.name)
            print("copied to:", dest)
        else:
            print(f"copy skipped: {dest} is not a folder")


if __name__ == "__main__":
    main()
