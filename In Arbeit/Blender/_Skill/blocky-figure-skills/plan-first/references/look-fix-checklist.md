# Look → find what's off → fix · repeat - checklist

Go top to bottom; the first failing item is the next fix. One fix per iteration.

## 0. Measure first (when a concept sheet exists)
- [ ] `concept_tools.score_views` run this round; IoU/aspect table updated.
- [ ] Aspect within +-10 % in every view (else fix proportions before anything else).
- [ ] Biggest RED (missing) and BLUE (extra) zones named with a concrete cause and fixed.
- [ ] Thin parts (fins, wings, blades) face the view in which the concept shows them broad.
- [ ] A change that lowered the numbers is reverted.

## A. Construction (broken builds - like a part flipped upright or flying off)
- [ ] Every part is where the plan says: no part rotated 90° wrong, none floating away, none sunk into the base.
- [ ] Children follow parents (wing/head move with body) - check `ob.parent`.
- [ ] Nothing pierces the pedestal floor; feet/base sit exactly on `top_z`.
- [ ] Symmetric parts are mirrored, not duplicated on one side.

## B. Silhouette and proportion
- [ ] Subject recognisable from the silhouette in all 3 views.
- [ ] TOP VIEW checked: arms/claws/legs/wings stand away from the body as in the concept (not hugging the head), symmetric, evenly spread.
- [ ] From above, EVERY limb segment (upper arm too, not only the hand) is separate from the body: open floor between them, limbs do not lie on top of each other.
- [ ] Head/face large and readable (creatures: head ≈ 30-45% of body height - toy proportions).
- [ ] Back view is not an empty box: add plates, spikes, tail, moss, crystals.
- [ ] Figure fills ~60-75% of frame height in the hero render.

## C. Style rules (from stud-style)
- [ ] Studs visible on main surfaces, not stretched; none modelled.
- [ ] 3-5 colours + glow; main colour clearly dominant.
- [ ] Ink outline visible on silhouette.
- [ ] Glow only on accents; bloom not washing out the figure.
- [ ] Edges crisp; no smooth blobs.

## D. Face (creatures)
- [ ] `ct.face_check` run after the last head change: eyes visible in all 6 tiles (incl. from below and far).
- [ ] Eyes not buried in `block_cloud` (sockets via `avoid`), no glow strip that reads as a grin/lamp, no cartoon brow slabs on scary faces.
- [ ] Eyes readable from the 3/4 hero angle (pupils face camera side).
- [ ] Expression matches brief (cute: big eyes, small mouth; boss: brows angled, teeth, glowing eyes).

## E. Presentation
- [ ] Pedestal fits the figure (`bk.fit_pedestal` ran): every foot/low part stands on the floor, nothing hangs far over the rim, no huge empty plate.
- [ ] Pedestal style matches theme; 2-4 story props.
- [ ] Background gradient + preset consistent with glow colour.
- [ ] No clipping camera, no black frame.

## F. Technical
- [ ] Script reruns from scratch without errors.
- [ ] Block count reasonable (< ~3000 per Part); render time OK.
- [ ] Export target? → run roblox-export checks.

## Diagnosis hints
| Symptom | Usual cause |
|---|---|
| Part appears at world origin | child location set as world coords - use pivot difference (Part does this) |
| Part in wrong place only after animation | driver expression overwrote rest value - expressions must start with the rest value |
| Bounds/camera wrong | stale matrices - `view_layer.update()` before reading `matrix_world` |
| Holes between tilted blocks | missing core box - `block_cloud` adds one; raise `shell` or lower `tilt` |
