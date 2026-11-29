# MLD Observations

Experience and thoughts from hand-marking mixed-layer depth (MLD) on hundreds of shallow-profiler
profiles using the `MLD.py` annotation tool: Talk about patterns, edge cases, ambiguity, heuristics.


> This file is **not** part of the Jupyter Book; it is a working doc in the repo.


## MLD suite


The MLD effort is a small suite of files.


| Piece | File | Role |
|---|---|---|
| Design / spec | `MLDAnnotationPlan.md` | Annotation workflow, interaction model, label schema, decisions. **Read first.** |
| Candidate profiles | `PreSelectProfiles.py` | Reproducible seeded sampling: one profile per N-day block per site from pp06. `--bless` promotes chosen set to the repo. |
| Blessed candidate lists | `mld_candidates/` | The committed, shared candidate CSVs (`mld_candidates_<site>_block<NN>.csv`) that all annotators label against. See `mld_candidates/README.md`. |
| Annotator | `MLD.py` | Standalone TkAgg GUI to hand-label MLD on blessed candidates. |
| Collaborator env | `environment-mld.yml` | Portable minimal conda spec for running `MLD.py` on another machine. |
| Human labels (output) | `~/ooi/<site>/metadata/annotations/mld_labels_<site>_block<NN>_<who>.csv` | Label tables living in the data folder: One row per (gpi, sensor, who). |
| Observations (this file) | `MLDObservations.md` | Qualitative experience notes from doing the labeling. |
| ML / downstream | `Analysis.md` → "Mixed Layer Depth" / 1-D CNN section | Where the labels become training data (1-D CNN, heatmap head, sampling-density note). |


See also the "annotation problem" framing in the `argosy-conventions` steering file, and the
`ArgosyOverview.md` → "Pointers to Key Actions" entry for building the training dataset.


## On the *click* label records


- **Key = (gpi, sensor, who).** A profile can carry independent MLD calls for temperature,
  salinity, density, and DO, by each labeler.
- **`no_mld_recorded = True`** is a deliberate label: "there is no discernible MLD here," distinct
  from "not yet visited." Teaching the model to make this call is a central goal (see
  `Analysis.md`). We need to agree on what constitutes `no-MLD`.
- Both `value_raw` and `value_filtered` are stored, plus the filter key + slider settings, so a
  label stays interpretable regardless of which filter was active when it was made.


## Observations


### On MLD label uncertainty (Rob, 26-NOV-2026)

The MLD pick is frequently arbitrary, because of signal noise and because real profiles depart
from the ideal form (uniform layer, sharp base, clean cline). So we do not try to fit or explain
MLDs that disagree widely between T, S and DO for the same profile. If they spread more than
about 10 m, that is much more likely a consequence of label choice than of ocean structure. For
now, charts show all three sensors plus their mean (grey dot), and flag profiles whose spread
exceeds 10 m (hollow grey dot). This applies to ascent and descent labels alike (descent labels:
`mld_labels_sb_science_descent_R.csv`, see `DescentData.md`).

Open topic: the T/S/DO mean is currently unweighted. It could be weighted per sensor, for example
by the sharpness of the elbow at the base of the mixed layer (a sharp transition gives a more
trustworthy pick than a gradual one). Not pursued yet.


### From Rob Training


Entries should include who, date, context and any amount of speculation. 

> **Descent overlay note:** The idea is to add a button that overlays descent data on a particular 
> ascent profile. When this happens: Daily indices 4 (midnight) and 9
> (post-noon) have built-in descent pauses, so their descent traces should look "lumpy" (clustered
> depths, longer dwell) in comparison with smooth-descent profiles. This is expected, not 
> an artifact. Descent is second-class/noisier by design (see `DescentData.md`): use it as 
> a qualitative read on water-column stability, not for placing MLD.


- Rob, 19-Sep-2026. The implicit *view* of MLD annotation is from the surface down. After completing 2024-25 x 4 sensors: A surprising number of MLs terminate with excursions to warmer water, commonly 20 or 30 meters thick. Even double excursions: Colder to warmer (than ML) to colder resuming the archetypical profile. This is above the thermocline proper. Current examples: sb T GPIs 929, 1077, 1365. However the white whale is corroboration in Salinity or DO: None in these examples; so keep looking.
    - Rob, 19-Sep-2026. Another very clean: sb T 13271. Not corroborated... suggests looking at the descent
    - Rob, 19-Sep-2026. Another very clean: sb T 13994. Corroborated by DO!


- Rob, 20-Sep-2026. Flagging sb salinity anomaly starting Jan 2017: A deep lens or double lens down below 50 meters of higher salinity but **warning** this could be primarily a chart autoscale artifact. Worth a look though. First appears in GPI 5042. Variants in 5088, 5125, 5173, 5213, 5237, 5262, etc... 5469 has an interesting complement-corroboration from DO. Last of the sequence might be 5611 (10-MAR-2018). Suggest check each DESCENT corroboration. 


- Rob, 19-Sep-2026. We can flag ranges of bad profiles for embargo. See sb 1711 (2016-05-07): erratic in T and DO. Look at adjacent profiles: Is this an embargo range?


- Rob, 20-Sep-2026. sb GPI 2457 and subsequent have an oxygen-rich lens below the MLD. Through perhaps 2915; so the date range is 19-AUG-2016 through 12-OCT-2016 and even beyond then.

- Rob, 24-Sep-2026. ab GPI 16970 Salinity has a minor inversion/deviation at 60 meters; not a big deal by itself but this develops into a 1 psu lens in 17054, persisting to 17156 and then continuing to persist while dropping down to below 80 meters in 17196, 17197, back up to 60 m in 17203 and continuing through 17311. It seems like a coherent narrative, the full date range 01-11-2023 through 28-12-2023, almost two months. Over the same interval the temperature was textbook monotonic. Density followed salinity. DO was not in sync with salinity but rather followed its own peculiar excursions. 


- Rob, 25-SEP-2026. ab GPI 7130 through 8600: Oxygen inversion for like six months: June through December 2019.

> NOTE: Rob went back with an improved `MLD.py` to re-annotate all 3 sites x all 4 sensors in October. This produced a new set of anomalies (in addition to allowing `No Usable Data` added to options).


- Rob, 10-OCT-2026. oo GPI 1613 2016-05-04 Salinity **massive** inversion. Thorough exploration needed. Similar anomaly 2026-09-22 GPI 2224, again Salinity at OO. Are these peculiar to OO?

- Rob, 10-OCT-2026. oo GPI 4826 2019-02-24 Salinity lens 16m thick centered at 100m. COINCIDENT with DO and somewhat corroborated in temperature. This really seems to be a cline-interrupting entity.

- Rob, 11-OCT-2026. oo GPI 9828 2023-01-23 Temperature shows an anomalously deep mixed layer down to 106.5m.

- Rob, 11-OCT-2026. oo GPI 10899 2023-09-19 Temperature shows SP in a long-term *broken* state with no data shallower than 140m; engineering would have to confirm; maybe HITL? Ends around 2024-08-13 so that's about a year of down time.

- Rob, 12-OCT-2026. sb GPI 10631 2021-02-13 Salinity very clean massive inversion 28m to 115m. Not corroborated, not time-extended; interesting. Also note that autoscaling the horizontal axis could lead to exaggeration... Salinity range is 32.24 to 32.36 i.e. .12; usual/adjacent range is 32 to 34 i.e. 2. For the same profile the DO range is 70 to 85, compared with the usual 100 - 300; so 5%. So for this anomaly the leader hypothesis is instrumentation glitch. The second place hypothesis is super peculiar water. Worth a look with bundle_chart.

- Rob, 12-OCT-2026. sb GPI 5504 and adjacent 2018-02-26 DO. "raptor wing" inversion blocks: the block edge 20m thick includes a regular oscillation of 3 to 4 umol/kg. 5531 has an interesting raw signal noise figure. Goes away 10 days later. Reappears in 5611.


### From Rob Science


Using `--science` and a date range compiles MLD data separately from the training dataset: Every profile. When a training result is present (one of 3 outcomes: A depth, a `No MLD`, or an `XUD`) that is indicated on the display: Either as a dot on the chart (that can be relocated in science mode) or as text in the chart title.


- Rob, 30-OCT-2026. sb GPI 17147, 17148 (late January 2024): Temperature. Smallest possible coincidence interval. Inversion layer at 60 meters.


- Rob, 30-OCT-2026. sb GPI 17171 (late January 2024): Salinity. Inversion layer at 60 meters+. Single profile.


- Rob, 30-OCT-2026. sb GPI 17199 (late January 2024): Salinity and Temperature and DO. Double ML with subtle transition: 7m to 30m to 38m to 61m. Persists for 3: 17199, 17200, 17201.


- Rob, 31-OCT-2026. sb GPI 18089+ (early August 2024): Temperature: Super shallow cline, no discernable ML, inversion feature down around 90m. Echoed in DO and ~vaguely~ in Salinity. Persists to 18090, 18091, ... 18099; then starts to deform and break up. More or less gone at 18105; but the shallow cline with almost no ML persists. Then the 60 - 80m inversion returns. One more peculiarity: The DO has a separate upper inversion layer that pushes *its* cline down to the 30 to 70m range; in contrast to the temperature cline that is generally shallower at 10 to 50m. The DO shallow inversion persists all the way to the end of the month; so we do not have an end profile for this feature.      


- Rob, 04-NOV-2026. sb GPI 18689 (late October 2024): Temperature. XUD in isolation. What was going on with the ADCP? See also GPI 18525.

- Rob, 04-NOV-2026. sb GPI 18494 (early October 2024): Salinity. Massive saline lens at 25m 2 profiles.


- Rob, 04-NOV-2026. sb GPI 18611 (15-OCT 2024): Salinity. 1.0 PSU salinity lens at 25m. 


- Rob, 04-NOV-2026. sb GPI 18478+++18493+++ to 15-OCT (18610) and beyond, super stable: DO. Inversion directly below MLD at 19m, persists for a long time (inherited from September???) In fact this is the longest lasting inversion signal I've seen to date. It continues to varying strengths all the way to 18747, the last GPI of October. DO inversion is a topic that should be expanded across all years and all 3 sites.


- Rob, 09-NOV-2026. sb GPI 17293 +- Feb 2024: Temperature, extended sequence: Super sharp cline down to 80 meters and then very interesting layer structure down to 165+. 


- Rob, ditto. sb GPI 17325 +-1 Feb 7 2024: Temperature shallow inversion layer, maybe 3 profiles. The ensuing sequence continues pretty funky and 17338 is worth a look. Generally "Investigate the entire time range" is what I'd suggest.


- Rob, 13-NOV-2026. sb GPI 17685 mid March 2024: Salinity lens only visible as noise in the raw signal. Persists +- several profiles. Corroborated in T and DO but not as raw noise. Interesting. Another occurrence around March 27 2024.


- Rob, 13-NOV-2026. sb GPI 17910 eary April 2024: Salinity inversion layer, persists for awhile.


- Rob, 13-NOV-2026. sb GPI 17410 Feb 16. DO has a massive surface starvation event. Sensor problem or...?


- Rob, 13-NOV-2026. sb GPI 17963 mid-April extended duration DO inversion layer very small but persisting. As a precursor to the later big one: Is there a Chlor-A signal here as well?


- Rob, 19-NOV-2026. ab (NOT SB!!) GPI 17418 early January 2024 Temperature: The thermocline is exceedingly sharp and at the bottom rolls over into a structured vertical; altogether resembling a shelf. Moreover by 17424 the vertical structure includes a temperature inversion that persists through much of January. It will disappear and reappear; about 120 meters, quite wide.


- Rob, 19-NOV-2026. ab (NOT SB!!) GPI 17447 Jan 12 Salinity: Thin (5m) inversion layer, persists for 5+ days to GPI 17492 JAN 17; good self-coincidence example. Actually after a hiatus of a few profiles it returned and lasted at least into February!


- Rob, 27-NOV-2026. sb (NOT AB!!!) GPI 17067 Jan 9 DO, Ascent vs Descent. Interesting erratic ascent signal in dissolved oxygen from 105 to 70 meters suggesting sensor error: Compare the descent and there is still some structure present but with a big 45 umol/kg shift towards nominal. Then look at salinity: Agreement, normal. Then look at temperature: interesting mix of agreement and disagreement. Very difficult to attribute all this. 


### Observations on dissolved oxygen near-surface inversions


We are particularly interested in DO inversions that are supported by ChlorA peaks. Abbreviate subsurface oxygen max as **SOM**. Abbreviate the Chlor-A Max as **CM**. These are both depths. Ideally we'd eventually recover data *value* at those depths.


Let's record observations as a sequence of standardized entries. We intend to eventually turn this into a table/chart.


Rob started off using `bundle chart` with nProfiles = 27, nominally 3 day "segments". `meanstd` or `bundle chart` mode as needed. The example entry below is from Slope Base. 


The "Wendi" hypothesis asserts that the autotrophs are calling the shots; and that the ChlorA maximum descends (after using up nutrients); and this drags the SOM down behind it. So "anti-Wendi" means a DO max *below* the ChlorA max; in short "SOM > CM".


Some DO-inversion profiles have a distinct ML; some do not.


Entry format:


- Who, GPI, yr-doy, note, optional second note
    - optional sub-note


Example:


- Rob, 9441, 2020-276, CM < SOM, anti-Wendi thru 9575
        - many nearby segments have CM without SOM
   


## Good archetype profiles


For the synthetic dataset these site + GPI + type identifiers are what "really easy" examples look like, either with a MLD in meters or a `No MLD` result. This table has left to right entries: site key, User (R = Rob), GPI nnnn (self-explanatory; for that site), sensor type from {Temp, Salinity, Density, DO}, MLD result. Assume for all cases that the filter is adaptive_savgol_mad with window 59 and adaptivity 2.


- oo R GPI 567 Temp result 55.0m
- oo R GPI 881 Temp result 52.6m
- oo R GPI 1027 Temp result 47.4m
- oo R GPI 2561 Temp result 61.1m
- oo R GPI 5075 Temp result No MLD
- oo R GPI 5437 Temp result No MLD
- oo R GPI 2547 Salinity result 61.8m
- oo R GPI 2561 Salinity result 61.8m 
- oo R GPI 2667 Salinity result 72.0m
- oo R GPI 3913 Salinity result 24.0m
- oo R GPI 4064 Salinity result No MLD
- oo R GPI 5075 Salinity result No MLD
- oo R GPI 2667 DO result 72.4m
- oo R GPI 2747 DO result 55.2m
- oo R GPI 4443 DO result 63.8
- oo R GPI 1812 DO result No MLD
- oo R GPI 1914 DO result No MLD
- oo R GPI 2078 DO result No MLD




## Open questions


These can be resolved and relocated to the "plan" document `MLDAnnotationPlan.md`


- Area between successive curves: Illusion but still suggests scanning for big jumps, another type of anomaly
- Re-do the candidate selection process using more stringent criterion on how shallow the data goes?
- Criteria for no-MLD...
- Handling double (or more) mixed layers with some delineator
- Reconcile four sensors? 
- Suppose working on DO MLDs: Make an option to ghost-present other sensor MLDs as reference?
    - The plus is this would help resolve ambiguous choices by harmonizing across sensors
    - The minus is this will bias the decision on the MLD
