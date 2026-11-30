---
name: blocky-animals
description: Build pets, creatures, monsters and bosses in Blender out of many small tilted blocks with big readable faces and an ink outline, on a collector pedestal (stud-style). Use when the user asks for a blocky / Roblox-style / toy animal, pet, mascot, dragon, golem, kraken, crab, whale or boss figure. Uses the stud-style toolkit and the plan-first workflow. Not for smooth or realistic creatures.
---

# blocky-animals

Creatures are the hardest stud-style subject: organic shapes must read as built from blocks
("many small tilted blocks - never a smooth blob") and the face carries the character.

## Workflow (on top of plan-first)
1. Classify the creature → pick the body recipe (table below) and category (`creature` or `boss`).
2. Plan parts with joints: body, head (+jaw), limbs, wings, tail, floating parts. Each animatable part = own `Part` with pivot at the joint.
3. Build body masses with `bk.block_cloud(part, center, radii, mat, cell, tilt)`; add flat plates (belly/armour) and bands on top.
4. Build the face with `bk.eyes` + `bk.mouth` (face rules below). Faces point to -Y.
5. Add species signatures (horns, crest, fins, claws, shell, trident...) from spikes and boxes.
6. Add theme effects (glow lines, dash rings, sparkles) and the pedestal with 2-4 story props.
7. Look-fix loop until the checklist (plan-first) passes, including face check from the hero angle.

## Body recipes
| Creature type | Body construction | Signatures |
|---|---|---|
| Biped / golem | stacked big boxes (torso, hips), box limbs with gold bands, floating fists optional | shoulder plates + cones, chest gem, crystal back spikes |
| Quadruped / pet | horizontal `block_cloud` torso, 4 short box legs, big head box | ears (tapered boxes), tail chain of tilted blocks |
| Bird | upright `block_cloud` torso, stepped feather-block wings, block beak (`spike`) | crest, belly plate, feet as 3 small boxes |
| Crab / bug | wide flat box body, legs = 2-3 thin tilted boxes each, big claw boxes | eye stalks with big block eyes |
| Serpent / dragon | chain of tilted segments along a curve (each a small `block_cloud` or box), long box snout | horns, spine spikes, membrane wings (thin boxes / planes with glow edges) |
| Sea creature / whale | long `block_cloud` with arching back, tail fluke = stepped blocks | white belly blocks, spout, water/ice blocks on base |
| Octopus / kraken | big cube head, tentacles = chains of tilted boxes with glow dots | crown, trident prop, angry teeth |
Multiple heads (hydra) = repeat the neck+head chain with mirrored phase.

## Face rules
- Eyes: large white blocks (0.25-0.35 × head width) with black square pupils printed in front; tiny white highlight.
  Cute: big round-ish eyes far apart, no brows. Angry/boss: angled brow blocks, glowing eyes (`glow_mat` instead of white).
- Mouth: dark slab with square teeth (`bk.mouth`); boss = more/larger teeth, open jaw part.
- Mouth or face may be printed on the body itself (crab, chest) - still blocks, not textures.
- The face must be readable from the 3/4 hero angle (azimuth ≈ -30°).

## Rules
- MUST: no smooth spheres/metaballs; organic = `block_cloud` with tilt 5-10° and size jitter ~10%.
- MUST: face present and readable for every creature.
- MUST: ink outline on all solid parts (stud-style S5).
- SHOULD: toy proportions - head 30-45% of body height, short legs, big hands/claws.
- SHOULD: boss category: 1.3-1.6× size, angry face, more effects (glow, rings, sparkles), round pedestal with gear ring.

## Files
- `references/creature-patterns.md` - sizes, joint placement and animation roles per creature type.
- Example build: `../plan-first/scripts/build_template.py` (Lantern Owl, bird recipe).
