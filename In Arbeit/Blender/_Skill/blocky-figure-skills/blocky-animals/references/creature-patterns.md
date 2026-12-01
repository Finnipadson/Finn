# Creature patterns - sizes, joints, motion roles

All sizes for a figure of ~2.5 BU on a pedestal radius 1.3 (scale linearly). z measured from pedestal top.

| Type | Body | Head | Joints (pivot) | Motion roles (showcase) |
|---|---|---|---|---|
| Golem | torso 1.2×0.8×0.9 at z 1.3 | 0.5 cube on top | shoulders, hips, neck, fists float | body breathe, head look, fists bob (opposite phase), rings spin |
| Pet (4 legs) | cloud radii 0.6/0.4/0.35 at z 0.55 | 0.6 cube, front-top | neck, tail root | breathe, look, tail sway |
| Bird | cloud 0.55/0.45/0.6 at z 0.75 | 0.9×0.75×0.66 on body | neck, wing roots (shoulder) | breathe, look, wings flap (mirrored sign), prop bob |
| Crab | box 1.2×0.8×0.35 at z 0.5 | eyes on stalks | claw roots, eye stalks | breathe, claws flap, eyes look |
| Dragon / serpent | 6-10 segments along an S-curve | box snout 0.5 long | neck base, jaw, wing roots, tail segments | breathe, look, wings flap, tail sway with phase per segment |
| Whale | cloud 1.6/0.6/0.6 curved | front third of body | tail root, jaw | bob, tail sway, spout pulse |
| Kraken | 0.9 cube head | = body | tentacle roots | look, tentacles sway with phase offsets |

## Tilted-block guidelines
- `cell` 0.12-0.18 for bodies, 0.08-0.12 for heads/limbs (smaller = more detail, more blocks).
- `tilt` 5-8° calm creatures, 8-12° wild/ruined/bosses; `jitter` 0.1.
- Use `alt_mat` with ratio 0.1-0.2 for a second shade (scales, stone variation).

## Chains (tails, necks, tentacles)
Place segment i at a point on a curve, rotate it to the curve tangent, shrink 8-12% per segment.
For animation give every segment its own Part parented to the previous one, roles `sway` with
phase = i × 0.5 - creates a travelling wave that still loops perfectly.

## Wings
Bird: 4-6 stepped feather boxes, increasing tilt. Dragon: arm bones as thin boxes from the wing root,
membrane as thin dark boxes (or triangles) between them, glow edge lines (thin glow boxes) along the bones.

## Scorpion (measured on Kristallskorpion v2: 70/51/67 % -> 79/74/79 % IoU front/side/back)
- Concept proportions (H = top of tail above floor): width 0.97 H, length 1.04 H, body + crystals up to 0.44 H,
  knees 0.37 H, tail column 0.2 H wide, arch top 0.95 H, stinger tip 0.65 H hanging over the body front.
- Biggest wins: tail 0.44-0.5 DEEP but only 0.42 wide (a square tail made front/back 3 points worse);
  claw hand HIGH (0.3 H) with pincers curling down (pincers pointing straight forward made the side 40 % too long);
  tail crystals short and pointing up (long ones pushed the back edge out); taller carapace.
- TOP VIEW (user feedback, 3 rounds - the user drew the arm line): the claw arm starts at the FRONT CORNER OF THE
  BODY, behind/beside the head (shoulder ~x 0.52, y at the head's back edge), and runs DIAGONALLY out-forward to the
  elbow (~x 1.05, in front of the head); the head stands free between the two arms.
  Wrong 1: shoulder on the body side -> upper arm lies flat over the front legs and melts into the body from above.
  Wrong 2: shoulder at the head -> the arms look like they grow out of the head.
  SIDE (user drawing, 4th round): arm SHORT and STRAIGHT - hand at elbow height, pincers lying horizontal and pointing
  straight forward. A wrist that bends down to a low hand with pincers curling to the floor looked wrong.
  Move the first leg pair back so arm and leg do not overlap. When the concept TOP VIEW and SIDE view disagree about
  how far the claws reach forward, follow the TOP VIEW (side IoU drops a few points).
- Tail segments: chunky cube + black recessed joint core + second-colour rim + outer top plate - reads as separate
  blocks like the concept; one long studded band does not.
- Crystals: violet body + light facet, NO glowing tips everywhere (dots of light read as lamps); glow only on eyes,
  pincer/stinger veins and pedestal props.
