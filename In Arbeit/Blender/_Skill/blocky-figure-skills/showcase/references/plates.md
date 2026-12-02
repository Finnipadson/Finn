# Themed, animated plates (`stud-style/scripts/plates.py`)

The plate should belong to the creature and react to it. Pick ONE story beat per loop: the creature acts, the plate answers.

| Theme | Fits | Floor | Reaction | Status |
|---|---|---|---|---|
| crystal cave | scorpion, golem, cave dragon | broken slabs over a glowing vein, crystal clusters, splinters | energy wave centre -> rim, slabs jump, crystals shoot up | built: `plates.crystal_cave` |
| sea | fish, shark, whale | pool of blocky wave tiles in the middle, stone/sand rim | ring waves, splash blocks when it dives | idea |
| lava | fire dragon | crust slabs over lava (same generator, orange colours) | crust lifts, lava blocks pop up | static plate built: `plates.lava_rift` (same dict as `crystal_cave`); animation still open |

## Build order
1. `TOP[0] = plates.TOP_Z` (constant floor height), build and FINISH the figure.
2. `R = bk.footprint(NAME, TOP[0], pad=0.32)` (0.32 keeps the feet clear of the clusters at 0.9 R).
3. `PL = plates.crystal_cave(NAME, R)`; own colours via `colors=dict(stone=, slab=, slab_edge=, edge=, crystal=, facet=, gold=, glow=)`.
4. EXPORT FIRST (rest pose), then `animate()` exactly once, then clip and .blend.

## One-shot beats: `bk.drive_keys(id, path, idx, rest, keys, ctrl, idle=)`
- `keys = [(frame, offset), ...]`, first and last offset equal -> perfect loop; stays a simple driver (works with autorun off).
- Example Kristallskorpion, 150 frames, HIT = 66: wind-up 22-54, strike 61-67 (6 frames = fast), hold, recover
  by +36; wave: light ring i at HIT + speed*i/n, slabs at HIT + speed*r, T marks and clusters at HIT + speed.
- A limb that strikes needs one Part per segment (pivot at the joint, parented to the previous segment). Solve the joint
  angles numerically (target for the tip + clearance over crown/back) instead of guessing; 10-12 % stretch helps the reach.

## Lessons
- Contrast makes the beat: vein 0.3 calm -> 9 at the hit. At 1.1 calm it was already saturated pink and the wave invisible.
  Give the vein material a black base colour, otherwise the stage light alone makes it look lit.
- Light sits only 0.05 below the slab tops - deeper, the 16-22 degree camera sees only crack walls. Crack width 0.09.
- Chamfer edges by a true polygon offset; scaling the polygon gives edges of uneven width.
- Check stills at: calm, hit + 3, hit + 10, hit + 24, recovery; plus close-ups of the feet (slabs rise into them) and the
  strike from the front and the side; compare frame 1 with frames + 1 numerically.

## Concept sheet for a plate (image AI)
Attach the hero render of the finished figure, "keep the figure exactly, redesign ONLY the pedestal". Panels: the 2-4
animation states from the SAME camera with the figure, then the plate ALONE as TOP VIEW, SIDE VIEW and close-ups.
State counts for slabs/clusters/marks; the TOP VIEW decides when panels disagree.
