# Epipelagic structure


*Written November 2026.*



## Introduction


The writeup motivates and develops an interpretation framework for the epipelagic zone (the upper 200 meters of the ocean water column). The primary observational data is from shallow profilers described below. Initial motivation is from profile structure (sensor signal features) and from coincident profile anomalies. Current estimates are provided by an upward-looking ADCP installed on the shallow profiler support platform fixed at 200 meters. 


The narrative develops four explanatory mechanisms that are tested and compared using specific data subsets. For example we focus on the Slope Base shallow profiler temperature, salinity and dissolved oxygen signals from the first ten days of January 2024 to look at mixed layer depth (MLD) in relation to potential internal waves.


## Motivation from profile structure


To write, starting with the following two fragments...


profiles introduced, with MLD, isopycnals.


Shallow profilers collect water column data by means of eleven scalar and four vector sensors. The operational parameters follow:


| Parameter | Value (90 profiles, GPI 16992-17081) |
|---|---|
| Profile spacing | 9 per day; 130-230 min apart, 159 min on average |
| Ascent | ~188 m to ~6 m, 49-68 min (62 average), ~4.5 cm/s; CTD at 1 Hz = 22 samples/m |
| Descent, normal | ~26-34 min, ~9 cm/s on average; accelerates with depth (~3-5 cm/s near 30 m, ~9-10 cm/s at 130-160 m) |
| Descent, paused | daily index 4 (local midnight) and 9 (local ~13:40): 4-16 stops of ~50 s each, up to 95 min in all; the stops let the pH and pCO2 sensors equilibrate |
| Sensor position | scalar sensors at the top of the pod: they lead on ascent and trail on descent |
| Ascent-to-descent gap | at the MLD (~56 m): 22 min median (normal), 33 min (paused); larger at greater depth |


GPI is a global profile index provided by the RCA group. One series of GPI values is associated with each shallow profiler installation. Ascent and descent profiles are cut from the continuous time series data record using provided start/peak/end timestamps. Analysis uses the PostProcessor-6 (pp06) dataset, the cleaned per-profile files.



## Motivation from coincident anomalies


We often see transient or anomalous behavior in sensor profiles with time, departures from a canonical profile. (Here *profile* is represented as a chart of sensor values with depth.) Are such transients real phenomena or merely sensor aberrations? Certainly a persistent anomaly suggests the former. A signal feature at depth *d* in profile $P_i$ for sensor *s* that persists in profiles $P_{i+1}, \; P_{i+2}, \; \dots$ is most likely structural. Then how to interpret a given transient signal? Does the profile return to previous form after some time? Is an anomaly detected by other sensors? Can it be detected or validated by other sensing platforms or by models? More generally, what can we infer from anomalies about the structure of the upper water column?




### Terminology and concepts


- Reference profile: needed
- Anomaly or feature: A signal departure relative to the reference profile
- Coincidence: Anomalies that coincide, for example between temperature and salinity or between one profile and the next
- auto-coincidence: persistence of an anomalous, transient feature: One sensor, multiple consecutive profiles
- hetero-coincidence: as above but across two or more sensors
- xeno-coincidence: sensor anomalies that are validated by other sensing platforms
- shallow profiler data management
    - Distinguishing ascent (default) from descent profiles
    - Low pass filtering: reduced signal noise, lower verticla resolution
- Reducing vector data
- Coping with erratic signals
- Diurnal cycle / time-of-day effects 
    - PAR and spectral irradiance particularly
- Tidal influence and other sources of vertical displacement
    - Open task: Invoke the tidal signal resource from OSU (?)
- Eulerian framework interpretation by means of current data
    - The shallow profiler velocity sensor and two platform-mounted ADCPs yield time series estimates of current with depth 
- Profiling: The shallow profiler passes first up through the epipelagic from ~200 meters depth to near the surface (ideally close to 5 meters depth): 9 times per day. There are three shallow profilers and each has operated as of 2026 for about 11 years.
- Reference: An idealized or climatological profile, varying smoothly with season
- Temperature reference description, surface to 200 meters
    - vertical stem: mixed layer
    - elbow: base of the mixed layer, *transition layer*
    - cline: seasonal thermocline with maximum parameter/depth gradient
        - corresponding: pycnocline, halocline, oxycline
    - asymptote: With depth, a weakening gradient extending to 200 meters
- coherent water mass: *slab*, *intrusion*, *interleaving layer*
- interstice: intrusion boundary or interface
- epipelagic structure interpretations: Characterizing the epipelagic zone over time, on time scales from minutes to seasonal, spatial scales of centimeters to tens of kilometers
    - The four interpretations described below are viewed as complementary rather than exclusionary
    - composition model: A water-mass (intrusion) interpretation
        - Example: *Stacked sliding plates* moving according to a progressive vector diagram (PVD) driven by estimated current
    - generator model: a local source-sink interpretation, for example citing in-situ biogeochemical production driving oxygen concentration
    - vertical displacement (heave) model: localized vertical expression of extended-area phenomena: Tidal signals, internal waves, upwelling and so on
    - instrument artifacts: Non-physical signals


### Four interpretive models


1. **Water-mass (intrusion) interpretation.** (composition model) The epipelagic is assembled from water masses with
   finite thickness, horizontal scale and lifetime, carried past the fixed profiler. Thermohaline
   intrusions and interleaving are common where water masses meet (Ruddick & Richards 2003). Off
   Oregon the candidates include the poleward California Undercurrent below ~150 m (Pierce et al.
   2000) and Columbia River plume water at the surface. Beyond a "stacked slabs" interpretation: Mesoscale and submesoscale stirring is understood to draw water masses into thin, wide filaments and sheets.
   Horizontal scales typically exceed thickness by factors of 100-1000 (Smith & Ferrari 2009).
2. **Local source-sink interpretation.** (generator model) Persistent processes create the anomaly in place. The
   standard example is biological: a subsurface oxygen maximum produced by photosynthesis below
   the mixed layer, often near the deep chlorophyll maximum (Shulenberger & Reid 1981), and thin
   phytoplankton layers that persist for hours to days (Durham & Stocker 2012). See `som/SOM.md`.
3. **Vertical displacement.** (heave model) Internal waves and internal tides move the whole reference
   profile up and down; at a fixed depth this produces coincident anomalies in T, S and DO with no
   new water present. Internal tides are strong on the Oregon slope (Nash et al. 2007). This is
   the main competitor to interpretation 1 and must be removed before any water-mass claim.
4. **Instrumental artifact.** Examples: salinity spikes from the conductivity cell's thermal lag
   at sharp thermoclines (Lueck & Picklo 1990), and the oxygen sensor's slow response, which
   shifts features between ascent and descent (Bittig et al. 2014, for optodes).


The interpretations are not exclusive. The working bias of this
project is toward interpretation 1, so some of the following tests are intended to refute it (but may fail to do so).


The observed structures that interpretation 1 must account for: a mixed layer whose depth varies
and is often ambiguous or undetectable, and whose shape departs from a uniform layer; inversion
layers; intrusions; their boundaries; and current shear that may drive mixing. Examples are logged
in `MLDObservations.md` ("From Rob Science").


### Tests that separate the interpretations


- **Intrusion vs heave: work in density coordinates.** Re-express anomalies against density
  instead of depth. Heave anomalies largely vanish; an intrusion leaves T and S anomalies that
  compensate in density, i.e. a spiciness anomaly on an isopycnal (Flament 2002; Rudnick & Ferrari
  1999).
- **Intrusion vs local source-sink.** An intrusion carries a consistent signature across tracers
  (T, S, DO, nitrate, pH) and tends to arrive and leave abruptly. A local source acts mainly on one
  tracer, grows gradually, and follows the light cycle (compare PAR, and the midnight vs post-noon
  profiles, daily indices 4 and 9).
- **Any interpretation vs artifact.** Ascent and descent should agree after known direction-
  dependent effects are removed (sensor lag reverses sign between them; see the descent-bias tests
  below); the anomaly should not be confined to sharp-gradient depths (where spiking occurs); it
  should not recur at a fixed depth regardless of water properties; and an independent system
  (Argo, satellite, the other sites) should confirm it where coverage allows.
- **Advection consistency.** Under interpretation 1, an anomaly's duration at the profiler should
  shorten as the current at its depth strengthens. Requires the ADCP currents (`VectorData.md`).
- **Cross-site arrival.** Slope Base and Oregon Offshore are ~38 km apart. An intrusion seen at
  both with a delay consistent with the measured current would be strong evidence. Limitation:
  Oregon Offshore has no ADCP coverage above ~130 m.


### Currents: advection, dispersion and horizontal scale


Integrating the hourly current (from ADCPs) at one depth bin over time gives a progressive vector diagram
(PVD), a standard way to display fixed-point current records as a pseudo-trajectory (Thomson &
Emery 2024). It assumes the current measured at the site holds over the region the water travels,
and is Eulerian, not a true Lagrangian (water-following) path.

- **Advection** is the displacement of one depth bin's PVD. **Dispersion** is how fast the PVDs
  of neighbouring bins separate. Vertical shear combined with weak vertical mixing produces
  horizontal spreading, called shear dispersion (Taylor 1953; Young, Rhines & Garrett 1982);
  single-particle dispersion theory goes back to Taylor (1922).
- **Oscillatory flow.** At 44.5 N the semidiurnal tide (12.4 h) and inertial oscillations (period
  $12\,\text{h} / \sin\phi \approx 17$ h) make PVDs loop. The 24-hour excursion can be much larger
  than the net daily drift, so report both.
- **Shear-driven mixing.** Where shear is strong relative to stratification, the gradient
  Richardson number $Ri = N^2 / \left[(\partial u/\partial z)^2 + (\partial v/\partial z)^2\right]$
  falls below 1/4 and shear instability becomes possible (Miles 1961). The buoyancy frequency
  $N^2 = -(g/\rho_0)\,\partial\rho/\partial z$ comes from the CTD density profile and the shear from
  ADCP bin differences (8 m bins at Slope Base). Sharp changes in current direction with depth
  indicate shear, not turbulence by themselves; where speeds are a few cm/s the direction is
  mostly noise.

**Horizontal scale of an intrusion (lower bound).** If an intrusion drifts with the water and
changes little while passing the profiler (Taylor's frozen-field hypothesis, Taylor 1938), the
farthest the PVD at its depth travels from its starting point during the anomaly's lifetime is a
lower bound on the intrusion's horizontal size along that path. This gives a chord, not a diameter;
a curving PVD samples more than one direction, and many intrusions together give a distribution of
chord lengths from which a size distribution can be estimated. Biases: an intrusion that decays in
place or moves vertically out of view ends early and looks too small; profile spacing (~2.7 h)
limits timing; heave must be ruled out first.

### Next steps for the framework

1. ADCP currents for Slope Base, 1-8 Oct 2024, alongside the anomalies logged in that window (DO
   inversion from GPI 18478, saline lens at GPI 18494). One day (1 Oct) has been pulled and
   charted (`VectorData.md`).
2. Density-coordinate re-expression of those anomalies (heave test).
3. PVD per 8 m bin over each anomaly's lifetime: chord-length estimate; Richardson number at its
   boundaries.


## Internal wave narrative: Slope Base, 1-10 January 2024

**This time window:** Ascent MLD labels around 3 Jan 2024 (GPI 17015) jump as far as 20-30 m between consecutive profiles 2-3 h apart. T, S and DO move together, suggesting a heave signature. Can internal waves or tides be inferred from this profiler
data? Also: Can profile descent data serve as a
second sample per profile?



### Step 1: ascent vs descent mixed-layer depth

![Ascent (colour) vs descent (dashed) profiles of T, S, density and DO for GPI 17014-17021; dotted lines are the ascent MLD labels.](images/asc_desc_sb_17014-17021.png){width=100%}

**Data and method.** Descent CTD data (T, S, density, DO) were pulled via the OOI M2M API, sharded
with `pipeline/shard.py --direction descent` and run through the pp06 chain (`DescentData.md`).
Rob labeled descent MLDs for T, S and DO in `MLD.py --direction descent` (density is derived, so
not picked) and re-reviewed the ascent labels. Per profile: the mean of the T, S and DO MLDs, and
the **offset** = descent MLD minus ascent MLD (mean of the three per-sensor differences; error bar
= their standard deviation; positive = deeper on descent). Profiles with an error bar above 3 m or
fewer than two labeled sensors are dropped (80 of 90 kept). Script `_mld_asc_desc_delta.py`
(temporary); table `~/ooi/sb/analysis/mld_asc_desc_delta_sb_20240101-20240110.csv`.

| Quantity (kept profiles) | Value |
|---|---|
| Ascent mean MLD (10 days) | 54.9 +/- 4.7 m |
| Descent mean MLD (10 days) | 57.8 +/- 4.6 m |
| Offset, all three sensors | +2.61 +/- 3.03 m (n = 80) |
| Offset per sensor: T / S / DO | +2.86 / +2.66 / +2.30 m |
| Offset, normal / paused descents | +2.75 m (n = 62) / +2.13 m (n = 18) |
| T/S/DO spread within one ascent profile | 3.3 m on average |

![Ascent (black) and descent (red) mean MLD; descent minus ascent offset with error bars; predicted tide; offsets with error bar <= 3 m.](images/mld_asc_desc_delta_sb_20240101-20240110.png){width=100%}

**Reading.** If ascent and descent sampled the same ocean in the same way, the 10-day mean offset
would be 0 m: 22 minutes is too short for the mixed layer to deepen systematically, and heave
averages out over many cycles. The +2.6 m is therefore a **sampling bias**. Two features constrain
its cause: it is about the same for T, S and DO, and it is smaller on paused descents even though
their ascent-to-descent gap is longer (real ocean change would grow with the gap). The tests in
Step 2 identify the cause. The offset scatter (3.0 m) matches the labeling spread (3.3 m), so the
pairs show no internal-wave signal above label noise; the worked example below explains why they
could not.

**Tidal correction: tried and dropped.** The sea surface moves slightly in the 22-33 min between
the two crossings. Subtracting the predicted sea-level change between them (from
`tides/tidal_constituents.json`; full change, an upper bound) moved the mean offset from 2.61 to
2.60 m and the standard deviation by 2 cm, so the correction was removed. Physically it is smaller
still: the barotropic tide stretches the whole ~2900 m water column, so a level at 56 m moves
almost with the surface, and its depth below the surface changes by only ~2% of the sea-level
change.

### A worked example

Take an internal wave of amplitude 20 m (40 m crest to trough), phase speed 3 m/s and wavelength
100 km.

- **Period:** 100 km / 3 m/s = 33,300 s = 9.3 h. One full wavelength passes the profiler in one
  period, so a wave crest takes ~0.4 day to go by. The wave's energy travels more slowly, at the
  group speed (~1.3 m/s for a semidiurnal internal tide here; see the next section), and needs
  ~1 day to cover 100 km.
- **Ascent-to-descent gap as a fraction of the cycle:** 22 min = 1/25 of a cycle; 33 min (paused)
  = 1/17. So ~1/20.
- **Largest change in pycnocline depth between the two crossings** (at the steepest part of the
  wave):

$$\Delta\eta_{max} = 2A\,\sin\!\left(\frac{\pi\,\Delta t}{T}\right)$$

| Gap | Fraction of cycle | Max change |
|---|---|---|
| 22 min | 1/25 | ~5.0 m |
| 1/20 cycle | 1/20 | ~6.3 m |
| 33 min | 1/17 | ~7.4 m |

Averaged over random wave phase the typical change is about two-thirds of the maximum (~3.5 m for
22 min), which is comparable to the 3 m labeling noise. That is why MLD pairs cannot see it.

**Can 2-4 successive ascent/descent pairs resolve the wave?** Only marginally, and only with the
period assumed.
- Sampling rate is not the problem: profiles ~2.7 h apart give ~3.5 per 9.3 h cycle (above the
  2-per-cycle minimum) even without descents, and each pair adds the local rate of change.
- The unknowns are: one sinusoid has four (mean depth, amplitude, phase, period). Two pairs (~3 h,
  a third of a cycle) give 4 depths and 2 slopes, enough in principle, but they cannot tell a slow
  large wave from a fast small one unless the period is assumed (e.g. semidiurnal). Three pairs
  (~5.5 h) constrain amplitude and phase if the period is assumed. Four pairs (~8 h) are the
  minimum to estimate the period as well, and still fragile.
- What matters more is **precision** (a 5 m change is detectable in isopycnal depths, not in MLD
  labels with ~3 m noise) and **bias** (the descent bias must be removed first).
- Complications: several waves at once (semidiurnal internal tide 12.4 h, inertial ~17 h, higher
  modes); waves with periods shorter than ~5 h alias into the profile sampling; each ascent takes
  ~1 h, so a profile is not an instantaneous snapshot.
- The robust approach is therefore 1-2 day blocks (9-18 profiles, 18-36 samples with descents)
  fitted at known frequencies; a few pairs serve only as a local check on an individual event.

### What to expect at Slope Base

Order-of-magnitude estimates, not results.

- **The continental slope is a likely generator.** Internal tides form efficiently where the
  bottom slope matches the slope of internal-tide energy paths (rays). For the semidiurnal tide at
  44.5 N (frequency $\omega$, inertial frequency $f$):

$$s = \sqrt{\frac{\omega^2 - f^2}{N^2 - \omega^2}} \approx \frac{9.6\times10^{-5}\ \text{s}^{-1}}{N}$$

  which is ~0.05-0.1 for deep-water N of 1-2 x 10^-3 s^-1. The slope east of Slope Base drops
  ~2300 m over roughly 40 km or less, a gradient of ~0.06 or steeper: close to that range
  ("near-critical"), which makes it an efficient generator. This fits the mixing hotspots Nash et
  al. (2007) found on the Oregon slope.
- **Speed and wavelength (mode 1, water depth H ~2900 m, assumed mean N ~2 x 10^-3 s^-1):**
  characteristic speed $c \approx \bar N H / \pi \approx 2$ m/s; semidiurnal phase speed ~1.5 c
  = 2.5-3 m/s; wavelength ~100-150 km; group speed ~0.7 c = 1-1.5 m/s.
- **Phase:** not predictable from the surface tide. Waves generated on the slope travel through
  changing stratification and currents, so their phase drifts from day to day. Hence block-wise
  fits rather than one fit phase-locked to the tide.
- **Amplitude:** plausibly several to a few tens of meters in the pycnocline, well above the
  precision of isopycnal depths.

### Step 2: explaining the descent bias

Three hypotheses were tested in turn. Each test uses the same 90 profiles.

**Hypothesis A: a delay shared by T, S and DO** (e.g. water transit through the pumped CTD
plumbing, which T, C and the SBE 43 oxygen sensor share, or a time offset between the sensors and
the pressure used for depth). A delay of ~20 s at the measured speeds would produce 2.6 m.

*Test 1: what happens when the pod stops.* On the 20 paused descents there are 81 stop-sensor cases
with enough vertical gradient to analyze (`_pause_relaxation.py`, temporary). With a delay, the
reading keeps changing for the delay time after the pod stops, at the rate set by the gradient and
the speed before the stop; this gives an equivalent delay per stop.

![Paused descents: normalized change after each stop (left) and equivalent delay vs depth (right), for T, S and DO.](images/pause_relaxation_sb_202401.png){width=100%}

- **DO has a clear, consistent slow response:** after each stop it keeps moving toward its settled
  value for ~20-60 s (equivalent delay median 15 s, interquartile range 7-31 s). This is the oxygen
  sensor's own response time. A lag of 15-20 s by itself pushes the descent DO MLD ~2-3 m deeper
  than the ascent one, about the observed DO offset (+2.3 m).
- **T and S show no coherent drift.** A 20 s delay in temperature would produce a large, smooth
  post-stop drift in the pycnocline. Instead the changes are erratic in size and sign (equivalent
  delay interquartile range -7 to +19 s for T, -37 to +24 s for S). **Hypothesis A is rejected for
  T and S.** The erratic changes look like the pod disturbing the water around the sensors.

*Test 2: a label-free shift.* `_isopycnal_shift.py` (temporary) computes TEOS-10 potential density
(gsw) from pp06 T and S on a 0.5 m grid, for ascent and descent, and finds the depths of seven
isopycnals: the density values of the 10-day median ascent profile at 30, 45, 60, 80, 100, 130 and
160 m. Shift = descent depth minus ascent depth; 536 crossings with |shift| < 30 m. (The shallow
levels have fewer crossings because those isopycnals often lie inside the mixed layer.)

| Level (nominal depth) | 30 | 45 | 60 | 80 | 100 | 130 | 160 m |
|---|---|---|---|---|---|---|---|
| Isopycnal median shift (m) | +2.4 | +2.4 | +1.9 | +3.1 | +4.3 | +6.9 | +10.2 |
| Isotherm median shift (m), test 2b | +2.9 | +2.7 | +3.1 | +5.1 | +6.7 | +8.8 | +8.1 |

![Top: isopycnal depths (solid ascent, dashed descent). Middle: descent minus ascent shift. Bottom: shift vs descent speed.](images/isopycnal_shift_sb_20240101-20240110.png){width=100%}

- **The shift is in the data, not the labels.** Near the base of the mixed layer (30-60 m) it is
  ~2 m, matching the MLD offset, so the descent MLDs were picked consistently with the data.
- **It grows with depth**, to ~10 m at 160 m (overall median +3.7 m; normal +3.9 m, paused
  +3.2 m). Real ocean change cannot do that: heave has random sign and averages out over 90
  profiles, and the slow trend in the top panel is only ~0.2 m/h.

**Hypothesis B: a salinity error that reverses with direction**, such as the conductivity cell's
thermal lag (Lueck & Picklo 1990). A fixed density error becomes a larger isopycnal shift where
stratification weakens, which it does with depth. *Test 2b* repeats test 2 with isotherms
(temperature only; table above): the shifts still grow with depth (normal +5.6 m, paused +2.8 m).
**Hypothesis B is rejected:** the cause is shared by T and S.

**Hypothesis C: water carried along in the pod's wake, with a memory.** On descent the sensors
trail in the wake and sense water dragged down from above; on ascent they lead into undisturbed
water. If the sensed water comes from about descent speed x tau above the sensor:
- the shift grows with depth because the descent speeds up with depth;
- pauses flush the carried water, so paused descents show about half the shift although their
  speed just before each stop (0.086 m/s) matches the normal descents;
- the erratic post-stop T and S changes of test 1 look like turbulent flushing, not a sensor lag.

(A straight-line fit of shift against descent speed gives a slope of ~96 s, but depth and speed
are confounded in that fit, so test 3 is the better estimate of tau.)

*Test 3: fit the wake memory.* `_descent_wake_fit.py` (temporary) relabels each descent sample
with the depth the sensed water came from, modeled as a first-order lag of the pod's depth,
dz_eff/dt = (z - z_eff)/tau: while moving at speed w the sample shifts up by ~w x tau, and during a
pause z_eff catches up. Ascent depths are unchanged. Tau is scanned from 0 to 200 s and the
isopycnal and isotherm shifts recomputed.

![Wake-memory fit: per-level median shift vs tau (top) and fit error with normal and paused medians (bottom), for isopycnals (left) and isotherms (right).](images/descent_wake_fit_sb_20240101-20240110.png){width=100%}

- **Best tau = 60 s (isopycnals), 70 s (isotherms).** The rms of the per-level median shifts
  falls from 5.3 to 2.5 m (isopycnals) and from 5.8 to 2.0 m (isotherms).
- **Normal and paused descents now agree** (isotherms -0.50 and -0.25 m; before +5.6 and +2.8 m),
  which supports the flushing part of the model.
- **A depth trend remains:** at the best tau the shallow levels (30-60 m) are over-corrected to
  about -2 m and the deep levels under-corrected (+2 m for isotherms, +4.6 m for isopycnals at
  160 m). One tau explains most of the bias but not all. Either the memory lengthens with depth,
  or a second effect adds to it (e.g. a transient at the start of the ascent, near the bottom).
  **Unresolved.**
- **Practical consequence:** a descent corrected with tau ~65 s plus a per-level residual
  (subtracting the remaining median shift at each level) has, by construction, no mean bias. Its
  profile-to-profile scatter after correction has not been quantified yet.

### Step 3: heave in isopycnal depths

Isopycnal depths are the standard measure of heave: objective (no labeling) and precise
(22 samples/m on ascent). The top panel of the test 2 figure is the first direct view of the signal
the hunt is after:
- The isopycnals move up and down together across levels by ~10-20 m (e.g. 1-4 Jan), and the
  descent tracks the ascent closely.
- Below the pycnocline the isopycnals deepen by ~25 m from 5 to 11 Jan, a slower change than any
  internal tide.

Ascent depths alone (9 per day) are enough to resolve the semidiurnal tide (1.93 cycles/day) and
the inertial frequency (1.41 cycles/day, a 17.1 h period at 44.5 N), given 10 days: the frequency
resolution is 0.1 cycles/day and the Nyquist frequency 4.5 cycles/day. `_heave_blockfit.py`
(temporary, written, not yet run) computes a 10-day spectrum of each ascent isopycnal depth and
fits the diurnal tide (K1), the inertial frequency and the semidiurnal tide (M2) in 2-day blocks.
A 2-day block separates frequencies only 0.5 cycles/day apart, so K1 and inertial amplitudes can
trade off within a block; the 10-day spectrum decides which waves are present.

### Status and next steps

Status: the ascent-descent MLD pairs cannot detect internal waves, but isopycnal depths show
coherent heave of ~10-20 m. The descent bias is measured, mostly explained (oxygen sensor lag for
DO; a wake-memory effect for T and S, tau ~60-70 s), and leaves an unexplained depth-dependent
residual of ~2-4 m.

1. Run `_heave_blockfit.py`: which frequencies are present, and how strong the heave is in each
   2-day block. Candidate Panel 3 figure for the AGU poster.
2. Pull the ADCP currents for the same 10 days: a semidiurnal internal tide should also appear as
   oscillating velocity, with opposite sign above and below the pycnocline (mode 1), and inertial
   waves as clockwise rotation near 17 h. Compute N^2 and the Richardson number.
3. Add the bias-corrected descent as a second sample per profile (18 per day), after quantifying
   its scatter.
4. Resolve the residual depth trend of the descent bias (depth-dependent tau; ascent start
   transient).


## References

- Bittig, H. C., et al. (2014). Time response of oxygen optodes on profiling platforms and its dependence on flow speed and temperature. *Limnol. Oceanogr.: Methods* 12, 617-636. doi:10.4319/lom.2014.12.617
- Durham, W. M., & Stocker, R. (2012). Thin phytoplankton layers: characteristics, mechanisms, and consequences. *Annu. Rev. Mar. Sci.* 4, 177-207. doi:10.1146/annurev-marine-120710-100957
- Flament, P. (2002). A state variable for characterizing water masses and their diffusive stability: spiciness. *Prog. Oceanogr.* 54, 493-501. doi:10.1016/S0079-6611(02)00065-4
- Lueck, R. G., & Picklo, J. J. (1990). Thermal inertia of conductivity cells: observations with a Sea-Bird cell. *J. Atmos. Oceanic Technol.* 7, 756-768. doi:10.1175/1520-0426(1990)007<0756:TIOCCO>2.0.CO;2
- Miles, J. W. (1961). On the stability of heterogeneous shear flows. *J. Fluid Mech.* 10, 496-508. doi:10.1017/S0022112061000305
- Nash, J. D., Alford, M. H., Kunze, E., Martini, K., & Kelly, S. (2007). Hotspots of deep ocean mixing on the Oregon continental slope. *Geophys. Res. Lett.* 34. doi:10.1029/2006GL028170
- Pierce, S. D., Smith, R. L., Kosro, P. M., Barth, J. A., & Wilson, C. D. (2000). Continuity of the poleward undercurrent along the eastern boundary of the mid-latitude north Pacific. *Deep-Sea Res. II* 47, 811-829. doi:10.1016/S0967-0645(99)00128-9
- Ruddick, B., & Richards, K. (2003). Oceanic thermohaline intrusions: observations. *Prog. Oceanogr.* 56, 499-527. doi:10.1016/S0079-6611(03)00028-4
- Rudnick, D. L., & Ferrari, R. (1999). Compensation of horizontal temperature and salinity gradients in the ocean mixed layer. *Science* 283, 526-529. doi:10.1126/science.283.5401.526
- Shulenberger, E., & Reid, J. L. (1981). The Pacific shallow oxygen maximum, deep chlorophyll maximum, and primary productivity, reconsidered. *Deep-Sea Res. A* 28, 901-919. doi:10.1016/0198-0149(81)90009-1
- Smith, K. S., & Ferrari, R. (2009). The production and dissipation of compensated thermohaline variance by mesoscale stirring. *J. Phys. Oceanogr.* 39, 2477-2501. doi:10.1175/2009JPO4103.1
- Taylor, G. I. (1922). Diffusion by continuous movements. *Proc. London Math. Soc.* s2-20, 196-212 (often cited as 1921). doi:10.1112/plms/s2-20.1.196
- Taylor, G. I. (1938). The spectrum of turbulence. *Proc. R. Soc. Lond. A* 164, 476-490. doi:10.1098/rspa.1938.0032
- Taylor, G. I. (1953). Dispersion of soluble matter in solvent flowing slowly through a tube. *Proc. R. Soc. Lond. A* 219, 186-203. doi:10.1098/rspa.1953.0139
- Thomson, R. E., & Emery, W. J. (2024). *Data Analysis Methods in Physical Oceanography*, 4th ed. Elsevier. (PVD treatment not checked against this edition's page numbers.)
- Young, W. R., Rhines, P. B., & Garrett, C. J. R. (1982). Shear-flow dispersion, internal waves and horizontal mixing in the ocean. *J. Phys. Oceanogr.* 12, 515-527. doi:10.1175/1520-0485(1982)012<0515:SFDIWA>2.0.CO;2

DOIs and bibliographic details were checked against Crossref; the summaries of each paper's
content are from general knowledge, not re-read.


## Appendix: 10-day heave and current results (to be merged into "Hunting internal waves")

### Heave spectrum and block fits

`_heave_blockfit.py` (temporary): ascent isopycnal depths from test 2, linear trend removed;
Lomb-Scargle periodogram (handles the uneven profile spacing) and least-squares fits of K1, the
inertial frequency f and M2 in five 2-day blocks.

![Top: spectrum of ascent isopycnal depths. Middle: K1 and inertial amplitudes per 2-day block. Bottom: 80 m and 100 m isopycnal depths with block fits.](images/heave_blockfit_sb_20240101-20240110.png){width=100%}

| Isopycnal (nominal depth) | 30 | 45 | 60 | 80 | 100 | 130 | 160 m |
|---|---|---|---|---|---|---|---|
| Spectral peak (cycles/day) | 1.93 | 0.44 | 1.91 | 1.92 | 1.91 | 1.62 | 1.55 |
| Peak period (h) | 12.5 | 54.5 | 12.6 | 12.5 | 12.6 | 14.8 | 15.5 |
| M2 amplitude, median of blocks (m) | 9.1 | 6.3 | 3.1 | 3.2 | 2.8 | 3.1 | 3.1 |
| Inertial-band amplitude, median (m) | 6.2 | 5.6 | 2.7 | 2.1 | 2.9 | 7.6 | 8.3 |

- **Semidiurnal internal tide.** Four levels (30, 60, 80, 100 m) peak at 1.91-1.93 cycles/day,
  the M2 tide, and it is the tallest peak in the spectrum. Amplitude ~3 m (6 m crest to trough)
  at 60-130 m, steady from block to block as a tide should be. The 30 and 45 m values are less
  reliable: those isopycnals sit near the mixed-layer base, have fewer crossings, and mix heave
  with mixed-layer changes.
- **Near-inertial waves at depth.** At 130-160 m the peak is at 1.55-1.62 cycles/day (15-15.5 h),
  ~1.1 times the inertial frequency (1.41 cycles/day, 17.1 h), typical of near-inertial waves. Their
  block amplitude varies widely (0.4-9 m at 130 m), consistent with waves switched on by wind
  events. Within a 2-day block K1 and f are only 0.4 cycles/day apart and partly trade off.
- **Slow change.** The 45 m peak at 0.44 cycles/day (2.3 days) is slower than any tide:
  weather, eddies, or the slow deepening trend.
- Caveat: each block fit has 8 parameters for ~18 points, so the variance explained (0.6-0.9) is
  optimistic.

### Currents: rotary spectra and tidal / inertial fits

*A layer-by-layer explanation of these motions (drift, surface tide, internal tide, near-inertial) is in `iw/CurrentDecomposition.md`.*

An **inertial wave** is a horizontal current that, once set moving (usually by wind), keeps turning
under Earth's rotation: clockwise in the northern hemisphere, one circle per inertial period
(~17 h here). When it varies with depth and heaves the isopycnals it is a near-inertial internal
wave, with a frequency just above f, propagating slowly downward and away from where the wind
started it. (Hurricanes turn the other way because air is also pushed inward by the pressure
gradient; deflection to the right then circulates it counter-clockwise around the low.)

`_velocity_spectra.py` (temporary): the 240 hourly ADCP profiles (8 m bins, 19-179 m), analyzed as
total flow and as vertically varying flow (the 18-178 m average removed each hour; this is not the
full-depth barotropic flow, since the water is ~2900 m deep). Linear trend removed per depth.
Rotary spectra split clockwise (CW) from counter-clockwise (CCW) rotation; 10-day harmonic fits at
M2, f and K1 give the current ellipse at each depth.

![Rotary spectra (top), clockwise power by depth (middle) and 10-day ellipse fits (bottom), for total (left) and vertically varying (right) flow.](images/velocity_spectra_sb_20240101-20240110.png){width=100%}

| Band (share of rotary variance, total flow) | CW | CCW |
|---|---|---|
| Near-inertial, 1.25-1.75 cycles/day | 70.1% | 0.4% |
| Semidiurnal, 1.8-2.1 cycles/day | 8.6% | 0.8% |
| Diurnal, 0.85-1.15 cycles/day | 1.5% | 0.7% |

- **Near-inertial waves dominate the currents.** 70% of the detrended variance is near-inertial
  and almost purely clockwise. The peak is at ~1.5 cycles/day, slightly above f, matching the
  near-inertial heave peaks at 130-160 m. In the vertically varying flow the near-inertial power
  peaks at ~75-100 m, in the pycnocline: near-inertial shear concentrated there is the classic
  pattern after winter storms. The fit at exactly f gives a 4-8 cm/s ellipse; since the peak sits
  above f, the full wave current is probably larger.
- **Semidiurnal internal tide, weaker.** A clockwise M2 peak (~9% of variance), ellipse 2.5-4.5 cm/s,
  with a CW phase that shifts by ~120 deg between 19 and 179 m. A depth-varying phase means
  motion that varies with depth (internal tide), not a uniform surface tide. Consistent with the
  ~3 m semidiurnal heave at 60-100 m.
- **Diurnal is weak** in both heave and currents.

![PVDs by depth over 48 h from 1 Jan 2024: the whole column drifts north-northeast, faster near the surface, with semidiurnal and near-inertial wiggles.](images/pvd_column_sb_20240101_20240102.png){width=80%}

The mean flow, removed above, is strong: ~0.2 m/s median, the column carried north-northeast
~50 km in 2 days near the surface and ~21 km at 180 m (`vis/pvd_column_animate.py`; the
animation is in `~/ooi/sb/visualizations/`). Winter poleward flow is expected here (Davidson
Current near the surface, California Undercurrent at depth). At 0.2 m/s water crosses ~17 km a
day, so advection of horizontal MLD gradients past the profiler is a real competitor to heave for
individual MLD jumps.

### Conclusion so far

Over 1-10 Jan 2024 at Slope Base the upper 200 m carries an energetic near-inertial wave field
(likely storm-driven) and a semidiurnal internal tide, riding on strong, sheared northward flow.
Two independent measurements agree: the isopycnal heave and the ADCP currents show the same two
frequency bands. Together they account for much of the 10-20 m isopycnal motion and plausibly the
MLD jumps; advection may still contribute to individual jumps. Caveats: 10 days at one site; no
spectral confidence intervals yet (depth-averaged spectra are smoother, but neighbouring depths
are not independent).

Next: the Richardson number (CTD stratification with ADCP shear), to test whether the
near-inertial shear at 75-100 m can mix the water column at the times of the MLD jumps.
### Richardson number

`_richardson.py` (temporary): Ri = N^2 / S^2 at 20 levels (23-175 m) for each of the 90 ascents.
N^2 from ascent potential density between the ADCP bin depths (8 m); S^2 from the hourly ADCP at
the hour each depth was passed. Ri < 1/4 permits shear instability; at 8 m and hourly resolution
Ri is biased high (finer, faster shear is missed), so Ri < 1 is read as marginal.

![N^2 (top), S^2 (second), Ri with Ri = 1/4 and 1 contours and the ascent mean MLD (third); bottom: fraction of profiles with low Ri, near-inertial share of S^2, and median N^2 and S^2 by depth.](images/richardson_sb_20240101-20240110.png){width=100%}

| Depth (m) | 23 | 39 | 55 | 71 | 87 | 103 | 119 | 135 | 151 | 167 |
|---|---|---|---|---|---|---|---|---|---|---|
| Median Ri | 0.05 | 0.72 | 1.9 | 3.9 | 4.0 | 4.1 | 4.2 | 3.9 | 4.6 | 3.9 |
| Fraction Ri < 1/4 | 0.38 | 0.29 | 0.21 | 0.01 | 0.02 | 0.01 | 0.06 | 0.04 | 0.06 | 0.12 |
| Near-inertial share of S^2 | 0.48 | 0.20 | 0.74 | 0.48 | 0.59 | 0.33 | 0.44 | 0.23 | 0.33 | 0.45 |

- **Inside the mixed layer (23-39 m)** Ri is low because N^2 is near zero: the layer is already
  mixed, so low Ri there says little.
- **At the base of the mixed layer (~55-65 m)** stratification and shear both peak (median S^2
  ~1e-4 s^-2 near 63 m), Ri is marginal (median 1.9; a fifth of profiles below 1/4), and
  near-inertial motion carries most of the shear (74-80%). This is the classic setting in which
  storm-driven inertial shear deepens the mixed layer by entrainment.
- **In the pycnocline proper (70-150 m)** Ri is ~4 and rarely below 1/4: stable at this
  resolution.
- **Shear is strongest on 1-4 Jan** at 60-100 m and weaker afterwards, the same period as the
  largest MLD jumps (around GPI 17015).
- **MLD jump test: no relation profile by profile.** The minimum Ri in the 24 m below the MLD does
  not predict the size of the next MLD jump (Spearman rho = +0.04, n = 89; median min-Ri 1.36 for
  the largest quarter of jumps vs 1.46 for the rest). Jumps go both ways (deeper and shallower)
  within ~2.7 h, which mixing (one-way deepening) cannot do; reversible motion (heave by the
  near-inertial and semidiurnal waves, plus advection) fits better. Shear mixing plausibly deepens
  the mixed layer slowly in the background.