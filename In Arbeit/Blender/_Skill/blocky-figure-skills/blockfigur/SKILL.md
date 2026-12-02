---
name: blockfigur
description: One-command pipeline for blocky stud-style figures. "/blockfigur konzept <image and/or description>" returns a maximally detailed image-AI prompt for a multi-view concept sheet; "/blockfigur bau <concept sheet image>" builds the model in Blender from that sheet using the stud-style, plan-first and blocky-animals skills. Only run when the user types /blockfigur.
argument-hint: "konzept <Bild/Beschreibung> | bau <Konzeptbild> [Preset] [Kategorie]"
disable-model-invocation: true
---

# /blockfigur

Two modes. Read the first word of the arguments:
- `konzept` → Mode A (prompt only, no Blender).
- `bau` → Mode B (build).
- Missing/unclear: image that looks like a multi-view sheet (FRONT/SIDE/BACK labels) → Mode B; otherwise Mode A.

Answer the user in German; the image prompt itself is English (image AIs follow English more precisely).

---

## Mode A - `konzept`: write the concept-sheet prompt

### A1. Analyse the input
From the reference image and/or text, determine and note (briefly, in German, for the user):
- category: `creature | boss | prop | building`
- subject, personality, pose; what to take from the reference (design / colours / mood / pose)
- palette: MAIN ~60%, SECOND ~30%, ACCENT ~10% (gold #FFC21A unless the theme says otherwise), optional EXTRA, GLOW
  - read colours from the reference; give hex codes (sRGB)
- counts of every repeated part (eyes, legs, toes, horns, spikes, teeth, tail segments, props)
- EVERY asymmetric feature (held item, open vs closed claw, scar, one raised arm, lid direction...)
  and its image position in each view (see A2 rule)
- the states that must stay fixed (lid open, mouth open, wings spread...)
- expression described by features, never by one word
- pedestal: round (creatures, bosses, water/void/lava) or octagon (stone, buildings); floor theme; 2-4 props
If something critical is unknowable (subject unclear), ask ONE question. Otherwise choose and state the choice.

### A2. Asymmetry rule (most frequent failure)
Image AIs confuse "the character's left" with "image left". For every asymmetric feature write the
position in IMAGE terms per view. The character faces the viewer in FRONT:
| Character side | FRONT | BACK | SIDE (character's left side shown) | 3/4 FRONT (turned to its right) |
|---|---|---|---|---|
| character's LEFT | image RIGHT | image LEFT | near side (fully visible) | image right, nearer |
| character's RIGHT | image LEFT | image RIGHT | far side (partly hidden) | image left, farther |

### A3. Fill this template completely (no placeholders left, every `{}` replaced)
Remove the face lines for props/buildings and use the building callouts instead. Add the BOSS block only for bosses.

```
Create ONE character design reference sheet for a 3D model that will be rebuilt by hand from this image.
Accuracy and consistency between the views matter more than beauty.

SUBJECT: {category word} - {detailed subject: body shape, pose, personality, every limb and its state}.
REFERENCE: {follow the attached image closely for design, proportions, colours and mood | use the attached image only for ...}.
Keep it ONE identical character, shown cleanly from all sides.

STYLE (must apply to every view):
- chunky toy-brick / blocky 3D figure, collectible statue look, stylised 3D render, NOT pixel art, NOT voxel noise, NOT smooth
- built only from boxes, wedges and pyramids; crisp edges with a tiny bevel; flat faces
- organic masses ({which parts}) made of MANY SMALL SLIGHTLY TILTED BLOCKS, never a smooth blob
- flat printed square studs on surfaces like a printed grid (slightly lighter squares with a thin darker border),
  NO raised 3D studs, NO bumps, NO cylinders on top
- thin dark ink outline around every part
- FACE: {eyes: size, shape, pupils, highlight; brows: position + angle; mouth: shape, teeth, tongue}
  Expression = {expression described by features, e.g. "cheerful: brows raised and level, mouth corners up, eyes wide"}
- palette of exactly {n} colours + glow, no other colours anywhere:
  MAIN {name} {#hex} ~60% ({where}),
  SECOND {name} {#hex} ~30% ({where}),
  ACCENT {name} {#hex} ~10% ({where}),
  {EXTRA {name} {#hex} ({where only})}
  GLOW {name} {#hex} used ONLY on {small accents list} - never on large surfaces
- {gold bands / trims at: ...}

LAYOUT (one 16:9 landscape sheet, clean light grey background, even soft studio light from the front-top,
soft contact shadows only, no dramatic shadows, no rim glow):
- TOP ROW, same scale, same height, all standing on ONE shared ground line, orthographic, no perspective:
  FRONT view | SIDE view (shows the character's LEFT side, facing image-left) | BACK view | 3/4 FRONT view (turned to its right, ~20% larger)
- BOTTOM ROW: close-up callouts of: {1) face ... 2) ... 3) ...}, and ALWAYS one TOP VIEW box: the whole figure seen
  straight from above (orthographic, no pedestal needed), its front pointing to the image BOTTOM - shows how far
  arms, claws, legs, wings and tail stand away from the body
- bottom-right: colour swatches labelled MAIN / SECOND / ACCENT / {EXTRA /} GLOW with their hex codes
- the figure stands on a display pedestal: {round | octagonal} base, {floor description} studded floor,
  chunky gold rim band, {outer ring of separate small blocks with tiny glowing marks}, props: {props with positions,
  e.g. "two gold coins front-left, one cyan crystal right"}
- small text labels under each view: FRONT, SIDE, BACK, 3/4

EXACT POSITIONS OF ASYMMETRIC PARTS (image terms):
{one line per feature, e.g.
- open claw (character's LEFT claw): FRONT = image right | BACK = image left | SIDE = near side, fully visible | 3/4 = image right
- closed claw (character's RIGHT claw): FRONT = image left | BACK = image right | SIDE = far side, partly hidden | 3/4 = image left}

FIXED STATES (identical in all views): {e.g. chest lid OPEN, mouth OPEN, wings SPREAD}
COUNTS (identical in all views): {e.g. 2 eyes, 2 claws, 4 legs per side = 8 legs, each leg 2 segments, 3 coins, 2 crystals}

CONSISTENCY - KNOWN WEAKNESSES OF IMAGE AIs, AVOID THEM:
1. Every view shows the SAME character with the COUNTS above - count them in every view.
2. Mirroring: follow the EXACT POSITIONS table; the BACK view is a true rear view, so the character's left appears on the IMAGE LEFT.
3. Fixed states never change between views (e.g. an open lid is open in the back view too).
4. Identical proportions in every view: head size, body width, limb length match exactly in height on the shared ground line.
5. Same colours in every view; no colour shifts; nothing outside the palette.
6. The BACK view is fully designed ({back details}) - not a blank or a copy of the front.
7. The SIDE view shows real depth ({depth details}) - not a flattened front view.
8. No perspective distortion in FRONT/SIDE/BACK: no foreshortening, no camera tilt, no wide angle.
9. Nothing cut off by the image border; generous margin; views never overlap; callouts in their own boxes.
10. No motion blur, no glow haze, no particles or smoke covering shapes; glow only as small accents.
11. No smooth or rounded organic surfaces, no realistic fur/scales/wood grain, no texture noise - only blocks and printed studs.
12. Pedestal and its props identical in every view, in the same positions.
13. Expression identical in every view and matching the FACE line (watch the brow angle).
14. No text except view labels and swatch labels; no watermark, no logo, no signature.
15. The TOP VIEW box is a true top-down view of the SAME figure (same counts, same pose, same spread of limbs) -
    not a 3/4 view and not a different pose.

FINAL SELF-CHECK BEFORE OUTPUT: count {key counts} in each of the 4 views and in the TOP VIEW; verify the EXACT POSITIONS table in the
BACK view; verify the FIXED STATES in the BACK view; verify the brows. Fix any mismatch before finishing.

QUALITY: highest detail, sharp edges, clean readable silhouettes, high resolution, 16:9 landscape.
```

BOSS block (insert after STYLE for bosses): `BOSS: 1.5x bulk, menacing face (brows angled down toward the nose, glowing {GLOW} eyes, large square teeth), more glow lines on armour seams, floating parts with dashed orbit rings, round pedestal with a segmented gear-like outer ring.`
PROP/BUILDING callouts: door/lid, windows/details, roof/top, one material close-up; replace FACE with `DETAILS: {...}`.

### A4. Output to the user (German)
1. 3-5 bullet summary of what you decided (category, palette, asymmetries, fixed states).
2. The complete prompt in ONE code block.
   For figures with many small details (bosses, several heads) add a SECOND short prompt for the same chat: a DETAIL SHEET of the same figure,
   8 equal boxes (face front, face side, limbs, armour, wing, tail tip ...), no redesign. In Mode B pass it to `ct.detail_sheet(..., boxes=)`.
   Ask for FRONT / SIDE / BACK WITHOUT the pedestal and for the pedestal in its own box: the masks are clean at once (Mammut: 95/87/86 % in the first round).
3. Tips: use ChatGPT (GPT-Image) or Gemini; attach the reference image; if one view is wrong, reply to the image AI
   with the exact fix in English ("the BACK view shows the open claw on the image right - move it to the image left").
4. "Schick mir das Konzeptbild mit `/blockfigur bau`."

---

## Mode B - `bau`: build from the concept sheet - MEASURED, not eyeballed

Load and follow the skills `stud-style` (rules + `scripts/blocky_kit.py` + `scripts/concept_tools.py`), `plan-first`
(workflow) and, for creatures/bosses, `blocky-animals`. The kit lives in the sibling folder `../stud-style/scripts/`.
Goal: the build must look like the concept, verified by numbers (silhouette overlap per view) AND by eye.

### B1. Analyse the sheet with concept_tools (before writing any geometry)
```python
import concept_tools as ct
sheet = ct.analyze_sheet(CONCEPT, out_dir)          # -> out_dir/concept_views_debug.png
```
- Open `concept_views_debug.png`: green = what counts as the figure, red line = ground. Check every view:
  - wrong number of views (dark marker blocks on the gold rim split one rim into several) -> pass `boxes`;
  - wide, low figures (scorpion, crab, spider): the red line may sit on the floor disc or on the legs ->
    pass `grounds` = the row where the feet meet the floor (the floor disc between the legs must stay out);
  - neighbour pieces reaching into a crop (long tails/wings across the view gap) -> pass `boxes={view: (x0,y0,x1,y1)}`
    (start from `ct.find_views`, then move the edge) and re-run;
  - props on the pedestal counted as figure, or the figure cut at the wrong height -> pass `grounds={view: row}`.
  - daylight between legs or under claws shown green, thin antenna tips not green -> `ct.open_gaps(sheet)` before `score_views`;
- Copy the concept into `<Name>/Konzept/`, the original idea image too.
- Palette: hex codes from the swatches (exact). Map MAIN/SECOND/ACCENT/EXTRA/GLOW -> `bk.palette(...)`.
- Write a **PARTS LIST** into the PLAN: every element visible in the four views AND every callout box, each with its count
  (teeth, segments, fin blades, crystals, glow squares, ...). This list is the detail checklist for B4.
- Proportions: measure, don't guess. From the masks (`sheet[v]["mask"]`) read bbox width/height per view and the
  positions of landmarks (head front, eye row, fin roots, tail tip) as fractions of the figure bbox; convert to BU with
  the target height (creature 2.5 BU, boss 3.5 BU). Put the numbers into the PLAN comments.

### B2. Conflicts between views
Priority: 3/4 view > FRONT > SIDE > BACK > callouts (callouts win only for small details).
Majority vote for counts. The sheet wins over the prompt (e.g. no pillar drawn -> no pillar). Write every resolved
conflict down and tell the user in the final message.

### B3. Build (clean kit parts, sized by the measurements)
- Model folder: `Games/In Arbeit/Blender/Blockfiguren/<Name>/` if that project exists, else `./<Name>/`; script `<name>_build.py`
  copied from `plan-first/scripts/build_template.py`; renders in `<Name>/Renders/`.
- Build with kit parts (`Part.box/prism/spike`, `block_cloud`, blades, segments) - NOT with the voxel hull as final
  geometry: `ct.visual_hull` + `ct.color_voxels` + `ct.hull_to_parts` match the silhouette (80-90 %) but look like a
  noisy voxel blob and lose teeth, segments and patterns. Use the hull only as a proportion reference or for one
  organic mass that has no clean primitive shape.
- Thin parts (fins, wings, blades, ears): orient their FLAT side toward the views where the concept shows them broad;
  a blade seen edge-on is a line and loses the whole area (measured: pectoral fins seen edge-on = -20 % front IoU).
- Detail density: every PARTS LIST entry gets geometry; every main part gets >= 3 secondary details (bands, plates,
  rings, crystals, rivets as printed studs, glow squares). Callout boxes are built 1:1 (shape, count, colour).
- Blender: if the Blender MCP is connected (`get_addon_status`), build in the live scene (only `BK_<Name>` collections
  are touched) and save `<Name>/<name>.blend`; otherwise run headless `blender -b --factory-startup --python <script> -- <Renders> sheet`.
- Preset: from the arguments, else derived from the theme (warm/earth -> sunset, water/ice -> abyss, shadow/magic -> void,
  fire -> lava, light background sheet without theme -> sunset). Dark MAIN colour -> `setup_stage(light=2.0-2.5)`.

### B4. Measured fix loop (repeat until done)
1. `res = ct.score_views(NAME, sheet, out_png)` -> per view: IoU (silhouette overlap after best-fit overlay),
   aspect (model width/height relative to the concept; >1 = too wide) and zones (3x3 grid in IMAGE coordinates of that
   view with > 15 % missing / extra area). The png shows concept | model | diff (grey both, RED missing, BLUE extra).
2. Read the diff image + zones and name concrete causes ("side top-left 55 % missing = head top too low",
   "front mid-left missing = pectoral fin seen edge-on"). Fix the biggest red/blue areas first; aspect errors > 10 %
   before anything else (they shift everything).
3. DETAIL CHECK (the user's top priority): `ct.detail_sheet(CONCEPT, shots, out_png)` puts every close-up box of the
   concept (top row) above a model close-up from the matching angle (bottom row). `shots` = one
   `(target_xyz, azimuth, elevation, distance, lens)` per box, same order as `ct.find_callouts` (None = skip, e.g. the
   swatch box; if `find_callouts` returns fewer boxes than the sheet has, pass `boxes=[...]` read from the sheet). Compare box by box: shape of each detail, count, size relative to its part, colours, glow placement.
   Fix details here even when the IoU is already fine - the silhouette score cannot see teeth, eyes or facets.
4. FACE CHECK (creatures): `ct.face_check(head_centre, out_png)` after every head change - the user looks from low and
   far viewport angles, not only from the hero angle. Eyes must be visible and keep their mood in all 6 tiles.
5. Contact sheet with the concept angles PLUS the top view:
   `bk.contact_sheet(NAME, path, views=((0, 6), (90, 6), (180, 6), (32, 16), (0, 89)))`
   (model faces -Y; azimuth +90 = sees the model's LEFT side like the concept SIDE view; +32 = 3/4 showing its left side;
   elevation 89 = straight from above, front at the image bottom).
   TOP CHECK - every round, not only at the end: compare the model from above with the concept's TOP VIEW box
   (`ct.detail_sheet(CONCEPT, [(centre, 0, 89.9, dist, 50)], out_png, boxes=[top_box])`). The front/side/back
   silhouettes cannot show depth placement: how far arms/claws stand away from the head, the spread of the legs,
   wing and tail angles (Kristallskorpion: claws hugged the head although all 3 scores were fine - the user saw it
   from above). No TOP VIEW in the sheet -> still render it and check spacing and symmetry against the 3/4 view.
   Check by eye what numbers can't see: PARTS LIST counts, colours, face, patterns, asymmetries.
6. Rerun the whole build script, measure again. Keep a table of IoU/aspect per round; if a change makes the numbers
   worse, revert it.
Targets: IoU >= 80 % front and side, >= 75 % back, aspect within +-10 %, top view matches the limb spacing, every PARTS LIST item present, every
close-up box recognisable in the model close-up.
Unchanged scores after a change are not a bug: the change lies INSIDE the silhouette (crystals between bigger ones,
body hidden behind fins) - judge those with the detail sheet. A view whose IoU stays flat for 2 rounds needs a
different kind of fix (proportion, posture, a missing big part), not more small parts.
Stop when the targets are met or 2 rounds bring < 2 points; at most ~6 rounds. Report the final numbers honestly,
with the remaining differences (zones) in words.

### B4b. User feedback rounds
- The user judges from screenshots of the Blender viewport: render the SAME angle (`render_closeups`) before and after.
- A part the user calls odd/ridiculous is REMOVED or rebuilt in a different shape - never just scaled or recoloured.
- One complaint = one targeted fix + a close-up of exactly that area; do not touch areas the user did not mention.
- Save the .blend with `bk.prepare_viewport()` (Material Preview) - in Solid mode the ink outline shells look black.

### B5. Deliver (German, short)
Hero render (1080 px), contact sheet, score png, detail sheet (before/after), IoU/aspect table per round, list of resolved conflicts, remaining
differences, file paths.
Offer next steps: a themed animated plate (showcase `references/plates.md`), `/blockclip` for a video, `roblox-export` for Roblox. Commit if the workspace uses git.

## Rules
- Mode A never touches Blender; Mode B never invents parts that contradict the sheet - additions only where the sheet is silent, and say so.
- Never claim the build matches the sheet without the measured scores AND a visual comparison of the renders.
