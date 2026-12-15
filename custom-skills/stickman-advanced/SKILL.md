---
name: stickman_advanced
description: Make high-retention 3D Stickman story Shorts (55-66 s vertical, 1080x1920) with Blender 5.2 EEVEE: iconic stick-figure characters upgraded with full 3D rounded bodies, 3D hats, and expressive 2D faces inside detailed 3D worlds with driving 3D cars, modern skyscrapers, historic towns, railways, canyons, space bases, moving film cameras, Kokoro local voiceover, and faster-whisper word timing (100% free local tools).
---

# stickman-advanced v4 (3D Stickman + 3D Cars + Detailed 3D Worlds)

This folder (`custom-skills/stickman-advanced/`) is a complete local Blender 5.2 studio that produces finished vertical YouTube Shorts / Reels / TikToks (55 to 66 s, 1080x1920 at 30 fps) with **zero paid APIs, zero logins, and zero AI image generation required**:

- **3D Stickman Characters (`Stickman3D`)**: Keeps the iconic stickman appeal (round cream/white head, expressive animated 2D faces and mouths, colourful bean torso, dark stick limbs) upgraded to **true 3D geometry** (3D head sphere, curved spherical-cap face decals, 3D hats & hair, 3D rounded pill torso with 3D vests/ties/belts/buttons, 3D capsule limbs, hands & shoes) that catches real directional light, casts real 3D shadows, sits, runs, holds 3D props, and rides vehicles.
- **Driving 3D Cars & Vehicles (`vehicle()`)**: 50+ CC0 3D vehicles (`sedan`, `taxi`, `police`, `ambulance`, `firetruck`, `suv`, `suv-luxury`, `sedan-sports`, `hatchback-sports`, `truck`, `delivery`, `van`, `race`, `tractor`, `garbage-truck`) with **automatic spinning & steering 3D wheels**, Catmull-Rom curve path following (`drive_path`), drift/crash spin-outs (`spin_out`), suspension jolts (`jolt`), glowing 3D headlights/taillights, and flashing red/blue emergency sirens.
- **Any Era or World in Rich 3D**: Over **1,100+ cached CC0 3D models** across 11 Kenney kits (`car-kit`, `city-kit-roads`, `city-kit-commercial`, `city-kit-suburban`, `city-kit-industrial`, `racing-kit`, `train-kit`, `castle-kit`, `nature-kit`, `furniture-kit`, `space-kit`), **Poly Haven** 2K HDRI skies & PBR textures, procedural 3D canyon walls, railways with 3D pebbles, modern asphalt avenues (`asphalt_road`, `crosswalk`, `city_block`), historic masonry interiors, or any external `.glb` model (`load_glb`).
- **Legacy v2/v3 Modes Preserved**: Old 2D flat cut-out scenes and the 1900 European town art pack (`use_art()`) still work unchanged when requested, but **v4 `use_3d_world(True)` is now the default**.

---

## Hard Rules

1. **Free & Local Only**: Blender 5.2+, Kokoro-82M ONNX voiceover, `faster-whisper` word timestamps, Nunito OFL font, and CC0 assets from Poly Haven & Kenney. No ElevenLabs, no paid keys, no generative AI images unless the user explicitly asks.
2. **True Checked Facts**: Verify historical or scientific claims on the web and log sources in `story/sources.md`.
3. **Headless Blender, One Render at a Time**: Always run Blender with `-b --factory-startup`. Never open GUI windows or run two Blender renders concurrently.
4. **Stills First, Full Render Only After Approval**: Always render `--stills auto` (and key full-res moments), inspect every still yourself, fix any clipping/framing issues in `scene.py`, and show test stills + measured render time estimate to the user before launching a full animation render (follow `run_long_video_render`).
5. **No Em/En Dashes**: Never put U+2014 or U+2013 in scripts or on-screen captions.

---

## 0. AI Video Dubbing (Kokoro Voiceover + Subtitles on Any Video)

Use `kit/dub.py` to add Kokoro-82M voiceover, Whisper word-synced animated captions, and optional SFX onto **any** existing `.mp4` / `.webm` video:

```powershell
PY kit/dub.py path/to/video.mp4 path/to/script.json --out dubbed.mp4
PY kit/dub.py path/to/video.mp4 "Narrator line.`n[bm_george] Character quote!" --voice am_liam+am_puck
```

---

## 1. Setup & Asset Cache (One-Time)

From `custom-skills/stickman-advanced/`:

```powershell
python kit/setup.py
```

`kit/setup.py` writes `kit/env.json` with exact Windows/macOS/Linux paths for:
- `python`: dedicated venv (`~/.cache/stickman-studio/venv`) with `kokoro-onnx`, `soundfile`, `numpy`, `pillow`, `faster-whisper`, `imageio-ffmpeg`
- `blender`: portable Blender 5.2+ (`~/.cache/stickman-studio/blender/.../blender.exe`)
- `ffmpeg`, `kokoro_model`, `kokoro_voices`, `whisper`, and `font` (`Nunito.ttf`)

Fetch or verify the CC0 3D & PBR packs (cached in `~/.cache/stickman-studio/`):

```powershell
PY kit/assets.py fetch
PY kit/assets.py kenney
PY kit/assets.py list
```

(`PY` and `BLENDER` below mean the `python` and `blender` paths inside `kit/env.json`.)

**Runs Anywhere (Auto EEVEE GPU or Cycles CPU)**:
- `kit/setup.py` automatically probes Blender's live renderer on the current machine and writes `"render_engine"` into `kit/env.json`:
  - **GPU machines**: selects **EEVEE** (tries Blender 5.2 first, or falls back to Blender 4.1 LTS Classic EEVEE on integrated GPUs like AMD Radeon) for ~1.5–3 s/frame speed.
  - **CPU-only / headless VMs (no GPU)**: automatically falls back to **Cycles (`CPU` + OpenImageDenoise + adaptive sampling + 4-bounce cap)** so it renders cleanly anywhere without crashing!
- You can also override anytime with `--engine cycles` or `--engine eevee` on `kit/render.py` (or `STUDIO_ENGINE=CYCLES`). On modest hardware, use `--preview` (540x960, upscaled cleanly to 1080x1920 in `finish.py`) for fast turnarounds.

---

## 2. Story & Script (`story/script.json`)

1. Pitch **proven, visual topics** with physical action (vehicles, chases, engineering disasters, heists, survival, inventions, races, space mishaps) and wait for user approval before long renders.
2. Shape of a 55 to 66 s Short (**198 to 238 words** at 200-225 WPM):
   - **0-3 s Hook**: One punchy plain-fact sentence starting mid-action. No "Did you know?".
   - **Setup ("You see, ...")**: Who, where, and what went wrong.
   - **The Turn + Quoted Line**: Doubt, panic, or confrontation using a second Kokoro voice (`"voice": "bm_george"`, `"who": "officer"`).
   - **Escalation**: Concrete visual beats ("Seconds later...", "At the next bridge...").
   - **Payoff & Punchline**: What happened, why it worked, hard stop on the final punchline (no "follow for more").
3. Punctuation: commas, periods, question/exclamation marks only (no dashes, semicolons, or brackets).

```json
{
  "title": "The Taxi That Outran a Police Chase in Reverse",
  "voice": "am_liam+am_puck",
  "speed": 1.22,
  "pause": 0.08,
  "lines": [
    {"text": "In 1997, a London cabbie drove three miles backward through rush hour, and the police could not catch him."},
    {"text": "Pull over right now!", "voice": "bm_george", "speed": 1.12, "who": "officer"}
  ]
}
```

Available Kokoro voices: narrator `am_liam+am_puck`; male quotes `bm_george`, `am_michael`, `am_fenrir`, `bm_lewis`; female quotes `af_heart`, `bf_emma`.

---

## 3. Cast & Voice (`story/cast.json` -> `chars.py` & `voice.py`)

Define every character, uniformed group, and background crowd in `story/cast.json`:

```json
{
  "chars": {
    "cabbie": {"outfit": "#d35400", "trim": "#f4d03f", "hat": "flat_cap", "hair": "short",
               "extras": ["vest", "tie", "buttons"], "facial": "mustache", "height": 1.0},
    "officer": {"outfit": "#1f3a60", "trim": "#f1c40f", "hat": "police_cap",
                "extras": ["belt", "badge", "buttons"], "height": 1.03}
  },
  "groups": {
    "worker": {"count": 6, "seed": 2, "base": {"outfit": "#e67e22", "hat": "hard_hat", "extras": ["vest", "belt"]},
               "vary": {"facial": ["none", "mustache", "stubble"]}}
  },
  "crowd": {"count": 14, "seed": 9}
}
```

- **3D Hats**: `none`, `flat_cap`, `bowler`, `top_hat`, `shako`, `crown`, `crown_v3`, `hard_hat`, `police_cap`, `chef`, `beret`, `helmet`, `tricorn`, `straw_hat`, `headscarf`.
- **3D Hair**: `none`, `short`, `side_part`, `spiky`, `curly`, `bun`, `long`, `ponytail`.
- **3D Torso Extras**: `buttons`, `buttons2`, `belt`, `cross_straps`, `vest`, `tie`, `bowtie`, `apron`, `lab_coat`, `sash`, `badge`, `epaulettes`, `dress`.
- **2D Face Details** (curved cleanly onto the 3D head sphere): `facial` (`none`, `mustache`, `beard`, `stubble`), `glasses` (`true`/`false`), plus 13 expressions x open/shut mouth.

Generate the cast textures & voiceover timing:

```powershell
PY kit/chars.py story
PY kit/chars_art2.py story   # optional: maps cast_art2.json to 2D Nano Banana costumes in kit/art_v3b/
PY kit/voice.py story
```

**Nano Banana 2D Costume Pack (`kit/art_v3b/`)**:
- **Jobs & City**: `body_driver`, `body_pilot`, `body_swat`, `body_scientist`, `body_burglar`, `body_firefighter`, `body_suit`, `body_worker`, `body_astronaut`, `body_judge`, `body_doctor`, `body_ninja`
- **Fantasy, Action & Everyday**: `body_pirate`, `body_knight`, `body_wizard`, `body_king`, `body_robot`, `body_superhero`, `body_chef`, `body_explorer`, `body_athlete`, `body_cowboy`, `body_diver`, `body_zombie`

Check `story/cast/lineup.jpg` and verify `voice.py` prints `engine kokoro` with duration in range.

---

## 4. Build the 3D Scene (`story/scene.py`)

Start every v4 scene with:

```python
from studio import *

use_3d_world(True, pbr=True, outline=True)  # stickman_3d=False (default): 2D animated stickmen in 3D worlds

def W(line_i, word, n=1):
    t0, t1 = T.line(line_i)
    k = "".join(c for c in word.lower() if c.isalnum())
    hits = [w["s"] for w in T.words_in(t0 - 0.02, t1 + 0.05) if "".join(c for c in w["w"].lower() if c.isalnum()) == k]
    return hits[min(len(hits), n) - 1] if hits else t0
```

### 4.1 2D Animated Stickmen in 3D Worlds (Default) & `Stickman3D`

By default (`stickman_3d=False`), `char("driver", at, face=1, expr="neutral")` returns a **2D animated `Char`** with Nano Banana 2D costume bodies (`chars_art2.py`) and soft contact shadows inside the 3D world:
- **Movement**: `p.walk(t0, t1, to)`, `p.run(t0, t1, to)`, `p.march(t0, t1)`, `p.move(t0, t1, to)`, `p.sit(t0, t1)`, `p.ride(vehicle, t0, t1)`, `p.bounce(t0, t1, amp, hz)`.
- **Acting & 2D Game Props**: `p.expr(t, "shocked")`, `p.say(t0, t1)`, `p.gesture(t0, t1, "point")`, `p.tilt(t0, t1, deg)`, `p.turn(t, face)`, `p.gag(t0, t1, "sweat")`, and `p.hold_2d(<prop>, side="r", size=0.38)` with any 2D prop in `kit/art_v3b/`: `prop_briefcase`, `prop_money_bag`, `prop_megaphone`, `prop_wrench`, `prop_trophy`, `prop_radio`, `prop_sword`, `prop_shield`, `prop_crown`, `prop_pizza`, `prop_coffee`, `prop_gem`, `prop_phone`, `prop_camera`, `prop_laptop`, `prop_guitar`, `prop_flashlight`, `prop_map`.
- **2D Animals & Sea Creatures (`sprite_2d()`)**: Spawn any 2D creature or prop in 3D space with `s = sprite_2d(name, at, size=1.4, face=1, shadow=True)` and animate with `.walk(t0, t1, to)`, `.swim(t0, t1, to)`, `.fly(t0, t1, to)`, `.move(t0, t1, to)`, `.bounce()`, `.turn(t, face)`, `.pop_in(t)`:
  - **Land/Farm/Sky Animals**: `animal_lion`, `animal_elephant`, `animal_monkey`, `animal_bear`, `animal_wolf`, `animal_rabbit`, `animal_cow`, `animal_horse`, `animal_penguin`, `animal_frog`, `animal_eagle`, `animal_dragon` (plus `cat`, `dog`, `dog_b`, `goose`, `hen`, `pigeon_stand`).
  - **Sea Creatures & Reef**: `sea_shark`, `sea_whale`, `sea_dolphin`, `sea_octopus`, `sea_turtle`, `sea_crab`, `sea_clownfish`, `sea_jellyfish`, `sea_starfish`, `sea_seahorse`, `sea_orca`, `sea_coral`.

Pass `stickman_3d=True` to `use_3d_world(...)` if you specifically want `Stickman3D` meshes instead:
- **Movement**: `p.walk(t0, t1, to, hz=1.3)`, `p.run(t0, t1, to, hz=2.4)`, `p.march(t0, t1)`, `p.move(t0, t1, to)`, `p.sit(t0, t1)`, `p.bounce(t0, t1, amp, hz)`.
- **Acting (tie to key spoken words!)**: `p.expr(t, "shocked")`, `p.say(t0, t1)` (auto lip-syncs to `timing.json`), `p.gesture(t0, t1, "point")`, `p.tilt(t0, t1, deg)`, `p.turn(t, face)`, `p.gag(t0, t1, "sweat")`.
- **Expressions**: `neutral`, `happy`, `grin`, `smug`, `angry`, `shocked`, `worried`, `sad`, `laugh`, `sleep`, `determined`, `whistle`, `dizzy`.
- **Gestures**: `point`, `raise`, `wave`, `shrug`, `hips`, `hold`, `scratch`, `fist`, `facepalm`, `reach`, `salute`, `cover`.
- **3D Props, Articulated Limbs & Vehicles**:
  - **2-Joint Bending Elbows & Knees**: `Stickman3D` automatically bends knees when walking/running/sitting and bends elbows for gestures (`point`, `hips`, `facepalm`, `salute`, `hold`).
  - `p.hold_3d("briefcase" | "phone" | "money_bag" | "wrench" | "megaphone" | "flashlight" | "sword" | "coffee" | "ticket" | "steering_wheel" | <kit_model>, side="r")` attaches a 3D prop directly to the stickman's hand.
  - `p.ride(car_or_plane, t0, t1, seat=(0, 0, 0.45), visible=True)` seats the 3D stickman inside a transparent-glass pro vehicle or aircraft.

### 4.2 3D Cars, Airplanes, Helicopters, Boats & Physics (`vehicle()`, `aircraft()`, `boat()`, `crash_sim()`)

```python
# High-detail pro vehicles with transparent 3D glass windshields (stickman driver visible inside!) + chrome rims
hero = vehicle("supercar", at=A + V(-20, 2.0, 0.04), color="#e84118", headlights=True)
hero.drive_path(0.0, 8.5, [A + V(-5, 2.0, 0.04), A + V(10, -1.8, 0.04), A + V(30, -2.0, 0.04)])
tire_smoke(hero, 4.0, 6.2)

# Pro police cruiser & taxi, or 50+ Kenney car-kit models
cop = vehicle("police_pro", at=A + V(-32, 2.0, 0.04), headlights=True, siren=True)
cop.drive(0.0, 6.0, A + V(5, 2.0, 0.04)).spin_out(6.0, 8.2, A + V(16, 4.5, 0.04), spins=1.25).jolt(6.0, deg=8)

# Airplanes & Helicopters (spinning propellers/rotors + banking turns)
plane = aircraft("airliner", at=A + V(-40, 0, 14), length=12.0).fly_path(0.0, 8.0, [A + V(0, 0, 10), A + V(45, 8, 18)])
heli = aircraft("helicopter", at=A + V(0, 12, 16)).fly_path(0.0, 8.0, [A + V(15, 4, 14)])

# Boats & Ships (wave bobbing + sailing)
ship = boat("speedboat", at=A + V(-20, 25, -0.8)).sail_path(0.0, 8.0, [A + V(20, 28, -0.8)])
```

- **High-detail Pro Vehicles** (transparent glass windshields + interior dash + chrome rims): `supercar`, `muscle`, `bus`, `pickup`, `taxi_pro`, `police_pro`, `sedan_pro`.
- **Kenney `car-kit` models**: `sedan`, `sedan-sports`, `hatchback-sports`, `suv`, `suv-luxury`, `taxi`, `police`, `ambulance`, `firetruck`, `delivery`, `truck`, `van`, `garbage-truck`, `race`, `race-future`, `tractor`.
- **Ballistic 3D Crashes**: `crash_sim([crate1, crate2, cone1], t_start=6.0, impulse=(8, 2, 5))` scatters props with gravity and spin on impact.
- Camera integration: pass any `Vehicle`, `Aircraft`, or `Boat` directly to `Cam(t0, t1, target, ...)` and `.follow(target, lag=0.15)`.

### 4.3 One-Line 3D Location Presets & Custom Worlds (1,000 m Apart)

Place each story location 1,000 m apart (`A = V(0,0,0)`, `B = V(1000,0,0)`, `C = V(0,1000,0)`) so skylines and mountains never bleed across sets.

**Instant One-Line 3D Sets** (each returns a dict of key coordinates/props):
- `set_downtown(A)` — 4-lane avenue, crosswalks, traffic lights, skyscrapers, trees, benches
- `set_airport(B)` — runway with threshold markings & glowing edge lights, control tower, hangar
- `set_highway_bridge(C)` — 4-lane bridge over water with concrete piers, guardrails & canyon walls
- `set_harbor(D)` — stone quay, shipping containers, industrial warehouses, water
- `set_bank_vault(E)` — marble lobby, columns, chandelier, strongbox, desk
- `set_prison(F)` — stone cellblock, iron bars, bunk bed, overhead bulb
- `set_courtroom(G)` — oak-panelled courtroom, judge bench, spectator benches, chandelier
- `set_lab(H)` — modern white lab, glowing monitor screens, worktables
- `set_ocean(I)` — underwater sandy seabed, rocks, 2D coral reefs, deep blue water haze & sunbeam
- `set_jungle(J)` — tropical jungle clearing, palm & canopy trees, bushes, boulders
- `set_forest(K)` — temperate pine forest, fir trees, mountains, bushes & clouds
- `set_space(L)` — cratered lunar/alien surface, boulders & glowing energy crystals

**Extra Modular Kits** (13 Kenney packs, ~1,300+ models): `city-kit-roads`, `city-kit-commercial`, `city-kit-suburban`, `city-kit-industrial`, `car-kit`, `racing-kit`, `train-kit`, `castle-kit`, `pirate-kit`, `modular-buildings`, `nature-kit`, `furniture-kit`, `space-kit`, plus `load_glb("model.glb", at, height=1.8)` for external models.

### 4.4 Sound Effects (`sfx()`) & Camera Safety Linter (`lint_scene()`)

- **Auto SFX**: Call `sfx(kind, t, t_end=None, vol=0.55)` in `scene.py` to queue procedural 48 kHz SFX into `story/sfx.json`, automatically mixed under the narrator by `kit/finish.py`. Kinds: `siren`, `tire_screech`, `crash`, `explosion`, `jet_flyby`, `helicopter`, `whoosh`, `pop`, `alarm`, `horn`, `splash`, `ding`.
- **Automatic Safety Linter**: `finalize()` runs `lint_scene()`, warning if any `Cam` clips inside a building/wall, if a subject goes off-screen, or if a head drops into the bottom 30% caption band.

### 4.4 Moving Film Camera (`Cam`) & Lighting (`look=`)

- Every shot moves continuously (`Cam(t0, t1, target, size="mcu"|"medium"|"full"|"wide"|"set", height="low"|"chest"|"eye"|"high"|"top", yaw=..., look=..., into="dissolve"|"cut")`).
- Chain camera beats: `.hook()`, `.push()`, `.pull()`, `.orbit(deg)`, `.arc(deg)`, `.crane(deg, rise=)`, `.track(m)`, `.whip(deg)`, `.shake(at)`, `.follow(target, lag=0.18)`.
- Lighting presets (`look=`): `sunny`, `golden_hour`, `golden_low`, `day`, `golden`, `dusk2`, `night`, `overcast`, `interior`, `story_day`, `story_gold`, `story_night`, `story_room`.
- Keep faces above the bottom 30% caption band (`CAP_Y = 0.695`), never leave 0..`T.dur` with shot gaps, and use `into="cut"` on big punches or same-subject reframes.

---

## 5. Stills -> Render -> Finish -> Check

1. **Test Stills (Mandatory First Step)**:
   ```powershell
   BLENDER -b --factory-startup --python kit/render.py -- story --stills auto
   BLENDER -b --factory-startup --python kit/render.py -- story --stills 1.0,5.5
   ```
   Inspect every JPG in `story/stills/`, verify framing, lighting, ground contact, and measure seconds-per-frame. Show test stills to the user and get approval before a full render.
2. **Full Frame Render (Resume-Safe)**:
   ```powershell
   BLENDER -b --factory-startup --python kit/render.py -- story
   BLENDER -b --factory-startup --python kit/render.py -- story --handles
   ```
   (Add `--preview` for fast 50%-res / 8-sample renders on integrated GPUs; `finish.py` upscales to 1080x1920 automatically. Delete old JPGs in `story/frames/` before re-rendering modified ranges.)
3. **Assemble Final MP4 (Dissolves + Grade + Word Captions + -14 LUFS Audio)**:
   ```powershell
   PY kit/finish.py story
   ```
   Optional background music: place a free CC0/royalty-free `music.mp3` in `story/` before running `finish.py`.
4. **Automated Quality Gate**:
   ```powershell
   PY kit/check.py story
   ```
   Verifies 1080x1920, Kokoro voice, WPM, -14 LUFS loudness, cuts, zero frozen/black/flash frames, captions, and writes contact sheets in `story/check/`.

---

## 6. Worked v4 Example (`examples/chase_3d/`)

See `examples/chase_3d/` (`script.json`, `cast.json`, `scene.py`) for a complete working reference showing `use_3d_world(True)`, `Stickman3D` actors with lip-sync and gestures, a modern 4-lane 3D skyscraper avenue (`asphalt_road`, `crosswalk`, `city_block`), and a `taxi` + `police` cruiser chase with spinning wheels and flashing 3D sirens.
