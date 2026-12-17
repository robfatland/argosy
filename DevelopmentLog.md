# Development Log


This document:


- expands on project scope (see Red Zone and Umbrella sections)
- tracks progress
- is used for "what next?" content in three sections
    - Open Topics: Reminder list for this very complex project
    - Pending: Items to get too in the soon but not now time frame
    - Next: The now time frame


For observatory background see `OOIObservatory.md`. For workflow / filesystem detail 
see `DeveloperGuide.md`.


## Red Zone


The red zone is metaphorically getting from clean data to data analysis.


- Starting point: A spatiotemporal dataset to pave the way
    - OOI observatory (many arrays)
    - Regional Cabled Array (RCA): Northeast Pacific off the coast of Oregon
    - Single site/platform: Oregon Slope Base shallow profiler
    - One instrument: CTD
    - One sensor: Temperature
    - Full-resolution data from OOINET (legacy data system) in NetCDF format
    - Time series boxed by year
    - Profiles time-boxed using metadata (up to 9 per day)
        - Mostly using *ascent* with two exceptions for other sensors
    - 2015 through 2025
    - Result: A `redux` temperature profile dataset (comparatively low data volume)
        - Profiles index to dimension `time` (replacing `obs`) with associated `depth`
        - Back this up to AWS S3 object storage
        - Data folder is external to the `argosy` repo 
- Create visualization tools based on `matplotlib` residing in a notebook in this Argosy Jupyter Book
    - Plots tend to set up with temperature (etcetera) variation on the x-axis and depth on the y-axis
    - Plots can be single profile or bundled (an overlay of many related profiles)
        - Interactive bundle plots select time window width and starting point via two sliders
        - This uses the interactive widget
    - Create time-series animations of this data
    - From this start to formulate how to build a persistent anomaly dataset
- Add 10 more scalar sensors following these guidelines
    - Dissolved Oxygen, Salinity, Density, Backscatter, FDOM, Chlorophyll A
    - pCO2, pH, PAR, Nitrate
    - Follows the temperature plan
- Add four vector sensors
    - Point current measurement: east, north, up
    - spectral irradiance: 7 wavelengths, downwelling
    - instrument: spectrophotometer
        - sensor: optical absorbance
        - sensor: beam attenuation
        - 73 elements (wavelengths)
- For specs on the project file system see `DeveloperGuide.md`)
    - source data
    - metadata including profile time boundaries
    - separated sensor+profile data files ("sharding" (`redux`))
    - post-processing versions of the sharded data
- Build out analysis machinery

    

## Umbrella


The umbrella is abstractly "incorporating other data resources beyond the shallow profiler sensors
found at the Oregon Slope Base site". This term comes from considering remote sensing time series
data (with some geospatial extent) as the umbrella canopy; where the shallow profiler sensors 
comprise the umbrella pole.  


### Done: Data already incorporated


- **Tidal model predictions**: Harmonic constituents for the three RCA shallow profiler sites
  (Oregon Offshore, Oregon Slope Base, Axial Base) were extracted from the TPXO10-atlas-v2
  global tidal model. The extracted data is stored in `tidal_constituents.json` — self-contained
  for predicting tidal height at any time. Extraction scripts retired after producing the JSON.
  Analysis of start-depth vs tidal prediction documented in `TidalAnalysis.md`.


### Instruments/sensors/data streams beyond the shallow profiler 


This is at much lower task resolution.


- Use current sensors (ADCP etcetera) on the profiler platform for current
- Extend the Oregon Slope Base workflow to the other two shallow profilers in the RCA
- Incorporate NOAA sea surface state buoy data
- Apply the methodology to the shallow profiler platform moored at 200 meters
- Extend focus within RCA to other sensors
    - Horizontal Electrometer Pressure Inverted Echosounders (HPIES; 2 sites)
    - Broadband Hydrophone and other acoustic sensors as directed (see WL, SA)
    - Axial tilt meters, seismometers etcetera
- Glider data from Coastal Endurance
- NANOOS installations
- ARGO
- Global ocean dataset formerly known as GLODAP
- PO-DAAC data including 
- Inferred ocean surface chlorophyll (LANDSAT, MODIS etcetera) 
- Publish the pipeline and output results to be openly available
    - Includes appraisal of working on the OOI-hosted Jupyter Hub
    - Includes containerization as appropriate



## Open Topics

Ordered by priority (most important first).


- **Dependency on Chuck: H&T vs by-hand (science) MLDs, SB, Jan + Aug 2024, Temperature only.**
  Compare Holte & Talley (2009) algorithmic MLDs against the hand-labeled science-mode MLDs
  (`mld_labels_sb_science_*.csv`) for January and August 2024 at Slope Base, temperature only.
  Bonus: run inference with the 1-D CNN model on the same profiles and add it as a third column in
  the comparison. Blocked on Chuck (H&T results; output location TBD — see `vis/mld_coverage.py`
  SOURCES registry, cyan lane reserved).

- **Subsurface oxygen maximum (SOM): DO inversion below the MLD.** New topic folder `som/`; framework
  and tests in `som/SOM.md` (three bundle charts embedded). Open item: annotate the time intervals
  with a high-oxygen inversion (automated or by hand using the bundle chart). See `MLDObservations.md` (04-NOV-2026 entry) for the origin.

- **Science sweeps from MLD Observations + a catalog.** Review `MLDObservations.md` for the
  time ranges / sites of interest flagged there (lenses, inversions, deep mixed layers, broken
  intervals, etc.) and run an `MLD.py --science` sweep over each. Build a catalog (site, date range,
  sensor(s), motivating observation, science CSV, status) of those sweeps.

- **QARTOD.** Make first-class use of the per-observation QARTOD / QC flags delivered in the OOI
  L1/L2 files (`<var>_qartod_results`, `<var>_qartod_executed`, `<var>_qc_results`), which argosy has
  so far ignored. Two threads:
  - *Exclusion filter:* use the flags (plus engineering/metadata) to disqualify segments of a sensor
    time series automatically. See `PostProcessing.md` QC Filter section. Initial study shows 0.11%
    suspect temperature and 9.38% suspect conductivity in a 2018 CTD file; need to determine whether
    flagged data falls within profiles (actionable) or at rest (ignorable).
  - *Experiment — QARTOD vs. manual "No Data" (validate the trust layer):* pull QARTOD flags (Gold
    Copy S3 / download) for the LABELED profiles only (targeted, small) and compare per (gpi, sensor)
    the QARTOD verdict (fraction Fail=4 / Suspect=3) against the manual MLD label (No Data / No MLD /
    MLD value). Deliverable: an agreement table + confusion matrix. Payoffs: (a) independent
    validation of the human No-Data label; (b) if agreement is high, QARTOD could PRE-POPULATE the
    No-Data tag and save manual clicks on blank profiles; (c) concrete instance of folding QARTOD into
    the trust layer (BR G2). Expect strong agreement on gross junk and divergence in the gray zone
    (QARTOD flags individual values on range/climatology; "No Data" is a human gestalt) — the
    disagreements map where automated QC suffices vs. where human judgment is irreducible, a
    publishable DSC-relevant finding. Cloud-side, modest effort.

- **HIGH PRIORITY — Cline curve: a new derived data type (fit the cline below the MLD).** A new
  per-sensor derived product, analogous to MLD (one per sensor). An idealized profile is a near-
  vertical stem from the surface, an **elbow at the MLD**, then a **cline** that starts with a
  shallow slope and bends toward a deep asymptote; in practice the exception is the rule.
  Characterize the cline by fitting a curve that pivots at (near) the MLD point:
  - **Simplest:** a straight line pivoting at the MLD point; find the **slope** that minimizes
    sum-of-squared differences against the (filtered) profile below the MLD. Build this first and
    show a good match can be found.
  - **Two complications to add next:** (1) a **quadratic term** on top of the linear slope (better
    fit to the curving cline); (2) a **movable pivot** near — not fixed at — the MLD point
    (matters when the MLD is poorly defined and a vestigial stem hangs below where the MLD was
    pinned; MLD to date is human-selected). This is the 2-DOF idea (pivot + slope); the quadratic
    adds a 3rd parameter.
  - **Architecture:** write the fit as a **standalone module** (start with temperature). Decision
    to make: either (a) `MLD.py --cline` (default False) computes+draws the fit line through the
    MLD point for each profile with a registered MLD depth, using the filtered profile; or (b) a
    **pre-process** step computes clines into a product/metadata table and `MLD.py` only *charts*
    them. **Leaning (b)** — pre-compute, so the fit is a reusable derived product and MLD.py stays
    a viewer; but (a) is the faster way to prototype and eyeball fits. Advise/decide at build time.
  - Eventually for T, S, and DO. Relates to the VisQC cline-boundary work (`VisQC.md`) and the
    synthetic-dataset ground truth (which parameterizes MLD + cline).

- **Deep profiler O₂ integration**: Combine shallow profiler (RS01SBPS, 0–200m) with deep profiler
  (RS01SBPD, 200–2900m) to visualize the full water column oxygen structure including the OMZ core
  and deep recovery. See `Umbrella.md` → "Deep Profiler: Full Water Column Oxygen Structure".

- **Testing follow-up (high priority)**: Implement and run the tests defined in `Testing.md`
  (SGA synthetic validation, internal wave incompressibility check). Failed tests go to Open Topics.
  - Internal wave incompressibility: DONE. Stream function formulation passes at <3%.
    Remaining error is finite-amplitude (Lagrangian vs Eulerian). See `Testing.md` for details.

- **Address CF-compatibility (pp06 NetCDF → publish-ready), then re-publish MLD data on Zenodo.**
  Before pp06 goes up as a Zenodo product, the NetCDF files should pass a CF (Climate and Forecast)
  conventions check. Inspection of live `ab`-site pp06 files shows they are already most of the way
  there — they inherit strong variable-level metadata from OOI's NetCDF (`standard_name`, udunits
  `units`, `long_name`, correct `time`/`depth` axes, `ancillary_variables` → QARTOD). The gaps are
  mechanical: (1) no global `Conventions` attribute; (2) broken `coordinates: lat depth lon time` —
  `lat`/`lon` are referenced but absent (add scalar lat/lon from site metadata, or drop them from the
  string); (3) `depth` lacks `positive = "down"`; (4) inconsistent `_FillValue` (`-9999999.0` vs
  `nan` vs `-1e8`); (5) optional recommended globals (`title`, `institution`, `source`, `history`,
  `featureType` = DSG profile); (6) `compliance-checker` not installed in the `argosy` env. Fix via
  a new idempotent, `--dry-run`-first `postprocess_pp06_cfify.py` (same shape as
  `postprocess_pp06_filter3.py`). Estimated ~1–1.5 days total including verification. Touches all
  four sites × all years, rewrites in place → rely on the S3 mirror as backstop. Full assessment in
  `PathCurationSourceMaterial.md` → "CF-compliance of the pp06 NetCDF files".
  **Then:** re-publish the MLD data on Zenodo (a new version of the MLD training-set record — see
  `MLDDataRelease.md` → "How to cut the next version") by adding an exemplary sequence of pp06
  NetCDF files modified to be CF-compliant, so the labels ship alongside the profiles they label.

- Erratics filter: Identify and suppress spurious profile data (e.g. salinity bundles with 180 profiles
  frequently show 1–2 profiles with clearly non-physical values). Could operate as a pp05-level filter
  or a runtime toggle in the bundle chart. Needs a detection heuristic (e.g. profile mean outside
  N sigma of bundle mean, or individual points beyond physical bounds).

- **SGA two-cluster problem**: Multi-year runs converge to k=2 (seasonal dominance). Need diagnostic
  plan: try per-year analysis, force higher k, vary σ², examine outlier cluster composition,
  consider sub-annual windowing. See `SpectralGraphAnalysis.md` → "Known Issues / History".

- **Miniconda environment sprawl — refactor away the one-giant-env situation.** The single
  `argosy` conda env now carries hundreds of installed packages, many unrelated to argosy
  (e.g. torch/CUDA, qiskit + amazon-braket, pymatgen, transformers, icepyx/earthaccess) — see
  the pip section of `environment.yml`. This bloats the pinned snapshot, slows solves, and makes
  the env hard to reproduce on a collaborator's machine (which is exactly why a separate minimal
  `environment-mld.yml` was created for Chuck). Refactor direction to evaluate: (a) define what
  argosy *actually* needs (Phase-1 pipeline vs Phase-2 analysis vs book-build vs the standalone
  GUIs) and carve out purpose-scoped envs (e.g. `argosy` core + optional extras), pruning the
  unrelated science/ML stacks into their own separate envs; (b) maintain a hand-curated,
  minimally-pinned `environment.yml` as the portable source of truth and keep the full
  `conda env export` only as a lock/snapshot artifact (e.g. `environment.lock.yml`); (c) audit
  which top-level packages are directly imported by argosy code vs pulled in ad hoc, and remove
  the latter. Ties into the steering "environment stability" rule (snapshot after every
  install) and the portability lesson from the Chuck/MLD setup. Decide the target env
  topology before doing any destructive `conda remove`.

- **pCO2 on Oregon Offshore — check with Wendi/Joe: does it exist?** When ordering `oo` data
  (Sep 2026) there was no clear pCO2 (PCO2W) link in the OOINET order interface after a careful
  look. `oo` currently has 5 instrument orders (PHSEN, CTDPF, FLORT, NUTNR, PARAD) covering 10 of
  11 scalar sensors — proceeding with those 10. Confirm whether Oregon Offshore has a pCO2 sensor
  at all, or whether it's available via another route; add it if so.

- Explore access to and use of the data cube provided by Joe and Wendi: How does it map to the data scheme of this repo?

- DO source revalidation: CTD-derived DO was confirmed identical to DOFSTA and the CTD is used as the
  single source, but a side-by-side value comparison of DO vs the DO sensor data in the CTD instrument
  file is still pending. Related gripe (line ~180): "two streams for DO" plus a third — resolve before
  finalizing sensor variable names.

- Validation test: Calculate contour lines with independent code and compare with Vis.ipynb notebook
  values produced for curtain plots. Reference data: `~/ooi/sb/metadata/curtain_contour_values.csv`.

- Revisit ChlorA and CDOM curtain plots: Can they be redeemed? (Dynamic range shifts across time make
  single-colormap representation poor. Consider per-segment normalization or log scale.)

- **SGA depth grid range**: Does expanding the SGA depth quantization range add any value to
  the analysis? e.g. 185m - 27m becomes 195m - 5m; see png of histograms at
  `~/ooi/sb/analysis/sga/depth_range_histograms.png`. Also consider depth bin width as a
  hyperparameter: 2m (current, 80 bins) vs 1m (160 bins, doubles feature dimension). Finer bins
  may resolve thin layers but risk curse-of-dimensionality effects in the SGA distance metric.

- Cloud-native data access (future optimization): the current pipeline downloads from OOINET async
  staging URLs. Consider THREDDS/OPeNDAP or the OOI Gold Copy S3 buckets (`ooigoldcopy`) — an
  in-region S3→S3 copy could eliminate the download step entirely for cloud runs. Deferred to keep
  the first EC2 build to one new variable at a time.

- Is there a means of automated data retrieval from OOINET (eliminating the manual order step)?

- Coincidence detection plans: See `CoincidencePlans.md` for multi-sensor anomaly flagging
  (auto-coincidence and hetero-coincidence). Referenced from `Analysis.md` → Pending modifications.

- Bundle chart profile counting: the "Scanning redux folders" message counts shard files rather than
  unique profiles (e.g. "4394 profiles" for 2015 ≈ 4 sensors × ~1100, vs the intended "578 profiles
  (3285 possible)", line ~1050). Replace with the unique-profile count from `profileIndices` plus the
  maximum possible.

- Axis offset calculation for dual-sensor bundle plots (lines ~900-920): the formula for offsetting
  two sensor ranges could use a worked example; the existing concrete example doesn't match the
  formula exactly — verify the math.

- Revamp animations: frame timing and a per-frame "hold time" of d seconds (line ~450; matplotlib
  animations support frame duration, so resolve the "if possible").

- Vis notebook layout: place the curtain plot at the top of the Vis notebook; add a control in the
  interactive bundle chart to launch a bundle chart animation run; consolidate the bundle animation
  cells in Vis.ipynb (see analysis below).

- Clean up `chapters/StubWork.ipynb`: still uses hardcoded `~/ooi/...` paths (left as-is during
  the Aug 2026 `ooipaths.py` conversion since it's a scratch notebook). Either convert its cells
  to `ooipaths` accessors (cells ~2,3,4,9,11,13,25) or prune stale scratch cells.

- Open-science publishing: decide do-or-don't on OSF (Open Science Framework) as a project hub for repo+data+poster. Zenodo (code by-reference + poster/data by-upload) and Figshare (redundant visibility) are the current plan; OSF is the open question. See `Publishing.md`.

- Science conversations: baffle LH with cyclonicity, learn critical depth vis a population and
  compensation depth vis individual, and review SeaFlow with Cornell; inquire about a shallow
  profiler conversation with A.Gray.

- Reference notes (not tasks):
  - **Expertise reserve for making argosy AI-aligned:** Rich Signell, Scott Henderson, Ryan
    Abernathey — a collective reference for cloud-native / ARCO / Pangeo-style practice (Zarr,
    xarray, cloud data). No specific ask yet; a contact/expertise pool for the BR G1/G3
    (Zarr/CF/STAC) and MOAR AI-ready work.
  - Terminology for indexing profiles: "global profile index" means the ordinal global index across
    all time (from profileIndices); "daily profile number" is which profile of a given day (1–9).


## Completed (Oct 2026) — MLD training set published to Zenodo (v1)

- **DSC ION Functions review (FLO module) — completed.** Notes in `IONReview.md`.

- **Published the human-labeled MLD training set as a versioned Zenodo dataset.** Bundle =
  3 label CSVs (`sb`/`oo`/`ab`, 6,320 rows total; `ascent_start`/`ascent_end` folded in from
  the profile index) + 3 `profile_index_<site>.csv` slices + README.md + METHODS.md. Framed as
  the human training subset feeding the 1-D CNN (no model, no predictions, no synthetic data).
  Single annotator (Rob, `who = R`), stated plainly. v1 DOI `10.5281/zenodo.23650419`, concept
  DOI `10.5281/zenodo.23650418`. Submitted for review to the `nsf-ooi` community (publishes on
  curator acceptance). Staging bundle at `~/mld_zenodo_release/v1/` (kept out of both `~/argosy`
  and `~/ooi`); drag copy at `~/D/mld_zenodo_v1/`. Full release record + versioning procedure in
  `MLDDataRelease.md`; key-action pointer in `ArgosyOverview.md`.
- Along the way: documented the Zenodo "intellectual support" survey of the 24 `nsf-ooi` records
  (code/docs/GitHub coverage, and the currents/triplet-fluorometer topic gaps) in
  `PathCurationSourceMaterial.md`; logged the OOI data-products discoverability finding and the
  "AI-ready / llms.txt" idea in `OOIUsability.md`; and recorded the pp06 CF-compliance assessment
  as an Open Topic ("Address CF-compatibility").


## Completed (June 2026)

- Full re-shard complete (all instruments, all years 2015–2025). Redux data in `~/ooi/redux/`.
- `~/ooi/ooinet/` (204 GB source NetCDF) synced to `s3://s3ooi/ooinet/` and deleted locally.
- pCO2, nitrate, PAR, pH added to sharding pipeline and sharded.
- NOON/MIDNIGHT identification: DONE via `profile_duration_histograms.py` → `~/ooi/metadata/`.
- PAR fixed in Sensor Table.
- Bundle plot SENSORS dict already includes all 11 scalar sensors (temperature, salinity,
  density, dissolvedoxygen, cdom, chlora, backscatter, ph, pco2, nitrate, par).
- Vis notebook bundle chart: Modifications attempted (slider fix, CDOM/ChlorA/backscatter
  range updates, exclusion filter, time-aligned indexing). Changes proved fragile; notebook
  was reverted to git state. Rebuild plan documented in `~/argosy/VisNotebookRebuild.md`.


## Completed (Sep 2026) — Phase 1 pipeline validated on real oo data + --years/--sensors filters

- **Added `--years` (download.py + shard.py) and `--sensors` (shard.py) filters** for slice-testing
  and incremental top-ups. Verified.
- **Local slice test on Oregon Offshore PASSED**: `download.py --site oo --years 2016` then
  `shard.py --site oo --sensors dissolvedoxygen --years 2016` produced **2112 DO shards**
  (`RCA_oo_sp_dissolvedoxygen_2016_*`). Proves end-to-end: URL→instrument routing, year filter,
  sensor filter, per-site naming, restart-skip. Test data deleted after.
- **Settled the DO-source question**: `oo`'s CTD stream carries `corrected_dissolved_oxygen`
  (DO shards were written from CTD files), same as `sb`. The separate DOFST product is redundant
  for our purposes — ignore it.
- **Size finding (drives the cloud decision)**: 2016 `oo` source = ~47 GB (CTD alone 41 GB, FLORT
  5.4 GB, PAR 870 MB, NUTNR 28 MB, PHSEN 1.7 MB). Extrapolated across ~10 years, full `oo`
  download is plausibly ~300–400 GB → strongly favors downloading on the EC2 box (fast in-region
  pipe + 500 GB root) over the home connection. This is what the cloud build is for.
- Note: `download.py` pre-creates empty `<year>_<instrument>` folders for all 2014–2026 (harmless
  scaffolding; could be made lazy). pp05/pp06 not exercised in the slice test (same site-agnostic
  code already proven on sb).


## Completed (Sep 2026) — cloud Phase 1 pipeline scaffold (EC2 create/destroy)

- **`pipeline/` folder created** (Phase 1 = get data → shard → pp06), with README.
- **`pipeline/download.py`**: OOINET acquisition extracted from `DataDownload.ipynb` (cells 2+4)
  so notebook + EC2 call the SAME code (no duplication). `estimate_download_volume`,
  `bulk_download(instrument, ooi_instrument, site)`, `download_all(site)`; `ooipaths`-based dests;
  requests/bs4 optional-import guarded; CLI `--site/--estimate`. Compiles + imports clean.
- **`pipeline/run_pipeline.sh`**: EC2 entrypoint, local-then-sync (download→shard→pp→`aws s3 sync`
  to `s3://s3ooi/<site>/`). Honors `ARGOSY_SITE`.
- **`ooipaths.DEFAULT_SITE` now reads `$ARGOSY_SITE`** (validated), so the WHOLE pipeline can be
  pointed at a site with an env var — no per-script `--site` plumbing. Verified: unset→sb,
  ARGOSY_SITE=oo→oo paths.
- **`cloud/` CDK (Python) app**: `ArgosyPipelineStack` = on-demand EC2 (default `c6i.xlarge`,
  ~<$0.40/hr; 500 GB gp3 root, delete_on_termination), IAM role (S3 to s3ooi + SSM), SG (SSH from
  operator IP), user-data (miniconda + clone + env). `cdk deploy`=create, `cdk destroy`=delete
  (volume goes with the stack). `cloud/README.md` + `operational-recipes` steering recipe added.
  Python compiles; `cdk synth` NOT run here (aws-cdk not installed on this box — user does CDK setup).
- Decisions locked: EC2 on-demand (not spot/Batch) first pass; async-download-URL path (reuse
  existing scraper), not THREDDS/S3-gold-copy (logged as future); local-then-sync; CDK Python.


## Completed (Sep 2026) — multi-site enablement prep (Oregon Offshore / oo)

- **`oo` site skeleton created**: `~/ooi/oo/{ooinet/scalar,ooinet/vector,redux,postproc,metadata,
  analysis,visualizations,profileIndices}`. The 13 `CE04OSPS_profiles_2014..2026.csv` files copied
  into `~/ooi/oo/profileIndices/` (from the full clone that had landed under `sb/profileIndices/`).
- **`ooipaths` already site-generic**: the old `sb`-only guard in `ooinet_dir` was removed during
  the layout flip; all accessors validate the site and resolve `oo` correctly (verified:
  designator CE04OSPS, ooinet/redux/postproc/metadata paths, `shard_glob` → `RCA_oo_sp_...`).
- **Audit result**: DataDownload + DataSharding are site-parameterized via `SITE=op.DEFAULT_SITE`
  and `op.*` accessors, EXCEPT two spots (see Pending To Do): a hardcoded `RCA_sb_sp_...` shard
  filename in DataSharding, and a stale `~/ooi/ooinet/rca/SlopeBase/...` doc string in DataDownload.
- To process `oo`: set `SITE = "oo"` (or `op.DEFAULT_SITE` stays `sb`; pass site explicitly) in the
  notebooks after the two fixes below. Cloud-batch-vs-local decision deferred until the `oo` data
  order arrives (see "Cloud batch sharding pipeline" plan).


## Completed (Sep 2026) — docs reorg for personae + Phase 1/2 + republish

- **Repo reorganized around 4 personae + Phase 1/Phase 2.** Personae: Arthur Casual (science
  reader), Maggie Glass (OOI FB/DSC), Angus Neversee (external reuser), Chuck Boom (collaborator).
- **`DeveloperGuide.md` created** (absorbs the retired `Workflow.md`): technical map for
  Chuck+Angus — filesystem layout (per-site), workflow tasks 0–6, OOINET ordering, filename
  anatomy, shard convention. `Workflow.md` deleted; all refs repointed.
- **`README.md` rewritten** as the 30-sec front door (persona-framed; book link + stale note +
  Abernathey links; START HERE → ArgosyOverview; SETUP for Angus). Publish cmd kept OUT (steering).
- **`ArgosyOverview.md`**: added START HERE + "Who are you?" persona fork at top; reconciled
  companion-file list into Orientation/Phase1/Phase2/Reference/Working groups.
- **`_toc.yml`** restructured: Orientation / Phase 1 — Pipeline / Phase 2 — Analysis / Reference /
  Chapters. Working docs (this log, SessionState, VisQC, Testing, CoincidencePlans,
  pp06ErraticFilterPrompt, Publishing) intentionally excluded from the book.
- **`intro.md`** now opens with a reciprocal pointer to the GitHub repo.
- Deleted scaffolding `markdown.md`, `markdown-notebooks.md`. Added "New here → ArgosyOverview"
  preambles to Analysis, OOIObservatory, PostProcessing.
- **AGU poster scaffold** (`poster/AGUPoster.html` + README), **`operational-recipes` steering**
  (verified book-publish, per-file PDF, TkAgg-widget recipes), **`Publishing.md`** (DOI plan).
- **Book rebuilt + published** to GitHub Pages (34 warnings, all cosmetic/expected — toctree
  notices for repo-only docs, a Google-Docs-paste FAQ with H3/bookmark artifacts, slides.md).
  Fixed the one real dangling xref (`building-the-pdf`) in ArgosyOverview.
- **Deferred cleanup** (non-blocking): OOIFAQandGeneralInfoSummary.md H3-start + broken
  `bookmark=id.*` links (Google Docs export); slides.md missing image; decide whether
  chapters/ColumbiaPlume|InternalWaves|TidalSignal.ipynb + notebooks.ipynb join the book TOC.


## Completed (Sep 2026) — metadata subfolder sort

- **Metadata folder inventory + sort DONE** (resolves the old "jumbled catch-all" open topic).
  `~/ooi/<site>/metadata/` now has 7 subfolders, each with a self-documenting README (per the
  new steering guideline): `qc/`, `profiles/`, `features/`, `annotations/`, `external/`,
  `cache/`, `scans/`. Files were sorted WITHOUT renaming (naming-convention cleanup deferred).
  `ooipaths.metadata_dir(site, sub)` gained the `sub` arg + `METADATA_SUBDIRS`; producer/consumer
  scripts updated (pp05→qc, profile_duration_histograms→profiles, plume/iw feature extractors→
  features, satellite fetchers→external, curtain/animate caches→cache). Plume + iw scripts were
  also converted to ooipaths in the process (they'd been out of the earlier restructure scope).
  `annotations/` created as a documented placeholder (VisQC/plume/IW human labels will land there).
  Verified: all accessors resolve to relocated files; touched scripts compile.


## Completed (Aug 2026) — documentation cleanup

- **`PostProcessing.md` restructure**: Merged two duplicate "QC Filter" sections into one;
  rehomed the orphaned pp01/pp02 depth-histogram block; reordered into pipeline-logical flow
  (filesystem recap → pp01/02 → pp05/06 → tides → QC → data-ops pointer). File now 363 lines
  (under the 400-line convention).
- **HSD acronym typo fixed** (was "HDS", wrong expansion "High Data-density Sampling" →
  correct "High Sample Density") across `postprocess_pp06.py` (docstring + `HSD_SENSORS`/
  `hsd_manifest` identifiers; recompiles clean), `DevelopmentLog.md`, `SpectralGraphAnalysis.md`,
  `CodeManifest.md`. Verified NO real "HDS" text exists in any notebook cell source — the
  earlier grep hits in `ColumbiaPlume`, `StubWork`, `SpectralGraphAnalysis`, `Visualizations`
  notebooks were all base64 image-output blobs, not editable text. Nothing pending there.
- **Script-name/cross-reference audit**: No drift. All pp05/pp06 scripts and `PP05_QCAnalysis.md`
  exist; doc filter-to-script mapping matches the code.
- **`DataOps.md` created**: Split S3 sync/backup and localhost WSL vhdx disk management out of
  `PostProcessing.md`. Cross-references wired in `ArgosyOverview.md` (Pointers to Key Actions,
  companion-file index, pandoc PDF list) and `CodeManifest.md`. Also fixed a pre-existing
  duplicate/corrupted S3-backup pointer in `ArgosyOverview.md`.


## Pending To Do

- **Longer ADCP record for the near-inertial analysis** (Dec 2026). `_velocity_spectra.py` uses
  10 days (1-10 Jan 2024, hourly), so frequency resolution is 0.1 cycles/day: enough to separate
  f (1.41) from K1 (1.0) but not to resolve the "just above f" shift (~1.5-1.6 cycles/day). Rerun on
  a longer Slope Base ADCP window (e.g. 30-60 days). Hourly blocks are adequate; record length is the
  limit. See `EpipelagicStructure.md` (velocity spectra section).
- **Identify the small loops in the PVD current animation** (Dec 2026). Deeper paths in the Slope
  Base 1-2 Jan 2024 PVD (poster "Currents in 3-D") show small loops, likely near-inertial motion
  appearing where the mean drift is weaker than the 4-8 cm/s oscillation (expected loop diameter
  ~1 km = 2U/f). Confirm by timing loops (inertial ~17 h, ~3 loops in 48 h; M2 12.4 h, ~4 loops)
  and checking rotation sense (inertial = clockwise seen from above).
- **Verify local internal-tide generation at Slope Base** (Dec 2026; see `iw/CurrentDecomposition.md`
  layer 3). Claim to test: the M2 surface-tide current crossing the continental slope just east of
  Slope Base generates the M2 internal tide that heaves the upper 200 m. Facts so far (ETOPO1): Slope
  Base sits on flat ~2900 m seafloor; the slope rises ~1900 m over ~12 km just to the east (from
  ~125.35 W to ~125.20 W, gradient ~0.16), isobaths run N-S. Rough estimate: M2 ray slope
  sqrt((w^2 - f^2)/(N^2 - w^2)) ~0.06 for a deep N ~1.5e-3 rad/s (deep N not measured), so the slope
  is likely supercritical. To do: (1) cross-slope M2 barotropic current from a tide model (TPXO/FES);
  (2) deep N from a CTD cast or the deep profiler RS01SBPD; (3) ray paths from candidate generation
  sites up to 0-200 m at Slope Base; (4) compare predicted phase/amplitude with the ADCP M2 phase shift
  (~120 deg over 19-179 m) and the heave block fits. Remote (non-local) internal tides are the
  alternative to rule in or out (Nash et al. 2007, Oregon slope mixing hotspots).
- **Mean-current ("DC") profile reference dataset from the platform ADCP** (Dec 2026). The
  low-frequency drift vs depth is not linear: for 1-10 Jan 2024 at Slope Base it is ~20 cm/s (NNE)
  and nearly uniform from 18 to ~65 m, then falls to ~10 cm/s at 178 m (1-2 Jan: ~29 cm/s down to
  ~75 m, ~12.5 cm/s below 145 m). Build a reference set of the mean-current profile (speed,
  direction, shape) by site, season and deployment over the full ADCP record (ADCPTD at sb/ab since
  2014; VADCPB at all three since 2024). Average over whole inertial and tidal cycles (>= several
  days) so near-inertial and M2 motion does not leak into the mean. Linear-with-depth is the null
  hypothesis to test.
- **(Low urgency) Compare Gold Copy THREDDS vs M2M API for one window** (Dec 2026). Pull the same
  stream and time window both ways (e.g. Slope Base CTD or OPTAA, one day) and diff: sample count
  and rate, variable list, L1/L2 values, QC flags, annotations. Tests the unverified assumption that
  Gold Copy is a stored processing snapshot while M2M recomputes with current calibrations. M2M
  calls need Rob to run the script (credentials gate); Gold Copy is public via OPeNDAP.
- **Link `MLD.py` and `MLDTimeSeries.py`** (Nov 2026; NOT started, do not start without Rob).
  Give `MLD.py` an API that `MLDTimeSeries.py` can trigger via a marker click: the time-series
  viewer sends a sensor type, a site and a GPI to `MLD.py`, and `MLD.py` jumps to that profile.
  **Be super careful:** there is real potential to break existing `MLD.py` annotation behavior
  (label commits, Advance/Stay semantics, who-scoped files). Design first; keep `MLD.py`'s
  current behavior unchanged when no request arrives. Spec for the viewer is in
  `MLDAnnotationPlan.md` section 4.
- **TOP PRIORITY — Revisit PO.DAAC/satellite SST vs top-of-profile SP temperature** (Sep 2026;
  promoted to top). The comparison is currently VISUAL ONLY (`plume/surface_plot.py` Panel 3). Needs
  a fidelity metric that demonstrates SP-surface ↔ SST agreement is **better than an uninformed
  baseline** ("random SST") — e.g. a skill score vs a null such as time-shuffled or
  off-site SST, or vs climatology/persistence — not just correlation/RMSE/bias in isolation (still
  report those, plus seasonal breakdown). Substantiates the MOAR "SST tracks SP surface" claim. Also:
  reconcile the "PO.DAAC" vs actual "NOAA Coral Reef Watch" provider wording; generalize the plume
  fetchers off the hardcoded `slopebase`/sb lat-lon to the 2-letter site code. Detail in
  `plume/ColumbiaPlumePlan.md` → "Satellite cross-comparison: CRW SST vs top-of-profile SP
  temperature".

- **Align argosy to the MOAR AI-ready objectives** (new agenda, Sep 2026). Close the six "where
  argosy misses" gaps from `MakingOOIAIReady.md` so argosy is a credible AI-ready building block.
  Full roadmap in `BR.md` → "Roadmap: align argosy to the MOAR objectives". Priority/sequence:
  (G1) **shard → Zarr** (cloud-optimized ARCO format — HIGH priority, revisit sharding with Zarr as
  the primary output; also fixes the notebook "pull 15 GB" problem); (G3) CF/ACDD/STAC standardized
  metadata, done together with G1 at write time; (G2) trust layer (uncertainty + queryable
  provenance + first-class QARTOD, → pp07); (G5) standardized human-label schema + benchmark
  protocol (with the MLD work); (G4) RAG knowledge corpus from the docset; (G6) governance = the
  proposal's job, not code.

- **Harden the CDK user-data env bootstrap** (found during first `oo` deploy, Sep 2026):
  (1) `conda env create` now hits `CondaToSNonInteractiveError` — the user-data must run
  `conda tos accept --override-channels --channel https://repo.anaconda.com/pkgs/main` (and `/r`)
  BEFORE creating the env. (2) The `|| true` masks env-create failure so the box boots "green"
  but unusable — consider removing it or writing a readiness sentinel. (3) Consider defaulting to
  the minimal pipeline env (`python=3.11 xarray netcdf4 pandas numpy scipy requests beautifulsoup4
  boto3 awscli`) instead of the full `environment.yml` for the cloud box, since the box only runs
  Phase 1, not analysis/SGA/plots.
- **Thin `DataSharding.ipynb` to call `pipeline/shard.py`** (user notebook edit): the module
  now exists; replace the big inline cell with `from pipeline.shard import shard_all; shard_all(site=SITE)`.
- **Thin `DataDownload.ipynb` to call `pipeline/download.py`** (user applies notebook edits):
  replace the inline function defs in cells 2 & 4 with `from pipeline.download import
  estimate_download_volume, download_all` and a one-line call. Keeps the notebook as a thin
  wrapper; logic lives once in the module. (Audit/dedup/plot cells 6/8/11/13 stay in the notebook.)
- **Two notebook edits for multi-site (`oo`) processing** (user applies; then JSON-validate):
  1. `DataSharding.ipynb` — the shard filename is hardcoded `RCA_sb_sp_{output_var}_...`. Change to
     `f"RCA_{SITE}_sp_{output_var}_{profile_year}_{julian_day:03d}_{profile_index}_{daily_sequence}_V1.nc"`
     (`SITE` is already in scope). Otherwise `oo` shards get written with an `sb` token.
  2. `DataDownload.ipynb` — stale doc line says `~/ooi/ooinet/rca/SlopeBase/{scalar|vector}/...`;
     update to `~/ooi/<site>/ooinet/{scalar|vector}/<yyyy>_<instrument>` (cosmetic).
  Also: to run either notebook for Oregon Offshore, set `SITE = "oo"` in its preamble cell (or
  pass `site="oo"`), and confirm the OOINET order used platform `CE04OSPS`.
- **Complete the VisQC workflow** (`iw/VisQCInspector.py` + planned `iw/VisQCCorrector.py`).
  The Inspector is a working TkAgg GUI (steps through profiles, adjustable cline boundary lines)
  but is NOT functional as a QC tool: (1) it has no accept/correct/discard controls and writes
  NO output — the "visitation CSV" from VisQC.md is unimplemented; (2) `VisQCCorrector.py`
  (Stage 2, produces corrected `cline_extract`) does not exist; (3) it reads `*_thickness`
  columns that `cline_extract.py` does not yet produce (VisQC.md lists thickness as a future
  enhancement), so boundaries fall back to 40–60 m defaults. To finish: add the decision
  controls + visitation-CSV writer (output to `metadata/annotations/`), reconcile the thickness
  dependency (add thickness to cline_extract OR edit depth-only), build the Corrector, and it's
  already converted to ooipaths/per-site (Sep 2026). See `VisQC.md`.
- **pp06 filters for all 8 HSD sensors**: Filter 1 (salinity/density MRA) is implemented.
  Remaining sensors need their own filters:
  - CDOM: quantized signal, needs smoothing filter (see below)
  - ChlorA: likely similar quantization issues to CDOM
  - Backscatter: may have spike/erratic issues
  - Temperature: generally clean but check for rare spikes
  - Dissolved Oxygen: check for conductivity-coupled artifacts
  - PAR: high dynamic range, check for saturation/zeroing
- **CDOM smoothing research**: The FLORT ECO sensor outputs digitized counts with
  coarse resolution (quantization noise). Candidate filters:
  - Savitzky-Golay (polynomial local regression, preserves peaks/shape)
  - LOWESS/LOESS (locally weighted regression, robust to outliers)
  - Median filter (good for spike removal, preserves edges)
  - Depth-binned averaging (simple, interpretable)
  See references in Open Topics below.
- **Vis notebook rebuild**: Apply changes from `VisNotebookRebuild.md` (bundle plot slider fix,
  SENSORS dict range updates, exclusion filter, time-aligned indexing, curtain plot rewrite,
  animation data source selector).
- Regenerate noon/midnight metadata CSVs (`profile_duration_histograms.py`)
- Regenerate pp01/pp02 (`postprocess_special_profiles.py noon` and `midnight`)
- Check the `argosy` environment installed libraries against `environment.yml`
- LegacyCode/ directory: Review for archival or deletion (entirely superseded by current code)
- Order VELPT data for 2018–present (lower priority; deferred for SGA feature vector)
- Update `CodeManifest.md` to reflect the documentation refactor
- Copy updated `pre_shard_data_availability.png` to `~/argosy/images/` after each regeneration
- Backscatter shard: Verify using `optical_backscatter` not `total_volume_scattering_etcetera`
- Revamp animations (frame timing, hold time per frame)
- 2020 T vs S odd behaviors: Wide aneurism in salinity; suggest making mean/std box width a slider
- `20xx_do` folder: 33 DOFSTA files (2014-2025) from a separate fast-response DO instrument
  (DOFSTA102), NOT redundant with CTD-derived DO. Decide: integrate as second DO source or leave?
- Concerning NOON / MIDNIGHT determination:
    - From 2017 onward, three sensors operate exclusively on daily_index 4 (midnight)
      and 9 (post-noon, ~13:40 local):
        - **Nitrate**: ascent data, ~150 points/profile, full depth range
        - **pCO2**: descent data, ~10 points/profile
        - **pH**: descent data, ~10 points/profile (files exist for all 9 but only 4 and 9 usable)
    - In 2015–2016 these sensors operated on more/all profiles before being restricted.
- **input() fallback for cloud JupyterHubs**: `vis/bundle_chart.py` and `vis/bundle_animate.py`
  use `input()` which fails on cloud hubs (stdin disabled). Wrap in try/except with silent
  fallback to defaults. See steering conventions for the pattern.
- **Potential density (sigma-0)**: The pipeline uses in-situ density from the CTD data product.
  For analysis requiring accurate N² (internal waves, static stability), compute potential
  density using `gsw.sigma0(SA, CT)` from the TEOS-10 library. Negligible difference for
  visualization at 0–200 m, but matters for quantitative buoyancy frequency calculations
  and for comparison with deep profiler data spanning 0–2900 m.


## Next

### Today (2026-10-10) — top priority

1. **Frame a synthetic dataset.** Define a small, fully-synthetic shallow-profiler-like dataset
   (profiles with depth + T/S/density/DO etc.) with KNOWN ground truth — e.g. a prescribed MLD and
   cline structure per profile — so pipeline/analysis/ML code (MLD annotator, auto-pickers) can be
   validated against answers we control. Scope to decide: variables, profile count/shape, how MLD
   and clines are parameterized, noise model, and where it lives (code generator vs stored NetCDF
   shards mirroring the `redux`/pp06 schema). Deliverable: a short design note before any code.
2. **Start looking into the Zenodo implementation.** Investigate publishing the fixed pp06 dataset
   via Zenodo as the durable open-data home (offloads hosting + egress from public S3 — see `BR.md`
   open-Q 8 and the mitigations list). First pass: deposition model (record vs concept DOI,
   versioning), size limits vs our ~46 GB pp06, metadata/licensing, and API vs manual upload.
   Deliverable: findings note + a recommended path.
3. **Revisit zarr file version of pp06.** Reconsider publishing/storing pp06 as Zarr rather than
   (or alongside) the per-profile NetCDF shards — chunked, cloud-native access, consolidated
   metadata, better for xarray/dask and remote reads. Scope to decide: whether it supersedes or
   complements the shard layout, chunking scheme, and how it interacts with the Zenodo question
   (item 2) and the public-access model.
4. **MLD extender for shallow profiles with code name `scomplete`.**

   > A profile+sensor marked "No MLD" (classification process unable to arrive at value
   > solution) may have data up to within 8 meters or less of the surface. Solutions are marked
   > as No MLD because any visible stem was < 8m. We may reasonably assert in these cases that
   > there is a very thin ML. So we apply a post-annotation (or post-inference) step that will
   > necessitate another bool column in the annotation table `used_scomplete` meaning a
   > shallow-complete was applied: If this sensor+profile was marked No MLD but the data extended
   > up to 8 meters or less: Start at the shallowest data value on the *filtered* signal = the MLD
   > reference value for this profile and sensor, say call it `r`.  Proceed downward along the
   > profile data 'drawing out a vertical stem': Each sensor value must be within a threshold of
   > `r_sensor` for the stem to continue. Go down until `abs(data - r_sensor) > thresh_sensor` The
   > stem ends at the previous depth. If the stem is one sample in length: Leave it as `No_MLD` but
   > in all cases set `used_scomplete` to `True`. The stem depth (say 9 m) is written into the
   > table as the MLD for that sensor+profile. We can apply this method to training data or to the
   > inference data. Track how many times this algorithm was applied compared to how many
   > sensor+profiles there are to get a sense of impact. This is intended as a common sense
   > heuristic that granted may manufacture small MLs when there technically are none; but with the
   > value of recuperating a bunch of small MLs that either the annotator was unsure of or the
   > model won't find. It raises the question of which version to train with...

- **Filesystem restructure to per-site layout (in progress, Aug 2026)**. Adds a site
  dimension to the `~/ooi` data tree, centralized through a new `ooipaths.py` path module.

  Canonical site codes (verified against OOI, Aug 2026):

  | Code | Site | OOI designator | SP node | Array |
  |------|------|----------------|---------|-------|
  | `sb` | Oregon Slope Base | `RS01SBPS` | `SF01A` | RCA (Cabled Continental Margin) |
  | `oo` | Oregon Offshore | `CE04OSPS` | `SF01B` | Coastal Endurance (cabled) |
  | `ab` | Axial Base | `RS03AXPS` | `SF03A` | RCA |

  Agreed target layout (root stays `~/ooi`; no `rca/` level; site is top internal level;
  `profileIndices` and `metadata` move inside each site; drop doubled `redux` year prefix):

  ```
  ~/ooi/<site>/{ooinet, redux/<yyyy>, postproc/<pp>/<yyyy>, profileIndices, metadata}
  ```

  All three sites share the identical 15-sensor layout (4 vector + 11 scalar). `~/ooi` is
  implicitly the shallow-profiler corpus; deep profilers/seafloor get their own root later.

  Ordered plan:
  1. Canonicalize + record site codes (DONE — this table, Sites table in `PostProcessing.md`).
  2. Write `ooipaths.py` describing the CURRENT layout (DONE, Aug 2026). Every accessor verified
     to resolve to real on-disk paths. Two discoveries captured in the module, both matter for
     steps 4–5:
     - **pp nesting is inconsistent on disk**: pp01/pp02 use `postproc/<pp>/redux/redux<yyyy>`
       (extra `redux/` level) while pp06 uses `postproc/<pp>/redux<yyyy>`. `ooipaths.postproc_dir`
       models both faithfully now; the Step-4 flip UNIFIES them to `postproc/<pp>/<yyyy>`.
     - **profileIndices is already multi-site**, keyed by full OOI designator
       (`RS01SBPS/RS01SBPD`, `CE04OSPS/CE04OSPD`, `RS03AXPS/RS03AXPD` → sb/oo/ab, shallow+deep).
       So per-site profileIndices already exist by filename; the restructure formalizes the folder.
  3. Convert all scripts + notebooks to import from `ooipaths.py`; verify (dry runs, Module-1
     sanity check). Nothing moved yet — fully reversible. DONE (Aug 2026):
     - Scripts converted directly (23 files compile clean): 5 postprocess scripts, all SGA
       (config + module1-7 + depth_analysis + sensor_presence, via `op.analysis_dir('sga')`),
       `TimeSeriesProfileCorrelation.py`, `profile_duration_histograms.py`, and vis modules
       (`bundle_chart`, `bundle_animate`, `curtain_plot`, `curtain_batch`). SGA/vis import
       `ooipaths` via a `sys.path.insert(~/argosy)` preamble (needed under `%run`).
     - Notebook edits (DataDownload, DataSharding) handed to user as cell-by-cell instructions
       (per convention: user edits .ipynb, then JSON-validates). MidnightNoon (comments only)
       and StubWork (scratch) skipped. Added `op.ooinet_dir(site, channel)` for the raw
       `ooinet/rca/SlopeBase/{scalar,vector}` tree.
     - Verified: pp06 `--dry-run` resolved all 12 years to correct existing paths (160133
       manifest entries); SGA config+module1 ran from `chapters/` CWD and scanned real pp06.
     - Scope note: `plume/*.py` and `_check_*.py` intentionally NOT converted (option (a)).
     STEP-4 FLIP CONCERNS (join `redux<yyyy>` onto a base; revisit when redux_dir drops the
     doubled prefix): `curtain_core.load_profiles`, `sga_module1.py` (from pickled config),
     vis `SOURCE_PATHS` pp01/pp02 `/redux` level. Cosmetic hardcoded strings remain in
     `special_profiles.py` prints/README and deprecated `bundle_animation.py`.
  4. Flip `ooipaths.py` + move data + re-key S3. DONE (Sep 2026):
     - Phase A fixed the flip concerns (curtain_core discovers year dirs; sga_module1 +
       vis modules use `op.postproc_dir`/a `source_year_dir` helper).
     - Phase B flipped `ooipaths.py`: `~/ooi/<site>/redux/<yyyy>`, unified
       `postproc/<pp>/<yyyy>`, `ooinet[/channel]` (dropped `rca/SlopeBase`). All 23 callers compile.
     - Phase C: user ran local `mv` (all data now under `~/ooi/sb/`) and S3 re-key
       (`sb/redux`, `sb/postproc/pp06`); stray top-level `pp06/` deleted; `ooinet/` kept legacy
       keys; bucket policy repointed to `sb/redux/*` + `sb/postproc/*` (public read verified).
     - GOTCHA (record for future re-runs / new sites): the pp05 manifest stored ABSOLUTE
       source paths and had to be path-patched after the move (`sed` old→new prefix). Any
       generated file holding absolute paths needs the same treatment.
     - Verified post-move: all `ooipaths` accessors resolve to real dirs; pp06 `--dry-run`
       0 missing/0 errors; SGA module1 scanned real data (3695 profiles).
  5. Update docs in lockstep. DONE (Sep 2026): PostProcessing.md recap rewritten to per-site;
     DataOps.md S3 layout + policy + ooinet-legacy note; Sharding.md (profileIndices per-site as
     explicit ingest step + all shard paths); steering conventions; SensorTable.md; plus
     Testing, ColumbiaPlumePlan, TidalAnalysis, SpectralGraphAnalysis, InternalWaves, Workflow,
     PP05_QCAnalysis, SETUP, Visualization, CodeManifest, OOINETSlopeBaseDataStatus. Historical
     "Completed" log entries left as-is (accurate record of the pre-restructure state).

  **RESTRUCTURE COMPLETE (Sep 2026).** Code, local data, S3, and docs all on the per-site layout.

  Execution conventions: filesystem `mv` and S3 re-key handed to user as copy-paste commands;
  notebook edits given as cell-by-cell instructions for the user to apply (then validate JSON).
  Checkpoint between steps 3 and 4 (last fully-reversible point).

- **Cloud batch sharding pipeline (PLAN OF RECORD, Aug 2026).** Move raw→redux→postproc
  processing off localhost and next to the data in S3. Motivation: avoid the 204 GB round-trip
  through home internet, and avoid the maintenance toil of a persistent cloud VM / JupyterHub.

  Target flow:
    1. Execute OOI data orders; receive OOINET delivery notifications.
    2. Pull the delivered product files DIRECTLY to S3 (raw → `s3://s3ooi/<site>/ooinet/...`),
       not via localhost.
    3. Run sharding + postprocess as EPHEMERAL BATCH COMPUTE (AWS Batch or transient spot EC2;
       NOT a standing server). Job clones argosy, runs the existing `postprocess_pp*` / sharding
       scripts reading from S3 and writing redux/pp results back to S3, then self-terminates.
    4. Download only the compact results (~20 GB redux + postproc) to localhost for analysis.

  Enablers already in place: raw already treated as S3-resident (local `ooinet/` deleted);
  processing is script-based, not notebook-bound; `ooipaths.py` centralizes+site-parameterizes
  paths so the same scripts run local or cloud with only `OOI_ROOT` differing.

  **HARD REQUIREMENT — incremental / restartable ingest.** Dataset accumulation is stochastic:
  we will routinely go back and fill gaps (forgotten sensor, missing time chunk, vector data
  largely absent, only partial 2026 at Slope Base). The pipeline MUST shard ONLY the new/changed
  source and leave existing shards untouched — no full re-shard on every top-up.
  Design implications to work out when we build this:
    - Idempotent per-shard: a shard's existence (by deterministic filename) means "done"; skip it.
      Sharding keys off `RCA_<site>_sp_<sensor>_<yyyy>_<ddd>_<gpi>_<daily>_V1.nc`, so a shard's
      name is fully determined by its source → easy existence check before writing.
    - Detect new source: diff delivered OOINET files against what's already sharded (manifest or
      S3 listing), process only the delta. Consider a per-site/sensor/year ingest ledger.
    - pp05 manifest is already resumable per-year; but note it must be REGENERATED (or path-
      patched) after new redux lands, and it stores absolute paths (see restructure gotcha).
    - pp06 already skips existing outputs (`--dry-run` showed "skipped (already exists)").
    - Vector sensors (currvel, spkir, optaa, etc.) are largely un-ingested — the incremental
      scheme should treat "add a whole new sensor" as just another delta, not a special case.

  Status: PLAN ONLY, nothing built. Prerequisite: finish the current per-site restructure
  (Step 4 S3 re-key + Step 5 docs) so cloud jobs target the final `sb/` layout. When ready,
  next concrete step is a batch-job scaffold (boot script + how it invokes existing scripts
  against S3 paths).

- **Bundle chart terminology**: Clarify the meaning of `nProfiles` in the UI. Currently it means
  "number of consecutive global index positions to scan" not "number of profile traces drawn."
  If 3 of 27 positions have no data, you see 24 traces. Options: rename the slider (e.g.
  `nPositions` or `window`), add a display showing actual traces drawn, or change the docs.
  Resolve before sharing with collaborators.
- Apply Vis notebook rebuild (see `VisNotebookRebuild.md`)


## Bundle Chart applied to pp06

`nProfiles` is the nominal number of consecutive GPI-assigned profiles to render in bundle
mode or use for the meanstd calculation. This is a **maximum**: the bundle chart renders at
most this many traces. It renders fewer when filtering operations (pp05 exclusions, pp06
filters) have removed GPI-assigned profiles from the shard pool.

The implication: because of profile dropouts, the bundle chart's time window varies in
duration as the slider is moved. Two adjacent slider positions (e.g. index0=1000 vs
index0=1001) with the same nProfiles may span different calendar durations, since gaps
in the shard pool compress time coverage.

Example with nProfiles=10, index0=1000 on pp06:
- Global indices scanned: 1000, 1001, 1002, ..., 1009 (always 10 consecutive integers)
- If GPIs 1003 was removed by a pp06 filter: 9 traces rendered (not 10)
- The title shows the index range scanned: `(Global indices 1000 - 1009)`
- The actual data range (first to last trace) is read from the title date fields
