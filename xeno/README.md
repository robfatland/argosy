This folder `~/argosy/xeno/` contains files for **xeno-coincidence**: matching shallow-profiler
signals against external (non-OOI) sources, starting with CRW satellite SST vs SP surface temperature.
- **Status:** active (reviewed Dec 2026)
- **Purpose:** goodness-of-match tables and charts between shallow-profiler surface values and satellite SST/SSS
- **Next:** run the three-site procedure below (oo/ab inputs first) and compare skill across sites; then SMAP SSS vs SP salinity

## Files

- `xeno_sst.py` - one site-year (default sb 2024), temperature. Joins `surface_extract_<sitename>.csv`
  (top-10-point SP temperature per profile) with the temperature MLD science labels (sb only) and CRW SST.
  Splits SP into two series: profiles with an MLD depth (higher confidence) and "No MLD" profiles
  (lower confidence). Writes `~/ooi/<site>/metadata/features/xeno_sst_<site>_<year>_{daily|profile}.csv`
  and the square chart `~/ooi/<site>/visualizations/xeno_sst_<site>_<year>.png` (sub-ranges Jan-Feb,
  Mar-May, Aug-Oct, Nov-Dec skip the 2024 summer gap; they are fixed, so other years may need new ones).
  Options: `--site sb|oo|ab` (labels exist only for sb; oo/ab run label-free), `--year`,
  `--ignore-labels`, `--keep-deep-tops`, `--per-profile`, `--no-chart`. Label-free outputs carry a
  `_nolabels` suffix, `--keep-deep-tops` outputs a `_keepdeep` suffix.
- `xeno_sst_batch.py` - runs `xeno_sst.run()` label-free for every site-year (default sb/oo/ab,
  2015-2025), writes `~/ooi/<site>/metadata/features/xeno_sst_<site>_summary.csv`, prints a
  site x year table of the skill score vs climatology. Skips a site whose inputs are missing.

Inputs come from `plume/` (`surface_extract.py`, `fetch_sst.py`; both take `ARGOSY_SITE=sb|oo|ab`)
and `MLD.py` labels.

## Method

1. **SP surface temperature**: per profile, mean and std of the 10 shallowest valid pp06 temperature
   points (`plume/surface_extract.py`). `obs_depth_m` = shallowest depth reached.
2. **Deep-top cut**: drop each profile whose top is deeper than 15 m (`DEEP_TOP_M`), before averaging.
   In 2024 at sb this removed 469 of 2,298 profiles. Backup idea if the cut proves too blunt: weight
   profiles by top depth (inverse of the mean squared SP-SST mismatch per depth bin, fitted on one
   year and applied to another), or keep deep tops that are still above the labelled MLD.
3. **Daily reduction**: per UTC date, mean of the remaining profiles; std across them is the error bar.
4. **Satellite SST**: NOAA Coral Reef Watch CoralTemp v3.1 (ERDDAP `noaacrwsstDaily`), 5 km, one
   gap-filled value per day, night-only blend. No per-pixel error is published; the chart shades
   +/- 0.4 C, the source analysis (Geo-Polar Blended) std vs buoys (global, Dec 2011).
5. **Skill score** (mean-squared-error skill):

   $$SS = 1 - \frac{MSE_{SP}}{MSE_{clim}}$$

   where MSE_SP is the mean of (SP - SST)^2 and MSE_clim the mean of (climatology - SST)^2 over the
   same days. Climatology = CRW day-of-year mean over all OTHER years, 31-day circular smooth.
   SS = 1 perfect, 0 no better than climatology, < 0 worse. The yearly score is pooled over all
   matched days (not an average of the running values). The chart's top band is the same score
   in a centred 15-day window (at least 5 days): red < 0, blue 0-0.5, green >= 0.5.
   A shuffled-SST baseline is also printed; it is weak (~0.99 from the seasonal cycle alone) and
   should not be quoted as evidence of skill.

## Results so far (sb)

| run | days | bias | RMSE | SS_clim |
|---|---|---|---|---|
| 2024, MLD present, deep tops cut | 241 | +0.17 C | 0.36 C | 0.71 |
| 2024, No MLD, deep tops cut | 96 | +0.11 C | 0.45 C | 0.61 |
| 2024, no labels, day-median deep filter | 218 | | | 0.68 |
| 2023, no labels, day-median deep filter | 125 | | | 0.72 |

With deep tops kept, the No-MLD and label-free series score below 0: profiles that never reach the
warm surface layer are the main failure, more than the "No MLD" label. Remaining red stretches
(mid-Jan, mid-Dec 2024) are days when SST dips while SP holds steady and SST sits near climatology.
The 2024 sb chart is poster panel 2 (`poster/figs/p2_xeno_sst_sb_2024.png`).

## Procedure: compare the three shallow profilers (sb, oo, ab)

Run in WSL, `argosy` env active. sb inputs already exist; oo and ab need steps 1-2 once.

1. Satellite SST at each site (ERDDAP, about 12 yearly requests per site, a few minutes):
   ```bash
   ARGOSY_SITE=oo python ~/argosy/plume/fetch_sst.py
   ARGOSY_SITE=ab python ~/argosy/plume/fetch_sst.py
   ```
   Output: `~/ooi/<site>/metadata/external/satellite_sst_<sitename>.csv`
   (`oregonoffshore` 44.37415, -124.95648; `axialbase` 45.83049, -129.75326; sb `slopebase` 44.53, -125.39).
2. SP surface extract from pp06 (reads every profile 2015-2025; not yet timed, may be long):
   ```bash
   ARGOSY_SITE=oo python ~/argosy/plume/surface_extract.py
   ARGOSY_SITE=ab python ~/argosy/plume/surface_extract.py
   ```
   Output: `~/ooi/<site>/metadata/features/surface_extract_<sitename>.csv`
3. Score all site-years (label-free everywhere so the sites are comparable):
   ```bash
   python ~/argosy/xeno/xeno_sst_batch.py              # sb oo ab, 2015-2025
   python ~/argosy/xeno/xeno_sst_batch.py --sites sb   # sb only, as a quick check
   ```
   Output: per site-year daily tables, `xeno_sst_<site>_summary.csv`, and a printed table of
   SS_clim (days) by year and site plus the median per site.
4. Chart any one site-year: `python ~/argosy/xeno/xeno_sst.py --site oo --year 2022`.

Caveats for the comparison:
- Axial Base is far offshore; its SST departs less from climatology, so SS_clim is harder to earn
  there even at equal RMSE. Compare RMSE and bias alongside SS.
- `sensor_exclusions.csv` has no site column, so its (sb-derived) entries also apply at oo/ab in
  `surface_extract.py`. It has no temperature rows, so this comparison is unaffected.
- Years with few profile-days give noisy scores; read the day counts.
