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
- BOTTOM ROW: close-up callouts of: {1) face ... 2) ... 3) ... 4) ...}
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

FINAL SELF-CHECK BEFORE OUTPUT: count {key counts} in each of the 4 views; verify the EXACT POSITIONS table in the
BACK view; verify the FIXED STATES in the BACK view; verify the brows. Fix any mismatch before finishing.

QUALITY: highest detail, sharp edges, clean readable silhouettes, high resolution, 16:9 landscape.
```

BOSS block (insert after STYLE for bosses): `BOSS: 1.5x bulk, menacing face (brows angled down toward the nose, glowing {GLOW} eyes, large square teeth), more glow lines on armour seams, floating parts with dashed orbit rings, round pedestal with a segmented gear-like outer ring.`
PROP/BUILDING callouts: door/lid, windows/details, roof/top, one material close-up; replace FACE with `DETAILS: {...}`.

### A4. Output to the user (German)
1. 3-5 bullet summary of what you decided (category, palette, asymmetries, fixed states).
2. The complete prompt in ONE code block.
3. Tips: use ChatGPT (GPT-Image) or Gemini; attach the reference image; if one view is wrong, reply to the image AI
   with the exact fix in English ("the BACK view shows the open claw on the image right - move it to the image left").
4. "Schick mir das Konzeptbild mit `/blockfigur bau`."

---

## Mode B - `bau`: build from the concept sheet

Load and follow the skills `stud-style` (rules + `scripts/blocky_kit.py`), `plan-first` (workflow) and, for creatures/bosses,
`blocky-animals`. The kit lives in the sibling folder `../stud-style/scripts/`.

### B1. Read the sheet (write the result into the PLAN of the build script)
- Palette: take hex codes from the swatches (exact). Map MAIN/SECOND/ACCENT/EXTRA/GLOW → `bk.palette(...)`.
- Proportions: measure in the FRONT and SIDE views relative to total height (ground line → top): head, body, limbs,
  widths and depths. Convert to BU with the target height (default: creature 2.5 BU above the pedestal, boss 3.5 BU).
- Counts and asymmetries: list them and check every view.
- Callouts: use for face, hands/claws, special items.
- Pedestal: shape, floor colour, props and positions.
### B2. Conflicts between views
Priority: 3/4 view > FRONT > SIDE > BACK > callouts (callouts win only for small details).
Majority vote for counts. Write every resolved conflict down and tell the user in the final message
(e.g. "Rückansicht zeigte die Kiste geschlossen - ich habe sie offen gebaut wie in den anderen Ansichten").
### B3. Build
- Model folder: `Games/In Arbeit/Blender/<Name>/` if that project exists, else `./<Name>/`; script `<name>_build.py`
  copied from `plan-first/scripts/build_template.py`; renders in `<Name>/Renders/`.
- Blender: if the Blender MCP is connected (`get_addon_status`), build in the live scene (only `BK_<Name>` collections are touched)
  and save `<Name>/<name>.blend`; otherwise run headless `blender -b --factory-startup --python <script> -- <Renders> sheet`.
- Preset: from the arguments, else derived from the theme (warm/earth → sunset, water/ice → abyss, shadow/magic → void,
  fire → lava, light background sheet without theme → sunset).
### B4. Look-fix loop
Contact sheet with the same angles as the concept: `bk.contact_sheet(NAME, path, views=((0, 6), (90, 6), (180, 6), (32, 16)))`
(model faces -Y; azimuth +90 = camera on +X = sees the model's LEFT side like the concept SIDE view; +32 = 3/4 showing its left side) and compare
view by view with the concept: silhouette, proportions, counts, asymmetries, colours, face. Use the plan-first checklist.
One fix per iteration, max ~5 iterations, then report what still differs.
### B5. Deliver (German, short)
Hero render (1080 px), contact sheet, list of resolved conflicts, remaining differences, file paths.
Offer next steps: `/blockclip` for a video, `roblox-export` for Roblox. Commit if the workspace uses git.

## Rules
- Mode A never touches Blender; Mode B never invents parts that contradict the sheet - additions only where the sheet is silent, and say so.
- Never claim the build matches the sheet without having compared renders.
