# Subway Surfers 3D — C++20 & OpenGL 4.1 PBR Edition

A fast, realistic 3D endless railway runner built with a **native C++20 physics/world engine** (`clang++ -O3 -std=c++20`), **OpenGL 4.1 Core GLSL PBR + Curved-World + Soft Shadow + HDR Bloom shaders** (`ModernGL`), and an **ultra-snappy single-draw Retina GPU vector UI** (`PyCairo` + `Pygame-CE`).

## Quick Start

```zsh
cd /Users/ramrupsatpati/Desktop/Python/subway_surfers
python3 main.py
# or:
./run.sh
# or:
make run
```
*(Note: `main.py` automatically compiles `cpp_core/surfer_engine.cpp` into `libsurfer_engine.dylib` if missing or updated, and automatically switches to `../venv/bin/python` if launched via system `python3`.)*

## Controls

| Input | Action |
| :--- | :--- |
| **`A` / `Left Arrow`** (or Swipe Left) | Snappy lane switch Left |
| **`D` / `Right Arrow`** (or Swipe Right) | Snappy lane switch Right |
| **`W` / `Up Arrow` / `Space`** (or Swipe Up) | Jump (input-buffered + roof coyote time) |
| **`S` / `Down Arrow`** (or Swipe Down) | Mid-air Fast-Fall Slam & Parkour Roll |
| **`Double-Tap Space` / `E` / `Shift`** | Summon **Hoverboard** (crash-shield protection!) |
| **`1` / `2` / `3`** | Instant World Tour switch: **Sunset Canyon**, **Urban Metro**, **Neo Tokyo** |
| **`P` / `Esc`** | Pause / Resume / Back |
| **`R`** | Instant Run Restart |
| **`M`** | Toggle Surf-Funk Groove & SFX |

## Highlights

- **Native C++20 Simulation (`cpp_core/surfer_engine.cpp`)**: Runs in ~0.01 ms/frame (`>100,000 Hz` headroom), handling critically-damped lane springs, jump input buffering, fast-fall roll cancels, sloped boarding ramps, multi-car roof surfing, side-swipe stumbles with the chasing Inspector & Guard Dog, oncoming express trains with near-miss bonuses, coin magnet attraction, 3D particle physics, and zero-copy GPU instance bucketing.
- **Realistic 3D Rendering (`engine/shaders.py`, `engine/renderer.py`)**:
  - Subway Surfers Curved-World vertex bend synchronized across both the 2048x2048 9-tap PCF Shadow Map pass and the main HDR MSAA pass.
  - Cook-Torrance GGX specular PBR lighting, warm sky-to-canyon hemisphere GI, sunset rim lighting, volumetric spotlight shafts, half-res Gaussian HDR Bloom, and ACES Filmic Tone Mapping.
- **Snappy Retina GPU UI (`engine/ui_system.py`)**: Pre-packed 2x Retina `PyCairo` vector shelf-atlas rendered in a single instanced OpenGL draw call with 520-stiffness spring hover/press micro-interactions.
