---
name: showcase
description: Turn a finished stud-style / blocky Blender model into an animated, perfectly looping showcase clip with glow effects - breathing, head looking around, wings + tail motion, spinning rings, pulsing glow - with colour presets (abyss, void, lava, sunset, studio) and a calm <-> wild intensity knob. Use when the user wants a turntable, idle animation, social clip, loop video or "make it move/glow" for a blocky model.
---

# showcase

## Inputs
- A model built with the kit (Parts with pivots) - or any model whose animatable parts are separate objects with sensible origins.
- Preset: `abyss` (deep blue, cyan glow) · `void` (purple, pink glow) · `lava` (dark purple, orange glow, lava floor) · `sunset` (orange gradient, cyan glow) · `studio` (light, neutral). Default: the preset used for building.
- `wild` 0..1 (calm ↔ wild). Default 0.5. Frames 120 @ 30 fps (4 s loop). Format portrait 9:16 for social, square for stills.

## Workflow
1. `cam = bk.setup_stage(NAME, preset, aspect="portrait", res=1920)`.
2. `ctrl = bk.controller(NAME, wild)` - all motion reads `ctrl["wild"]`.
3. Assign motion roles (`bk.animate(obj, role, ctrl, frames, amp, phase, sign, turns)`):
   | Role | Use on | Notes |
   |---|---|---|
   | `breathe` | body/torso | scale pulse, z stronger than x/y |
   | `look` | head | yaw sweep + small nod (double frequency) |
   | `nod` | jaw/head | pitch only |
   | `flap` | wings, claws | use `sign=+1/-1` for left/right |
   | `sway` | tail, tentacles, chains | per-segment `phase` for a wave |
   | `bob` | floating fists, gems, props | different `phase` per item |
   | `spin` | dash rings, halos, sparkles | integer `turns` → perfect loop |
   `bk.pulse(glow_mat, ctrl, frames)` makes the glow breathe.
   One-shot beats (strike, jump, flash): `bk.drive_keys(...)`. Themed plate that reacts to the creature: `references/plates.md`.
4. Check: render frames 1, frames/4, frames/2 as stills (or a contact sheet) - poses plausible, nothing intersects badly.
5. `bk.render_clip(path.mp4, frames, fps)` (H.264; PNG sequence fallback).

## Rules
- MUST: perfect loop - every motion is a sine with an integer number of cycles per `frames` or a `drive_keys` beat that returns to its start value, spins use integer turns; render frames 1..frames (frame frames+1 == frame 1).
- MUST: export to Roblox BEFORE animating and call `animate()` only once per build (a second call reads the moved pose as rest).
- MUST: drivers start from the rest value (`rest + amp*...`); never overwrite the rest pose.
- MUST: drivers use only simple expressions (`sin`, `pi`, `frame`, variable `w`) - they run without Python autorun.
- SHOULD: wild scales amplitudes (`(0.4+w)`) - calm = 0.0-0.3, default 0.5, wild = 0.8-1.0; for wild also raise spin `turns` to 2 and bloom.
- SHOULD: stagger phases so not everything peaks together.

## Files
- `references/plates.md` - themed animated plates (crystal cave, ideas for sea/lava), beats, lessons, concept prompt recipe.
- `references/presets-and-motion.md` - preset colour tables, how to add a preset, camera move options, troubleshooting.

## Legs that move like real legs (user feedback 2026-12-02: rigid legs looked unnatural)
- NEVER turn a whole leg as one stiff piece from the hip. Build every walking leg as thigh -> shank -> foot (pivots hip, knee, ankle; knee pivot 2-5 px off the line towards its bend side: birds and hind legs back, front legs of mammals forward) and close the knee with a roll or let one block sit on the pivot.
- Use `leg_rig.solve(body, legs, frames, floor)` (stud-style/scripts/leg_rig.py) AFTER the body has its drivers: planted feet stay exact, knees bend when the body ducks, gestures follow a foot path `(frame, dy, dz, pitch)`.
- Scratch / paw path: lift with toes hanging (pitch 40-50) -> reach forward (pitch 12) -> touch down (pitch -4) -> long drag back, heel rising (pitch 14) -> lift again. Second stroke smaller than the first, about 30 frames per stroke.
- Weight first: 8-10 frames before the foot lifts, the body shifts to the other leg (-0.10..-0.13 BU), rolls 2-3 deg, the neck counter-rolls; small body pitch against every drag.
- `drive_keys` uses smoothstep between keys = full stop at every key, fine for single beats, jerky for paths with many keys. `leg_rig.smooth` runs through in-between keys.

## Arms that stand on the floor and leave it (Yeti-Koenig)
- `leg_rig.bake` (any number of keys, no 255 character limit) for body / head / jaw / cloth, then `leg_rig.solve_arms` (shoulder, elbow, fist, shoulder armour) and `leg_rig.plant_short` (short legs without a knee: foot planted, leg slides into the belly fur).
- Arm path in rest coordinates that the body carries along. When the body leans back 33 deg, "in front of the chest" moves UP: aim 25-40 px lower than the chest looks in the rest pose, else the fists cover the face.
- Every arm key needs the direction the forearm FRONT faces (crystals away from the bend) and the side the elbow points to.
- Standing up opens a gap between belt and legs: own upright `Hips` joint with fur, hidden inside the belt in the rest pose.
- Beats: duck (10 f) -> stand up (20 f) -> 6 alternating beats, 7 f apart -> fists overhead, hold 4 f -> smash in 8 f -> crouched roar 34 f -> settle 32 f.
- Frame the camera on the TALLEST pose (`frame_set(117)` before `setup_stage`).
- Spikes out of a low plate: scale them from 0 under the slab; longer parts parked inside the drum stick out below.
