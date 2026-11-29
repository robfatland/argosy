# Analysis

> New to argosy? Start at `ArgosyOverview.md`. This is a Phase 2 (analysis) document.


Our objective is to subject shallow profiler data and other 'umbrella' data
to analysis and interpretation. This document briefly reviews the data 
preparation pipeline and then describes analysis methods and objectives. 


## Analysis data preparation overview


The Argosy ingest pipeline is Phase 1 of a 2-phase process. It is about getting the data to a state where it can be analyzed and interpreted; and it is also about generating metadata annotations such as the thermocline depth or the presence of a CDOM anomaly for a particular profile. 


For shallow profiler data (15 sensors = 11 scalar + 4 vector) we have an ingest pipeline as follows using an *informal* level numbering nomenclature:


```
Data center > Level 1 raw data > Level 2 profile shards > postprocessing > Level 3+
```

Both Level 1 and Level 2 datasets are moved to cloud object storage (AWS S3) 
to preserve disk space on the working machine. Postprocessing is constructed 
as a sequence of stages and filters labeled for example `pp05 > pp06 > pp07`. 
The resulting "Level 3+" data is ready for analysis. Some additional context:


- Level 1 data is aggregated sensors (by instrument) provided by OOI
- Level 2 data is a collection of time series profiles
    - These are snipped (start/stop) from the continuous time series record
    - Start/stop times for individual profiles are taken from RCA-provided metadata
- `pp05` uses metadata to build a *valid profile manifest*: pointers to Level 2 data
- `pp06` applies multiple filters to create a folder containing actual data
    - This is a subset of the Level 2 data; in some cases altered by filters
    - `pp06` represents filtering at both the profile and the individual data sample level

## Derived oceanographic parameters


The following quantities can be computed from sensor data. Each represents
a physically meaningful reduction to low-dimensional data suitable for 
time-series analysis.


### Buoyancy Frequency (Brunt-Väisälä frequency, N²)

N² = -(g/ρ) × (dρ/dz)

The buoyancy frequency squared measures the static stability of the water column at a
given depth. It quantifies how strongly stratified the water is — how resistant it is
to vertical mixing.

- g: gravitational acceleration (9.81 m/s²)
- ρ: seawater density (from the density sensor, ~1024–1028 kg/m³)
- dρ/dz: vertical density gradient (computed from adjacent depth bins)

Interpretation:
- N² > 0: stably stratified. A vertically displaced parcel oscillates at frequency N.
- N² ≈ 0: well-mixed (uniform density).
- N² < 0: gravitationally unstable (denser water above lighter water — will overturn).

The depth of maximum N² is the **pycnocline** — the sharpest density gradient, which is
also where the thermocline and halocline contribute most strongly. This depth tracks:
- Seasonal mixed layer deepening (winter storms erode stratification)
- Internal wave oscillations (pycnocline heaves vertically on tidal timescales)
- Upwelling events (pycnocline shoals when deep water is brought to the surface)

Computation from pp06 data: use the density sensor profile, interpolate to a regular
depth grid, compute the centered difference dρ/dz, multiply by -g/ρ. Smooth lightly
(Savitzky-Golay or similar) before differentiating to avoid noise amplification.

Potential applications:
- Time series of pycnocline depth (depth of N² max) as a diagnostic for internal
  wave activity and seasonal stratification cycle
- Feature for SGA: pycnocline depth, pycnocline strength (peak N² value), and
  mixed layer depth (depth where N² first exceeds a threshold from the surface)
- Tidal signal detection: does pycnocline depth oscillate with tidal period?





### From density (or temperature + salinity)

**Mixed Layer Depth (MLD)**
Depth where density exceeds the near-surface reference value by a threshold
(commonly Δρ = 0.03 kg/m³ from the 10m value). Multiple criteria exist; see
de Boyer Montégut et al. (2004) for a review. Tracks seasonal stratification
and storm-driven mixing events.

**Potential Energy Anomaly (PEA)**
Simpson & Hunter (1974). The energy per unit area required to completely mix the
water column to uniform density:

    PEA = (g/H) ∫₀ᴴ (ρ̄ - ρ(z)) × z dz

where H is column height, ρ̄ is depth-averaged density. A single scalar per profile.
High PEA = strongly stratified; low PEA = well-mixed.

**Turner Angle (Tu)**
Describes whether stratification at each depth is driven by temperature or salinity
gradients, and identifies double-diffusive regimes (salt fingering vs diffusive
convection). Computed from the ratio of thermal and haline contributions to stability.

**Spiciness**
A function of T and S that varies along isopycnal surfaces (constant density).
Two water parcels with the same density but different T/S properties have different
spiciness. Useful for tracking water mass intrusions and lateral advection events
that don't alter the density profile.


### From temperature alone

**Isotherm depths**
Depth of specific isotherms (e.g. 8°C, 10°C, 12°C). Directly tracks vertical
displacement from internal waves and tidal heaving. A time series of isotherm
depth is the cleanest internal wave diagnostic.

**Thermocline gradient and depth**
Maximum dT/dz and the depth at which it occurs. Characterizes thermocline strength
and position.

**Heat content**
Depth-integrated temperature (or temperature anomaly relative to a deep reference):

    Q = ρ × Cp × ∫ T(z) dz

Proxy for upper-ocean heat uptake. Seasonal cycle should be prominent.


### From dissolved oxygen

**Apparent Oxygen Utilization (AOU)**
Difference between O₂ saturation concentration (computed from T, S using standard
gas solubility equations) and the measured O₂:

    AOU = O₂_sat(T, S) - O₂_measured

Positive AOU = net respiration since the water was last at the surface. Increases
with depth in the OMZ. Zero or negative at the surface (supersaturation indicates
net photosynthesis).

**O₂ saturation percentage**
(O₂_measured / O₂_sat) × 100. Values >100% indicate net biological production;
<100% indicates net consumption. The surface mixed layer is typically near 100%;
below the photic zone it drops as respiration dominates.


### From chlorophyll-A + PAR

**Euphotic depth (Zeu)**
Depth where PAR drops to 1% of the near-surface value. Defines the base of the
photic zone. Computed as the depth where ln(PAR) extrapolation crosses 1% of
surface PAR.

**Diffuse attenuation coefficient (Kd)**
Slope of ln(PAR) vs depth (Beer-Lambert law):

    PAR(z) = PAR(0) × exp(-Kd × z)

Measures water clarity. Higher Kd = more turbid (particles, phytoplankton absorb
and scatter light). Varies seasonally with bloom events.

**Chlorophyll maximum depth (DCM)**
Depth of peak chlorophyll-A fluorescence. The deep chlorophyll maximum is a persistent
feature of stratified open-ocean waters — phytoplankton concentrate at the depth
where light and nutrients are both available.


### From backscatter

**Particle load (integrated bbp)**
Depth-integrated particulate backscatter coefficient. Proxy for total suspended
particulate matter in the water column. Increases during bloom events, storm
resuspension, or lateral advection of turbid water.

**Particle layer depth**
Depth of the backscatter maximum. Often co-located with the chlorophyll maximum
(biological particles) or a benthic nepheloid layer (resuspended sediment, at
depths below our profiler range).


### Multi-sensor derived

**Richardson Number (Ri)**
Ri = N² / (dU/dz)²

Ratio of stratification (stabilizing) to current shear (destabilizing). Indicates
likelihood of shear-driven mixing:
- Ri > 0.25: stable (stratification suppresses mixing)
- Ri < 0.25: unstable (shear overcomes stratification, turbulent mixing likely)

Requires the velocity sensor (VELPT) to compute dU/dz. VELPT data is not yet
integrated into the pipeline (listed as Pending in DevelopmentLog.md).


## Prompt


There are 11 scalar sensors (scalar: one data value per sample) and four vector sensors 
(more than one data value per sample). The total count on the vector side is about 153 
data values per sample. In the shallow profiler framework these sensors can be said 
to instantaneously observe the water column (on a time scale of ten years) across a 
depth range of 180 meters. Hence we have a time axis (10 years), a depth axis, and 
11 scalar + 150 vector values per sample. List some possible approaches to analyzing 
this data with the scientific objective in mind of better characterizing the upper 
water column or epipelagic zone in this part of the northeast Pacific ocean. 


## Response


Given the rich multidimensional dataset (time × depth × {11 scalars / 4 vector }) 
spanning 10 years and 200 meters of the epipelagic zone, here are five analytical approaches:


### Empirical Orthogonal Function (EOF) / Principal Component Analysis


Decompose the spatiotemporal variability to identify dominant modes of water column structure. 
This would reveal:


- Primary patterns of vertical stratification and their temporal evolution
- Coupled behavior between scalar and vector measurements (e.g., how temperature gradients relate to current patterns)
- Seasonal vs. interannual modes of variability
- Potential identification of "regime shifts" in the epipelagic zone
- Implementation: Flatten depth profiles into feature vectors, apply EOF analysis separately to scalars and vectors, then examine correlations between their principal components.


### Unsupervised Clustering of Vertical Profiles


Use machine learning (k-means, hierarchical clustering, or Gaussian 
mixture models) to identify distinct "water column states".


- Classify profiles into categories (e.g., "well-mixed", "strongly stratified", "upwelling signature")
- Track frequency and duration of each state over the 10-year period
- Identify transition patterns between states and their environmental drivers
- Create a "state space" representation showing how the system moves through different configurations
- Value: This creates an objective taxonomy of epipelagic conditions without assuming functional forms.


### Mixed Layer Depth (MLD) Dynamics with Multi-Sensor Validation


The human-labeled MLD dataset (see the MLD annotation suite: `MLDAnnotationPlan.md`,
`PreSelectProfiles.py`, `MLD.py`, and the experience log `MLDObservations.md`) supports
extending the analysis:


- Calculate MLD using multiple criteria: temperature, density, salinity, dissolved oxygen, fluorescence
- Quantify agreement/disagreement between different MLD definitions
- Correlate MLD variations with vector data (current shear, spectral irradiance attenuation)
- Build predictive models for MLD evolution using lagged correlations with meteorological forcing
- Novel aspect: The vector sensors (especially spectral data) could reveal bio-optical signatures of mixing events.







## Intermezzo on MLD: Profile filtering and ML methods to automate annotation


A "Phase 1 annotation generator" idea: Choose a type of annotation (say MLD apparent on most profiles) > set up a human inspection scheme (standalone Python) > run this against some subset of the data (e.g. 1 randomly selected profile for every N days) subjected to some filtering > produce a training dataset > use some ML method to generate this annotation across the entire dataset > validate that result. Repeat for x-cline, etcetera. This scheme requires a filter and an ML method. The following is an edit of the AI suggestions on both: Filters and ML.



### On-the-fly filters for gradient-based MLD/cline picking


LTTB (Largest-Triangle-Three-Buckets) is a downsampling algorithm; useful for charting but not noise reduction. Instead: Opt for a filter that provides a differentiable version of the input signal; ideally adaptively: Minimal filtering where none is needed; signal emerging from clutter where the profile has clutter.


1. Savitzky–Golay (savgol) fits a low-order polynomial (degree 2–3) in a sliding window and reports the fit value the derivative. (`scipy.signal.savgol_filter(..., deriv=1)`). Produces a smoothed gradient directly, not via multiple passes. Smooth signal is nearly untouched by a quadratic; noise gets averaged. Down sid: The window size is fixed, so it is missing that element of local adaptivity. Note: `savgol` is already in use in Phase 1: Applied to CDOM and Chlor-A to arrive at `pp06`.


2. Locally adaptive smoothing. Compute a rolling local standard deviation or  alternatively the Median Absolute Deviation (MAD). MAD is more robust to spiky noise. SD/MAD will modulate the smoothing strength point-by-point: low implies near-zero smoothing; high implies widen the window / increase regularization. 
One idea for implementation is use a variable-window savgol or a variable-bandwidth kernel smoother driven by localized SD/MAD. Another idea: Look at LOWESS/LOESS (statsmodels) that uses local regression; and set bandwidth as a function of local roughness.


3. Suppose the above `savgol` business proves unsatisfactory. 3, 4 and 5 are some "what else is there?" ideas, beginning with Total-Variation denoising (TVD): Minimize noise while allowing sharp steps (e.g. a thermocline).


4. Robust pre-pass + smooth. A Hampel filter (rolling-median + MAD outlier replacement) to address isolated spikes first; prior to a light savgol/LOWESS pass.


5. "PCHIP / smoothing splines through a robust knot set." A smoothing spline (scipy.interpolate.UnivariateSpline with a tuned smoothing factor s, or make_smoothing_spline) gives an analytic, differentiable curve; or more accurately a series of curves nailed together end to end at "knots". Since the spline is a little polynomial it is easy to differentiate to get a gradient. PCHIP is monotonicity-preserving between knots, which avoids the overshoot that fools gradient pickers near steps.


We can build the inspector application with choosable filter options. The choice used (with slider settings) is recorded as part of the metadata for each profile. This can inform the approach to the ML model training.


**Summary**

- `savgol-with-deriv=1` is a good baseline starting point
- Adaptive SD/MAD is recommended for adaptation to different noise figures
- Suggested: `MLDAnnotationPlan.md` 



### Machine Learning methods for automating SP profile annotation


Convolutional Neural Nets (CNNs) were developed around pattern recognition in images, corresponding to one view of the annotation task. The MLD is a "best choice" of a point or local shape on a depth-ordered sensor trace. We have a region of near-uniform value followed by the onset of a gradient.

**Sampling density & the "no-MLD" challenge (design note).** The `PreSelectProfiles.py` scheme samples one profile per N-day block; **N=5 is fine**. The apparent ~2% sampling (1 of ~45 profiles/block) is misleading — profiles within a block are near-duplicates (same water mass/season), so denser sampling (N=3/4) mostly adds redundant labels, not new information, at a large cost in human clicks. N=5 yields ~73 labels/site/year (~2–2.4k/sensor over 3 sites × ~11 yr): modest but ample for a small 1D CNN, especially with self-supervised pretraining on the ~1M unlabeled profiles plus augmentation. The **hard part is teaching the model to say "no MLD" rather than always emitting a depth** — many profiles have no discernible mixed layer. This is an output-encoding and label-consistency problem, not a volume one: use the heatmap-over-depth head (abstain = flat heatmap, no confident peak) and verify Chuck/Rob **agree on the no-MLD criterion** (the `no_mld_recorded` rows), since a noisy abstain class no extra labeling can fix. If ever label-starved, prefer active-learning top-ups (sample where the model is uncertain) over uniformly shrinking N.

Why a 1D CNN fits well
That's exactly the kind of translation-tolerant local pattern convolutions are built to detect. Treat each profile as a 1D sequence over a fixed depth grid (say 0–200 m resampled to N points), with channels for T, S, ρ, DO — a 4-channel 1D signal, directly analogous to how a CNN sees RGB. The network learns gradient/curvature detectors in early layers and composes them into "this is where the mixed layer ends" in deeper layers. It's efficient, needs less data than heavier architectures, and trains fast enough to iterate against your human labels overnight.

The key design decision is how you frame the output, and this matters more than the architecture:

Regression — output a single scalar MLD depth. Simplest, but a bare depth gives you no confidence and struggles with genuinely ambiguous or double-mixed-layer profiles.
Segmentation / per-depth classification — label every depth bin "mixed" vs "not," essentially a 1D U-Net. Naturally handles ambiguity, gives you a boundary with a transition width (which maps beautifully onto your top/max/bottom cline framing), and degrades gracefully on weird profiles.
Heatmap regression — predict a probability distribution over depth for "MLD is here" (a soft Gaussian around the label). This is the trick pose-estimation uses to localize keypoints, and it's my pick: it gives sub-bin precision and a calibrated uncertainty, and the peak sharpness tells you when the model is unsure — exactly the anomaly signal you mentioned wanting.
So: 1D CNN backbone, heatmap-over-depth head. That's where I'd start.

Where I'd push back on stopping at a CNN
Two considerations that may pull you elsewhere:

Physics-awareness. A pure CNN doesn't know that ρ is (nonlinearly) determined by T and S, or that MLD from a density threshold and MLD from a temperature threshold should agree except when they physically shouldn't (barrier layers, compensated layers). Feeding all four channels lets the model learn those relationships, but you could also bake them in. That doesn't change the architecture, just the inputs and maybe an auxiliary loss.

The de-noising problem you raised. This is the real argument against betting everything on a CNN. If you train on your human labels after adaptive filtering, the CNN learns "human MLD given a clean trace." But scratchiness is where auto-methods fail, so the interesting model would ingest the raw trace and learn to be robust to noise itself — which a CNN can do given enough varied training data, but it's data-hungry there. An attention/Transformer sequence model, or a hybrid CNN-front-end + small Transformer, tends to be better at "ignore the local jitter, attend to the global structure." I wouldn't start there — too much data and tuning for a first pass — but it's the natural upgrade if the CNN plateaus on noisy profiles.

Two things that will dominate model choice more than the architecture
Label volume and consistency. Your one-profile-per-day sampling yields maybe a few thousand human-labeled MLDs per site per year — enough for a modest 1D CNN, likely not enough for a data-hungry Transformer from scratch. If labeling is the bottleneck, lean into it: pretrain self-supervised on the ~million unlabeled profiles (mask-and-reconstruct, or contrastive), then fine-tune the small labeled set. That self-supervised pretraining is where the million-profile scale actually becomes an asset rather than just a labeling burden.
Label uncertainty. Humans won't place MLD identically twice. If you capture multiple human passes on the same profiles (or the accept/correct/discard signal your VisQCInspector already records), train against a distribution rather than a point — which again favors the heatmap formulation over scalar regression.
Net: yes, a 1D multi-channel CNN with a heatmap-over-depth head is the right first bet — cheap, fast, and well-matched to the problem. Keep two moves in your back pocket: self-supervised pretraining on the unlabeled million to stretch a small label set, and a CNN+attention hybrid if noisy profiles turn out to be the hard cases. This is speculation, not a recommendation to build yet — it's parked with the rest until tomorrow.


### Benchmark baseline: Holte & Talley (2009) reference implementation

Chuck to trial the Holte & Talley algorithmic MLD as the benchmark the ML model is compared
against. Found implementation: **`https://github.com/garrettdreyfus/python-holteandtalley`**
(a Python port of the H&T MATLAB algorithm). Run it over the same profiles the model predicts on,
so the comparison is like-for-like. Cite `holte2009` for the method.


### Known risk: slanted density profiles (MLD-from-ρ)

Density profiles are frequently NOT a flat-top-then-cline shape but a **steady slant** (density
increasing ~linearly with depth, no homogeneous surface slab). This is often PHYSICALLY REAL —
weak continuous near-surface stratification means there genuinely is no density mixed layer (the
"no-MLD" case), and a slant is the honest signal. Concern: this could muddy training. Mitigations,
in order:
1. **Label-consistency audit FIRST** (not an architecture problem). Verify Rob + Chuck consistently
   marked slanted-ρ profiles as `no_mld_recorded=True` rather than picking an arbitrary depth on the
   slope. Inconsistent targets for the same visual pattern is what actually harms training. This is
   the density-specific instance of the "agree on the no-MLD criterion" check.
2. **Feed Δρ-from-reference** for the density channel (density difference from the ~10 m value, the
   standard MLD-from-density formulation and what H&T's density criterion uses) — makes the
   threshold-crossing structure more consistent across profiles. Preprocessing change, not
   architecture.
3. **Lean on the shared backbone**: the density head sees T and S features, so a slant that is really
   a T–S-compensated layer vs. a genuine gradient can be disambiguated — an argument FOR the
   4-heads-one-backbone design. Revisit density special-casing only if the ρ head lags after 1–2.






### Depth-Resolved Anomaly Detection and Event Characterization


Identify and catalog "interesting events" across the 10-year record:


- Upwelling events (temperature, nutrient, chlorophyll signatures)
- Phytoplankton blooms (fluorescence, backscatter, oxygen supersaturation)
- Internal wave passages (isopycnal displacement, current oscillations)
- Storm mixing events (erosion of stratification)
- Approach: Use multivariate anomaly detection (e.g., isolation forests, autoencoders) trained on "typical" profiles to flag unusual conditions, then manually characterize event types


### Spectral Analysis of Vertical Structure Evolution


Treat each depth as a time series and apply spectral methods:


- Identify dominant temporal frequencies at each depth (diurnal, tidal, seasonal, interannual)
- Use wavelet analysis to capture non-stationary periodicities
- Examine phase relationships between depths (e.g., how surface signals propagate downward)
- Cross-spectral analysis between scalar and vector components to identify coupled oscillations
- Insight: This reveals the "memory" of the system at different depths and timescales
    - e.g., surface layers respond to daily forcing while deeper layers show seasonal patterns.


### Integrated Water Column "Fingerprinting"


Create composite indices that integrate multiple sensors:


- Productivity Index: Combine chlorophyll, PAR, nutrients, oxygen
- Stratification Index: Combine temperature, salinity, density gradients
- Mixing Intensity: Combine current shear, density stability, backscatter variability
- Track these indices over time to create a holistic view of epipelagic zone "health" and variability.


AI recommendation: Start with approach clustering: Exploratory, will inform other approaches. 
The clustering results can guide which specific processes (MLD dynamics, events, spectral 
features) deserve deeper investigation. The EOF analysis would be a strong second step 
to understand the dominant modes within each cluster.


## Pivot to spectral graph theory


Polemic: The water column is not just a collection of measurements. It is a dynamical 
system whose structure can be encoded as a graph, where spectral methods reveal 
that structure's fundamental properties.


Spectral graph theory naturally handles the multi-scale, multi-sensor 
nature of the data. It doesn't assume linearity (unlike PCA) and can 
reveal non-obvious relationships. The eigenvalue spectrum provides a 
compact summary of system complexity, and the eigenvectors give you 
interpretable "modes" of water column behavior.


### Core Graph Construction


#### Depth-Time Similarity Graph


- Nodes: Each profile (time point) becomes a node 
- Edges: Complete graph with edges weighted by profile similarity
    - use a kernel function
        - Gaussian kernel on multivariate distance (all 11 scalars + vector summaries)
        - Edge weight reflects how similar two water column states are
- Spectral Analysis:
    - Graph Laplacian eigenvalues reveal the intrinsic dimensionality of water column states
    - Fiedler vector (2nd eigenvector) often reveals natural clustering/transitions
    - Spectral clustering identifies coherent regimes more robustly than k-means
    - Diffusion maps embed high-dimensional profiles into low-dimensional manifolds


Oceanographic Insight: The eigenvalue spectrum tells you how many "fundamental modes" 
characterize the epipelagic zone. A large spectral gap suggests distinct regimes 
(e.g., summer stratification vs. winter mixing).


### Temporal Evolution Graph (Visibility Graph)


Construction: Use horizontal visibility graph algorithm on time series of 
integrated metrics (e.g., total water column heat content, integrated chlorophyll) 


- Nodes: Time points 
- Edges: Connect time points that are "mutually visible" in the time series
- Spectral Analysis
    - Degree distribution reveals temporal complexity (periodic vs. chaotic)
    - Clustering coefficient indicates memory/persistence
    - Spectral entropy quantifies predictability


Oceanographic Insight: Distinguishes between regular seasonal cycles and 
chaotic/turbulent periods. High spectral entropy suggests external forcing dominates.


### Sensor Correlation Graph


- Nodes: Each of your 11 scalar + 150 vector components 
- Edges: Weighted by correlation (or mutual information) across all time-depth samples
- Spectral Analysis:
    - Community detection identifies groups of co-varying sensors
    - Graph cuts reveal which sensors provide redundant vs. unique information
    - Centrality measures identify "keystone" sensors that capture system state


Oceanographic Insight: Discovers emergent relationships (e.g., "bio-optical cluster", 
"physical stratification cluster"). Could guide sensor prioritization for future deployments.


#### Multi-Layer Depth Network


- Structure: Each depth level is a separate graph layer 
    - Nodes: Time points at each depth Intra-layer
    - Edges: Connect temporally adjacent measurements at the same depth 
    - Inter-layer edges: Connect the same time point across depths (vertical coupling)
- Spectral Analysis
    - Supra-Laplacian captures both temporal evolution and vertical coupling
    - Eigenvectors reveal depth-dependent temporal patterns
    - Can identify depths that are strongly coupled vs. decoupled
    - Algebraic connectivity quantifies vertical coherence


Oceanographic Insight: Reveals how surface forcing propagates downward, 
identifies the pycnocline as a "bottleneck" in the graph structure.


### Persistent Homology + Mapper Algorithm


Hybrid approach: Use Mapper to create a graph representation of the high-dimensional data manifold Process:


- Project data to 2-3D using PCA or diffusion maps
- Cover the projection with overlapping bins
- Cluster data within each bin
- Create graph where nodes are clusters, edges connect overlapping clusters
- Spectral Analysis:
    - Standard graph spectral methods on the resulting Mapper graph
    - Persistent homology tracks topological features (loops, voids) across scales


Oceanographic Insight: Reveals the "shape" of your data - e.g., does the epipelagic 
zone cycle through states in a loop (seasonal), or explore a more complex manifold?


### Specific Spectral Graph Metrics for Oceanography


- Algebraic Connectivity (Fiedler Value)
    - Measures how "well-connected" the water column is
    - Low values → strong stratification (surface decoupled from depth)
    - High values → well-mixed conditions
- Spectral Gap
    - Large gap → distinct regimes (e.g., upwelling vs. non-upwelling)
    - Small gap → continuous gradation of states
- Heat Kernel Signature
    - Characterizes each profile by how "information" diffuses through the graph
    - Profiles with similar signatures are dynamically similar even if instantaneously different
- Graph Fourier Transform
    - Decompose spatial (depth) patterns into "graph frequencies"
    - Low frequencies = large-scale vertical structure
    - High frequencies = fine-scale features (e.g., thin layers)


### Recommended Implementation Strategy


- Start with Depth-Time Similarity Graph
    - Construct graph with ~3,000-9,000 nodes (daily profiles over 10 years)
    - Compute Laplacian eigenspectrum
    - Apply spectral clustering to identify regimes
    - Visualize using diffusion map embedding


- Progress to the Sensor Correlation Graph (SCG)
    - Identify sensor communities
    - Use this to create "super-nodes" (sensor groups) for a reduced representation
    
    
- Integrate this with the Multi-Layer Depth Network
    - Examine how spectral properties change with depth
    - Identify critical depths where graph structure changes


- Software Tools
    - NetworkX (Python): General graph analysis
    - graph-tool (Python): Fast spectral methods for large graphs
    - PyGSP (Python): Graph signal processing, includes graph Fourier transforms
    - giotto-tda (Python): Persistent homology and Mapper
    - igraph (R/Python): Efficient community detection


## Spectral Graph Analysis


### Modules 1 and 2


Data preparation: Load and interpolate the sensor data by profile, result being an un-normalized feature matrix.
The output 2D table captures three dimensions of information: profile (time), sensor type and depth (binned).


- `feature_matrix.npy` is a `numpy` binary array file: { n-sensors x n-depth-bins columns } X { n-profiles rows }. This is referred
to as a feature matrix, as in "what is the feature measurement for temperature at 80 meters depth in a particular profile?"
- `feature_names.pkl` is a Python pickle file containing a list of { n-sensors x n-depth-bins } (e.g. 7 x 91 = 637)
strings, one per column of the feature matrix. Each string is formatted as "{sensor}_{depth}m", e.g. "temperature_0m", "temperature_2m", ..., "backscatter_180m". This is the column key for the feature matrix - it tells you what physical quantity each column represents.


The feature matrix together with the feature names form the core data structure for the graph analysis: 
The feature matrix is the numerical data, and feature_names is its labeled column index. 


- rows are individual profiles per the global numbering from `profileIndices`
- columns have a fast and a slow dimension
    - fast is depth bins (2 meters per bin)
    - slow is sensor (currently 7 types)



### Module 3


Module 3 reads both `feature_matrix.npy` and `feature_names.pkl`. It normalizes the matrix,
handles missing data, and writes the results as `feature_matrix_normalized.npy` which has 
the same shape as `feature_matrix` but with z-score values instead of physical units.


### Module 4


- Let nProf be the number of profiles in consideration
- The source data from Module 3 has 
    - column count = nSensors x nBins {nS x nB} 
    - row count = nProf
    - An individual row is the {nS x nB} characterization of a profile
- The output matrices are square nProf rows x nProf columns
    - First output: Calculated squared Euclidean distance matrix: Distances between all pairs of profiles
        - Calculated from z-scores weights all sensors and depths equally
    - Second output: Similarity matrix: Apply a Gaussian kernel to produce weights on \[0, 1\]. 
    - Third output: A sparse *adjacency matrix* with strong weights retained, weak weights set to 0
        - Called an n-NN for n-Nearest Neighbors graph


### Module 5


- Analyze the adjacency matrix
    - Compute eigenvalues and eigenvectors
    - 


### Module 6



### Module 7



### Pending modifications

- Various control parameters for modules 1-7
    - depth bin size (initially 2 meters)
- Modules should always announce (print) what they are doing as they start and that they are done when they stop.
- To accommodate pH and pCO2 we will need more metadata on which profiles are 
midnight / noon runs.
- It is worth thinking about tidal correction and 'blowdown' correction: When
a current transverse to the anchor axis effectively lowers the shallow profiler
resting structure in the water column.
- We want to take a pre-analysis cleaning pass over the data
- We want to accommodate and flag coincident excursions from multiple sensors.
  See `EpipelagicStructure.md` for auto-coincidence and hetero-coincidence detection plans.
- We want to flag "thin layer blips"



## Ingest these prompt / responses


### Prompt on cluster counts


Describe how I should be thinking about module 6, particularly with the idea of running it iteratively to get a reasonable number of clusters. I ran it once for just 2018 and got 10 clusters, most of which looked reasonable. And then I ran it again for a four year span 2016 through 2019 and it arrived at just two clusters as the default.


#### Response on two runs, namely 2018 vs 2016--2019


The two results are actually telling you something real, not contradicting each other.


What the silhouette score is optimizing


Silhouette measures how well-separated clusters are relative to their internal cohesion. With 4 years of data the dominant signal is the seasonal cycle - summer stratified vs. winter mixed. That contrast is so strong it overwhelms everything else, so k=2 wins the silhouette contest. With just 2018 the seasonal signal is still present but the algorithm has more resolution to find finer structure within seasons, so k=10 emerges.


How to think about the hierarchy


The clusters exist at multiple scales simultaneously:


Scale 1 (coarse): 2 clusters = winter mixing vs. summer stratification
Scale 2 (medium): ~4-6 clusters = spring transition, summer stratified, fall transition, winter mixed, upwelling events
Scale 3 (fine): 10+ clusters = sub-seasonal states, bloom events, anomalous profiles


The "right" number depends on your scientific question, not the silhouette score.


Iterative approach I'd recommend


Start with the 4-year run and override the default. Force k=4, k=6, k=8, k=10 and look at the cluster temporal plots each time. You're looking for:


Clusters that are seasonally coherent (good)


Clusters that are temporally scattered with no pattern (probably over-split noise)


Two clusters that always co-occur in the same season (probably should be merged)


The elbow plot from Module 6 is more useful than the silhouette score here - look for where adding another cluster stops meaningfully reducing inertia.


The 2018 result as a reference


Your 10-cluster 2018 result is valuable ground truth. Run the 4-year analysis at k=10 and compare - do the same physical states appear? Do they recur across years? That cross-validation tells you whether the clusters are robust oceanographic regimes or artifacts of a single year's data.



### Prompt on z-score


What is z-score?


#### z-score response


The z-score of a single value x is:


z = (x - mean) / std


It answers: "how many standard deviations is this value from the mean of its distribution?"


So if temperature at 10m has a mean of 12°C and std of 2°C, then a measurement of 16°C has z-score = (16-12)/2 = 2.0. A measurement of 10°C has z-score = -1.0.


Z-score normalization (what Module 3 does) applies this transformation to every column of the feature matrix independently. Each of the 637 columns gets its own mean and std computed, then every value in that column is replaced by its z-score.


The result: every column has mean=0 and std=1 regardless of its original units.


Why this matters for the distance calculation: Without it, the Euclidean distance would be dominated by whichever sensor has the largest absolute values. Density ranges from 1024-1028 kg/m³. Dissolved oxygen ranges from 50-300 µmol/kg. Salinity ranges from 32-34 PSU. If you compute raw distances, the dissolved oxygen differences (hundreds of units) would swamp the salinity differences (single units), even if salinity is equally informative oceanographically.


After z-score normalization every sensor contributes on equal footing - a 1-std deviation change in temperature counts the same as a 1-std deviation change in chlorophyll. The distance then measures "how unusual is this profile" in a sensor-agnostic way.




### prompt similarity to adjacency


Describe again the progression: From similarity (what is it? Inner product of column i and j?) to adjacency (edge weights on what range?)


#### response


Similarity here is not an inner product.


Squared Euclidean distance (Module 4, what's actually computed):


sq_d_ij = sum over all 637 features of (x_ik - x_jk)^2


Range: \[ 0, $\infty$). Zero means identical profiles, large means very different.


Similarity via Gaussian kernel (still Module 4):


s_ij = exp(-sq_d_ij / (2 * sigma^2))


Range: (0, 1]. Every pair gets a similarity value. s=1 means identical, s→0 means very different. This is the full similarity_matrix - dense, every entry nonzero.


Adjacency matrix (also Module 4, after the k-NN or epsilon-ball step):


This is where sparsification happens. For k-NN, most entries of similarity_matrix are zeroed out - only the k strongest similarities per node survive as edges. So:


Retained edges: weight in (0, 1], same values as similarity_matrix
Dropped edges: set to exactly 0
Range of nonzero entries: (0, 1].


So the distinction is: similarity_matrix is the complete dense pairwise similarity, adjacency is the sparse graph where weak connections have been pruned to zero. The Laplacian is then built from the adjacency, not the full similarity matrix.


An inner product would give you cosine similarity, which measures the angle between two profile vectors. That's a valid alternative but it conflates magnitude with direction - two profiles with the same shape but different absolute values would appear similar. The Euclidean distance approach treats absolute differences as meaningful, which is appropriate here since the features are z-score normalized.



## aside on AI2 Asta

    
I ran 20 experiments using AutoDiscovery on 81 x 4 profile files: { density, dissolved oxygen, salinity, temperature }. 
Files were for 2016, January 1 -- 9, 9 profiles per day. I borrowed text from an earlier prompt file (since removed) to write up context for 
the data exploration. Of the 324 upload files a number (40+) had to be reloaded; so that is an obstacle.


URL: `https://autodiscovery.allen.ai/runs/3d1b04de-de13-4a16-b6e4-43b6f874fb28`
    

