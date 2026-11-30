---
name: blockclip
description: Render a perfectly looping showcase video clip of a blocky stud-style Blender model - "/blockclip [model] [preset] [calm|wild|0-1] [length] [format] [static|turntable] [motions]". Uses the showcase skill. Only run when the user types /blockclip.
argument-hint: "[Modell] [abyss|void|lava|sunset|studio] [calm|wild|0-1] [4s|6s|8s] [9:16|1:1|16:9] [static|turntable] [breathe,look,flap,sway,bob,spin]"
disable-model-invocation: true
---

# /blockclip

Load and follow the `showcase` skill (motion roles, loop rules) and `stud-style` (toolkit in `../stud-style/scripts/blocky_kit.py`).

## 1. Parse arguments (any order, all optional) - answer the user in German
| Argument | Values | Default |
|---|---|---|
| model | model / folder name | the model built most recently in this session; else the newest `<Name>/<name>_build.py` in the Blender project folder; if several candidates → ask once |
| preset | abyss, void, lava, sunset, studio | the preset in the model's PLAN |
| intensity | `calm` = 0.2, `wild` = 0.9, or a number 0-1 | 0.5 |
| length | 4s, 6s, 8s (or frames) | 4s |
| fps | 24, 30, 60 | 30 |
| format | 9:16 (portrait, 1080×1920), 1:1 (1080×1080), 16:9 (1920×1080) | 9:16 |
| camera | static (3/4 view) or turntable (1 full turn per loop) | static |
| motions | subset of breathe, look, nod, flap, sway, bob, spin, pulse | auto by part names (below) |
Before rendering, tell the user the resolved settings in one line (e.g. "LanternOwl · abyss · wild 0.9 · 4 s · 30 fps · 9:16 · statisch").

## 2. Auto-assign motion roles by part name (when motions not given)
| Part name contains | Role |
|---|---|
| Body, Torso, Shell | breathe |
| Head | look |
| Jaw | nod |
| Wing | flap (L: sign +1, R: sign -1) |
| Tail, Tentacle, Neck segments | sway (phase = 0.5 × segment index) |
| Fist, Gem, Lantern, Float, Prop | bob (phase staggered by 1.0) |
| Halo, Ring, Sparkle, FX | spin (turns 1; wild ≥ 0.8 → 2) |
| glow materials | pulse |
Parts without a match stay still. Report the assignment in one line.

## 3. Build + render
1. Rebuild the model with its build script (`build()`), `bk.isolate(NAME)`.
2. `bk.setup_stage(NAME, preset, aspect=..., res=1920 for 9:16/16:9, 1080 for 1:1)`; re-colour glow materials to the preset glow if the preset differs from the build preset.
3. `ctrl = bk.controller(NAME, intensity)`; apply roles with `frames = length × fps`.
4. Turntable: create an empty at the model centre, parent the camera to it (keep transform), `bk.animate(empty, "spin", ctrl, frames, turns=1)`.
5. Preview check: render frames 1, frames/4, frames/2, 3·frames/4 at 480 px (still renders), inspect: no part flies through another, glow not washed out, nothing leaves the frame (turntable!). Fix amplitudes/phases if needed.
6. `bk.render_clip("<Name>/Renders/<name>_<preset>_<intensity>.mp4", frames, fps)` - run headless in the background for long renders.
7. Loop check: render frame 1 and frame `frames` + 1 as stills and compare (must be identical apart from noise).

## 4. Deliver (German, short)
Path to the MP4, settings line, motion assignment, one preview still, any remaining issue. Commit renders only if the user wants videos in git (MP4s are large).

## Rules
- Perfect loop is mandatory (integer cycles, integer turns, frame_end = frames).
- Never change the model's geometry here - only stage, presets and motion. Model changes go through `/blockfigur bau` or the build script.
