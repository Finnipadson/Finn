---
name: plan-first
description: Workflow for building any stud-style / blocky model in Blender - first write a parts list, then ONE rerunnable build script with a STEPS list of (label, function) pairs, then iterate with a look -> find what's off -> fix -> repeat render loop. Use before writing any bpy code for a new blocky model, prop, building or creature, and whenever a blocky build needs changes. Requires the stud-style skill (shared toolkit).
---

# plan-first

Never model by issuing many ad-hoc Blender commands. Plan the parts, encode them as one script that
rebuilds everything from scratch, and verify with renders after every change.

## Inputs
- Required: what to build (subject). Everything else has defaults.
- Derived/defaulted: category (`creature|prop|building|boss`), preset (`sunset|abyss|void|lava|studio`),
  palette (3-5 colours, 60/30/10), height (creature/prop 2.5 BU, building 3.5 BU, boss 3.5-4 BU).
- Ask the user ONLY if the subject itself is unclear or two requirements contradict (e.g. "realistic" + "blocky").

## Workflow
1. **Plan (no code yet).** Write the parts list in the build script's `PLAN` dict and as comments:
   - silhouette: 3-8 primary blocks with rough sizes in BU and pivots (joints for animation),
   - secondary parts, faces, story props, effects, pedestal style,
   - palette with roles (main/second/accent/glow/extra), preset, category.
   Order parts bottom-up and parent-before-child: pedestal → body → limbs → head → fx; then `bk.fit_pedestal`
   (plate size from the finished figure - wide figures like scorpions, crabs, dragons with spread wings need a bigger
   plate) and only THEN the pedestal props, placed relative to the fitted radius.
2. **Script.** Copy `scripts/build_template.py` to `<Model>/<model>_build.py`. One function per part,
   registered in `STEPS = [("label", _fn), ...]`. `build()` calls `bk.begin(NAME)` first, so the script is
   idempotent - rerun it after every change instead of patching objects by hand.
3. **Look.** `bk.contact_sheet(NAME, path)` → 4 views (front 3/4, side, back, TOP) in one small PNG. Inspect it -
   ALWAYS including the top view: spacing of limbs, claws, wings and tail is only visible from above.
   (MCP `look`, or read the PNG). Also render one 1080 px hero when the shape is settled.
4. **Find what's off.** Go through `references/look-fix-checklist.md` in order. Write down concrete
   defects ("left wing floats 0.1 BU off the body", "pupils not visible from 3/4 view").
5. **Fix · repeat.** Change ONE thing per iteration in the relevant step function, rerun the whole
   script, look again. Stop when the checklist passes or two iterations bring no visible improvement;
   report remaining issues honestly.

## Decision rules
- Part symmetric? → loop `for s in (-1, 1)` in one step function.
- Part must animate (head, wing, tail, jaw, floating fist, ring)? → its own `Part` with a pivot at the joint.
- Organic mass (belly, shell, cloud, foliage)? → `bk.block_cloud` (many tilted blocks), never a sphere.
- Hard architecture (tower, wall, chest)? → aligned `box`/`prism`, tilt only for ruins/rubble.
- More than ~3000 blocks in one Part? → split the part or raise `cell` (performance + export limits).
- Script crashed mid-way? → fix and rerun the full script (begin() cleans up); never continue from a half state.

## Rules
- MUST: one script, rerunnable, STEPS list, parts list first.
- MUST: render-check after each step group; never claim a look you have not rendered.
- MUST: keep user data safe - only `BK_<name>` collections are cleared; save the .blend as `<Model>/<model>.blend`.
- MUST: call `bk.prepare_viewport()` right before saving a .blend - otherwise Blender opens it in Solid mode
  (no studs, no glow, black outline shells) and the user thinks the model differs from the renders.
- SHOULD: one change per iteration (attribution of improvements/regressions).

## Files
- `scripts/build_template.py` - complete working example (Lantern Owl) + CLI: `-- <out_dir> [sheet|still|clip|export|all] [preset] [wild]`.
- `references/look-fix-checklist.md` - read in step 4 of every iteration.

## Definition of done
Script reruns cleanly from an empty scene; contact sheet passes the checklist; hero render inspected;
script + .blend + renders saved in the model folder.
