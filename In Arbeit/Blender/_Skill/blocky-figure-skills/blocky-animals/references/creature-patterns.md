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
