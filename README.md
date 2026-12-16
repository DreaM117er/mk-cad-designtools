English | [繁體中文](README.zh-TW.md) | [日本語](README.jp.md)

# Custom Mechanical Keyboard Side-View ME Simulator

|![](assets/001.png)|![](assets/002.png)|
|--|--|
|![](assets/003.png)|![](assets/004.png)|
|<!-- Trackball calculator preview, screenshot pending -->|<!-- -->|

## Overview

This is a geometry simulation tool built by a designer who got tired of dealing with typing-angle interferences while designing a keyboard—and burned quite a few `AI Tokens` to make it happen. Yep, that designer is me, `DreaM117er`.

The tool has several core features as well as areas still being refined. Main capabilities are listed below, and changelog updates will be posted under `Releases`.

1. Keyboard Side-View Cross-Section Simulator:
    - `MX`: Standard Cherry MX mechanical switch specifications.
    - `Choc`: Based on Kailh Low Profile switches, supporting `v1` and `v2` (dual-slot Choc stem / MX cross stem).
    - `GLP`: Based on Gateron Low Profile switches, supporting `2.0` and `3.0` (`2.0` / `MX` pin footprints).
    - `CLP`: Cherry Low Profile cross-stem switches. *(Not yet added)*
    - `ULP`: Ultra Low Profile laptop mechanical switches, including Kailh and Cherry. *(Will not be added)*
2. Mouse Scroll Wheel & Encoder Shaft Calculator:
    - `ec10e_dfa.html`
    - Based on standard `ALPS EC10E` specifications, with selectable `H` heights from `7` to `14 mm`.
    - Calculates top-case cutout clearance for the upper protrusion of the scroll wheel.
3. Trackball Optical Sensor, Lens Three-View & Mechanism Simulator: *(under development)*
    - `trackball_calculator.html`
    - Optical sensors (15 datasheets archived in `datasheets/sensors/`) and matched lenses modeled from official datasheets; simulates the optical center, lens three-view drawings, custom sensor PCB dimensions and the datasheet-limited working distance `ds`.
    - Custom ball diameter, sensor azimuth `0°–180°` (top → left → bottom) and Pin 1 direction toggle.
    - Base-plane datum (ball center height = `r + d`) with main PCB `dw`/`du`, distance-linkage mode and a perfect-fit mode aligning the sensor PCB with the main PCB.
    - Support configuration: balls / miniature bearings (ID, OD and thickness `B`), support angle `α`, `2–5` supports in top-view azimuth layout (PCD pitch circle), and support datum-plane tilt `β` with full `±180°` rotation (`±90°` sideways, `±180°` flipped above the ball, with a preload warning when supports sit on the upper hemisphere).
    - CAP cover and spherical enclosure: standard mode with CAPA/CAPB horizontal openings (opening distance `W_open`, left/right cover length and thickness, cover height `H_cap`); advanced mode with spherical opening direction `ψ_dir` / full angle `ψ_open`, opening chord length and a reference minimum spherical enclosure radius (including the sensor module outline).
    - Full interference checks: bottoming out, main PCB collision, sensor module collision, support-to-support collision and stability warnings.
    - Seven collapsible step panels: Select Optical Sensor, Select Lens, Custom Mechanism Parameters, Trackball & Sensor Settings, Main PCB Settings, Trackball Support Settings, Opening & Spherical Enclosure Configuration.
    - In development: linked interference warnings between the supports and the CAP / spherical enclosure, and trilingual UI translation for this calculator.
    - Reference: [skubmdi's trackball simulation diagram](https://x.com/skubmdi/status/2131396857880588332).
4. USB `Type-C` Receptacle Support:
    - Standard surface-mount (`SMT`).
    - Mid-mount (sunken PCB cutout).
    - Independent daughterboard.
    - Side-facing or rear-facing (north-facing) port orientation.
5. All dimensions are customizable except locked physical constants:
    - Input precision: 3 decimal places (`0.001 mm`).
    - Diagram display precision: 2 decimal places (`0.01 mm`, matching most `CAD` software defaults).
    - Settings panels in all three calculators start fully collapsed by default, and their open/collapsed state is remembered between visits.
6. Data Sources:
    - Official `Datasheets` (added to the repository folder whenever new specs are supported).
    - Absolute offsets calculated manually in `KiCAD Footprint Editor` by subtracting pad/line coordinates from the center point.
    - Locked constant: Mechanical switch `XY` cutout width is standardized at `14 mm`.

Launch directly in your browser:
- [Custom Mechanical Keyboard Side-View ME Simulator](https://dream117er.github.io/mk-cad-designtools/?lang=en)
- [EC10E Scroll Wheel Z-Stack & DFA Extraction Simulator](https://dream117er.github.io/mk-cad-designtools/ec10e_dfa.html?lang=en)
- [Trackball Optical Sensor, Lens Three-View & Mechanism Simulator](https://dream117er.github.io/mk-cad-designtools/trackball_calculator.html?lang=en) *(under development)*


## Notes

1. This tool is for design reference only.
2. Manufacturing and assembly tolerances must be calculated and accounted for separately.
3. Conventional keyboard mounting structures (`Top`, `Sandwich`, `Gasket`) are not currently simulated.


## Built With

1. `Gemini Pro` `Neon`.
2. `KiCAD` and `FreeCAD`.
3. A `Casio` calculator for manual coordinate subtraction.
4. `Muse AI`.
