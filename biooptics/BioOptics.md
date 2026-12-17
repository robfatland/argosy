# Bio-optics on the midnight and noon profiles

Plan, Dec 2026. Site: Slope Base (`RS01SBPS`). This starts an offshoot of argosy that works only with
the two special profiles of each day, **#4 (midnight) and #9 (post-noon)**, because that is where the
sparse sensors run: the spectrophotometer (ac-s), nitrate, pH and pCO2. Spectral irradiance (SPKIR)
runs on every profile and joins them on #9 (daylight) and #4 (darkness, its dark reference).

First goal: an **ac-s product that is comparable from one deployment to the next** ("L3"). The
delivered OOI values are not, as the screen below shows.

Sources: prototype-userguide pages [optaa](https://robfatland.github.io/prototype-userguide/optaa.md)
and [spkir](https://robfatland.github.io/prototype-userguide/spkir.md) (and an answer from the guide's
assistant, Dec 2026), the curated Zenodo ac-s record, ION OPT functions, and a per-deployment screen
of the Gold Copy files run for this plan.


## 1. Science objectives

Starting point: the ac-s science uses listed by the prototype-userguide (`optaa.md`, and its answer to
test T20, Dec 2026): particle load and POC, particle size, chlorophyll from the 676 nm line height
(free of quenching), CDOM, scattering vs absorption, and cross-checks with the FLORT. The objectives
below put those together with the other #4/#9 sensors. Each names what it needs and the first test.
All of them live below ~25 m (the ac-s never samples above that).

**O1. What the deep chlorophyll maximum (DCM) is made of.** A fluorescence DCM can be a biomass
maximum or just cells holding more chlorophyll per carbon in dim light (photoacclimation).
- Needs: ac-s line height (chlorophyll), c_p(660) (carbon proxy), FLORT chlorophyll, SPKIR on #9
  (light at the DCM), nitrate (nitracline depth).
- First test: does the c_p maximum sit at the line-height maximum (biomass) or above it
  (photoacclimation)? Chlorophyll : c_p ratio against depth and against light.

**O2. Daytime quenching, measured rather than assumed.** Fluorescence is suppressed in daylight; the
line height is not.
- Needs: FLORT chlorophyll and ac-s line height on #4 (midnight) and #9 (noon) of the same day.
- First test: FLORT / line-height ratio, noon over midnight, against depth and SPKIR irradiance.
  Gives a correction for FLORT chlorophyll on the seven profiles a day the ac-s does not sample.

**O3. The midnight–noon carbon signal.** Daytime photosynthesis should raise particulate carbon and
oxygen and lower pCO2 between midnight and early afternoon, in the same water.
- Needs: c_p (POC proxy), CTD oxygen, pCO2 and pH (descent), nitrate, all on #4 and #9, matched on σ₀
  (heave would otherwise mix different water).
- First test: noon minus midnight of each, by σ₀ layer and season. Consistent signs across the four
  independent sensors would be a strong hetero-coincidence; mismatches point to intrusion or heave.

**O4. Sinking and remineralization below the DCM** (Isabella's hypotheses 1 and 2, poster panel 3).
- Needs: c_p and the particle-size index γ below the DCM, nitrate, oxygen, pH / pCO2.
- First test: do particles get larger (flatter c_p slope) below the DCM, and does that layer show
  more nitrate and pCO2 and less oxygen than its density alone predicts?

**O5. Light: closing the loop between irradiance and the water.** Diffuse attenuation Kd(λ) from
SPKIR depends on absorption plus backscattering, which the ac-s and FLORT measure. Agreement is an
**independent check on the ac-s absolute level**, deployment by deployment, which is exactly what the
apples-to-apples problem (section 3) needs.
- Needs: SPKIR on #9 (Kd at 412–683 nm, #4 as its dark), ac-s a(λ) at the same bands, FLORT backscatter.
- First test: Kd against (a + b_b) over the top ~100 m, per deployment. A deployment whose ac-s
  carries a large offset should fail this check.

**O6. CDOM and water masses.** Blue absorption tracks dissolved organic matter (mixed with particles
on this unit).
- Needs: a_pg(412/440), FLORT FDOM, salinity and σ₀.
- First test: a_pg(440) against salinity on isopycnals; departures flag intrusions (the framework's
  intrusion model) and upwelled water.

Links to existing argosy work: `som/SOM.md` (does phytoplankton production make the subsurface oxygen
maximum? O1, O3), poster panel 3 (O1, O4), `EpipelagicStructure.md` (heave sets the σ₀ matching in O3).

## 2. What we know about the ac-s on this profiler (verified)

- Sea-Bird ac-s, `RS01SBPS-SF01A-3B-OPTAAD101`, stream `optaa_sample`. Products `optical_absorption`
  (OPTABSN_L2) and `beam_attenuation` (OPTATTN_L2), m⁻¹, particles + dissolved, pure water removed.
  The file also carries the raw counts (signal, reference, dark) needed to reprocess from L0.
- Samples **only the ascents of #4 and #9**: two ~63-minute bursts a day (~07:22–08:25 and
  ~20:42–21:45 UTC) at 4 Hz, ~13,900 spectra per burst, from ~192 m up to **~24–28 m**. The CTD on the
  same ascent goes on to ~9 m, so the **top ~15–25 m is never sampled**.
- Bursts continue when the profiler is parked (Aug 2024: every burst at 191–193 m).
- **Channel count changes by deployment** (77–90), with different centre wavelengths, and separate
  `wavelength_a` / `wavelength_c` arrays.
- QARTOD runs only a gross-range test and passes implausible values.
- Not on the Data Explorer ERDDAP for Slope Base. Gold Copy THREDDS and M2M have it.
- Size: ~245 MB of delivered file per day (2026, 90 channels), so **~80–90 GB per deployment-year**.


## 3. The apples-to-apples problem: a screen of all 14 deployments

One Gold Copy file from the middle of each deployment; medians of the delivered L2 below 170 m
("deep") and above 40 m ("top"); `aref` = median absorption reference counts at the bluest channel.

| Dep | File date | Channels | Depth span (m) | c(440) deep / top | a(440) deep / top | c(660) deep / top | aref blue | Delivered L2 plausible? |
|---|---|---|---|---|---|---|---|---|
| 1 | — | — | — | (mis-filed CTD file) | | | | not screened |
| 2 | 2015-09-30 | — | — | all NaN | | | | no |
| 3 | 2016-10-11 | 77 | 14–195 | 0.97 / 1.06 | 0.16 / 0.20 | 0.83 / 0.89 | 1 | no (reference counts ~0) |
| 4 | 2017-12-24 | 84 | 22–191 | 1.27 / 1.33 | 2.71 / 2.65 | 0.38 / 0.43 | 1,456 | no (a > c) |
| 5 | 2018-06-30 | 87 | 153–191 | 0.08 / — | 0.07 / — | 0.03 / — | 1,074 | short deployment, deep only |
| 6 | 2019-01-06 | 83 | 23–192 | 0.27 / 0.37 | **27.97** / 27.91 | 0.03 / 0.11 | 1,401 | c yes, a no |
| 7 | 2019-08-10 | 86 | 23–193 | 0.13 / 0.21 | 0.14 / 0.13 | 0.08 / 0.14 | 1,262 | **yes** |
| 8 | 2021-02-14 | 83 | 18–196 | 0.23 / 0.29 | 0.28 / 0.31 | 0.11 / 0.17 | 1,396 | **yes** |
| 9 | 2022-04-29 | 85 | 21–191 | 1.05 / 1.15 | 0.27 / 0.28 | 0.59 / 0.68 | 1,113 | c offset |
| 10 | 2023-02-24 | 83 | 21–85 | — / 0.22 | — / 0.11 | — / 0.11 | 1,330 | profile incomplete in this file |
| 11 | 2024-02-10 | 77 | 24–189 | 4.80 / 4.72 | **−1.07** / −1.08 | 2.13 / 2.10 | 412 | no |
| 12 | 2025-02-15 | 87 | 20–189 | 1.52 / 1.77 | 0.21 / 0.31 | 0.83 / 1.06 | 5,110 | c offset |
| 13 | 2025-08-12 | 90 | 161–190 | 0.05 / — | 0.11 / — | 0.04 / — | 4,698 | 1 day, deep only |
| 14 | 2026-02-04 | 90 | 20–190 | 1.82 / 1.95 | 0.17 / 0.18 | 1.12 / 1.22 | 4,406 | c offset; 6.6 by Aug 2026 |

What this says (one file per deployment, so treat as a first look):

- Only deployments **7 and 8** deliver L2 values in the open-ocean range (deep c(440) ~0.1–0.3 m⁻¹,
  rising toward the top). Most others carry offsets of 1–5 m⁻¹ in c, or impossible a.
- The curated Zenodo product nevertheless **includes** deployments 3, 4, 6, 7, 8, 9, 10, 11 (to May
  2024), 12 and 14 for this profiler. Its authors processed from the raw counts with `acspype`. So
  either their reprocessing fixes these offsets, or the curated values carry them too. **This is the
  first thing to find out** (step P1 below).
- Candidate causes, each testable from L0: (a) wrong or stale calibration (device file) in OOI's
  L0→L2; (b) lamp change: blue reference counts jump from ~1,100–1,500 (deps 4–10) to ~4,400–5,100
  (deps 12–14), consistent with the curated record's note that pre-2023 incandescent lamps degraded;
  (c) fouling or drift within a deployment (dep 14: deep c(440) 1.8 in Feb, ~6.6 in Aug 2026).
- Within a deployment the **spectral shape** and the **depth structure** (top minus deep) may survive
  an offset even when the absolute level does not. That is the basis of the relative tier in section 4.


## 4. Proposed product levels

Outputs go to `~/ooi/sb/...` via `ooipaths.py` (a `biooptics` analysis/postproc path is to be added),
never to the repo.

**L2r — argosy reprocessed ac-s (per deployment).** From the M2M L0 counts with **one pipeline for
all deployments**: `acspype` (the curated product's code), the deployment's own device file from OOI
asset management, internal-temperature correction, T/S correction from the science-pod CTD (argosy's
CTD handling), and one scattering correction for all deployments. Keep OOI's L2 alongside for
comparison. Decision needed: proportional correction at **715 nm** (OOI) or **730 nm** (curated);
choose one so values match one of them exactly.

**L3a — profile spectra (per #4/#9 ascent).** One record per profile (keyed by GPI): 1 m depth bins
from the shallowest good bin (~25 m) to ~190 m, spectra interpolated to **1 nm, 405–730 nm** (the
curated grid, so the two can be compared directly). Variables: a_pg, c_pg, b_pg = c_pg − a_pg, each
with median and MAD per bin and a sample count; σ₀ per bin (from the CTD); flags (parked, short,
reference counts < 500, a > c, positive spectral slope — the curated exclusion rules); deployment,
serial number, lamp type.

**L3b — cross-deployment normalization, two tiers.**

- *Absolute tier:* only deployments whose L2r passes plausibility tests (deep c(440) in the
  open-ocean range; top > deep; a < c across most of the spectrum; deep-water values consistent with
  neighbouring deployments within a stated tolerance). Expected to include 7 and 8; others only if
  reprocessing fixes them.
- *Relative tier:* every deployment, each profile expressed **relative to its own deep reference**
  (median spectrum at 170–190 m, the same profile). This removes a constant instrument offset and
  keeps depth structure and spectral shape. To check first: that the 170–190 m water is optically
  quiet enough to serve as a reference (its day-to-day spread in deps 7–8). Within-deployment drift
  is tracked from the deep reference over time and compared with the curated drift-corrected record
  (Zenodo 21812662, a moving-minimum baseline).

**L3c — derived quantities (per profile and depth bin).**

| Quantity | From | Tier | Notes |
|---|---|---|---|
| Particle load, POC proxy | c_p(660) (OOI's review used POC ≈ 380 × c_p(650)) | absolute | needs the dissolved part removed; on this unit c_pg includes it (small in the red) |
| Particle size index | spectral slope γ of c_pg, power law 405–730 nm | relative-safe only if offset removed | offset flattens the slope; use the deep-referenced spectra |
| Chlorophyll without quenching | 676 nm absorption line height above a 650–715 nm baseline | relative-safe (a local baseline cancels a flat offset) | compare with FLORT chlorophyll on the same ascent |
| CDOM-plus-detritus index | a_pg(412) or a_pg(440) | absolute | particles and dissolved not separable on this unit |
| Scattering / absorption ratio | b_pg / a_pg at 550 nm | relative | mineral and detrital vs pigmented particles |


## 5. The companion sensors on #4 and #9

| Sensor | On #4 / #9 | Phase | Points | Use in the joint dataset |
|---|---|---|---|---|
| ac-s | both | ascent, ~190 → ~25 m | ~13,900 spectra | L3a/L3c above |
| Nitrate (SUNA) | both | ascent | ~150 | same ascent: direct depth/σ₀ match to ac-s |
| pH (SAMI) | both | descent, at the stops | ~10–13 | ~1–1.5 h after the ascent; match on σ₀ |
| pCO2 (SAMI) | both | descent, at the stops | ~10–12 | as pH; ~half the days in 2021 have pCO2 |
| SPKIR | #9 daylight; #4 dark | ascent | 4 Hz | #9: Ed(λ), Kd(λ), euphotic depth; #4: per-channel dark level for the #9 profile of the same day |
| CTD (T, S, σ₀, DO) | all | ascent | ~1 Hz | σ₀ grid, MLD, oxygen |
| FLORT | all | ascent | ~1 Hz | chl, backscatter, FDOM cross-checks |

- **Match ascent and descent on σ₀, not depth.** Isopycnals move several metres between the ascent
  and the descent of one profile (internal tide and near-inertial heave, `EpipelagicStructure.md`),
  so a depth match would mix different water.
- **Use #4 as the SPKIR dark reference** for the same day's #9, which handles the per-channel
  negative offsets the user guide documents.
- **Midnight minus noon** on the same day is a natural first comparison for every sensor (diel
  signals in chlorophyll fluorescence vs line height, oxygen, pCO2).


## 6. Getting the data (M2M)

Streams for Slope Base `SF01A` (inventory from the M2M memory/probe, Nov 2026):

| Sensor | M2M path (node/sensor/method/stream) |
|---|---|
| ac-s | `SF01A/3B-OPTAAD101/streamed/optaa_sample` |
| SPKIR | `SF01A/3D-SPKIRA101/streamed/spkir_data_record` |
| Nitrate | `SF01A/4A-NUTNRA101/streamed/nutnr_a_sample` (+ `nutnr_a_dark_sample`) |
| pH | `SF01A/2D-PHSENA101/streamed/phsen_data_record` |
| pCO2 | `SF01A/4F-PCO2WA101/streamed/pco2w_a_sami_data_record` |
| CTD | `SF01A/2A-CTDPFA102/streamed/ctdpf_sbe43_sample` |
| FLORT | `SF01A/3A-FLORTD101/streamed/flort_d_data_record` |

- Agent writes the request script (pattern: `_m2m_currents_probe.py`); **Rob runs it**, since the
  agent cannot read the credentials. Raw files land under `~/ooi/sb/ooinet/vector/<yyyy>_optaa/`
  and `<yyyy>_spkir/`; scalar sensors use the existing `scalar/` folders.
- **Volume:** ac-s ~225–245 MB/day, so a year is ~80–90 GB. Process each delivered chunk into L2r/L3a
  and delete the raw file, or run on the disposable EC2 box (`cloud/`). Check `Get-PSDrive C` before
  any large pull. Open question: whether M2M accepts a parameter subset to shrink the files (not
  verified).
- The **SPKIR dark reference** and profile cutting use the RCA profile index already in
  `~/ooi/sb/profileIndices/`.


## 7. Time range

- **Pilot (two weeks): 1–14 Mar 2021, deployment 8.** Spring, inside the only full-year deployment
  whose delivered L2 looked plausible; no annotated outages in that window; nitrate, pH and pCO2
  shards exist for 2021. About 3–3.5 GB of ac-s.
- **Year: deployment 8, 3 Aug 2020 – 4 Aug 2021.** A full seasonal cycle. Known interruptions:
  17–20 and 25 Aug 2020 (cable), 7–19 Sep and 1–10 Oct 2020 (platform blow-downs), 2–22 Nov 2020 (south
  line down), 13–15 Jan 2021 (power).
- **Cross-deployment test: deployment 8 → 9 (Aug 2021).** 4 Aug to 24 Aug gap; dep 9's delivered c
  jumps to ~1 m⁻¹. If L2r removes the jump, the reprocessing route works. (Annotation: the ac-s failed
  15 Sep 2021 and stayed failed, yet dep-9 files from Apr 2022 exist; check what they are.)
- **Later: deployment 11 (Sep 2023 – May 2024)** for the 2024 SOM/DCM work and poster panel 3, but
  only after L2r fixes its delivered values (c(440) ~4.8, a negative).


## 8. Steps

- **P0 (no new data).** Range-read one Slope Base profiler file from the curated Zenodo zip (it is
  4.9 GB; read only the deployment-8 and deployment-14 `.nc` members) and compare deep c(440) with
  the delivered L2 in the table. Tells us whether the curated product already solves the offsets.
- **P1 (pilot pull).** M2M: 1–14 Mar 2021, all seven streams above.
- **P2 (L2r).** Reprocess the pilot from L0 with `acspype` + the device file; compare L2r, OOI L2 and
  the curated file profile by profile.
- **P3 (L3a/L3c on the pilot).** Bin, derive, and make the first joint #4/#9 profiles with nitrate,
  pH, pCO2, SPKIR (Kd, with the #4 dark), CTD and FLORT.
- **P4 (decide normalization).** Deep-reference stability in deps 7–8; set the absolute-tier tests.
- **P5 (scale up).** Deployment 8 full year, then the 8 → 9 boundary, then other deployments.


## 9. Open decisions and questions

- Which objectives (O1–O6, section 1) come first. O5 doubles as the absolute check for section 3.
- Scattering correction reference: 715 nm (OOI) or 730 nm (curated).
- Use the curated Zenodo product as the base instead of reprocessing, if P0 shows it is already
  consistent? (Faster; less control over the method.)
- Local disk vs EC2 for the year-scale pulls.
- Whether any new product (L3 ac-s, joint #4/#9 set) becomes public on S3 like pp06 — ask before
  extending the bucket policy.
- Ask Ian Black / Chris Wingard (OSU) why the delivered L2 for deps 9–14 carries large offsets and
  whether their processing removes them.
- `VectorData.md` describes the ac-s as having 73 channels and calls Kd an inherent property; both
  are wrong (77–90 channels; Kd is apparent). Fix when that file is next touched.
