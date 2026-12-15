# Stickman 3D Studio Skill (Blender EEVEE + 2D Animated Stickmen in 3D Worlds)

An upgraded AI agent skill (`custom-skills/stickman-advanced/` + `custom-skills/run_long_video_render/`) that builds complete vertical 3D story Shorts (**1080x1920, 30 fps**) locally in **Blender** using **100% free, offline/open-source tools**:

- **2D Animated Stickmen, Animals, Sea Creatures & Game Assets in 3D Worlds (Default)**: Includes **66 Nano Banana 2D sprites** in `kit/art_v3b/`: **24 stickman torso costumes** (jobs, fantasy, sci-fi, sports, everyday), **12 land/farm/sky animals** (`lion`, `elephant`, `monkey`, `bear`, `wolf`, `rabbit`, `cow`, `horse`, `penguin`, `frog`, `eagle`, `dragon`), **12 sea creatures & coral** (`shark`, `whale`, `dolphin`, `octopus`, `turtle`, `crab`, `clownfish`, `jellyfish`, `starfish`, `seahorse`, `orca`, `coral`), and **18 game props** (`sword`, `shield`, `crown`, `pizza`, `coffee`, `gem`, `phone`, `camera`, `laptop`, `guitar`, `flashlight`, `map`, `briefcase`, `money_bag`, `megaphone`, `wrench`, `trophy`, `radio`) animated via `Char` and `sprite_2d()` inside **12 one-line 3D worlds** (`set_downtown`, `set_airport`, `set_highway_bridge`, `set_harbor`, `set_bank_vault`, `set_prison`, `set_courtroom`, `set_lab`, `set_ocean`, `set_jungle`, `set_forest`, `set_space`). (`stickman_3d=True` remains available if 3D stickman meshes are needed.)
- **Driving 3D Cars & Vehicles (`vehicle()`)**: 50+ CC0 3D vehicles (`taxi`, `police`, `sedan`, `suv`, `ambulance`, `firetruck`, `truck`, `race`, etc.) with **automatic spinning & steering 3D wheels**, smooth Catmull-Rom curve driving (`drive_path`), skid/crash spin-outs (`spin_out`), glowing headlights/taillights, and flashing red/blue emergency sirens.
- **1,100+ Free CC0 3D World Models & PBR Materials**: One-command downloader (`kit/assets.py`) for 11 **Kenney** 3D kits (cars, roads, skyscrapers, suburban, industrial, racing, trains, castles, nature, furniture, space) and **Poly Haven** 2K HDRI skies & PBR textures, plus `load_glb()` for any custom `.glb` model.
- **Local AI Voice & Word-Exact Captions**: **Kokoro-82M** ONNX narrator + multi-voice character quotes, **faster-whisper** word-level timestamps, moving film camera (`Cam`) with cross-dissolves, color grading, and `-14 LUFS` broadcast loudness (`kit/finish.py`).
- **Dub & Subtitle ANY Video (`kit/dub.py`)**: Pass **any** `.mp4`/`.webm` video + script (plain text or multi-voice JSON) to automatically generate Kokoro-82M voiceover, Whisper word-synced animated captions, and optional SFX at `-14 LUFS`.
- **Runs Anywhere (Auto GPU EEVEE or CPU Cycles)**: `kit/setup.py` automatically probes the machine — selecting **EEVEE** on GPU systems (Blender 5.2, or Blender 4.1 LTS on older iGPUs) and automatically falling back to **Cycles (`CPU` + OpenImageDenoise + adaptive sampling)** on CPU-only / headless VMs. Force either anytime with `--engine cycles` or `--engine eevee`.

---

## Demo Video & Preview Stills (`examples/chase_3d/`)

- **Rendered 1080x1920 3D Demo Video**: [`custom-skills/stickman-advanced/examples/chase_3d/final.mp4`](custom-skills/stickman-advanced/examples/chase_3d/final.mp4) (`20.9 s`, 3D stickmen, driving 3D taxi & police cruiser, Kokoro VO, word-synced captions, `-13.9 LUFS`)

| 3D Taxi & Skyscraper Avenue | 3D Police Stickman Close-Up | Golden-Hour Police Chase |
| :---: | :---: | :---: |
| ![Shot 0](custom-skills/stickman-advanced/examples/chase_3d/stills/shot00.jpg) | ![Shot 1](custom-skills/stickman-advanced/examples/chase_3d/stills/shot01.jpg) | ![Shot 3](custom-skills/stickman-advanced/examples/chase_3d/stills/shot03.jpg) |

![Full Contact Sheet](custom-skills/stickman-advanced/examples/chase_3d/check/sheet.jpg)

---

## Quick Start

```bash
cd custom-skills/stickman-advanced

# 1. Auto-install portable Blender, Python venv, Kokoro-82M, Whisper & Nunito font (writes kit/env.json)
python kit/setup.py

# 2. Fetch CC0 Poly Haven HDRIs/textures & 11 Kenney 3D model packs (~200 MB cached in ~/.cache/stickman-studio/)
python kit/assets.py fetch
python kit/assets.py kenney
```

Then run the worked 3D car-chase example (`examples/chase_3d/`) using the `python` (`PY`) and `blender` (`BLENDER`) paths written to `kit/env.json`:

```bash
PY kit/chars.py examples/chase_3d
PY kit/voice.py examples/chase_3d

# Fast look-check stills
BLENDER -b --factory-startup --python kit/render.py -- examples/chase_3d --stills auto

# Full animation render + dissolve handles + final MP4 assembly
BLENDER -b --factory-startup --python kit/render.py -- examples/chase_3d
BLENDER -b --factory-startup --python kit/render.py -- examples/chase_3d --handles
PY kit/finish.py examples/chase_3d
```

---

## Repository Layout

- `custom-skills/stickman-advanced/SKILL.md` — Full v4 agent skill instructions & scene API reference
- `custom-skills/stickman-advanced/kit/` — `setup.py`, `assets.py`, `chars.py`, `voice.py`, `studio.py`, `render.py`, `finish.py`, `check.py`, `art_v3b/`, `rater/`
- `custom-skills/stickman-advanced/examples/chase_3d/` — Worked v4 3D Stickman + 3D Cars + Modern 3D City example (`script.json`, `cast.json`, `scene.py`, `stills/`)
- `custom-skills/run_long_video_render/SKILL.md` — Companion skill for checkpointed long renders, progress milestones, and approval gates
