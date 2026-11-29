"""
MLD.py — interactive MLD (mixed-layer depth) annotator for the training-dataset workflow.

Standalone TkAgg GUI (matplotlib) in the VisQCInspector.py lineage. Reads a site's BLESSED
candidate list (repo folder ~/argosy/mld_candidates/), shows one sensor's profile at a time,
and lets a human place an MLD by clicking the chart. Labels are written one row per
(gpi, sensor, who) to a per-who CSV in the data tree. Full design: MLDAnnotationPlan.md.

Key behaviors
  - Active sensor: temperature (default) / salinity / density / dissolvedoxygen. Only the
    active sensor's trace is shown; only one MLD is recorded per interaction. Density trace
    is the pp06 `density` shard (potential density deferred).
  - Display State 1 — filter: file data (default) OR file data with the active filter applied.
  - Display State 2 — raw overlay (only when a filter is applied): also draw the raw file data
    in red behind the black filtered trace (red drawn first, overwritten by black), or not.
  - Filters: None / savgol / adaptive_savgol_std / adaptive_savgol_mad, with sliders. The
    window slider runs 3..101 samples; the adaptivity slider runs 0..3 (headroom past 1).
  - A click always COMMITS a real MLD for the current (gpi, sensor, who), overwriting any
    prior value, in BOTH modes. So a pick (marker + line + table row) persists when you switch
    Active sensor and return — enabling quick cross-sensor comparison. The modes differ only
    in what happens after the commit:
      Advance on click:          commit, then advance to the next candidate.
      Stay on click (default):   commit, then remain (click again to reposition).
  - <Advance>: keys on the COMMITTED table, never the transient marker. If a real MLD is
    already on record for (gpi, sensor, who) it is left untouched (Advance never overwrites a
    click with no-MLD); otherwise Advance records an explicit "no MLD recorded". no-MLD is a
    real, necessary annotation (many profiles have no clear mixed layer). To log no-MLD in Stay
    mode: either never click, or click then <Clear pick> then <Advance>.
  - <Clear pick>: resets the current profile's ACTIVE sensor to untouched — clears a pending
    pick and DELETES any committed label for (gpi, sensor, who), so it re-registers as
    unlabeled (marker/line removed; Fwd/Rev-to-Null will find it again).
  - Marker/trace color is per sensor: temperature=red, salinity=green, density=gold, DO=blue.
  - A **right-click** anywhere in the chart is a shortcut for the <Advance> button (commit the
    current sensor's state — real MLD if one exists, else no-MLD — and advance).
  - Navigation: prev/next, <◀ Start> (jump to the very first candidate), plus Forward-to-Null /
    Reverse-to-Null (jump to the next/previous candidate with no label for the ACTIVE sensor by
    the CURRENT who).
  - Session settings (active sensor, filter, sliders, display states, advance mode) persist
    across advances. who is fixed at launch by --who (no UI control).

Recorded per label: continuous click depth (interpolated), raw value AND filtered value at
that depth, sensor, who, filter key + structured params, no_mld_recorded flag, reviewed_at.

Display notes: depth axis runs 0 m (top) to a floor that defaults to 100 m (slider 10..200 m). Returning to an already-labeled
(gpi, sensor) shows the committed MLD as a dashed line plus a dot in the sensor color, so
the User can see it is labeled and where.

Usage:
    python MLD.py                        # site sb, block 5, who C (Chuck), start at first
    python MLD.py --site oo --who R      # Rob labeling Oregon Offshore
    python MLD.py --site oo --year 2018  # start at first 2018 candidate, continue past
    python MLD.py --block-days 7         # use the block07 candidate list

Requires TkAgg + python3-tk (interactive; needs a display). See operational-recipes §3.
"""

import argparse
import sys
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd
import xarray as xr

import matplotlib
matplotlib.use("TkAgg")  # interactive backend; must precede pyplot import
import matplotlib.pyplot as plt
from matplotlib.widgets import Button, RadioButtons, CheckButtons, Slider

from scipy.signal import savgol_filter

# Repo root importable so `import ooipaths` works.
sys.path.insert(0, str(Path("~/argosy").expanduser()))
import ooipaths as op

# ── Constants ─────────────────────────────────────────────────────────────────

MLD_SENSORS = ("temperature", "salinity", "density", "dissolvedoxygen")
SENSOR_LABELS = {
    "temperature": "Temperature (°C)",
    "salinity": "Salinity (PSU)",
    "density": "Density (kg/m³)",
    "dissolvedoxygen": "Dissolved O₂ (µmol/kg)",
}
# Per-sensor color, used for BOTH the profile trace and the committed/pending MLD marker
# so a sensor reads the same everywhere. The raw overlay is drawn red (see draw()).
SENSOR_COLORS = {
    "temperature": "red", "salinity": "green",
    "density": "gold", "dissolvedoxygen": "blue",
}
RADIO_TO_SENSOR = {"Temp": "temperature", "Sal": "salinity",
                   "Density": "density", "DO": "dissolvedoxygen"}

WHO_CODES = ("A", "C", "R", "X")  # C = Chuck (default), R = Rob

FILTERS = ("None", "savgol", "adaptive_savgol_std", "adaptive_savgol_mad")

MAX_DEPTH = 100.0  # depth-axis bottom for the annotation view (0 m top .. 100 m bottom)


def _flag_true(v):
    """Truthiness test for a boolean label flag that is robust to the many forms it can
    take across a round-trip: Python bool, numpy.bool_ (note numpy.bool_(True) is NOT the
    Python True object, so `is True` fails), the strings 'True'/'1', or NaN/''/None."""
    if v is True:
        return True
    if v is False or v is None:
        return False
    try:
        import math
        if isinstance(v, float) and math.isnan(v):
            return False
    except Exception:
        pass
    return str(v).strip().lower() in ("true", "1", "1.0")

LABEL_COLUMNS = [
    "site", "gpi", "timestamp", "sensor",
    "mld_depth", "value_raw", "value_filtered",
    "who", "filter_key", "filter_p1", "filter_p2",
    "no_mld_recorded", "xud_recorded", "reviewed_at",
]


# ── Candidate + label file locations ────────────────────────────────────────────

def blessed_candidates_path(site, block_days):
    return op.ARGOSY_ROOT / "mld_candidates" / f"mld_candidates_{site}_block{block_days:02d}.csv"


def labels_path(site, block_days, who):
    """Per-who label CSV in the data tree; block tag ties it to the candidate set."""
    return (op.metadata_dir(site, "annotations")
            / f"mld_labels_{site}_block{block_days:02d}_{who}.csv")


def science_labels_path(site, who, direction="ascent"):
    """Separate SCIENCE label CSV — never touches training. One per site+who (+direction:
    descent labels go to their own file, mld_labels_<site>_science_descent_<who>.csv)."""
    tag = "science_descent" if direction == "descent" else "science"
    return (op.metadata_dir(site, "annotations")
            / f"mld_labels_{site}_{tag}_{who}.csv")


def load_science_candidates(site, gpi_files, start, end):
    """Enumerate EVERY pp06 GPI whose timestamp falls in [start, end] (contiguous, no block
    sampling), ordered by time. Timestamp per GPI is read once from any available shard."""
    start, end = pd.Timestamp(start), pd.Timestamp(end)
    rows = []
    for gpi, entry in gpi_files.items():
        f = next(iter(entry.values()), None)
        if f is None:
            continue
        try:
            ds = xr.open_dataset(f)
            ts = pd.Timestamp(ds["time"].values[0])
            ds.close()
        except Exception:
            continue
        if start <= ts <= end:
            rows.append({"gpi": int(gpi), "timestamp": ts})
    if not rows:
        raise SystemExit(f"No pp06 profiles for site {site} in [{start.date()}, {end.date()}].")
    df = pd.DataFrame(rows).sort_values("timestamp").reset_index(drop=True)
    return df


def seed_science_from_training(site, who, sci_path, start, end):
    """One-time: if the science CSV does not exist, create it by copying the TRAINING labels
    (block05) whose timestamp falls in [start, end]. Science clicks thereafter never touch
    training. Overlapping re-runs are fine — seeding only happens when the file is absent."""
    if sci_path.exists():
        return
    train_path = labels_path(site, 5, who)
    sci_path.parent.mkdir(parents=True, exist_ok=True)
    if train_path.exists():
        df = pd.read_csv(train_path)
        if "timestamp" in df.columns and len(df):
            ts = pd.to_datetime(df["timestamp"], errors="coerce")
            in_range = df[(ts >= pd.Timestamp(start)) & (ts <= pd.Timestamp(end))]
        else:
            in_range = df.iloc[0:0]
        for c in LABEL_COLUMNS:
            if c not in in_range.columns:
                in_range[c] = "" if c not in ("no_mld_recorded", "xud_recorded") else False
        in_range[LABEL_COLUMNS].to_csv(sci_path, index=False)
        print(f"seeded science CSV from {train_path.name}: {len(in_range)} rows in range "
              f"-> {sci_path.name}")
    else:
        pd.DataFrame(columns=LABEL_COLUMNS).to_csv(sci_path, index=False)
        print(f"no training CSV to seed from; created empty science CSV {sci_path.name}")


# ── Data loading ────────────────────────────────────────────────────────────────

def load_candidates(site, block_days, year=None):
    """Load the blessed candidate list; keep only rows with a selected gpi.

    Returns a DataFrame ordered by timestamp. `year` sets the START index (not a filter):
    the caller begins at the first candidate whose timestamp year >= year.
    """
    path = blessed_candidates_path(site, block_days)
    if not path.exists():
        raise SystemExit(
            f"Blessed candidate file not found: {path}\n"
            f"Generate + bless it first:  python PreSelectProfiles.py "
            f"--site {site} --block-days {block_days} ; ... --bless")
    df = pd.read_csv(path)
    df = df[df["gpi"].notna()].copy()
    df["gpi"] = df["gpi"].astype(int)
    df["timestamp"] = pd.to_datetime(df["timestamp"])
    df = df.sort_values("timestamp").reset_index(drop=True)
    return df


def build_gpi_file_index(site, direction="ascent"):
    """Map gpi -> {sensor: Path} across all pp06 years for the four MLD sensors.
    direction='descent' reads the postproc/pp06_descent tree (V1D shards; see DescentData.md)."""
    idx = {}
    pp06_base = op.postproc_base(site) / ("pp06_descent" if direction == "descent" else "pp06")
    if not pp06_base.exists():
        return idx
    for year_dir in sorted(p for p in pp06_base.iterdir() if p.is_dir() and p.name.isdigit()):
        for sensor in MLD_SENSORS:
            for f in year_dir.glob(f"RCA_{site}_sp_{sensor}_*.nc"):
                parts = f.stem.split("_")
                try:
                    gpi = int(parts[6])
                except (IndexError, ValueError):
                    continue
                idx.setdefault(gpi, {})[sensor] = f
    return idx


def load_profile(gpi_files, gpi, sensor):
    """Load one sensor profile: returns (depth, values) sorted by depth, NaNs dropped.

    depth is positive-down (abs), matching VisQCInspector convention. (None, None) if
    the file is absent or unreadable.
    """
    entry = gpi_files.get(gpi)
    if not entry or sensor not in entry:
        return None, None
    try:
        ds = xr.open_dataset(entry[sensor])
        vals = ds[sensor].values
        depth = np.abs(ds["depth"].values)
        ds.close()
    except Exception:
        return None, None
    valid = ~(np.isnan(vals) | np.isnan(depth))
    vals, depth = vals[valid], depth[valid]
    order = np.argsort(depth)
    return depth[order], vals[order]


# ── Filters ──────────────────────────────────────────────────────────────────────

def _odd(n):
    n = int(round(n))
    return n if n % 2 == 1 else n + 1


def apply_filter(depth, vals, filter_key, p1, p2):
    """Return a filtered copy of `vals` on the same depth grid.

    p1/p2 meanings:
      savgol                : p1 = window length (odd), p2 = polyorder (1..5)
      adaptive_savgol_std   : p1 = base window (odd),   p2 = adaptivity (0..1)
      adaptive_savgol_mad   : p1 = base window (odd),   p2 = adaptivity (0..1)
    `None` returns vals unchanged. Any filter failure falls back to the raw values
    (never crashes the caller). Guards short/degenerate profiles.
    """
    if filter_key == "None" or vals is None or len(vals) < 5:
        return vals
    try:
        return _apply_filter_impl(vals, filter_key, p1, p2)
    except Exception:
        # A degenerate profile or bad param combo should never kill the interaction;
        # fall back to the unfiltered trace.
        return vals


def _apply_filter_impl(vals, filter_key, p1, p2):
    n = len(vals)
    win = _odd(p1)
    win = max(3, min(win, n if n % 2 == 1 else n - 1))
    poly = int(round(p2)) if filter_key == "savgol" else 2
    poly = max(1, min(poly, win - 1))

    if filter_key == "savgol":
        return savgol_filter(vals, win, poly)

    # Adaptive: blend a light (base) and heavy (wide) savgol per-point by local roughness.
    heavy_win = _odd(min(win * 3, n if n % 2 == 1 else n - 1))
    heavy_win = max(win, heavy_win)
    light = savgol_filter(vals, win, min(2, win - 1))
    heavy = savgol_filter(vals, heavy_win, min(2, heavy_win - 1))

    # Local roughness in a rolling window (std or MAD of the residual from `light`).
    resid = vals - light
    half = max(1, win // 2)
    rough = np.zeros(n)
    for i in range(n):
        lo, hi = max(0, i - half), min(n, i + half + 1)
        seg = resid[lo:hi]
        if filter_key == "adaptive_savgol_mad":
            med = np.median(seg)
            rough[i] = np.median(np.abs(seg - med)) * 1.4826
        else:  # std
            rough[i] = np.std(seg)

    # Normalize roughness to a 0..1 weight, THEN scale by adaptivity p2 (>= 0), clipping
    # the per-point weight back to [0, 1]:
    #   p2 = 0  -> weight 0 everywhere (pure light/base trace)
    #   p2 = 1  -> weight tracks normalized local roughness (only the roughest point hits 1)
    #   p2 > 1  -> pushes more of the profile toward the heavy trace (weight saturates at 1
    #             over a wider band); the slider allows up to 3 for headroom.
    # (Previously p2 ran 1..5 and saturated the weight to ~1 everywhere, making the
    # adaptivity control a no-op — see slider range in _build_ui / _sync_slider_ranges.)
    rmax = np.max(rough) if np.max(rough) > 0 else 1.0
    w = np.clip((rough / rmax) * float(p2), 0.0, 1.0)
    return (1.0 - w) * light + w * heavy


# ── Annotator ──────────────────────────────────────────────────────────────────

class MLDAnnotator:
    def __init__(self, site, block_days, who, start_year=None,
                 science=False, sci_start=None, sci_end=None, direction="ascent"):
        self.site = site
        self.block_days = block_days
        self.who = who
        self.science = science
        self.direction = direction
        self.gpi_files = build_gpi_file_index(site, direction)
        # Descent mode: also index the ascent pp06 files, drawn as a faint context trace.
        self.asc_files = build_gpi_file_index(site) if direction == "descent" else None
        if science and direction == "descent":
            # Descent science labels: own CSV, never seeded from (ascent) training labels.
            self.labels_path = science_labels_path(site, who, direction)
            if not self.labels_path.exists():
                self.labels_path.parent.mkdir(parents=True, exist_ok=True)
                pd.DataFrame(columns=LABEL_COLUMNS).to_csv(self.labels_path, index=False)
            self.candidates = load_science_candidates(site, self.gpi_files, sci_start, sci_end)
        elif science:
            # Contiguous time-range mode -> science CSV (seeded once from training), its own
            # candidate list = every pp06 GPI in [sci_start, sci_end]. Never touches training.
            self.labels_path = science_labels_path(site, who)
            seed_science_from_training(site, who, self.labels_path, sci_start, sci_end)
            self.candidates = load_science_candidates(site, self.gpi_files, sci_start, sci_end)
        else:
            self.candidates = load_candidates(site, block_days, start_year)
            if self.candidates.empty:
                raise SystemExit(f"No candidate profiles with a selected gpi for site {site}.")
            self.labels_path = labels_path(site, block_days, who)
        self.labels = self._load_labels()

        # Session state (sticky across advances)
        self.active_sensor = "temperature"
        self.depth_floor = MAX_DEPTH   # adjustable depth-axis bottom (slider, 10..200 m)
        self.filter_key = "None"
        self.p1 = 11.0   # savgol window / adaptive base window
        self.p2 = 2.0    # savgol polyorder / adaptive adaptivity
        self.show_raw_overlay = True
        self.auto_advance = False  # default to Stay-on-click

        # Pending pick (Mode 2): (depth, value_raw, value_filtered) or None
        self.pending = None

        # Start index
        self.idx = self._start_index(start_year)

        self._build_ui()
        self.draw()

    # -- labels I/O --
    def _load_labels(self):
        if self.labels_path.exists():
            df = pd.read_csv(self.labels_path)
            for c in LABEL_COLUMNS:
                if c not in df.columns:
                    # Boolean flags default to False (NOT NaN — bool(NaN) is True, which
                    # would make old rows read as XUD/no-MLD). Other missing cols -> NaN.
                    df[c] = False if c in ("no_mld_recorded", "xud_recorded") else np.nan
            # Normalize the boolean flags so stray NaN/blank/str values read as False.
            for c in ("no_mld_recorded", "xud_recorded"):
                df[c] = df[c].map(lambda v: str(v).strip().lower() in ("true", "1", "1.0"))
            return df[LABEL_COLUMNS]
        return pd.DataFrame(columns=LABEL_COLUMNS)

    def _save_labels(self):
        self.labels_path.parent.mkdir(parents=True, exist_ok=True)
        self.labels.to_csv(self.labels_path, index=False)

    def _has_label(self, gpi, sensor):
        """True if ANY row exists for (gpi, sensor, this who) — real MLD or no-MLD."""
        if self.labels.empty:
            return False
        m = ((self.labels["gpi"] == gpi) & (self.labels["sensor"] == sensor)
             & (self.labels["who"] == self.who))
        return bool(m.any())

    def _has_real_mld(self, gpi, sensor):
        """True only if a committed REAL MLD (not a no-MLD record) exists for
        (gpi, sensor, this who). This — not the transient `pending` marker — is what
        <Advance> must consult, so it never overwrites a click-committed MLD with no-MLD."""
        if self.labels.empty:
            return False
        m = ((self.labels["gpi"] == gpi) & (self.labels["sensor"] == sensor)
             & (self.labels["who"] == self.who))
        if not m.any():
            return False
        r = self.labels[m].iloc[-1]
        return (not bool(r.get("no_mld_recorded", False))) and pd.notna(r.get("mld_depth")) \
            and str(r.get("mld_depth")) != ""

    def _has_xud(self, gpi, sensor):
        """True if a committed XUD ('no usable data') record exists for (gpi, sensor, this who).
        XUD carries no depth, so _has_real_mld misses it; <Advance> consults this so it never
        overwrites an XUD with a no-MLD record."""
        if self.labels.empty:
            return False
        m = ((self.labels["gpi"] == gpi) & (self.labels["sensor"] == sensor)
             & (self.labels["who"] == self.who))
        if not m.any():
            return False
        return _flag_true(self.labels[m].iloc[-1].get("xud_recorded", False))

    def _start_index(self, start_year):
        if start_year is None:
            return 0
        yrs = self.candidates["timestamp"].dt.year.values
        hits = np.where(yrs >= int(start_year))[0]
        return int(hits[0]) if len(hits) else 0

    # -- current profile helpers --
    def _row(self):
        return self.candidates.iloc[self.idx]

    def _current_gpi(self):
        return int(self._row()["gpi"])

    def _load_active(self):
        """Return (depth, raw, filtered) for the active sensor at the current profile."""
        depth, raw = load_profile(self.gpi_files, self._current_gpi(), self.active_sensor)
        if depth is None:
            return None, None, None
        filt = apply_filter(depth, raw, self.filter_key, self.p1, self.p2)
        return depth, raw, filt

    # ── UI construction ──
    def _build_ui(self):
        self.fig = plt.figure(figsize=(14, 9))
        try:
            self.fig.canvas.manager.window.wm_geometry("+40+20")
        except Exception:
            pass

        self.ax = self.fig.add_axes([0.30, 0.30, 0.66, 0.62])

        # Sensor selector
        ax_sensor = self.fig.add_axes([0.02, 0.72, 0.20, 0.18])
        ax_sensor.set_title("Active sensor", fontsize=9)
        self.radio_sensor = RadioButtons(ax_sensor, ("Temp", "Sal", "Density", "DO"), active=0)
        self.radio_sensor.on_clicked(self._on_sensor)

        # Filter selector
        ax_filter = self.fig.add_axes([0.02, 0.50, 0.20, 0.20])
        ax_filter.set_title("Filter", fontsize=9)
        self.radio_filter = RadioButtons(ax_filter, FILTERS, active=0)
        self.radio_filter.on_clicked(self._on_filter)

        # Display-state toggles: raw overlay + advance mode
        ax_chk = self.fig.add_axes([0.02, 0.38, 0.20, 0.10])
        self.chk = CheckButtons(ax_chk, ["Raw overlay", "Advance on click"],
                                [self.show_raw_overlay, self.auto_advance])
        self.chk.on_clicked(self._on_check)

        # Sliders for filter params. p2's meaning (and range) depends on the filter:
        #   savgol            -> polyorder, integer 1..5
        #   adaptive_savgol_* -> adaptivity, 0..1
        # _sync_slider_ranges() sets p2's range to match the active filter.
        ax_s1 = self.fig.add_axes([0.32, 0.20, 0.55, 0.03])
        ax_s2 = self.fig.add_axes([0.32, 0.15, 0.55, 0.03])
        self.slider_p1 = Slider(ax_s1, "window", 3, 101, valinit=self.p1, valstep=2)
        self.slider_p2 = Slider(ax_s2, "poly / adapt", 1, 5, valinit=self.p2)
        self.slider_p1.on_changed(self._on_slider)
        self.slider_p2.on_changed(self._on_slider)
        self._sync_slider_ranges()

        # Depth-floor slider: adjustable axis bottom, 10..200 m (default MAX_DEPTH=100).
        ax_floor = self.fig.add_axes([0.32, 0.11, 0.55, 0.03])
        self.slider_floor = Slider(ax_floor, "depth floor (m)", 10, 200,
                                   valinit=self.depth_floor, valstep=5)
        self.slider_floor.on_changed(self._on_floor)

        # Navigation + advance buttons
        def _btn(x, w, label):
            a = self.fig.add_axes([x, 0.05, w, 0.05])
            return Button(a, label)

        self.btn_prev = _btn(0.02, 0.07, "◀ Prev")
        self.btn_next = _btn(0.10, 0.07, "Next ▶")
        self.btn_rnull = _btn(0.19, 0.11, "◀ Rev-to-Null")
        self.btn_fnull = _btn(0.31, 0.11, "Fwd-to-Null ▶")
        self.btn_advance = _btn(0.44, 0.10, "Advance")
        self.btn_clear = _btn(0.55, 0.09, "Clear pick")
        self.btn_start = _btn(0.65, 0.08, "◀ Start")
        self.btn_xud = _btn(0.74, 0.08, "XUD ▶")

        self.btn_prev.on_clicked(lambda e: self._goto(self.idx - 1))
        self.btn_next.on_clicked(lambda e: self._goto(self.idx + 1))
        self.btn_rnull.on_clicked(lambda e: self._to_null(-1))
        self.btn_fnull.on_clicked(lambda e: self._to_null(+1))
        self.btn_advance.on_clicked(self._on_advance)
        self.btn_clear.on_clicked(self._on_clear)
        self.btn_start.on_clicked(lambda e: self._jump_to_start())
        self.btn_xud.on_clicked(self._on_xud)

        self.status = self.fig.text(0.02, 0.01, "", fontsize=8, color="#333")

        self.fig.canvas.mpl_connect("button_press_event", self._on_click)

    # ── Drawing ──
    def draw(self):
        self.ax.clear()
        depth, raw, filt = self._load_active()
        row = self._row()
        gpi = int(row["gpi"])
        ts = pd.Timestamp(row["timestamp"]).strftime("%Y-%m-%d")

        if self.asc_files is not None:
            # Descent mode: faint ascent trace (same GPI) behind, as context only.
            za, va = load_profile(self.asc_files, gpi, self.active_sensor)
            if za is not None and len(za):
                self.ax.plot(va, za, color="gray", lw=1.0, alpha=0.35, zorder=0)

        if depth is None or len(depth) == 0:
            self.ax.text(0.5, 0.5, f"No {self.active_sensor} data for GPI {gpi}",
                         ha="center", va="center", transform=self.ax.transAxes)
        else:
            color = SENSOR_COLORS[self.active_sensor]
            if self.filter_key == "None":
                self.ax.plot(raw, depth, color=color, lw=1.0)
            else:
                if self.show_raw_overlay:
                    # Drawn FIRST in red so the black filtered trace overwrites it and the
                    # difference between raw and filtered (e.g. jitter marking cline onset)
                    # is easy to see.
                    self.ax.plot(raw, depth, color="red", lw=1.0, zorder=1)
                self.ax.plot(filt, depth, color="black", lw=1.2, zorder=2)
            self.ax.set_xlabel(SENSOR_LABELS[self.active_sensor], color=color)

        self.ax.set_ylim(self.depth_floor, 0)
        self.ax.set_ylabel("Depth (m)")
        self.ax.grid(True, alpha=0.3)

        # Existing committed label for this (gpi, sensor)? Draw a dashed line at the recorded
        # depth AND a dot on the displayed trace, in the per-sensor color, so a returning User
        # can see the profile has been labeled, for which sensor, and where. A no-MLD record
        # is NOT drawn (there is no depth to mark).
        marker_color = SENSOR_COLORS[self.active_sensor]
        if self._has_label(gpi, self.active_sensor):
            r = self.labels[(self.labels["gpi"] == gpi)
                            & (self.labels["sensor"] == self.active_sensor)].iloc[-1]
            _mld = r.get("mld_depth")
            _has_depth = (not _flag_true(r.get("no_mld_recorded"))
                          and not _flag_true(r.get("xud_recorded"))
                          and pd.notna(_mld) and str(_mld).strip() != "")
            if _has_depth:
                mld_d = float(_mld)
                self.ax.axhline(mld_d, color=marker_color, lw=1.4, ls="--", zorder=3)
                if depth is not None and len(depth) > 0:
                    trace = filt if (self.filter_key != "None" and filt is not None) else raw
                    xval = float(np.interp(mld_d, depth, trace))
                    self.ax.plot([xval], [mld_d], "o", color=marker_color,
                                 markersize=7, markeredgecolor="black", zorder=4)

        # Pending (Stay-mode) pick, same per-sensor color and size as the committed marker
        # (a click commits immediately, so pending and committed represent the same thing).
        if self.pending is not None:
            d, vr, vf = self.pending
            xval = vf if (self.filter_key != "None") else vr
            self.ax.plot([xval], [d], "o", color=marker_color, markersize=7,
                         markeredgecolor="black", zorder=5)

        # Status field: unlabeled, or (for a labeled sensor) No MLD / No Usable Data / "<d> m".
        short = {"temperature": "temp", "salinity": "sal",
                 "density": "density", "dissolvedoxygen": "DO"}.get(
                     self.active_sensor, self.active_sensor)
        if not self._has_label(gpi, self.active_sensor):
            status = "unlabeled"
        else:
            r = self.labels[(self.labels["gpi"] == gpi)
                            & (self.labels["sensor"] == self.active_sensor)].iloc[-1]
            if _flag_true(r.get("xud_recorded")):
                status = "No Usable Data"
            elif _flag_true(r.get("no_mld_recorded")) or pd.isna(r.get("mld_depth")) \
                    or str(r.get("mld_depth")) == "":
                status = "No MLD"
            else:
                status = f"{float(r['mld_depth']):.1f} m"
        mode = "advance-on-click" if self.auto_advance else "stay-on-click"
        dtag = ""
        if self.direction == "descent":
            dtag = "DESCENT (gray = ascent)  "
            f = self.gpi_files.get(gpi, {}).get(self.active_sensor)
            try:
                if f is not None and f.stem.split("_")[7] in ("4", "9"):
                    dtag = "DESCENT, PAUSED (idx " + f.stem.split("_")[7] + ")  "
            except IndexError:
                pass
        self.fig.suptitle(
            f"{dtag}MLD [{self.site}/{self.who}]  GPI {gpi}  {ts}  "
            f"[{self.idx + 1}/{len(self.candidates)}]  |  {short} ({status})  "
            f"|  filter={self.filter_key}  |  {mode}",
            fontsize=11, fontweight="bold")
        self.fig.canvas.draw_idle()

    def _set_status(self, msg):
        self.status.set_text(msg)
        self.fig.canvas.draw_idle()

    # ── Interpolation of a click depth to raw + filtered values ──
    def _values_at(self, depth, raw, filt, click_depth):
        if depth is None or len(depth) == 0:
            return np.nan, np.nan
        vr = float(np.interp(click_depth, depth, raw))
        vf = float(np.interp(click_depth, depth, filt)) if filt is not None else vr
        return vr, vf

    # ── Event handlers ──
    def _on_sensor(self, label):
        self.active_sensor = RADIO_TO_SENSOR[label]
        self.pending = None
        self.draw()

    def _on_filter(self, label):
        self.filter_key = label
        self._sync_slider_ranges()
        self.draw()

    def _sync_slider_ranges(self):
        """Re-range the p2 slider to match the active filter's parameter.

        savgol -> polyorder in [1, 5]; adaptive -> adaptivity in [0, 1]. Adjusts the
        slider bounds, its axis, its step, and reseats self.p2 into the valid range so
        the adaptivity control is actually effective (p2 saturated at >=1 previously).
        """
        s2 = self.slider_p2
        if self.filter_key in ("adaptive_savgol_std", "adaptive_savgol_mad"):
            lo, hi, default, step, label = 0.0, 3.0, 0.5, None, "adaptivity"
        else:  # savgol (or None; harmless when no filter shown)
            lo, hi, default, step, label = 1.0, 5.0, 2.0, 1.0, "polyorder"
        s2.valmin, s2.valmax = lo, hi
        s2.valstep = step
        s2.ax.set_xlim(lo, hi)
        s2.label.set_text(label)
        # Clamp/seat current value into the new range.
        newval = min(max(self.p2, lo), hi)
        if not (lo <= self.p2 <= hi):
            newval = default
        s2.set_val(newval)   # triggers _on_slider -> updates self.p2

    def _on_check(self, label):
        if label == "Raw overlay":
            self.show_raw_overlay = not self.show_raw_overlay
        elif label == "Advance on click":
            self.auto_advance = not self.auto_advance
        self.draw()

    def _on_slider(self, _val):
        self.p1 = self.slider_p1.val
        self.p2 = self.slider_p2.val
        self.draw()

    def _on_floor(self, _val):
        self.depth_floor = float(self.slider_floor.val)
        self.draw()

    def _on_click(self, event):
        if event.inaxes is not self.ax:
            return
        # Right-click (button 3) is a shortcut for the <Advance> button: commit the
        # current sensor's state (real MLD if one exists, else no-MLD) and advance.
        if event.button == 3:
            self._on_advance(event)
            return
        # Middle-click (button 2) is a shortcut for the <XUD> button: mark this
        # (gpi, sensor, who) as "no usable data" and advance.
        if event.button == 2:
            self._on_xud(event)
            return
        if event.button != 1:
            return
        if event.ydata is None:
            return
        click_depth = float(event.ydata)
        depth, raw, filt = self._load_active()
        if depth is None or len(depth) == 0:
            # No trace to pick against — don't record a junk label (NaN values).
            self._set_status("no data for this sensor/profile — use Advance to skip "
                             "(records 'no MLD') or switch sensor")
            return
        vr, vf = self._values_at(depth, raw, filt, click_depth)

        # In BOTH modes a click COMMITS a real MLD immediately (overwriting any prior row for
        # this gpi/sensor/who). This lets the pick — marker, line, and table row — persist when
        # the User switches Active sensor and returns, enabling cross-sensor comparison without
        # extra clicks. The two modes differ only in what happens after the commit:
        #   Auto-advance on click -> advance to the next candidate.
        #   Stay on click         -> remain here (keep a pending marker for immediate feedback;
        #                            the committed marker is redrawn anyway).
        self._record(click_depth, vr, vf, no_mld=False)
        if self.auto_advance:
            self._advance_after_commit()
        else:
            self.pending = (click_depth, vr, vf)
            self._set_status(f"saved {self.active_sensor} @ {click_depth:.1f} m "
                             f"(raw={vr:.3f}, filt={vf:.3f}) — click again to reposition, "
                             f"Clear pick to remove")
            self.draw()

    def _on_clear(self, _e):
        """Reset the current profile's ACTIVE sensor to untouched.

        Clears a staged (Mode-2) pending pick AND deletes any committed label row for the
        current (gpi, active_sensor, who) — removing the green MLD line/dot and making the
        profile register as unlabeled again (so Fwd/Rev-to-Null will land on it). Persists
        the deletion to the CSV.
        """
        self.pending = None
        gpi = self._current_gpi()
        removed = False
        if not self.labels.empty:
            mask = ((self.labels["gpi"] == gpi)
                    & (self.labels["sensor"] == self.active_sensor)
                    & (self.labels["who"] == self.who))
            removed = bool(mask.any())
            if removed:
                self.labels = self.labels[~mask][LABEL_COLUMNS]
                self._save_labels()
        if removed:
            self._set_status(f"cleared {self.active_sensor} label for GPI {gpi} "
                             f"-> {self.labels_path.name} (now untouched)")
        else:
            self._set_status(f"{self.active_sensor} for GPI {gpi} already untouched")
        self.draw()

    def _on_advance(self, _e):
        """Advance to the next candidate WITHOUT tampering with an existing pick.

        Advance keys on the COMMITTED table state, not the transient `pending` marker
        (which gets cleared by sensor switches / navigation while the real row survives):
          - A real MLD already committed for (gpi, sensor, who) -> leave it untouched,
            just advance. (This is the click-then-Advance and the click/switch-sensor/
            switch-back/Advance case — Advance must NOT overwrite it with no-MLD.)
          - Otherwise (no real MLD: never clicked, or clicked then <Clear pick>) -> record
            an explicit no-MLD ('there is no clear MLD here') and advance. no-MLD is a
            legitimate, necessary annotation — many profiles have no clear mixed layer.
        """
        gpi = self._current_gpi()
        if self._has_real_mld(gpi, self.active_sensor):
            # Real MLD already on record from a click; do not touch it.
            self._set_status(f"kept committed {self.active_sensor} MLD for GPI {gpi}; advancing")
        elif self._has_xud(gpi, self.active_sensor):
            # XUD already on record; Advance must NOT overwrite it with no-MLD (XUD has no
            # depth, so _has_real_mld misses it — the bug this guards against).
            self._set_status(f"kept committed {self.active_sensor} XUD for GPI {gpi}; advancing")
        else:
            self._record(np.nan, np.nan, np.nan, no_mld=True)
        self._advance_after_commit()

    def _on_xud(self, _e):
        """Mark the ACTIVE sensor for this profile as XUD = 'no usable data' and advance.

        Distinct from no-MLD: no-MLD means a signal is present but no mixed layer is
        resolvable (a VALID training target); XUD means the sensor+profile has no usable
        signal (blank or erratic) and must be EXCLUDED from training entirely. Overwrites
        any prior row for (gpi, sensor, who)."""
        self._record(np.nan, np.nan, np.nan, no_mld=False, xud=True)
        self._advance_after_commit()

    # ── Recording ──
    def _record(self, depth, value_raw, value_filtered, no_mld, xud=False):
        gpi = self._current_gpi()
        row = self._row()
        p1 = "" if self.filter_key == "None" else round(float(self.p1), 3)
        p2 = "" if self.filter_key == "None" else round(float(self.p2), 3)
        new = {
            "site": self.site,
            "gpi": gpi,
            "timestamp": pd.Timestamp(row["timestamp"]).isoformat(),
            "sensor": self.active_sensor,
            # XUD and no-MLD both carry NO depth; blank the depth/value fields for either.
            "mld_depth": "" if (no_mld or xud) else round(float(depth), 3),
            "value_raw": "" if (no_mld or xud) else round(float(value_raw), 4),
            "value_filtered": "" if (no_mld or xud) else round(float(value_filtered), 4),
            "who": self.who,
            "filter_key": self.filter_key,
            "filter_p1": p1,
            "filter_p2": p2,
            "no_mld_recorded": bool(no_mld),
            "xud_recorded": bool(xud),
            "reviewed_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        }
        # Overwrite any prior (gpi, sensor, who) row.
        if not self.labels.empty:
            keep = ~((self.labels["gpi"] == gpi)
                     & (self.labels["sensor"] == self.active_sensor)
                     & (self.labels["who"] == self.who))
            self.labels = self.labels[keep]
        self.labels = pd.concat([self.labels, pd.DataFrame([new])], ignore_index=True)
        self.labels = self.labels[LABEL_COLUMNS]
        self._save_labels()
        tag = "XUD (no usable data)" if xud else ("no-MLD" if no_mld else f"{depth:.1f} m")
        self._set_status(f"saved {self.active_sensor} {tag} for GPI {gpi} -> {self.labels_path.name}")

    def _advance_after_commit(self):
        self.pending = None
        if self.idx < len(self.candidates) - 1:
            self.idx += 1
        self.draw()

    # ── Navigation ──
    def _goto(self, new_idx):
        self.pending = None
        self.idx = max(0, min(new_idx, len(self.candidates) - 1))
        self.draw()

    def _jump_to_start(self):
        """Jump back to the very first candidate profile."""
        self._goto(0)
        self._set_status("jumped to first candidate (idx 1)")

    def _to_null(self, direction):
        """Jump to the next/previous candidate with no label for the active sensor+who."""
        n = len(self.candidates)
        i = self.idx + direction
        while 0 <= i < n:
            gpi = int(self.candidates.iloc[i]["gpi"])
            if not self._has_label(gpi, self.active_sensor):
                self._goto(i)
                self._set_status(f"jumped to unlabeled {self.active_sensor} (idx {i + 1})")
                return
            i += direction
        self._set_status(f"no unlabeled {self.active_sensor} profiles in that direction")

    def run(self):
        plt.show()


# ── CLI ────────────────────────────────────────────────────────────────────────

def main():
    ap = argparse.ArgumentParser(description="Interactive MLD annotator.")
    ap.add_argument("--site", choices=op.SITES, default="sb", help="Site (default sb).")
    ap.add_argument("--block-days", type=int, default=5,
                    help="Block width of the candidate list to load (default 5).")
    ap.add_argument("--who", choices=WHO_CODES, default="C",
                    help="Labeler identity, fixed for the session (default C = Chuck).")
    ap.add_argument("--year", type=int, default=None,
                    help="Start at the first candidate in this year (continues past it).")
    ap.add_argument("--science", action="store_true",
                    help="SCIENCE mode: label a CONTIGUOUS time range (every pp06 profile in "
                         "[--start,--end], no block sampling). Output goes to a separate science "
                         "CSV (seeded once from training), never touching the training labels.")
    ap.add_argument("--start", default=None, help="science mode: range start YYYY-MM-DD")
    ap.add_argument("--end", default=None, help="science mode: range end YYYY-MM-DD")
    ap.add_argument("--direction", choices=("ascent", "descent"), default="ascent",
                    help="descent: label pp06_descent profiles (science mode only) into "
                         "mld_labels_<site>_science_descent_<who>.csv, with the ascent drawn "
                         "faintly behind. Default ascent (unchanged behavior).")
    args = ap.parse_args()

    if args.science and not (args.start and args.end):
        raise SystemExit("--science requires --start and --end (YYYY-MM-DD).")
    if args.direction == "descent" and not args.science:
        raise SystemExit("--direction descent requires --science --start --end.")

    annot = MLDAnnotator(args.site, args.block_days, args.who, start_year=args.year,
                         science=args.science, sci_start=args.start, sci_end=args.end,
                         direction=args.direction)
    mode = f"SCIENCE [{args.start}..{args.end}]" if args.science else f"block_days={args.block_days}"
    if args.direction == "descent":
        mode += " DESCENT"
    print(f"MLD annotator — site={args.site}, who={args.who}, {mode}, "
          f"candidates={len(annot.candidates)}, labels_file={annot.labels_path}")
    annot.run()


if __name__ == "__main__":
    main()
