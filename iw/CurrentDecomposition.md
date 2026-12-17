# Decomposing the currents at Slope Base, layer by layer

A teaching build-up of the water motion seen by the shallow profiler and the platform ADCP at Slope
Base. It starts from still water and adds one kind of motion at a time, saying at each step what the
profiler and the ADCP would see. Companion to `EpipelagicStructure.md` (internal-wave narrative,
heave and velocity-spectra results). Frequencies are written in d-1 (cycles per day).

Status (Dec 2026): layers 0–2 and layer 3 part 1 written; layer 3 part 2 and layers 4–5 to follow.

| Layer | Motion | Period | Varies with depth? | Moves the density surfaces relative to each other? |
|---|---|---|---|---|
| 0 | none (stratified still water) | — | — | no |
| 1 | steady drift ("DC") | none (days and longer) | yes: sheared | no |
| 2 | surface tide (M2) | 12.42 h | no | no |
| 3 | internal tide (M2) | 12.42 h | yes | **yes** |
| 4 | near-inertial waves | ~17 h at 44.5° N | yes | yes |
| 5 | what's left over (faster waves, noise) | — | — | — |


## Reference frequencies

- Free internal waves can exist only between a low limit **f** and a high limit **N**.
  - **f, the inertial frequency**, set by Earth's rotation and latitude: f = 2Ω sin(latitude), with
    Ω = 7.292 × 10⁻⁵ rad/s. At 44.5° N, **f = 1.41 d-1** (period 17.1 h).
  - **N, the buoyancy frequency**, set by how fast potential density increases with depth:
    N² = −(g/ρ₀)·dρ/dz. It **depends on depth**, and is ~0 in the mixed layer, where density is
    uniform.
- Tidal frequencies against those limits:

| Name | What | Frequency | Period | Free internal wave possible here? |
|---|---|---|---|---|
| K1 | main diurnal tide | 1.00 d-1 | 23.93 h | **no**: below f, so trapped near its source (e.g. along the slope) |
| f | inertial | 1.41 d-1 | 17.1 h | lower limit |
| M2 | principal lunar semidiurnal tide | 1.93 d-1 | 12.42 h | **yes** |
| N, 60–80 m | buoyancy (Jan 2024) | ~260 d-1 | ~6 min | upper limit |
| N, 100–130 m | buoyancy (Jan 2024) | ~140 d-1 | ~10 min | upper limit |

N values come from the 10-day median σ₀ levels in the Jan 2024 isopycnal analysis
(`_isopycnal_shift.py`): 24.74 at 60 m, 25.48 at 80 m, 25.84 at 100 m, 26.17 at 130 m (kg/m³ − 1000).


## Layer 0: still water

- The column: the top 200 m of an ocean **~2900 m deep**.
- Its structure, January 2024:
  - **Top ~45 m: the mixed layer.** Winter wind and cooling stir it to nearly uniform density. The
    30 m and 45 m "isopycnals" in the heave analysis are both σ₀ ≈ 24.61, because both sit inside it.
  - **Below: smooth stratification.** Density increases with depth, quickly at first, then more slowly.
- **Marker surfaces** of constant potential density at ~45 (mixed-layer base), 60, 80, 100, 130 and
  160 m. Flat, and they never move.
- What the profiler sees: identical profiles, forever.


## Layer 1: the steady drift ("DC")

- **Picture: sliding plates.** The whole column slides horizontally; each depth at its own speed.
  Nothing moves vertically, and the marker surfaces stay flat at their depths.
- **What the profiler sees:** still identical profiles. Horizontal motion of uniform water changes
  nothing in a vertical profile.
- **Measured (platform ADCP, 1–10 Jan 2024):** the drift runs NNE, and its speed is **not linear**
  with depth. It is nearly uniform down to ~65–75 m, then falls off.

| Depth | 10-day mean speed | Run in 12 h | 1–2 Jan only |
|---|---|---|---|
| 18–65 m | ~20 cm/s | ~8.6 km | ~29 cm/s, 12.5–13 km |
| ~100 m | 16 cm/s | 7.0 km | 22 cm/s, 9.6 km |
| 178 m | 10 cm/s | 4.2 km | 12.6 cm/s, 5.5 km |

- Caveat: a mean over 48 h is not a whole number of inertial cycles (17.1 h), so part of the
  layer-4 oscillation leaks into it. Averages over many days are cleaner.
- Probably the winter northward slope current (not checked).
- Open: the shape of the DC profile by season and site over the full ADCP record (DevelopmentLog to-do).


## Layer 2: the surface tide (M2)

### What it is

- **The forcing:** the Moon's pull, with Earth turning beneath it, gives two tidal bulges, so any
  point passes under them every 12.42 h. **M2** is the name of that lunar semidiurnal frequency,
  1.93 d-1.
- **The response is not the bulge.** To follow the Moon the bulge would have to sweep west at
  ~400 m/s at the equator; a long wave in 4 km of water travels at ~200 m/s, and continents block
  the way. Each basin instead responds at the M2 frequency with its own pattern:
  - the tide rotates around **amphidromes**: points of near-zero tide, around which high water
    circles once per tidal period (counterclockwise around most in the Northern Hemisphere);
  - along coasts it travels as a **Kelvin wave**, which keeps the coast on its right (Coriolis turns
    moving water to the right in the Northern Hemisphere).
- **Off Oregon** the M2 tide therefore travels **south to north**: high water reaches California,
  then Oregon, then Washington, and continues counterclockwise around the Gulf of Alaska. How far
  it continues west toward northeast Asia as one coherent wave is uncertain (several amphidromes;
  energy leaks into the Bering Sea).
- **Two wave types to keep by name** (both appear again for the internal tide, layer 3):

| Name | Where | Current | Rotation | Ellipse axis ratio |
|---|---|---|---|---|
| **Kelvin wave** | trapped against a coast (or the equator), travels with the coast on its right in the Northern Hemisphere; amplitude fades offshore | along the coast only, in step with the surface (north at high water, south at low) | none | 0 (a line) |
| **Poincaré wave** | open water, no coast needed; exists only above f | turns as it oscillates | clockwise (N. Hemisphere) | f / frequency (0.73 for M2 at 44.5° N) |

- **It is a surface tide, not an internal wave.** It moves the whole ocean, surface included. The f
  and N limits apply only to internal waves, which ride on the density layering.

### What it does to the column

- **The deck of cards.** Think of the marker surfaces as a deck of cards with the bottom card on the
  seafloor.
  - As the tide rises, water flows in sideways (the tidal current converges), and **every card gets
    slightly thicker** by the same fraction, about 1 m in 2900 m, or 0.03%. The cards never separate:
    water is nearly incompressible.
  - Each card rises in proportion to its height above the seafloor. A ~1 m tide lifts the 200 m
    level by (2700/2900) × 1 m ≈ 0.93 m.
  - Each card keeps its potential density: it is a property of the water itself.
- **What the profiler sees: nothing.** Between 80 and 100 m the difference in lift is ~1 m × 20/2900
  ≈ 7 mm, so the spacing of the markers does not change. And the profiler measures depth from
  pressure: when the whole column, surface included, rises, the pressure at each marker barely
  changes.
- Tidal amplitude: close to a meter on the Oregon coast. Not checked for Slope Base, but a coastal
  Kelvin wave fades offshore only over distances much larger than the ~100 km to Slope Base.

### What the ADCP sees

- **The current oscillates; it does not add a northward flow.** The wave travels north, but over a
  cycle the water only swings back and forth (net zero).
- **Size**, from the wave relation for a long wave of amplitude η in depth H:

$$
u = \eta \sqrt{g / H}
$$

  With η = 1 m, g = 9.81 m/s², H = 2900 m: **u ≈ 6 cm/s**, which moves water about **±400 m**. The
  ADCP's M2 fits are 2.5–4.5 cm/s (but include the internal tide, layer 3).
- **The same at every depth**, from 19 m to 179 m: the same size, direction and timing. That
  depth-uniform motion is the fingerprint of a surface tide. Subtracting the depth average (the
  "vertically varying" flow in `_velocity_spectra.py`) removes it.

### The ellipse: shape, sense and phase

- **Shape**, as the ratio of short axis to long axis (long axis north–south):

| Case | Axis ratio | Eccentricity | Rotation |
|---|---|---|---|
| Pure coastal Kelvin wave | 0 (a north–south line) | 1 | none |
| Free tide wave in open water (Poincaré wave) | f / M2 = 1.41 / 1.93 ≈ 0.73 | ≈ 0.68 | clockwise |
| Slope Base (expected) | between 0 and 0.73 | between 1 and 0.68 | probably clockwise |

- **Phase:** the current runs **with** the surface. Strongest north at high water, strongest south
  at low water, weakest at mid-tide (rising or falling).
- **Speed** varies between the maximum (along the long axis) and the axis ratio × maximum. It reaches
  zero only in the flat-line limit.

### One cycle of a marker cube

A red cube with the density of the surrounding water, at any depth from 10 to 190 m. Positions are
relative to the drift at that depth (layer 1). Example values: 3 cm/s maximum, so the long axis has
a half-length of ~210 m, and the half-width is at most ~150 m.

| Hour | Tide | Position on the ellipse | Heading | Speed | Height (z) |
|---|---|---|---|---|---|
| 0 | low water | east end | south | max (3 cm/s) | −1 m |
| 3 | mid-tide, rising | south end | west | min (ratio × 3 cm/s) | 0 |
| 6 | high water | west end | north | max | +1 m |
| 9 | mid-tide, falling | north end | east | min | 0 |
| 12 | low water | back to the east end | south | max | −1 m |

- The cube is **highest when it moves north fastest**.
- Every depth does this together. With the drift added, the full path is a long NNE line (4–9 km in
  12 h, depending on depth) with one gentle wobble and a ±1 m bob.

### The bridge to layer 3

- The ADCP's M2 current at Slope Base **changes its timing with depth**, by ~120° between 19 and
  179 m. A pure surface tide cannot do that, so some of the M2 motion is internal.
- More generally: any change in the **spacing** of the marker surfaces, which is what panel 1's
  heave measures, must come from motion inside the stratified water. Layers 3 and 4.


## Layer 3: the internal tide (M2)

- **Name:** the **internal tide** (also called the baroclinic tide): an internal wave at the M2
  frequency. The surface tide of layer 2 is its energy source.

### Part 1: where it comes from

- **The new ingredient: the seafloor is not flat.** Slope Base sits on flat ~2900 m seafloor just
  west of the foot of the continental slope (ETOPO1):

| Longitude | Depth |
|---|---|
| 125.70–125.35° W (Slope Base at 125.39° W) | ~2900 m, flat |
| 125.30° W | ~2700 m |
| 125.25° W | ~1800 m |
| 125.20° W | ~1000 m |

  The slope rises ~1900 m over ~12 km (gradient ~0.16); isobaths run **north–south**.
- **The mechanism**
  - The surface-tide current (layer 2) swings back and forth, and its **east–west part crosses the
    isobaths**.
  - Water flowing across a slope must move up or down to follow the floor: **the slope forces vertical
    motion**.
  - That disturbance spreads into the stratified water as an internal wave at 1.93 d-1. It can travel
    freely because f (1.41 d-1) < 1.93 d-1 < N (140–260 d-1 in the upper 200 m).
  - Generation happens wherever the tidal flow crosses sloping floor, all the way up the slope; the
    source may be much shallower than Slope Base itself, or remote.
- **Why stratification is required**
  - *Uniform water:* a parcel pushed up the slope arrives among water of its own density. No restoring
    force, nothing oscillates, no wave.
  - *Stratified water:* a parcel pushed up is denser than its new neighbours. Buoyancy pulls it back;
    it overshoots (inertia) and oscillates. That oscillation radiates as the wave.
  - **N** measures the restoring force; N² is proportional to how fast σ₀ increases with depth.
  - **Potential** density, because the density increase from compression (overburden) gives no
    buoyancy; σ₀ removes it.
- **Why the much stronger DC does not do this**

| | DC (layer 1) | M2 surface tide (layer 2) |
|---|---|---|
| Speed | ~10–20 cm/s (10-day means, 178 m to top); up to ~30 cm/s on 1–2 Jan | ~3–6 cm/s |
| Direction vs isobaths (N–S) | 1–2 Jan ~6° (nearly along); 10-day mean ~35° (partly across) | east–west part crosses them |
| Frequency | 0 (steady) | 1.93 d-1 |
| Inside the f–N band? | **no**: a steady push makes a steady pattern, not a free wave | **yes**: radiates an internal wave |
| Effect of the slope | steers it along the isobaths (a steady effect) | converts surface-tide energy into the internal tide |

  Also, the 0–200 m water the ADCP sees lies far above this slope (its top is still ~1000 m deep here).
- **Open:** verify by calculation that local generation explains what we see (DevelopmentLog to-do:
  cross-slope tidal current, deep N, ray paths, comparison with the ADCP phase and the heave fits). A
  first rough estimate puts the M2 ray slope at ~0.06 (with a guessed deep N), well below the
  topographic slope of ~0.16, which favours generation and reflection.

### Is it isolated in the data?

- **Heave (profiler isopycnals):** yes, directly. The surface tide does not change the spacing of the
  density surfaces (layer 2), so the M2 term in the isopycnal-depth fits is internal tide only:
  ~1.5–7.7 m at 60–160 m, ~5–10 m at the mixed-layer base (2-day blocks, 1–10 Jan 2024).
- **ADCP rotary spectrum:** not by itself. The semidiurnal band (1.8–2.1 d-1) holds 8.6% clockwise and
  0.8% counterclockwise of the total-flow variance, but it mixes surface and internal tide.
- **ADCP harmonic fits, two versions:**

| Version | M2 ellipse (long axis) | Rotation | Phase from 19 to 179 m | Contains |
|---|---|---|---|---|
| Total flow | 2.5–4.5 cm/s | clockwise at 16 of 21 depths | changes ~120° | surface + internal tide |
| Vertically varying (depth mean removed) | 0.8–2.8 cm/s | clockwise at all 21 depths | changes ~120° | mostly internal tide |

  The depth mean is over 18–178 m only, not the full 2900 m column, so it is not a perfect estimate
  of the surface tide; the vertically varying version is an approximate isolation of the internal tide.

## Layer 4: near-inertial waves — to be written

## Layer 5: what's left over — to be written
