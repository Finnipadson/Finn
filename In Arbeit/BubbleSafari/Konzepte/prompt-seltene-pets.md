# Prompts: Vorlagen für die 15 seltenen Pets (Episch / Legendär / Mythisch, Welten 1–5)

Erzeugt von `prompt_seltene_pets.py`. Gleiches Format wie die Kristallwolf-Vorlage (`ansichten-kristallwolf-v2.webp`, `details-kristallwolf-v2.webp`).
Pro Pet 2 Schritte im selben Chat (ChatGPT / Gemini):
1. Ansichten-Blatt: **2 Bilder anhängen** – `tiere-v2-<welt>.webp` (Design) und `ansichten-kristallwolf-v2.webp` (Stil + Aufbau). Speichern als `ansichten-<pet>.webp`.
2. Detail-Blatt: das Ergebnis aus Schritt 1 anhängen. Speichern als `details-<pet>.webp`.
Ist eine Ansicht falsch, der Bild-KI genau den Fehler auf Englisch schreiben (z. B. „the SIDE view shows both eyes – make it a true 90 degree profile“).

## Blütenhirsch (Wiese)

**Schritt 1** – anhängen: `tiere-v2-wiese.webp` + `ansichten-kristallwolf-v2.webp` → speichern als `ansichten-bluetenhirsch.webp`

```
Create ONE character design reference sheet for a 3D game pet that will be rebuilt by hand from this image.
Accuracy and consistency between the views matter more than beauty.

ATTACHED IMAGES:
- image 1 (tiere-v2-wiese.webp): the pet design. Use ONLY the LEFT pet of the BOTTOM row (the deer with blossom antlers). Keep its design, colours, pose,
  accessories and facial expression. Ignore all other pets, particles, sparkles, swirls and ground effects in that image.
- image 2 (ansichten-kristallwolf-v2.webp): the STYLE and LAYOUT to copy exactly (block style, line weight, light, background,
  box layout, labels, swatches). Do NOT copy the wolf itself.

SUBJECT: cute epic meadow pet - a slender golden-brown deer standing calmly on all four legs, head raised and turned to the front, cream chest, belly, inner legs and muzzle, white spots on the back, big branching antlers (each antler 5 tines) overgrown with small pink and white blossoms and green leaves, a garland of pink and white flowers and leaves around the neck that continues along the back to the hip, short cream tail, dark brown hooves.

STYLE (must apply to every view, same as image 2):
- chunky blocky 3D game pet, collectible toy look, stylised 3D render, NOT pixel art, NOT voxel noise, NOT smooth
- body, head and legs built from MANY SMALL SLIGHTLY TILTED BLOCKS of 2-3 shades of one colour (like the wolf's fur),
  never one smooth blob and never a perfect voxel grid
- crystals, horns, claws, teeth and gems are sharp faceted prisms with light/mid/dark facets
- thin dark ink outline around every part, crisp edges with a tiny bevel, flat faces, no raised studs
- FACE: big friendly blue eyes with a white highlight, no brows, small dark nose, closed gentle smile, ears sideways with cream inside. Expression = calm and friendly: eyes wide, mouth corners slightly up.
- palette of exactly these colours + glow, no other colours anywhere:
  MAIN golden brown #C8873C ~60% (body, legs, head),
  SECOND cream #F4E3C3 ~20% (chest, belly, muzzle, spots),
  ACCENT blossom pink #F28DB6 ~10% (blossoms), EXTRA leaf green #64B046 (leaves) and antler brown #7A4E2A (antlers, hooves),
  GLOW none - this pet does not glow (eyes blue #4AB4F0)

LAYOUT (one 16:9 landscape sheet, clean very light grey background, even soft studio light from the front-top,
soft contact shadows only, no dramatic shadows, no rim glow, NO pedestal, NO ground decoration):
- TOP ROW, same scale, same height, all standing on ONE shared ground line, orthographic, no perspective:
  FRONT view | SIDE view (shows the pet's LEFT side, head pointing to image LEFT) | BACK view | 3/4 view (turned to its right, ~10% larger)
- BOTTOM ROW, 6 framed boxes: FACE (head straight from the front) | HEAD SIDE | ANTLER (one antler with its blossoms) | GARLAND (neck and back flowers) | HOOF | TOP VIEW (the whole pet seen
  straight from above, orthographic, head pointing to the image BOTTOM - shows how far legs, antlers and tail stand away from the body)
- right of the bottom row: colour swatches labelled MAIN / SECOND / ACCENT / EXTRA / GLOW with their hex codes
- small text labels under each view and box

EXACT POSITIONS OF ASYMMETRIC PARTS (image terms; the pet's LEFT = image RIGHT in FRONT, image LEFT in BACK, near side in SIDE):
- the flower garland is symmetric; the white back spots are symmetric (no asymmetric parts).

FIXED STATES (identical in all views): head raised, mouth closed, all four hooves on the ground
COUNTS (identical in all views): 4 legs, 2 antlers with 5 tines each, 2 ears, 2 eyes

CONSISTENCY - KNOWN WEAKNESSES OF IMAGE AIs, AVOID THEM:
1. Every view shows the SAME pet with the COUNTS above - count them in every view.
2. Mirroring: follow the EXACT POSITIONS; the BACK view is a true rear view.
3. Fixed states never change between views.
4. Identical proportions in every view: head size, body length, leg length match exactly on the shared ground line.
5. Same colours in every view; nothing outside the palette.
6. The BACK view is fully designed (back spots, garland along the spine, tail) - not a blank or a copy of the front.
7. The SIDE view shows real depth - a true 90 degree profile with only ONE eye visible, not a turned 3/4 view.
8. No perspective distortion in FRONT/SIDE/BACK: no foreshortening, no camera tilt, no wide angle.
9. Nothing cut off by the image border; generous margin; views never overlap; the antlers fit completely inside each view.
10. No particles, sparkles, floating objects, magic swirls, mist, smoke or glow haze anywhere; glow only as small accents.
11. No smooth or rounded organic surfaces, no realistic fur/feathers/scales - only blocks and faceted prisms.
12. Expression identical in every view and matching the FACE line (watch the brow angle).
13. No text except view labels and swatch labels; no watermark, no logo.
14. The TOP VIEW is a true top-down view of the SAME pose - not a 3/4 view.

FINAL SELF-CHECK BEFORE OUTPUT: count legs, antler tines and ears in each of the 4 views and the TOP VIEW; verify the asymmetric parts in the
BACK view. Fix any mismatch before finishing.

QUALITY: highest detail, sharp edges, clean readable silhouettes, high resolution, 16:9 landscape.
```

**Schritt 2** – anhängen: `ansichten-bluetenhirsch.webp` → speichern als `details-bluetenhirsch.webp`

```
Create ONE detail reference sheet for the game pet shown in the attached turnaround sheet (ansichten-bluetenhirsch.webp).
Keep the pet EXACTLY as in the attached sheet: same design, colours, proportions, accessories, counts and facial expression.
Do not redesign, do not add or remove anything.

STYLE (same as the attached sheet): chunky pet built from many small slightly tilted blocks, faceted crystals and claws,
thin dark ink outline, crisp edges, even soft studio light from the front-top, plain very light grey background.
No pedestal, no ground decoration, no particles, no sparkles, no glow haze, no motion lines.

LAYOUT: 16:9 landscape, highest resolution, 2 rows x 4 equal framed boxes with a small label under each box:
row 1: FACE FRONT | FACE SIDE | ANTLER (one antler from the side, count the tines and blossoms) | GARLAND (neck flower garland from the front)
row 2: BACK FLOWERS (flowers along the spine from above) | FRONT LEG + HOOF | TAIL (from behind) | TOP VIEW (whole pet from above, head to the image bottom)
- close-ups are magnified, sharp and orthographic; every box shows only this pet
- nothing overlaps, nothing is cut off by the border

CONSISTENCY - CHECK BEFORE FINISHING:
1. Each close-up shows the SAME part as in the attached sheet with the SAME count (4 legs, 2 antlers with 5 tines each, 2 ears, 2 eyes).
2. Colours match the attached sheet exactly; no new colours.
3. Asymmetric details stay on the same body side: the pet's LEFT side is image RIGHT in FACE FRONT.
4. Expression in FACE FRONT and FACE SIDE is identical to the attached sheet.
```

## Rosenpfau (Wiese)

**Schritt 1** – anhängen: `tiere-v2-wiese.webp` + `ansichten-kristallwolf-v2.webp` → speichern als `ansichten-rosenpfau.webp`

```
Create ONE character design reference sheet for a 3D game pet that will be rebuilt by hand from this image.
Accuracy and consistency between the views matter more than beauty.

ATTACHED IMAGES:
- image 1 (tiere-v2-wiese.webp): the pet design. Use ONLY the MIDDLE pet of the BOTTOM row (the blue peacock with the open tail fan). Keep its design, colours, pose,
  accessories and facial expression. Ignore all other pets, particles, sparkles, swirls and ground effects in that image.
- image 2 (ansichten-kristallwolf-v2.webp): the STYLE and LAYOUT to copy exactly (block style, line weight, light, background,
  box layout, labels, swatches). Do NOT copy the wolf itself.

SUBJECT: cute legendary meadow pet - a proud royal-blue peacock standing on two legs, body facing the front, a HUGE open tail fan standing up behind it like a wheel (11 long feathers, teal with a pink-magenta gem eye in a gold rim at each tip), light blue wing feathers folded at the sides, a crown of pink roses and leaves on the head, a collar of pink roses around the neck, short head crest, small orange-yellow beak, dark navy legs with gold anklets.

STYLE (must apply to every view, same as image 2):
- chunky blocky 3D game pet, collectible toy look, stylised 3D render, NOT pixel art, NOT voxel noise, NOT smooth
- body, head and legs built from MANY SMALL SLIGHTLY TILTED BLOCKS of 2-3 shades of one colour (like the wolf's fur),
  never one smooth blob and never a perfect voxel grid
- crystals, horns, claws, teeth and gems are sharp faceted prisms with light/mid/dark facets
- thin dark ink outline around every part, crisp edges with a tiny bevel, flat faces, no raised studs
- FACE: big blue eyes with a white highlight and a thin white ring, no brows, small yellow-orange beak, calm proud look. Expression = proud: eyes half-open, head held high.
- palette of exactly these colours + glow, no other colours anywhere:
  MAIN royal blue #2E5AD0 ~45% (body, neck, head),
  SECOND teal #2EC2BE ~35% (tail fan, wing tips),
  ACCENT rose pink #F06A9E ~10% (roses, gem eyes), EXTRA gold #FFC21A (gem rims, anklets) and leaf green #5DAE47,
  GLOW magenta #FF6FD8 used ONLY on the 11 gem eyes of the tail - never on large surfaces

LAYOUT (one 16:9 landscape sheet, clean very light grey background, even soft studio light from the front-top,
soft contact shadows only, no dramatic shadows, no rim glow, NO pedestal, NO ground decoration):
- TOP ROW, same scale, same height, all standing on ONE shared ground line, orthographic, no perspective:
  FRONT view | SIDE view (shows the pet's LEFT side, head pointing to image LEFT) | BACK view | 3/4 view (turned to its right, ~10% larger)
- BOTTOM ROW, 6 framed boxes: FACE (head straight from the front) | HEAD SIDE | TAIL FEATHER (one feather with its gem eye) | ROSE CROWN | FOOT | TOP VIEW (the whole pet seen
  straight from above, orthographic, head pointing to the image BOTTOM - shows how far legs, the tail fan and the wings stand away from the body)
- right of the bottom row: colour swatches labelled MAIN / SECOND / ACCENT / EXTRA / GLOW with their hex codes
- small text labels under each view and box

EXACT POSITIONS OF ASYMMETRIC PARTS (image terms; the pet's LEFT = image RIGHT in FRONT, image LEFT in BACK, near side in SIDE):
- no asymmetric parts; the tail fan is symmetric with its middle feather on the centre line.

FIXED STATES (identical in all views): tail fan fully OPEN behind the body, wings folded, beak closed
COUNTS (identical in all views): 2 legs, 11 tail feathers, 11 gem eyes, 2 wings, 2 eyes

CONSISTENCY - KNOWN WEAKNESSES OF IMAGE AIs, AVOID THEM:
1. Every view shows the SAME pet with the COUNTS above - count them in every view.
2. Mirroring: follow the EXACT POSITIONS; the BACK view is a true rear view.
3. Fixed states never change between views.
4. Identical proportions in every view: head size, body length, leg length match exactly on the shared ground line.
5. Same colours in every view; nothing outside the palette.
6. The BACK view is fully designed (back of the tail fan with the feather shafts, wing backs) - not a blank or a copy of the front.
7. The SIDE view shows real depth - a true 90 degree profile with only ONE eye visible, not a turned 3/4 view.
8. No perspective distortion in FRONT/SIDE/BACK: no foreshortening, no camera tilt, no wide angle.
9. Nothing cut off by the image border; generous margin; views never overlap; the tail fan fits completely inside each view.
10. No particles, sparkles, floating objects, magic swirls, mist, smoke or glow haze anywhere; glow only as small accents.
11. No smooth or rounded organic surfaces, no realistic fur/feathers/scales - only blocks and faceted prisms.
12. Expression identical in every view and matching the FACE line (watch the brow angle).
13. No text except view labels and swatch labels; no watermark, no logo.
14. The TOP VIEW is a true top-down view of the SAME pose - not a 3/4 view.

FINAL SELF-CHECK BEFORE OUTPUT: count tail feathers, gem eyes and legs in each of the 4 views and the TOP VIEW; verify the asymmetric parts in the
BACK view. Fix any mismatch before finishing.

QUALITY: highest detail, sharp edges, clean readable silhouettes, high resolution, 16:9 landscape.
```

**Schritt 2** – anhängen: `ansichten-rosenpfau.webp` → speichern als `details-rosenpfau.webp`

```
Create ONE detail reference sheet for the game pet shown in the attached turnaround sheet (ansichten-rosenpfau.webp).
Keep the pet EXACTLY as in the attached sheet: same design, colours, proportions, accessories, counts and facial expression.
Do not redesign, do not add or remove anything.

STYLE (same as the attached sheet): chunky pet built from many small slightly tilted blocks, faceted crystals and claws,
thin dark ink outline, crisp edges, even soft studio light from the front-top, plain very light grey background.
No pedestal, no ground decoration, no particles, no sparkles, no glow haze, no motion lines.

LAYOUT: 16:9 landscape, highest resolution, 2 rows x 4 equal framed boxes with a small label under each box:
row 1: FACE FRONT | FACE SIDE | ROSE CROWN (from the front) | TAIL FEATHER (one feather tip flat from the front: gem eye, gold rim)
row 2: TAIL FAN FROM BEHIND | WING (folded, from the side) | FOOT + ANKLET | TOP VIEW (whole pet from above, head to the image bottom)
- close-ups are magnified, sharp and orthographic; every box shows only this pet
- nothing overlaps, nothing is cut off by the border

CONSISTENCY - CHECK BEFORE FINISHING:
1. Each close-up shows the SAME part as in the attached sheet with the SAME count (2 legs, 11 tail feathers, 11 gem eyes, 2 wings, 2 eyes).
2. Colours match the attached sheet exactly; no new colours.
3. Asymmetric details stay on the same body side: the pet's LEFT side is image RIGHT in FACE FRONT.
4. Expression in FACE FRONT and FACE SIDE is identical to the attached sheet.
```

## Frühlings-Einhorn (Wiese)

**Schritt 1** – anhängen: `tiere-v2-wiese.webp` + `ansichten-kristallwolf-v2.webp` → speichern als `ansichten-fruehlingseinhorn.webp`

```
Create ONE character design reference sheet for a 3D game pet that will be rebuilt by hand from this image.
Accuracy and consistency between the views matter more than beauty.

ATTACHED IMAGES:
- image 1 (tiere-v2-wiese.webp): the pet design. Use ONLY the RIGHT pet of the BOTTOM row (the pastel unicorn). Keep its design, colours, pose,
  accessories and facial expression. Ignore all other pets, particles, sparkles, swirls and ground effects in that image.
- image 2 (ansichten-kristallwolf-v2.webp): the STYLE and LAYOUT to copy exactly (block style, line weight, light, background,
  box layout, labels, swatches). Do NOT copy the wolf itself.

SUBJECT: cute mythic meadow pet - a lavender-white unicorn pony standing on all four legs, head turned to the front, a golden spiral horn, a flowing pastel rainbow mane (pink, yellow, mint, light blue bands) falling to one side of the neck, a matching rainbow tail, a crown of pink and peach flowers on the head, a thick garland of flowers and leaves around the neck, golden hooves.

STYLE (must apply to every view, same as image 2):
- chunky blocky 3D game pet, collectible toy look, stylised 3D render, NOT pixel art, NOT voxel noise, NOT smooth
- body, head and legs built from MANY SMALL SLIGHTLY TILTED BLOCKS of 2-3 shades of one colour (like the wolf's fur),
  never one smooth blob and never a perfect voxel grid
- crystals, horns, claws, teeth and gems are sharp faceted prisms with light/mid/dark facets
- thin dark ink outline around every part, crisp edges with a tiny bevel, flat faces, no raised studs
- FACE: big light-blue eyes with long dark lashes and a white highlight, no brows, small pink nostrils, closed sweet smile, pink ears. Expression = sweet and happy: eyes wide, mouth corners up.
- palette of exactly these colours + glow, no other colours anywhere:
  MAIN lavender white #EDE2F6 ~55% (body, head, legs),
  SECOND pastel pink #F7A8D2 ~20% (mane band, flowers, ears),
  ACCENT gold #FFC21A ~10% (horn, hooves), EXTRA rainbow bands mint #8EE8C8, yellow #FFE27A, light blue #9AD4FF and leaf green #6DBA52,
  GLOW soft gold #FFE58A used ONLY on the horn tip - never on large surfaces

LAYOUT (one 16:9 landscape sheet, clean very light grey background, even soft studio light from the front-top,
soft contact shadows only, no dramatic shadows, no rim glow, NO pedestal, NO ground decoration):
- TOP ROW, same scale, same height, all standing on ONE shared ground line, orthographic, no perspective:
  FRONT view | SIDE view (shows the pet's LEFT side, head pointing to image LEFT) | BACK view | 3/4 view (turned to its right, ~10% larger)
- BOTTOM ROW, 6 framed boxes: FACE (head straight from the front) | HEAD SIDE | HORN + FLOWER CROWN | MANE | HOOF | TOP VIEW (the whole pet seen
  straight from above, orthographic, head pointing to the image BOTTOM - shows how far legs, mane and tail stand away from the body)
- right of the bottom row: colour swatches labelled MAIN / SECOND / ACCENT / EXTRA / GLOW with their hex codes
- small text labels under each view and box

EXACT POSITIONS OF ASYMMETRIC PARTS (image terms; the pet's LEFT = image RIGHT in FRONT, image LEFT in BACK, near side in SIDE):
- the mane falls on the pet's RIGHT side of the neck: FRONT = image left | BACK = image right | SIDE = far side, only its top edge visible

FIXED STATES (identical in all views): mouth closed, all four hooves on the ground, tail hanging down in a soft S
COUNTS (identical in all views): 4 legs, 1 horn, 2 ears, 2 eyes, 5 mane colour bands

CONSISTENCY - KNOWN WEAKNESSES OF IMAGE AIs, AVOID THEM:
1. Every view shows the SAME pet with the COUNTS above - count them in every view.
2. Mirroring: follow the EXACT POSITIONS; the BACK view is a true rear view.
3. Fixed states never change between views.
4. Identical proportions in every view: head size, body length, leg length match exactly on the shared ground line.
5. Same colours in every view; nothing outside the palette.
6. The BACK view is fully designed (mane from behind, tail, garland bow) - not a blank or a copy of the front.
7. The SIDE view shows real depth - a true 90 degree profile with only ONE eye visible, not a turned 3/4 view.
8. No perspective distortion in FRONT/SIDE/BACK: no foreshortening, no camera tilt, no wide angle.
9. Nothing cut off by the image border; generous margin; views never overlap; no rainbow trails, the mane and tail are solid blocks, not effects.
10. No particles, sparkles, floating objects, magic swirls, mist, smoke or glow haze anywhere; glow only as small accents.
11. No smooth or rounded organic surfaces, no realistic fur/feathers/scales - only blocks and faceted prisms.
12. Expression identical in every view and matching the FACE line (watch the brow angle).
13. No text except view labels and swatch labels; no watermark, no logo.
14. The TOP VIEW is a true top-down view of the SAME pose - not a 3/4 view.

FINAL SELF-CHECK BEFORE OUTPUT: count legs, ears and the horn in each of the 4 views and the TOP VIEW; verify the asymmetric parts in the
BACK view. Fix any mismatch before finishing.

QUALITY: highest detail, sharp edges, clean readable silhouettes, high resolution, 16:9 landscape.
```

**Schritt 2** – anhängen: `ansichten-fruehlingseinhorn.webp` → speichern als `details-fruehlingseinhorn.webp`

```
Create ONE detail reference sheet for the game pet shown in the attached turnaround sheet (ansichten-fruehlingseinhorn.webp).
Keep the pet EXACTLY as in the attached sheet: same design, colours, proportions, accessories, counts and facial expression.
Do not redesign, do not add or remove anything.

STYLE (same as the attached sheet): chunky pet built from many small slightly tilted blocks, faceted crystals and claws,
thin dark ink outline, crisp edges, even soft studio light from the front-top, plain very light grey background.
No pedestal, no ground decoration, no particles, no sparkles, no glow haze, no motion lines.

LAYOUT: 16:9 landscape, highest resolution, 2 rows x 4 equal framed boxes with a small label under each box:
row 1: FACE FRONT | FACE SIDE | HORN + FLOWER CROWN (from the front) | NECK GARLAND (from the front)
row 2: MANE (from the side, show the colour bands) | TAIL (from the side) | HOOF | TOP VIEW (whole pet from above, head to the image bottom)
- close-ups are magnified, sharp and orthographic; every box shows only this pet
- nothing overlaps, nothing is cut off by the border

CONSISTENCY - CHECK BEFORE FINISHING:
1. Each close-up shows the SAME part as in the attached sheet with the SAME count (4 legs, 1 horn, 2 ears, 2 eyes, 5 mane colour bands).
2. Colours match the attached sheet exactly; no new colours.
3. Asymmetric details stay on the same body side: the pet's LEFT side is image RIGHT in FACE FRONT.
4. Expression in FACE FRONT and FACE SIDE is identical to the attached sheet.
```

## Glimmer-Eule (Pilzwald)

**Schritt 1** – anhängen: `tiere-v2-pilzwald.webp` + `ansichten-kristallwolf-v2.webp` → speichern als `ansichten-glimmereule.webp`

```
Create ONE character design reference sheet for a 3D game pet that will be rebuilt by hand from this image.
Accuracy and consistency between the views matter more than beauty.

ATTACHED IMAGES:
- image 1 (tiere-v2-pilzwald.webp): the pet design. Use ONLY the LEFT pet of the BOTTOM row (the owl with mushrooms and twig antlers). Keep its design, colours, pose,
  accessories and facial expression. Ignore all other pets, particles, sparkles, swirls and ground effects in that image.
- image 2 (ansichten-kristallwolf-v2.webp): the STYLE and LAYOUT to copy exactly (block style, line weight, light, background,
  box layout, labels, swatches). Do NOT copy the wolf itself.

SUBJECT: cute epic mushroom-forest pet - a round chunky owl standing upright on two feet, brown-purple feathers, cream face disc and chest, two small twig antlers on the head with moss and two tiny red white-dotted toadstools, moss and leaves on the shoulders, small red toadstools on both wings, wings folded at the sides with purple feather tips ending in small glowing yellow dots, yellow talons.

STYLE (must apply to every view, same as image 2):
- chunky blocky 3D game pet, collectible toy look, stylised 3D render, NOT pixel art, NOT voxel noise, NOT smooth
- body, head and legs built from MANY SMALL SLIGHTLY TILTED BLOCKS of 2-3 shades of one colour (like the wolf's fur),
  never one smooth blob and never a perfect voxel grid
- crystals, horns, claws, teeth and gems are sharp faceted prisms with light/mid/dark facets
- thin dark ink outline around every part, crisp edges with a tiny bevel, flat faces, no raised studs
- FACE: HUGE round yellow-orange eyes with black pupils and a white highlight, dark purple brows angled slightly down to the beak, small hooked yellow beak. Expression = wise and alert: eyes wide open, brows slightly lowered.
- palette of exactly these colours + glow, no other colours anywhere:
  MAIN warm brown #7A5236 ~40% (body, head),
  SECOND purple #7B4FA0 ~25% (wings, brows),
  ACCENT cream #F0DDBE ~15% (face disc, chest), EXTRA moss green #5E9E3A and toadstool red #E0352B with white dots,
  GLOW warm yellow #FFD84A used ONLY on the eyes and the 6 wing-tip dots - never on large surfaces

LAYOUT (one 16:9 landscape sheet, clean very light grey background, even soft studio light from the front-top,
soft contact shadows only, no dramatic shadows, no rim glow, NO pedestal, NO ground decoration):
- TOP ROW, same scale, same height, all standing on ONE shared ground line, orthographic, no perspective:
  FRONT view | SIDE view (shows the pet's LEFT side, head pointing to image LEFT) | BACK view | 3/4 view (turned to its right, ~10% larger)
- BOTTOM ROW, 6 framed boxes: FACE (head straight from the front) | HEAD SIDE | TWIG ANTLERS + TOADSTOOLS | WING | TALONS | TOP VIEW (the whole pet seen
  straight from above, orthographic, head pointing to the image BOTTOM - shows how far legs, wings and twig antlers stand away from the body)
- right of the bottom row: colour swatches labelled MAIN / SECOND / ACCENT / EXTRA / GLOW with their hex codes
- small text labels under each view and box

EXACT POSITIONS OF ASYMMETRIC PARTS (image terms; the pet's LEFT = image RIGHT in FRONT, image LEFT in BACK, near side in SIDE):
- no asymmetric parts (mushrooms are mirrored on both sides).

FIXED STATES (identical in all views): wings folded at the sides, beak closed, both feet on the ground
COUNTS (identical in all views): 2 eyes, 2 twig antlers, 2 head toadstools, 2 wings, 6 glowing wing dots, 2 feet with 4 talons each

CONSISTENCY - KNOWN WEAKNESSES OF IMAGE AIs, AVOID THEM:
1. Every view shows the SAME pet with the COUNTS above - count them in every view.
2. Mirroring: follow the EXACT POSITIONS; the BACK view is a true rear view.
3. Fixed states never change between views.
4. Identical proportions in every view: head size, body length, leg length match exactly on the shared ground line.
5. Same colours in every view; nothing outside the palette.
6. The BACK view is fully designed (back feathers, moss and toadstools on the back, short tail feathers) - not a blank or a copy of the front.
7. The SIDE view shows real depth - a true 90 degree profile with only ONE eye visible, not a turned 3/4 view.
8. No perspective distortion in FRONT/SIDE/BACK: no foreshortening, no camera tilt, no wide angle.
9. Nothing cut off by the image border; generous margin; views never overlap; 
10. No particles, sparkles, floating objects, magic swirls, mist, smoke or glow haze anywhere; glow only as small accents.
11. No smooth or rounded organic surfaces, no realistic fur/feathers/scales - only blocks and faceted prisms.
12. Expression identical in every view and matching the FACE line (watch the brow angle).
13. No text except view labels and swatch labels; no watermark, no logo.
14. The TOP VIEW is a true top-down view of the SAME pose - not a 3/4 view.

FINAL SELF-CHECK BEFORE OUTPUT: count eyes, toadstools, wing dots and talons in each of the 4 views and the TOP VIEW; verify the asymmetric parts in the
BACK view. Fix any mismatch before finishing.

QUALITY: highest detail, sharp edges, clean readable silhouettes, high resolution, 16:9 landscape.
```

**Schritt 2** – anhängen: `ansichten-glimmereule.webp` → speichern als `details-glimmereule.webp`

```
Create ONE detail reference sheet for the game pet shown in the attached turnaround sheet (ansichten-glimmereule.webp).
Keep the pet EXACTLY as in the attached sheet: same design, colours, proportions, accessories, counts and facial expression.
Do not redesign, do not add or remove anything.

STYLE (same as the attached sheet): chunky pet built from many small slightly tilted blocks, faceted crystals and claws,
thin dark ink outline, crisp edges, even soft studio light from the front-top, plain very light grey background.
No pedestal, no ground decoration, no particles, no sparkles, no glow haze, no motion lines.

LAYOUT: 16:9 landscape, highest resolution, 2 rows x 4 equal framed boxes with a small label under each box:
row 1: FACE FRONT | FACE SIDE | TWIG ANTLERS (head from above-front, toadstools) | WING (folded, from the side, feather tips with glow dots)
row 2: SHOULDER MOSS + TOADSTOOL | TALONS (from the front) | BACK (from behind) | TOP VIEW (whole pet from above, head to the image bottom)
- close-ups are magnified, sharp and orthographic; every box shows only this pet
- nothing overlaps, nothing is cut off by the border

CONSISTENCY - CHECK BEFORE FINISHING:
1. Each close-up shows the SAME part as in the attached sheet with the SAME count (2 eyes, 2 twig antlers, 2 head toadstools, 2 wings, 6 glowing wing dots, 2 feet with 4 talons each).
2. Colours match the attached sheet exactly; no new colours.
3. Asymmetric details stay on the same body side: the pet's LEFT side is image RIGHT in FACE FRONT.
4. Expression in FACE FRONT and FACE SIDE is identical to the attached sheet.
```

## Pilzkönig-Bär (Pilzwald)

**Schritt 1** – anhängen: `tiere-v2-pilzwald.webp` + `ansichten-kristallwolf-v2.webp` → speichern als `ansichten-pilzkoenigbaer.webp`

```
Create ONE character design reference sheet for a 3D game pet that will be rebuilt by hand from this image.
Accuracy and consistency between the views matter more than beauty.

ATTACHED IMAGES:
- image 1 (tiere-v2-pilzwald.webp): the pet design. Use ONLY the MIDDLE pet of the BOTTOM row (the brown bear with crown and mushroom cape). Keep its design, colours, pose,
  accessories and facial expression. Ignore all other pets, particles, sparkles, swirls and ground effects in that image.
- image 2 (ansichten-kristallwolf-v2.webp): the STYLE and LAYOUT to copy exactly (block style, line weight, light, background,
  box layout, labels, swatches). Do NOT copy the wolf itself.

SUBJECT: legendary mushroom-forest pet - a big strong brown bear standing on all four legs, a golden crown with three red white-dotted toadstools on its head, a royal cape draped over the back that looks like a red toadstool cap (red with white dots, cream fur trim with dark spots) reaching down to the hind legs, a gold clasp with an orange-yellow gem on the chest, moss and leaves on the shoulders, dark brown paws with green moss bands around the wrists.

STYLE (must apply to every view, same as image 2):
- chunky blocky 3D game pet, collectible toy look, stylised 3D render, NOT pixel art, NOT voxel noise, NOT smooth
- body, head and legs built from MANY SMALL SLIGHTLY TILTED BLOCKS of 2-3 shades of one colour (like the wolf's fur),
  never one smooth blob and never a perfect voxel grid
- crystals, horns, claws, teeth and gems are sharp faceted prisms with light/mid/dark facets
- thin dark ink outline around every part, crisp edges with a tiny bevel, flat faces, no raised studs
- FACE: small golden-yellow eyes with a highlight, thick dark brows angled down to the nose, tan muzzle with a black nose, mouth closed. Expression = stern and royal: brows lowered, mouth a straight line.
- palette of exactly these colours + glow, no other colours anywhere:
  MAIN bear brown #6B4228 ~45% (body, head, legs),
  SECOND toadstool red #D7322A ~30% (cape, toadstools),
  ACCENT gold #FFC21A ~10% (crown, clasp), EXTRA cream #F2E2C8 (cape trim, dots, muzzle) and moss green #5C9C38,
  GLOW amber #FFB43A used ONLY on the chest gem and the eyes - never on large surfaces

LAYOUT (one 16:9 landscape sheet, clean very light grey background, even soft studio light from the front-top,
soft contact shadows only, no dramatic shadows, no rim glow, NO pedestal, NO ground decoration):
- TOP ROW, same scale, same height, all standing on ONE shared ground line, orthographic, no perspective:
  FRONT view | SIDE view (shows the pet's LEFT side, head pointing to image LEFT) | BACK view | 3/4 view (turned to its right, ~10% larger)
- BOTTOM ROW, 6 framed boxes: FACE (head straight from the front) | HEAD SIDE | CROWN + TOADSTOOLS | CAPE (from behind) | PAW | TOP VIEW (the whole pet seen
  straight from above, orthographic, head pointing to the image BOTTOM - shows how far legs, the cape stand away from the body)
- right of the bottom row: colour swatches labelled MAIN / SECOND / ACCENT / EXTRA / GLOW with their hex codes
- small text labels under each view and box

EXACT POSITIONS OF ASYMMETRIC PARTS (image terms; the pet's LEFT = image RIGHT in FRONT, image LEFT in BACK, near side in SIDE):
- no asymmetric parts.

FIXED STATES (identical in all views): cape draped over the back, mouth closed, all four paws on the ground
COUNTS (identical in all views): 4 legs, 3 crown toadstools, 1 chest gem, 2 ears, 2 eyes

CONSISTENCY - KNOWN WEAKNESSES OF IMAGE AIs, AVOID THEM:
1. Every view shows the SAME pet with the COUNTS above - count them in every view.
2. Mirroring: follow the EXACT POSITIONS; the BACK view is a true rear view.
3. Fixed states never change between views.
4. Identical proportions in every view: head size, body length, leg length match exactly on the shared ground line.
5. Same colours in every view; nothing outside the palette.
6. The BACK view is fully designed (the whole cape with its dots and fur trim) - not a blank or a copy of the front.
7. The SIDE view shows real depth - a true 90 degree profile with only ONE eye visible, not a turned 3/4 view.
8. No perspective distortion in FRONT/SIDE/BACK: no foreshortening, no camera tilt, no wide angle.
9. Nothing cut off by the image border; generous margin; views never overlap; 
10. No particles, sparkles, floating objects, magic swirls, mist, smoke or glow haze anywhere; glow only as small accents.
11. No smooth or rounded organic surfaces, no realistic fur/feathers/scales - only blocks and faceted prisms.
12. Expression identical in every view and matching the FACE line (watch the brow angle).
13. No text except view labels and swatch labels; no watermark, no logo.
14. The TOP VIEW is a true top-down view of the SAME pose - not a 3/4 view.

FINAL SELF-CHECK BEFORE OUTPUT: count legs, crown toadstools and cape dots in each of the 4 views and the TOP VIEW; verify the asymmetric parts in the
BACK view. Fix any mismatch before finishing.

QUALITY: highest detail, sharp edges, clean readable silhouettes, high resolution, 16:9 landscape.
```

**Schritt 2** – anhängen: `ansichten-pilzkoenigbaer.webp` → speichern als `details-pilzkoenigbaer.webp`

```
Create ONE detail reference sheet for the game pet shown in the attached turnaround sheet (ansichten-pilzkoenigbaer.webp).
Keep the pet EXACTLY as in the attached sheet: same design, colours, proportions, accessories, counts and facial expression.
Do not redesign, do not add or remove anything.

STYLE (same as the attached sheet): chunky pet built from many small slightly tilted blocks, faceted crystals and claws,
thin dark ink outline, crisp edges, even soft studio light from the front-top, plain very light grey background.
No pedestal, no ground decoration, no particles, no sparkles, no glow haze, no motion lines.

LAYOUT: 16:9 landscape, highest resolution, 2 rows x 4 equal framed boxes with a small label under each box:
row 1: FACE FRONT | FACE SIDE | CROWN (from the front, 3 toadstools) | CHEST CLASP + GEM
row 2: CAPE FROM BEHIND (dots, fur trim) | SHOULDER MOSS | FRONT PAW + MOSS BAND | TOP VIEW (whole pet from above, head to the image bottom)
- close-ups are magnified, sharp and orthographic; every box shows only this pet
- nothing overlaps, nothing is cut off by the border

CONSISTENCY - CHECK BEFORE FINISHING:
1. Each close-up shows the SAME part as in the attached sheet with the SAME count (4 legs, 3 crown toadstools, 1 chest gem, 2 ears, 2 eyes).
2. Colours match the attached sheet exactly; no new colours.
3. Asymmetric details stay on the same body side: the pet's LEFT side is image RIGHT in FACE FRONT.
4. Expression in FACE FRONT and FACE SIDE is identical to the attached sheet.
```

## Wurzelgeist-Elch (Pilzwald)

**Schritt 1** – anhängen: `tiere-v2-pilzwald.webp` + `ansichten-kristallwolf-v2.webp` → speichern als `ansichten-wurzelgeistelch.webp`

```
Create ONE character design reference sheet for a 3D game pet that will be rebuilt by hand from this image.
Accuracy and consistency between the views matter more than beauty.

ATTACHED IMAGES:
- image 1 (tiere-v2-pilzwald.webp): the pet design. Use ONLY the RIGHT pet of the BOTTOM row (the wooden elk spirit with glowing veins). Keep its design, colours, pose,
  accessories and facial expression. Ignore all other pets, particles, sparkles, swirls and ground effects in that image.
- image 2 (ansichten-kristallwolf-v2.webp): the STYLE and LAYOUT to copy exactly (block style, line weight, light, background,
  box layout, labels, swatches). Do NOT copy the wolf itself.

SUBJECT: mythic mushroom-forest pet - a big elk made of dark bark and wood blocks, glowing yellow vein cracks running over body, legs and head, huge branching root antlers (each antler 4 branches) with two small glowing lanterns hanging from them, moss, leaves and three small red toadstools on the back and neck, a beard of moss under the chin, stepping forward with its LEFT front leg raised.

STYLE (must apply to every view, same as image 2):
- chunky blocky 3D game pet, collectible toy look, stylised 3D render, NOT pixel art, NOT voxel noise, NOT smooth
- body, head and legs built from MANY SMALL SLIGHTLY TILTED BLOCKS of 2-3 shades of one colour (like the wolf's fur),
  never one smooth blob and never a perfect voxel grid
- crystals, horns, claws, teeth and gems are sharp faceted prisms with light/mid/dark facets
- thin dark ink outline around every part, crisp edges with a tiny bevel, flat faces, no raised studs
- FACE: glowing yellow eyes without pupils, heavy bark brows angled down to the nose, dark muzzle, mouth closed. Expression = ancient and stern: brows lowered, eyes narrow and glowing.
- palette of exactly these colours + glow, no other colours anywhere:
  MAIN bark brown #5A3A22 ~55% (body, legs, head),
  SECOND moss green #5E9A34 ~25% (moss, leaves),
  ACCENT antler brown #7B5434 ~10% (antlers), EXTRA toadstool red #D8352A with cream #F2E4C8 dots,
  GLOW warm yellow #FFD447 used ONLY on the thin vein cracks, the eyes and the 2 lanterns - never on large surfaces

LAYOUT (one 16:9 landscape sheet, clean very light grey background, even soft studio light from the front-top,
soft contact shadows only, no dramatic shadows, no rim glow, NO pedestal, NO ground decoration):
- TOP ROW, same scale, same height, all standing on ONE shared ground line, orthographic, no perspective:
  FRONT view | SIDE view (shows the pet's LEFT side, head pointing to image LEFT) | BACK view | 3/4 view (turned to its right, ~10% larger)
- BOTTOM ROW, 6 framed boxes: FACE (head straight from the front) | HEAD SIDE | ANTLER + LANTERN | GLOWING VEINS (leg close-up) | HOOF | TOP VIEW (the whole pet seen
  straight from above, orthographic, head pointing to the image BOTTOM - shows how far legs, antlers and the raised leg stand away from the body)
- right of the bottom row: colour swatches labelled MAIN / SECOND / ACCENT / EXTRA / GLOW with their hex codes
- small text labels under each view and box

EXACT POSITIONS OF ASYMMETRIC PARTS (image terms; the pet's LEFT = image RIGHT in FRONT, image LEFT in BACK, near side in SIDE):
- raised front leg = the elk's LEFT front leg: FRONT = image right | BACK = image left | SIDE = near side, fully visible | 3/4 = image right
- lanterns: one on each antler (symmetric)

FIXED STATES (identical in all views): LEFT front leg raised, mouth closed, the other three hooves on the ground
COUNTS (identical in all views): 4 legs, 2 antlers with 4 branches each, 2 lanterns, 3 toadstools, 2 eyes

CONSISTENCY - KNOWN WEAKNESSES OF IMAGE AIs, AVOID THEM:
1. Every view shows the SAME pet with the COUNTS above - count them in every view.
2. Mirroring: follow the EXACT POSITIONS; the BACK view is a true rear view.
3. Fixed states never change between views.
4. Identical proportions in every view: head size, body length, leg length match exactly on the shared ground line.
5. Same colours in every view; nothing outside the palette.
6. The BACK view is fully designed (moss and toadstools on the back, veins, short tail) - not a blank or a copy of the front.
7. The SIDE view shows real depth - a true 90 degree profile with only ONE eye visible, not a turned 3/4 view.
8. No perspective distortion in FRONT/SIDE/BACK: no foreshortening, no camera tilt, no wide angle.
9. Nothing cut off by the image border; generous margin; views never overlap; the antlers fit completely inside each view.
10. No particles, sparkles, floating objects, magic swirls, mist, smoke or glow haze anywhere; glow only as small accents.
11. No smooth or rounded organic surfaces, no realistic fur/feathers/scales - only blocks and faceted prisms.
12. Expression identical in every view and matching the FACE line (watch the brow angle).
13. No text except view labels and swatch labels; no watermark, no logo.
14. The TOP VIEW is a true top-down view of the SAME pose - not a 3/4 view.

FINAL SELF-CHECK BEFORE OUTPUT: count legs, antler branches, lanterns and toadstools in each of the 4 views and the TOP VIEW; verify the asymmetric parts in the
BACK view. Fix any mismatch before finishing.

QUALITY: highest detail, sharp edges, clean readable silhouettes, high resolution, 16:9 landscape.
```

**Schritt 2** – anhängen: `ansichten-wurzelgeistelch.webp` → speichern als `details-wurzelgeistelch.webp`

```
Create ONE detail reference sheet for the game pet shown in the attached turnaround sheet (ansichten-wurzelgeistelch.webp).
Keep the pet EXACTLY as in the attached sheet: same design, colours, proportions, accessories, counts and facial expression.
Do not redesign, do not add or remove anything.

STYLE (same as the attached sheet): chunky pet built from many small slightly tilted blocks, faceted crystals and claws,
thin dark ink outline, crisp edges, even soft studio light from the front-top, plain very light grey background.
No pedestal, no ground decoration, no particles, no sparkles, no glow haze, no motion lines.

LAYOUT: 16:9 landscape, highest resolution, 2 rows x 4 equal framed boxes with a small label under each box:
row 1: FACE FRONT | FACE SIDE | ANTLER (one antler with its lantern, from the front) | BACK MOSS + TOADSTOOLS (from above)
row 2: GLOWING VEINS (side of the body) | RAISED FRONT LEG + HOOF | TAIL (from behind) | TOP VIEW (whole pet from above, head to the image bottom)
- close-ups are magnified, sharp and orthographic; every box shows only this pet
- nothing overlaps, nothing is cut off by the border

CONSISTENCY - CHECK BEFORE FINISHING:
1. Each close-up shows the SAME part as in the attached sheet with the SAME count (4 legs, 2 antlers with 4 branches each, 2 lanterns, 3 toadstools, 2 eyes).
2. Colours match the attached sheet exactly; no new colours.
3. Asymmetric details stay on the same body side: the pet's LEFT side is image RIGHT in FACE FRONT.
4. Expression in FACE FRONT and FACE SIDE is identical to the attached sheet.
```

## Seerosen-Krokodil (Sumpf)

**Schritt 1** – anhängen: `tiere-v2-sumpf.webp` + `ansichten-kristallwolf-v2.webp` → speichern als `ansichten-seerosenkrokodil.webp`

```
Create ONE character design reference sheet for a 3D game pet that will be rebuilt by hand from this image.
Accuracy and consistency between the views matter more than beauty.

ATTACHED IMAGES:
- image 1 (tiere-v2-sumpf.webp): the pet design. Use ONLY the LEFT pet of the BOTTOM row (the green crocodile with the lily pad). Keep its design, colours, pose,
  accessories and facial expression. Ignore all other pets, particles, sparkles, swirls and ground effects in that image.
- image 2 (ansichten-kristallwolf-v2.webp): the STYLE and LAYOUT to copy exactly (block style, line weight, light, background,
  box layout, labels, swatches). Do NOT copy the wolf itself.

SUBJECT: epic swamp pet - a long low green crocodile standing on four short bent legs, head facing the front, WIDE OPEN jaws with many white triangle teeth and a pink mouth inside, cream belly and lower jaw, a ridged back of raised dark green scale blocks, a big lily pad with one pink lotus flower lying on its back between the shoulders, moss patches on the back, long tail with a row of ridges.

STYLE (must apply to every view, same as image 2):
- chunky blocky 3D game pet, collectible toy look, stylised 3D render, NOT pixel art, NOT voxel noise, NOT smooth
- body, head and legs built from MANY SMALL SLIGHTLY TILTED BLOCKS of 2-3 shades of one colour (like the wolf's fur),
  never one smooth blob and never a perfect voxel grid
- crystals, horns, claws, teeth and gems are sharp faceted prisms with light/mid/dark facets
- thin dark ink outline around every part, crisp edges with a tiny bevel, flat faces, no raised studs
- FACE: yellow eyes with a black slit pupil set on top of the head, dark green brow ridges angled down to the snout. Expression = hungry and grumpy: brows lowered, jaws wide open.
- palette of exactly these colours + glow, no other colours anywhere:
  MAIN crocodile green #4E9A3A ~55% (body, head, legs, tail),
  SECOND dark green #2F6B2A ~20% (back ridges, scales),
  ACCENT cream #EEE2B8 ~15% (belly, lower jaw, teeth), EXTRA mouth pink #E6747E and lotus pink #F49AC8,
  GLOW yellow #FFE45A used ONLY on the eyes - never on large surfaces

LAYOUT (one 16:9 landscape sheet, clean very light grey background, even soft studio light from the front-top,
soft contact shadows only, no dramatic shadows, no rim glow, NO pedestal, NO ground decoration):
- TOP ROW, same scale, same height, all standing on ONE shared ground line, orthographic, no perspective:
  FRONT view | SIDE view (shows the pet's LEFT side, head pointing to image LEFT) | BACK view | 3/4 view (turned to its right, ~10% larger)
- BOTTOM ROW, 6 framed boxes: FACE (head straight from the front) | HEAD SIDE | OPEN JAWS (from the side) | LILY PAD + LOTUS | FOOT | TOP VIEW (the whole pet seen
  straight from above, orthographic, head pointing to the image BOTTOM - shows how far legs, legs and tail stand away from the body)
- right of the bottom row: colour swatches labelled MAIN / SECOND / ACCENT / EXTRA / GLOW with their hex codes
- small text labels under each view and box

EXACT POSITIONS OF ASYMMETRIC PARTS (image terms; the pet's LEFT = image RIGHT in FRONT, image LEFT in BACK, near side in SIDE):
- no asymmetric parts (the lotus sits on the centre line).

FIXED STATES (identical in all views): jaws WIDE OPEN, tail straight back with a slight curve
COUNTS (identical in all views): 4 legs with 4 claws each, 1 lily pad, 1 lotus, 2 eyes, 10 teeth per jaw side

CONSISTENCY - KNOWN WEAKNESSES OF IMAGE AIs, AVOID THEM:
1. Every view shows the SAME pet with the COUNTS above - count them in every view.
2. Mirroring: follow the EXACT POSITIONS; the BACK view is a true rear view.
3. Fixed states never change between views.
4. Identical proportions in every view: head size, body length, leg length match exactly on the shared ground line.
5. Same colours in every view; nothing outside the palette.
6. The BACK view is fully designed (back ridges, lily pad from behind, tail ridges) - not a blank or a copy of the front.
7. The SIDE view shows real depth - a true 90 degree profile with only ONE eye visible, not a turned 3/4 view.
8. No perspective distortion in FRONT/SIDE/BACK: no foreshortening, no camera tilt, no wide angle.
9. Nothing cut off by the image border; generous margin; views never overlap; the long tail fits completely inside each view.
10. No particles, sparkles, floating objects, magic swirls, mist, smoke or glow haze anywhere; glow only as small accents.
11. No smooth or rounded organic surfaces, no realistic fur/feathers/scales - only blocks and faceted prisms.
12. Expression identical in every view and matching the FACE line (watch the brow angle).
13. No text except view labels and swatch labels; no watermark, no logo.
14. The TOP VIEW is a true top-down view of the SAME pose - not a 3/4 view.

FINAL SELF-CHECK BEFORE OUTPUT: count legs, teeth and back ridges in each of the 4 views and the TOP VIEW; verify the asymmetric parts in the
BACK view. Fix any mismatch before finishing.

QUALITY: highest detail, sharp edges, clean readable silhouettes, high resolution, 16:9 landscape.
```

**Schritt 2** – anhängen: `ansichten-seerosenkrokodil.webp` → speichern als `details-seerosenkrokodil.webp`

```
Create ONE detail reference sheet for the game pet shown in the attached turnaround sheet (ansichten-seerosenkrokodil.webp).
Keep the pet EXACTLY as in the attached sheet: same design, colours, proportions, accessories, counts and facial expression.
Do not redesign, do not add or remove anything.

STYLE (same as the attached sheet): chunky pet built from many small slightly tilted blocks, faceted crystals and claws,
thin dark ink outline, crisp edges, even soft studio light from the front-top, plain very light grey background.
No pedestal, no ground decoration, no particles, no sparkles, no glow haze, no motion lines.

LAYOUT: 16:9 landscape, highest resolution, 2 rows x 4 equal framed boxes with a small label under each box:
row 1: FACE FRONT (open jaws) | FACE SIDE (open jaws, count the teeth) | LILY PAD + LOTUS (from above) | BACK RIDGES (from the side)
row 2: TAIL (from above) | FRONT FOOT (from the front) | BELLY (from below) | TOP VIEW (whole pet from above, head to the image bottom)
- close-ups are magnified, sharp and orthographic; every box shows only this pet
- nothing overlaps, nothing is cut off by the border

CONSISTENCY - CHECK BEFORE FINISHING:
1. Each close-up shows the SAME part as in the attached sheet with the SAME count (4 legs with 4 claws each, 1 lily pad, 1 lotus, 2 eyes, 10 teeth per jaw side).
2. Colours match the attached sheet exactly; no new colours.
3. Asymmetric details stay on the same body side: the pet's LEFT side is image RIGHT in FACE FRONT.
4. Expression in FACE FRONT and FACE SIDE is identical to the attached sheet.
```

## Irrlicht-Reiher (Sumpf)

**Schritt 1** – anhängen: `tiere-v2-sumpf.webp` + `ansichten-kristallwolf-v2.webp` → speichern als `ansichten-irrlichtreiher.webp`

```
Create ONE character design reference sheet for a 3D game pet that will be rebuilt by hand from this image.
Accuracy and consistency between the views matter more than beauty.

ATTACHED IMAGES:
- image 1 (tiere-v2-sumpf.webp): the pet design. Use ONLY the MIDDLE pet of the BOTTOM row (the grey-blue heron). Keep its design, colours, pose,
  accessories and facial expression. Ignore all other pets, particles, sparkles, swirls and ground effects in that image.
- image 2 (ansichten-kristallwolf-v2.webp): the STYLE and LAYOUT to copy exactly (block style, line weight, light, background,
  box layout, labels, swatches). Do NOT copy the wolf itself.

SUBJECT: legendary swamp pet - a tall elegant heron standing on two long thin dark legs, white neck in an S-curve and white chest, grey-blue back, long blue-teal wings folded at the sides with glowing cyan feather edges, three dark crest feathers at the back of the head, a long pointed yellow-grey beak, two small glowing cyan wisp lights hanging from the crest feathers (attached, not floating).

STYLE (must apply to every view, same as image 2):
- chunky blocky 3D game pet, collectible toy look, stylised 3D render, NOT pixel art, NOT voxel noise, NOT smooth
- body, head and legs built from MANY SMALL SLIGHTLY TILTED BLOCKS of 2-3 shades of one colour (like the wolf's fur),
  never one smooth blob and never a perfect voxel grid
- crystals, horns, claws, teeth and gems are sharp faceted prisms with light/mid/dark facets
- thin dark ink outline around every part, crisp edges with a tiny bevel, flat faces, no raised studs
- FACE: yellow eye with a black pupil and a thin dark eye stripe, no brows, long beak closed. Expression = calm and watchful: eye open, head level.
- palette of exactly these colours + glow, no other colours anywhere:
  MAIN heron grey-blue #7E98B0 ~40% (back, wings top),
  SECOND white #EEF2F6 ~30% (neck, chest),
  ACCENT teal #2E9AB0 ~15% (wing feathers), EXTRA beak yellow-grey #C9B76A and leg dark #2E3440,
  GLOW cyan #6FF0FF used ONLY on the wing feather edges and the 2 wisp lights - never on large surfaces

LAYOUT (one 16:9 landscape sheet, clean very light grey background, even soft studio light from the front-top,
soft contact shadows only, no dramatic shadows, no rim glow, NO pedestal, NO ground decoration):
- TOP ROW, same scale, same height, all standing on ONE shared ground line, orthographic, no perspective:
  FRONT view | SIDE view (shows the pet's LEFT side, head pointing to image LEFT) | BACK view | 3/4 view (turned to its right, ~10% larger)
- BOTTOM ROW, 6 framed boxes: FACE (head straight from the front) | HEAD SIDE | HEAD + CREST + WISPS | WING (folded) | FOOT | TOP VIEW (the whole pet seen
  straight from above, orthographic, head pointing to the image BOTTOM - shows how far legs, wings and beak stand away from the body)
- right of the bottom row: colour swatches labelled MAIN / SECOND / ACCENT / EXTRA / GLOW with their hex codes
- small text labels under each view and box

EXACT POSITIONS OF ASYMMETRIC PARTS (image terms; the pet's LEFT = image RIGHT in FRONT, image LEFT in BACK, near side in SIDE):
- no asymmetric parts.

FIXED STATES (identical in all views): wings folded, beak closed, standing on both legs
COUNTS (identical in all views): 2 legs, 3 toes forward + 1 back per foot, 3 crest feathers, 2 wisp lights, 2 wings

CONSISTENCY - KNOWN WEAKNESSES OF IMAGE AIs, AVOID THEM:
1. Every view shows the SAME pet with the COUNTS above - count them in every view.
2. Mirroring: follow the EXACT POSITIONS; the BACK view is a true rear view.
3. Fixed states never change between views.
4. Identical proportions in every view: head size, body length, leg length match exactly on the shared ground line.
5. Same colours in every view; nothing outside the palette.
6. The BACK view is fully designed (back feathers, wing backs, tail feathers) - not a blank or a copy of the front.
7. The SIDE view shows real depth - a true 90 degree profile with only ONE eye visible, not a turned 3/4 view.
8. No perspective distortion in FRONT/SIDE/BACK: no foreshortening, no camera tilt, no wide angle.
9. Nothing cut off by the image border; generous margin; views never overlap; the long legs and the beak fit completely inside each view; no cattails, no water.
10. No particles, sparkles, floating objects, magic swirls, mist, smoke or glow haze anywhere; glow only as small accents.
11. No smooth or rounded organic surfaces, no realistic fur/feathers/scales - only blocks and faceted prisms.
12. Expression identical in every view and matching the FACE line (watch the brow angle).
13. No text except view labels and swatch labels; no watermark, no logo.
14. The TOP VIEW is a true top-down view of the SAME pose - not a 3/4 view.

FINAL SELF-CHECK BEFORE OUTPUT: count legs, toes, crest feathers and wisps in each of the 4 views and the TOP VIEW; verify the asymmetric parts in the
BACK view. Fix any mismatch before finishing.

QUALITY: highest detail, sharp edges, clean readable silhouettes, high resolution, 16:9 landscape.
```

**Schritt 2** – anhängen: `ansichten-irrlichtreiher.webp` → speichern als `details-irrlichtreiher.webp`

```
Create ONE detail reference sheet for the game pet shown in the attached turnaround sheet (ansichten-irrlichtreiher.webp).
Keep the pet EXACTLY as in the attached sheet: same design, colours, proportions, accessories, counts and facial expression.
Do not redesign, do not add or remove anything.

STYLE (same as the attached sheet): chunky pet built from many small slightly tilted blocks, faceted crystals and claws,
thin dark ink outline, crisp edges, even soft studio light from the front-top, plain very light grey background.
No pedestal, no ground decoration, no particles, no sparkles, no glow haze, no motion lines.

LAYOUT: 16:9 landscape, highest resolution, 2 rows x 4 equal framed boxes with a small label under each box:
row 1: FACE FRONT | FACE SIDE (beak, crest, wisps) | NECK S-CURVE (from the side) | WING (folded, glowing edges)
row 2: TAIL FEATHERS (from behind) | LEG + FOOT (count toes) | CHEST (from the front) | TOP VIEW (whole pet from above, head to the image bottom)
- close-ups are magnified, sharp and orthographic; every box shows only this pet
- nothing overlaps, nothing is cut off by the border

CONSISTENCY - CHECK BEFORE FINISHING:
1. Each close-up shows the SAME part as in the attached sheet with the SAME count (2 legs, 3 toes forward + 1 back per foot, 3 crest feathers, 2 wisp lights, 2 wings).
2. Colours match the attached sheet exactly; no new colours.
3. Asymmetric details stay on the same body side: the pet's LEFT side is image RIGHT in FACE FRONT.
4. Expression in FACE FRONT and FACE SIDE is identical to the attached sheet.
```

## Nebelschlange (Sumpf)

**Schritt 1** – anhängen: `tiere-v2-sumpf.webp` + `ansichten-kristallwolf-v2.webp` → speichern als `ansichten-nebelschlange.webp`

```
Create ONE character design reference sheet for a 3D game pet that will be rebuilt by hand from this image.
Accuracy and consistency between the views matter more than beauty.

ATTACHED IMAGES:
- image 1 (tiere-v2-sumpf.webp): the pet design. Use ONLY the RIGHT pet of the BOTTOM row (the giant coiled teal serpent). Keep its design, colours, pose,
  accessories and facial expression. Ignore all other pets, particles, sparkles, swirls and ground effects in that image.
- image 2 (ansichten-kristallwolf-v2.webp): the STYLE and LAYOUT to copy exactly (block style, line weight, light, background,
  box layout, labels, swatches). Do NOT copy the wolf itself.

SUBJECT: mythic swamp pet - a giant serpent coiled in one round flat ring on the ground, the front third of the body rising up in a tall S-curve, head at the top facing the front with an OPEN mouth and two long white fangs, teal-green scale blocks on top, pale mint belly plates in horizontal bands on the raised neck, moss patches and one pink lotus on the coil, a small fin-crest along the back of the head.

STYLE (must apply to every view, same as image 2):
- chunky blocky 3D game pet, collectible toy look, stylised 3D render, NOT pixel art, NOT voxel noise, NOT smooth
- body, head and legs built from MANY SMALL SLIGHTLY TILTED BLOCKS of 2-3 shades of one colour (like the wolf's fur),
  never one smooth blob and never a perfect voxel grid
- crystals, horns, claws, teeth and gems are sharp faceted prisms with light/mid/dark facets
- thin dark ink outline around every part, crisp edges with a tiny bevel, flat faces, no raised studs
- FACE: glowing cyan eyes with a dark slit pupil, heavy teal brow scales angled down to the snout, forked pink tongue. Expression = threatening: brows lowered, mouth open, fangs visible.
- palette of exactly these colours + glow, no other colours anywhere:
  MAIN serpent teal #2E7E78 ~50% (body scales),
  SECOND mint #BFE8D6 ~25% (belly plates),
  ACCENT moss green #5E9E3A ~10% (moss), EXTRA dark teal #1E4F4C (scale edges) and lotus pink #F49AC8,
  GLOW cyan #6FF0FF used ONLY on the eyes - never on large surfaces; NO mist

LAYOUT (one 16:9 landscape sheet, clean very light grey background, even soft studio light from the front-top,
soft contact shadows only, no dramatic shadows, no rim glow, NO pedestal, NO ground decoration):
- TOP ROW, same scale, same height, all standing on ONE shared ground line, orthographic, no perspective:
  FRONT view | SIDE view (shows the pet's LEFT side, head pointing to image LEFT) | BACK view | 3/4 view (turned to its right, ~10% larger)
- BOTTOM ROW, 6 framed boxes: FACE (head straight from the front) | HEAD SIDE | OPEN MOUTH + FANGS (from the side) | BELLY PLATES | COIL + LOTUS | TOP VIEW (the whole pet seen
  straight from above, orthographic, head pointing to the image BOTTOM - shows how far legs, the coil stand away from the body)
- right of the bottom row: colour swatches labelled MAIN / SECOND / ACCENT / EXTRA / GLOW with their hex codes
- small text labels under each view and box

EXACT POSITIONS OF ASYMMETRIC PARTS (image terms; the pet's LEFT = image RIGHT in FRONT, image LEFT in BACK, near side in SIDE):
- the lotus sits on the coil at the serpent's LEFT front: FRONT = image right | BACK = image left | SIDE = near side

FIXED STATES (identical in all views): body coiled in one ring, neck raised in an S, mouth OPEN
COUNTS (identical in all views): 2 fangs, 2 eyes, 1 lotus, 1 coil ring

CONSISTENCY - KNOWN WEAKNESSES OF IMAGE AIs, AVOID THEM:
1. Every view shows the SAME pet with the COUNTS above - count them in every view.
2. Mirroring: follow the EXACT POSITIONS; the BACK view is a true rear view.
3. Fixed states never change between views.
4. Identical proportions in every view: head size, body length, leg length match exactly on the shared ground line.
5. Same colours in every view; nothing outside the palette.
6. The BACK view is fully designed (the raised neck from behind with the back scales and head crest, the coil) - not a blank or a copy of the front.
7. The SIDE view shows real depth - a true 90 degree profile with only ONE eye visible, not a turned 3/4 view.
8. No perspective distortion in FRONT/SIDE/BACK: no foreshortening, no camera tilt, no wide angle.
9. Nothing cut off by the image border; generous margin; views never overlap; NO mist, NO water, NO smoke - only the serpent.
10. No particles, sparkles, floating objects, magic swirls, mist, smoke or glow haze anywhere; glow only as small accents.
11. No smooth or rounded organic surfaces, no realistic fur/feathers/scales - only blocks and faceted prisms.
12. Expression identical in every view and matching the FACE line (watch the brow angle).
13. No text except view labels and swatch labels; no watermark, no logo.
14. The TOP VIEW is a true top-down view of the SAME pose - not a 3/4 view.

FINAL SELF-CHECK BEFORE OUTPUT: count eyes, fangs and the lotus in each of the 4 views and the TOP VIEW; verify the asymmetric parts in the
BACK view. Fix any mismatch before finishing.

QUALITY: highest detail, sharp edges, clean readable silhouettes, high resolution, 16:9 landscape.
```

**Schritt 2** – anhängen: `ansichten-nebelschlange.webp` → speichern als `details-nebelschlange.webp`

```
Create ONE detail reference sheet for the game pet shown in the attached turnaround sheet (ansichten-nebelschlange.webp).
Keep the pet EXACTLY as in the attached sheet: same design, colours, proportions, accessories, counts and facial expression.
Do not redesign, do not add or remove anything.

STYLE (same as the attached sheet): chunky pet built from many small slightly tilted blocks, faceted crystals and claws,
thin dark ink outline, crisp edges, even soft studio light from the front-top, plain very light grey background.
No pedestal, no ground decoration, no particles, no sparkles, no glow haze, no motion lines.

LAYOUT: 16:9 landscape, highest resolution, 2 rows x 4 equal framed boxes with a small label under each box:
row 1: FACE FRONT (open mouth) | FACE SIDE (fangs, tongue, head crest) | BELLY PLATES (neck from the front) | BACK SCALES (neck from behind)
row 2: COIL (from the side) | LOTUS + MOSS on the coil | TAIL TIP | TOP VIEW (whole pet from above, head to the image bottom)
- close-ups are magnified, sharp and orthographic; every box shows only this pet
- nothing overlaps, nothing is cut off by the border

CONSISTENCY - CHECK BEFORE FINISHING:
1. Each close-up shows the SAME part as in the attached sheet with the SAME count (2 fangs, 2 eyes, 1 lotus, 1 coil ring).
2. Colours match the attached sheet exactly; no new colours.
3. Asymmetric details stay on the same body side: the pet's LEFT side is image RIGHT in FACE FRONT.
4. Expression in FACE FRONT and FACE SIDE is identical to the attached sheet.
```

## Karakal (Wüste)

**Schritt 1** – anhängen: `tiere-v2-wueste.webp` + `ansichten-kristallwolf-v2.webp` → speichern als `ansichten-karakal.webp`

```
Create ONE character design reference sheet for a 3D game pet that will be rebuilt by hand from this image.
Accuracy and consistency between the views matter more than beauty.

ATTACHED IMAGES:
- image 1 (tiere-v2-wueste.webp): the pet design. Use ONLY the LEFT pet of the BOTTOM row (the caracal cat with ear tufts). Keep its design, colours, pose,
  accessories and facial expression. Ignore all other pets, particles, sparkles, swirls and ground effects in that image.
- image 2 (ansichten-kristallwolf-v2.webp): the STYLE and LAYOUT to copy exactly (block style, line weight, light, background,
  box layout, labels, swatches). Do NOT copy the wolf itself.

SUBJECT: epic desert pet - a lean caracal cat standing on all four legs, head turned to the front, orange-tan fur, cream chest, belly and muzzle, very tall pointed ears with long black ear tufts, white whiskers, dark brown paws and lower legs, a short tail with a dark tip, a small red scar mark on its LEFT hind leg.

STYLE (must apply to every view, same as image 2):
- chunky blocky 3D game pet, collectible toy look, stylised 3D render, NOT pixel art, NOT voxel noise, NOT smooth
- body, head and legs built from MANY SMALL SLIGHTLY TILTED BLOCKS of 2-3 shades of one colour (like the wolf's fur),
  never one smooth blob and never a perfect voxel grid
- crystals, horns, claws, teeth and gems are sharp faceted prisms with light/mid/dark facets
- thin dark ink outline around every part, crisp edges with a tiny bevel, flat faces, no raised studs
- FACE: narrow yellow eyes with a black pupil, dark tear lines from the eyes to the muzzle, dark brows angled down to the nose, mouth closed. Expression = fierce and focused: brows lowered, eyes narrow.
- palette of exactly these colours + glow, no other colours anywhere:
  MAIN caracal orange-tan #C47A3A ~55% (body, head, legs),
  SECOND cream #F1DDBA ~20% (chest, belly, muzzle),
  ACCENT dark brown #4A2E1E ~10% (ear tufts, paws, tail tip, tear lines), EXTRA red scar #C8383A and whisker white #FFFFFF,
  GLOW yellow #FFD447 used ONLY on the eyes - never on large surfaces

LAYOUT (one 16:9 landscape sheet, clean very light grey background, even soft studio light from the front-top,
soft contact shadows only, no dramatic shadows, no rim glow, NO pedestal, NO ground decoration):
- TOP ROW, same scale, same height, all standing on ONE shared ground line, orthographic, no perspective:
  FRONT view | SIDE view (shows the pet's LEFT side, head pointing to image LEFT) | BACK view | 3/4 view (turned to its right, ~10% larger)
- BOTTOM ROW, 6 framed boxes: FACE (head straight from the front) | HEAD SIDE | EARS + TUFTS | SCAR (hind leg) | PAW | TOP VIEW (the whole pet seen
  straight from above, orthographic, head pointing to the image BOTTOM - shows how far legs, ears, legs and tail stand away from the body)
- right of the bottom row: colour swatches labelled MAIN / SECOND / ACCENT / EXTRA / GLOW with their hex codes
- small text labels under each view and box

EXACT POSITIONS OF ASYMMETRIC PARTS (image terms; the pet's LEFT = image RIGHT in FRONT, image LEFT in BACK, near side in SIDE):
- scar = on the caracal's LEFT hind leg: FRONT = hidden | BACK = image left | SIDE = near side, fully visible | 3/4 = visible on the near hind leg

FIXED STATES (identical in all views): mouth closed, all four paws on the ground, tail held slightly up
COUNTS (identical in all views): 4 legs, 2 ears, 2 ear tufts, 2 eyes, 3 whiskers per side, 1 scar

CONSISTENCY - KNOWN WEAKNESSES OF IMAGE AIs, AVOID THEM:
1. Every view shows the SAME pet with the COUNTS above - count them in every view.
2. Mirroring: follow the EXACT POSITIONS; the BACK view is a true rear view.
3. Fixed states never change between views.
4. Identical proportions in every view: head size, body length, leg length match exactly on the shared ground line.
5. Same colours in every view; nothing outside the palette.
6. The BACK view is fully designed (tail with dark tip, back of the ears with tufts) - not a blank or a copy of the front.
7. The SIDE view shows real depth - a true 90 degree profile with only ONE eye visible, not a turned 3/4 view.
8. No perspective distortion in FRONT/SIDE/BACK: no foreshortening, no camera tilt, no wide angle.
9. Nothing cut off by the image border; generous margin; views never overlap; 
10. No particles, sparkles, floating objects, magic swirls, mist, smoke or glow haze anywhere; glow only as small accents.
11. No smooth or rounded organic surfaces, no realistic fur/feathers/scales - only blocks and faceted prisms.
12. Expression identical in every view and matching the FACE line (watch the brow angle).
13. No text except view labels and swatch labels; no watermark, no logo.
14. The TOP VIEW is a true top-down view of the SAME pose - not a 3/4 view.

FINAL SELF-CHECK BEFORE OUTPUT: count legs, ears, tufts and the scar position in each of the 4 views and the TOP VIEW; verify the asymmetric parts in the
BACK view. Fix any mismatch before finishing.

QUALITY: highest detail, sharp edges, clean readable silhouettes, high resolution, 16:9 landscape.
```

**Schritt 2** – anhängen: `ansichten-karakal.webp` → speichern als `details-karakal.webp`

```
Create ONE detail reference sheet for the game pet shown in the attached turnaround sheet (ansichten-karakal.webp).
Keep the pet EXACTLY as in the attached sheet: same design, colours, proportions, accessories, counts and facial expression.
Do not redesign, do not add or remove anything.

STYLE (same as the attached sheet): chunky pet built from many small slightly tilted blocks, faceted crystals and claws,
thin dark ink outline, crisp edges, even soft studio light from the front-top, plain very light grey background.
No pedestal, no ground decoration, no particles, no sparkles, no glow haze, no motion lines.

LAYOUT: 16:9 landscape, highest resolution, 2 rows x 4 equal framed boxes with a small label under each box:
row 1: FACE FRONT | FACE SIDE | EAR (from the front, tuft) | SCAR (left hind leg close-up)
row 2: FRONT PAW (from the front) | TAIL (from the side) | BACK (from behind) | TOP VIEW (whole pet from above, head to the image bottom)
- close-ups are magnified, sharp and orthographic; every box shows only this pet
- nothing overlaps, nothing is cut off by the border

CONSISTENCY - CHECK BEFORE FINISHING:
1. Each close-up shows the SAME part as in the attached sheet with the SAME count (4 legs, 2 ears, 2 ear tufts, 2 eyes, 3 whiskers per side, 1 scar).
2. Colours match the attached sheet exactly; no new colours.
3. Asymmetric details stay on the same body side: the pet's LEFT side is image RIGHT in FACE FRONT.
4. Expression in FACE FRONT and FACE SIDE is identical to the attached sheet.
```

## Panzer-Skorpion (Wüste)

**Schritt 1** – anhängen: `tiere-v2-wueste.webp` + `ansichten-kristallwolf-v2.webp` → speichern als `ansichten-panzerskorpion.webp`

```
Create ONE character design reference sheet for a 3D game pet that will be rebuilt by hand from this image.
Accuracy and consistency between the views matter more than beauty.

ATTACHED IMAGES:
- image 1 (tiere-v2-wueste.webp): the pet design. Use ONLY the MIDDLE pet of the BOTTOM row (the armoured brown scorpion). Keep its design, colours, pose,
  accessories and facial expression. Ignore all other pets, particles, sparkles, swirls and ground effects in that image.
- image 2 (ansichten-kristallwolf-v2.webp): the STYLE and LAYOUT to copy exactly (block style, line weight, light, background,
  box layout, labels, swatches). Do NOT copy the wolf itself.

SUBJECT: legendary desert pet - a big armoured scorpion standing on 8 legs (4 per side), two large pincers held forward and open, dark maroon-brown armour plates with tan-gold bands on every segment, a segmented tail (6 segments) curled up and forward over the back, ending in a glowing amber stinger, small head with glowing yellow eyes.

STYLE (must apply to every view, same as image 2):
- chunky blocky 3D game pet, collectible toy look, stylised 3D render, NOT pixel art, NOT voxel noise, NOT smooth
- body, head and legs built from MANY SMALL SLIGHTLY TILTED BLOCKS of 2-3 shades of one colour (like the wolf's fur),
  never one smooth blob and never a perfect voxel grid
- crystals, horns, claws, teeth and gems are sharp faceted prisms with light/mid/dark facets
- thin dark ink outline around every part, crisp edges with a tiny bevel, flat faces, no raised studs
- FACE: two glowing yellow eyes on the front of the head, heavy armour brows angled down to the centre, small mandibles. Expression = aggressive: brows lowered, pincers raised.
- palette of exactly these colours + glow, no other colours anywhere:
  MAIN maroon brown #6A3424 ~55% (armour plates),
  SECOND tan gold #C8913A ~25% (bands, pincer insides),
  ACCENT dark brown #3A2018 ~10% (joints, legs), EXTRA pincer tip ivory #F2DDB0,
  GLOW amber #FFB33A used ONLY on the stinger and the eyes - never on large surfaces

LAYOUT (one 16:9 landscape sheet, clean very light grey background, even soft studio light from the front-top,
soft contact shadows only, no dramatic shadows, no rim glow, NO pedestal, NO ground decoration):
- TOP ROW, same scale, same height, all standing on ONE shared ground line, orthographic, no perspective:
  FRONT view | SIDE view (shows the pet's LEFT side, head pointing to image LEFT) | BACK view | 3/4 view (turned to its right, ~10% larger)
- BOTTOM ROW, 6 framed boxes: FACE (head straight from the front) | HEAD SIDE | PINCER (open, from above) | TAIL + STINGER (from the side) | LEG | TOP VIEW (the whole pet seen
  straight from above, orthographic, head pointing to the image BOTTOM - shows how far legs, pincers, legs and tail stand away from the body)
- right of the bottom row: colour swatches labelled MAIN / SECOND / ACCENT / EXTRA / GLOW with their hex codes
- small text labels under each view and box

EXACT POSITIONS OF ASYMMETRIC PARTS (image terms; the pet's LEFT = image RIGHT in FRONT, image LEFT in BACK, near side in SIDE):
- no asymmetric parts (both pincers open the same way).

FIXED STATES (identical in all views): both pincers OPEN and held forward, tail curled up over the back
COUNTS (identical in all views): 8 legs (4 per side), 2 pincers, 6 tail segments, 1 stinger, 2 eyes

CONSISTENCY - KNOWN WEAKNESSES OF IMAGE AIs, AVOID THEM:
1. Every view shows the SAME pet with the COUNTS above - count them in every view.
2. Mirroring: follow the EXACT POSITIONS; the BACK view is a true rear view.
3. Fixed states never change between views.
4. Identical proportions in every view: head size, body length, leg length match exactly on the shared ground line.
5. Same colours in every view; nothing outside the palette.
6. The BACK view is fully designed (tail from behind, armour plate bands) - not a blank or a copy of the front.
7. The SIDE view shows real depth - a true 90 degree profile with only ONE eye visible, not a turned 3/4 view.
8. No perspective distortion in FRONT/SIDE/BACK: no foreshortening, no camera tilt, no wide angle.
9. Nothing cut off by the image border; generous margin; views never overlap; the tail fits completely inside each view.
10. No particles, sparkles, floating objects, magic swirls, mist, smoke or glow haze anywhere; glow only as small accents.
11. No smooth or rounded organic surfaces, no realistic fur/feathers/scales - only blocks and faceted prisms.
12. Expression identical in every view and matching the FACE line (watch the brow angle).
13. No text except view labels and swatch labels; no watermark, no logo.
14. The TOP VIEW is a true top-down view of the SAME pose - not a 3/4 view.

FINAL SELF-CHECK BEFORE OUTPUT: count legs per side, tail segments and pincers in each of the 4 views and the TOP VIEW; verify the asymmetric parts in the
BACK view. Fix any mismatch before finishing.

QUALITY: highest detail, sharp edges, clean readable silhouettes, high resolution, 16:9 landscape.
```

**Schritt 2** – anhängen: `ansichten-panzerskorpion.webp` → speichern als `details-panzerskorpion.webp`

```
Create ONE detail reference sheet for the game pet shown in the attached turnaround sheet (ansichten-panzerskorpion.webp).
Keep the pet EXACTLY as in the attached sheet: same design, colours, proportions, accessories, counts and facial expression.
Do not redesign, do not add or remove anything.

STYLE (same as the attached sheet): chunky pet built from many small slightly tilted blocks, faceted crystals and claws,
thin dark ink outline, crisp edges, even soft studio light from the front-top, plain very light grey background.
No pedestal, no ground decoration, no particles, no sparkles, no glow haze, no motion lines.

LAYOUT: 16:9 landscape, highest resolution, 2 rows x 4 equal framed boxes with a small label under each box:
row 1: FACE FRONT | FACE SIDE | PINCER (open, from above) | STINGER (close-up)
row 2: TAIL SEGMENTS (from the side) | LEG (from the side, count the segments) | BACK ARMOUR (from above) | TOP VIEW (whole pet from above, head to the image bottom)
- close-ups are magnified, sharp and orthographic; every box shows only this pet
- nothing overlaps, nothing is cut off by the border

CONSISTENCY - CHECK BEFORE FINISHING:
1. Each close-up shows the SAME part as in the attached sheet with the SAME count (8 legs (4 per side), 2 pincers, 6 tail segments, 1 stinger, 2 eyes).
2. Colours match the attached sheet exactly; no new colours.
3. Asymmetric details stay on the same body side: the pet's LEFT side is image RIGHT in FACE FRONT.
4. Expression in FACE FRONT and FACE SIDE is identical to the attached sheet.
```

## Sphinx-Katze (Wüste)

**Schritt 1** – anhängen: `tiere-v2-wueste.webp` + `ansichten-kristallwolf-v2.webp` → speichern als `ansichten-sphinxkatze.webp`

```
Create ONE character design reference sheet for a 3D game pet that will be rebuilt by hand from this image.
Accuracy and consistency between the views matter more than beauty.

ATTACHED IMAGES:
- image 1 (tiere-v2-wueste.webp): the pet design. Use ONLY the RIGHT pet of the BOTTOM row (the golden sphinx cat with pharaoh headdress). Keep its design, colours, pose,
  accessories and facial expression. Ignore all other pets, particles, sparkles, swirls and ground effects in that image.
- image 2 (ansichten-kristallwolf-v2.webp): the STYLE and LAYOUT to copy exactly (block style, line weight, light, background,
  box layout, labels, swatches). Do NOT copy the wolf itself.

SUBJECT: mythic desert pet - a big golden lion-cat sitting upright like a sphinx on its hind legs with both front legs straight, a royal blue-and-gold striped pharaoh headdress (nemes) with a cyan gem on the forehead, gold armour bands on all four legs, a gold collar, a long tail with blue-gold rings curled to one side, a small red scar on its LEFT cheek.

STYLE (must apply to every view, same as image 2):
- chunky blocky 3D game pet, collectible toy look, stylised 3D render, NOT pixel art, NOT voxel noise, NOT smooth
- body, head and legs built from MANY SMALL SLIGHTLY TILTED BLOCKS of 2-3 shades of one colour (like the wolf's fur),
  never one smooth blob and never a perfect voxel grid
- crystals, horns, claws, teeth and gems are sharp faceted prisms with light/mid/dark facets
- thin dark ink outline around every part, crisp edges with a tiny bevel, flat faces, no raised studs
- FACE: glowing golden-yellow eyes with a black pupil and dark eyeliner, dark brows angled down to the nose, small dark nose, mouth closed. Expression = noble and stern: brows lowered, mouth straight.
- palette of exactly these colours + glow, no other colours anywhere:
  MAIN lion gold #D6A23E ~55% (body, head, legs),
  SECOND royal blue #2E4FA8 ~20% (headdress stripes, tail rings),
  ACCENT gold #FFC21A ~15% (headdress stripes, armour bands, collar), EXTRA dark brown #5A3A1E (brows, nose) and scar red #C8383A,
  GLOW cyan #5FF0E8 used ONLY on the forehead gem and small gems in the armour bands - never on large surfaces

LAYOUT (one 16:9 landscape sheet, clean very light grey background, even soft studio light from the front-top,
soft contact shadows only, no dramatic shadows, no rim glow, NO pedestal, NO ground decoration):
- TOP ROW, same scale, same height, all standing on ONE shared ground line, orthographic, no perspective:
  FRONT view | SIDE view (shows the pet's LEFT side, head pointing to image LEFT) | BACK view | 3/4 view (turned to its right, ~10% larger)
- BOTTOM ROW, 6 framed boxes: FACE (head straight from the front) | HEAD SIDE | HEADDRESS + GEM | LEG ARMOUR | TAIL RINGS | TOP VIEW (the whole pet seen
  straight from above, orthographic, head pointing to the image BOTTOM - shows how far legs, tail and headdress stand away from the body)
- right of the bottom row: colour swatches labelled MAIN / SECOND / ACCENT / EXTRA / GLOW with their hex codes
- small text labels under each view and box

EXACT POSITIONS OF ASYMMETRIC PARTS (image terms; the pet's LEFT = image RIGHT in FRONT, image LEFT in BACK, near side in SIDE):
- scar = on the cat's LEFT cheek: FRONT = image right | BACK = hidden | SIDE = near side, fully visible | 3/4 = image right
- tail curls around the cat's RIGHT side: FRONT = image left | BACK = image right | SIDE = far side, tip visible

FIXED STATES (identical in all views): sitting upright, front legs straight, mouth closed
COUNTS (identical in all views): 4 legs, 4 armour bands, 1 forehead gem, 5 tail rings, 2 eyes, 1 scar

CONSISTENCY - KNOWN WEAKNESSES OF IMAGE AIs, AVOID THEM:
1. Every view shows the SAME pet with the COUNTS above - count them in every view.
2. Mirroring: follow the EXACT POSITIONS; the BACK view is a true rear view.
3. Fixed states never change between views.
4. Identical proportions in every view: head size, body length, leg length match exactly on the shared ground line.
5. Same colours in every view; nothing outside the palette.
6. The BACK view is fully designed (headdress from behind with its braid, back, tail) - not a blank or a copy of the front.
7. The SIDE view shows real depth - a true 90 degree profile with only ONE eye visible, not a turned 3/4 view.
8. No perspective distortion in FRONT/SIDE/BACK: no foreshortening, no camera tilt, no wide angle.
9. Nothing cut off by the image border; generous margin; views never overlap; NO sand swirl, NO floating cubes.
10. No particles, sparkles, floating objects, magic swirls, mist, smoke or glow haze anywhere; glow only as small accents.
11. No smooth or rounded organic surfaces, no realistic fur/feathers/scales - only blocks and faceted prisms.
12. Expression identical in every view and matching the FACE line (watch the brow angle).
13. No text except view labels and swatch labels; no watermark, no logo.
14. The TOP VIEW is a true top-down view of the SAME pose - not a 3/4 view.

FINAL SELF-CHECK BEFORE OUTPUT: count legs, armour bands, tail rings and the scar position in each of the 4 views and the TOP VIEW; verify the asymmetric parts in the
BACK view. Fix any mismatch before finishing.

QUALITY: highest detail, sharp edges, clean readable silhouettes, high resolution, 16:9 landscape.
```

**Schritt 2** – anhängen: `ansichten-sphinxkatze.webp` → speichern als `details-sphinxkatze.webp`

```
Create ONE detail reference sheet for the game pet shown in the attached turnaround sheet (ansichten-sphinxkatze.webp).
Keep the pet EXACTLY as in the attached sheet: same design, colours, proportions, accessories, counts and facial expression.
Do not redesign, do not add or remove anything.

STYLE (same as the attached sheet): chunky pet built from many small slightly tilted blocks, faceted crystals and claws,
thin dark ink outline, crisp edges, even soft studio light from the front-top, plain very light grey background.
No pedestal, no ground decoration, no particles, no sparkles, no glow haze, no motion lines.

LAYOUT: 16:9 landscape, highest resolution, 2 rows x 4 equal framed boxes with a small label under each box:
row 1: FACE FRONT | FACE SIDE | HEADDRESS (from behind, braid) | FOREHEAD GEM (close-up)
row 2: FRONT LEG ARMOUR BAND | TAIL RINGS (from the side) | COLLAR | TOP VIEW (whole pet from above, head to the image bottom)
- close-ups are magnified, sharp and orthographic; every box shows only this pet
- nothing overlaps, nothing is cut off by the border

CONSISTENCY - CHECK BEFORE FINISHING:
1. Each close-up shows the SAME part as in the attached sheet with the SAME count (4 legs, 4 armour bands, 1 forehead gem, 5 tail rings, 2 eyes, 1 scar).
2. Colours match the attached sheet exactly; no new colours.
3. Asymmetric details stay on the same body side: the pet's LEFT side is image RIGHT in FACE FRONT.
4. Expression in FACE FRONT and FACE SIDE is identical to the attached sheet.
```

## Schneeleopard (Schnee)

**Schritt 1** – anhängen: `tiere-v2-schnee.webp` + `ansichten-kristallwolf-v2.webp` → speichern als `ansichten-schneeleopard.webp`

```
Create ONE character design reference sheet for a 3D game pet that will be rebuilt by hand from this image.
Accuracy and consistency between the views matter more than beauty.

ATTACHED IMAGES:
- image 1 (tiere-v2-schnee.webp): the pet design. Use ONLY the LEFT pet of the BOTTOM row (the spotted snow leopard). Keep its design, colours, pose,
  accessories and facial expression. Ignore all other pets, particles, sparkles, swirls and ground effects in that image.
- image 2 (ansichten-kristallwolf-v2.webp): the STYLE and LAYOUT to copy exactly (block style, line weight, light, background,
  box layout, labels, swatches). Do NOT copy the wolf itself.

SUBJECT: epic snow pet - a crouching snow leopard on all four legs ready to pounce, head low and facing the front, snarling OPEN mouth with white fangs, white-grey fur with black-grey rosette spots, a row of icy blue crystal spikes along the spine from the neck to the hip, a very long thick spotted tail curled up in a loop with an ice crystal at the tip, white whiskers.

STYLE (must apply to every view, same as image 2):
- chunky blocky 3D game pet, collectible toy look, stylised 3D render, NOT pixel art, NOT voxel noise, NOT smooth
- body, head and legs built from MANY SMALL SLIGHTLY TILTED BLOCKS of 2-3 shades of one colour (like the wolf's fur),
  never one smooth blob and never a perfect voxel grid
- crystals, horns, claws, teeth and gems are sharp faceted prisms with light/mid/dark facets
- thin dark ink outline around every part, crisp edges with a tiny bevel, flat faces, no raised studs
- FACE: yellow eyes with a black pupil, dark brows angled down to the nose, pink nose, open snarl with 4 fangs. Expression = fierce: brows lowered, mouth open snarling.
- palette of exactly these colours + glow, no other colours anywhere:
  MAIN snow white-grey #E4E6EC ~55% (body, head, legs),
  SECOND dark grey #3E424C ~20% (rosette spots),
  ACCENT ice blue #6EC8F0 ~10% (crystal spikes), EXTRA light grey #B8BCC6 and mouth pink #D9607A,
  GLOW cyan-white #BFF6FF used ONLY on the crystal tips - never on large surfaces

LAYOUT (one 16:9 landscape sheet, clean very light grey background, even soft studio light from the front-top,
soft contact shadows only, no dramatic shadows, no rim glow, NO pedestal, NO ground decoration):
- TOP ROW, same scale, same height, all standing on ONE shared ground line, orthographic, no perspective:
  FRONT view | SIDE view (shows the pet's LEFT side, head pointing to image LEFT) | BACK view | 3/4 view (turned to its right, ~10% larger)
- BOTTOM ROW, 6 framed boxes: FACE (head straight from the front) | HEAD SIDE | SPINE CRYSTALS | TAIL + CRYSTAL TIP | PAW | TOP VIEW (the whole pet seen
  straight from above, orthographic, head pointing to the image BOTTOM - shows how far legs, legs and the curled tail stand away from the body)
- right of the bottom row: colour swatches labelled MAIN / SECOND / ACCENT / EXTRA / GLOW with their hex codes
- small text labels under each view and box

EXACT POSITIONS OF ASYMMETRIC PARTS (image terms; the pet's LEFT = image RIGHT in FRONT, image LEFT in BACK, near side in SIDE):
- no asymmetric parts (spots may vary but keep them similar on both sides).

FIXED STATES (identical in all views): crouching low, mouth OPEN, tail curled up in a loop
COUNTS (identical in all views): 4 legs, 4 fangs, 2 ears, 7 spine crystals, 1 tail crystal, 2 eyes

CONSISTENCY - KNOWN WEAKNESSES OF IMAGE AIs, AVOID THEM:
1. Every view shows the SAME pet with the COUNTS above - count them in every view.
2. Mirroring: follow the EXACT POSITIONS; the BACK view is a true rear view.
3. Fixed states never change between views.
4. Identical proportions in every view: head size, body length, leg length match exactly on the shared ground line.
5. Same colours in every view; nothing outside the palette.
6. The BACK view is fully designed (spine crystals from behind, tail loop) - not a blank or a copy of the front.
7. The SIDE view shows real depth - a true 90 degree profile with only ONE eye visible, not a turned 3/4 view.
8. No perspective distortion in FRONT/SIDE/BACK: no foreshortening, no camera tilt, no wide angle.
9. Nothing cut off by the image border; generous margin; views never overlap; the tail fits completely inside each view.
10. No particles, sparkles, floating objects, magic swirls, mist, smoke or glow haze anywhere; glow only as small accents.
11. No smooth or rounded organic surfaces, no realistic fur/feathers/scales - only blocks and faceted prisms.
12. Expression identical in every view and matching the FACE line (watch the brow angle).
13. No text except view labels and swatch labels; no watermark, no logo.
14. The TOP VIEW is a true top-down view of the SAME pose - not a 3/4 view.

FINAL SELF-CHECK BEFORE OUTPUT: count legs, spine crystals and fangs in each of the 4 views and the TOP VIEW; verify the asymmetric parts in the
BACK view. Fix any mismatch before finishing.

QUALITY: highest detail, sharp edges, clean readable silhouettes, high resolution, 16:9 landscape.
```

**Schritt 2** – anhängen: `ansichten-schneeleopard.webp` → speichern als `details-schneeleopard.webp`

```
Create ONE detail reference sheet for the game pet shown in the attached turnaround sheet (ansichten-schneeleopard.webp).
Keep the pet EXACTLY as in the attached sheet: same design, colours, proportions, accessories, counts and facial expression.
Do not redesign, do not add or remove anything.

STYLE (same as the attached sheet): chunky pet built from many small slightly tilted blocks, faceted crystals and claws,
thin dark ink outline, crisp edges, even soft studio light from the front-top, plain very light grey background.
No pedestal, no ground decoration, no particles, no sparkles, no glow haze, no motion lines.

LAYOUT: 16:9 landscape, highest resolution, 2 rows x 4 equal framed boxes with a small label under each box:
row 1: FACE FRONT (snarl) | FACE SIDE | SPINE CRYSTALS (from the side) | FUR SPOTS (close-up)
row 2: TAIL LOOP + CRYSTAL TIP | FRONT PAW (from the front) | BACK (from behind) | TOP VIEW (whole pet from above, head to the image bottom)
- close-ups are magnified, sharp and orthographic; every box shows only this pet
- nothing overlaps, nothing is cut off by the border

CONSISTENCY - CHECK BEFORE FINISHING:
1. Each close-up shows the SAME part as in the attached sheet with the SAME count (4 legs, 4 fangs, 2 ears, 7 spine crystals, 1 tail crystal, 2 eyes).
2. Colours match the attached sheet exactly; no new colours.
3. Asymmetric details stay on the same body side: the pet's LEFT side is image RIGHT in FACE FRONT.
4. Expression in FACE FRONT and FACE SIDE is identical to the attached sheet.
```

## Eis-Rentier (Schnee)

**Schritt 1** – anhängen: `tiere-v2-schnee.webp` + `ansichten-kristallwolf-v2.webp` → speichern als `ansichten-eisrentier.webp`

```
Create ONE character design reference sheet for a 3D game pet that will be rebuilt by hand from this image.
Accuracy and consistency between the views matter more than beauty.

ATTACHED IMAGES:
- image 1 (tiere-v2-schnee.webp): the pet design. Use ONLY the MIDDLE pet of the BOTTOM row (the reindeer with ice crystal antlers). Keep its design, colours, pose,
  accessories and facial expression. Ignore all other pets, particles, sparkles, swirls and ground effects in that image.
- image 2 (ansichten-kristallwolf-v2.webp): the STYLE and LAYOUT to copy exactly (block style, line weight, light, background,
  box layout, labels, swatches). Do NOT copy the wolf itself.

SUBJECT: legendary snow pet - a sturdy brown reindeer standing on all four legs, head facing the front, a thick cream neck ruff, huge antlers made of icy blue crystals (each antler 5 crystal points), clusters of ice crystals on the shoulders, along the back and around the lower legs, dark hooves, short cream tail.

STYLE (must apply to every view, same as image 2):
- chunky blocky 3D game pet, collectible toy look, stylised 3D render, NOT pixel art, NOT voxel noise, NOT smooth
- body, head and legs built from MANY SMALL SLIGHTLY TILTED BLOCKS of 2-3 shades of one colour (like the wolf's fur),
  never one smooth blob and never a perfect voxel grid
- crystals, horns, claws, teeth and gems are sharp faceted prisms with light/mid/dark facets
- thin dark ink outline around every part, crisp edges with a tiny bevel, flat faces, no raised studs
- FACE: glowing cyan eyes with a white highlight, dark brown brows angled down to the nose, dark nose, mouth closed. Expression = proud and cold: brows lowered, head high.
- palette of exactly these colours + glow, no other colours anywhere:
  MAIN reindeer brown #6A4A34 ~45% (body, head, legs),
  SECOND cream #EDE3D2 ~20% (neck ruff, muzzle, tail),
  ACCENT ice blue #6EC8F0 ~25% (antlers, crystals), EXTRA dark brown #3A2A20 (hooves, nose),
  GLOW cyan #7FF4FF used ONLY on the eyes and the crystal tips - never on large surfaces; NO frost breath

LAYOUT (one 16:9 landscape sheet, clean very light grey background, even soft studio light from the front-top,
soft contact shadows only, no dramatic shadows, no rim glow, NO pedestal, NO ground decoration):
- TOP ROW, same scale, same height, all standing on ONE shared ground line, orthographic, no perspective:
  FRONT view | SIDE view (shows the pet's LEFT side, head pointing to image LEFT) | BACK view | 3/4 view (turned to its right, ~10% larger)
- BOTTOM ROW, 6 framed boxes: FACE (head straight from the front) | HEAD SIDE | CRYSTAL ANTLER | SHOULDER CRYSTALS | LEG CRYSTALS + HOOF | TOP VIEW (the whole pet seen
  straight from above, orthographic, head pointing to the image BOTTOM - shows how far legs, antlers and legs stand away from the body)
- right of the bottom row: colour swatches labelled MAIN / SECOND / ACCENT / EXTRA / GLOW with their hex codes
- small text labels under each view and box

EXACT POSITIONS OF ASYMMETRIC PARTS (image terms; the pet's LEFT = image RIGHT in FRONT, image LEFT in BACK, near side in SIDE):
- no asymmetric parts.

FIXED STATES (identical in all views): mouth closed, all four hooves on the ground
COUNTS (identical in all views): 4 legs, 2 antlers with 5 crystal points each, 2 ears, 2 eyes, 4 leg crystal clusters

CONSISTENCY - KNOWN WEAKNESSES OF IMAGE AIs, AVOID THEM:
1. Every view shows the SAME pet with the COUNTS above - count them in every view.
2. Mirroring: follow the EXACT POSITIONS; the BACK view is a true rear view.
3. Fixed states never change between views.
4. Identical proportions in every view: head size, body length, leg length match exactly on the shared ground line.
5. Same colours in every view; nothing outside the palette.
6. The BACK view is fully designed (back crystals, neck ruff from behind, tail) - not a blank or a copy of the front.
7. The SIDE view shows real depth - a true 90 degree profile with only ONE eye visible, not a turned 3/4 view.
8. No perspective distortion in FRONT/SIDE/BACK: no foreshortening, no camera tilt, no wide angle.
9. Nothing cut off by the image border; generous margin; views never overlap; the antlers fit completely inside each view; no frost cloud.
10. No particles, sparkles, floating objects, magic swirls, mist, smoke or glow haze anywhere; glow only as small accents.
11. No smooth or rounded organic surfaces, no realistic fur/feathers/scales - only blocks and faceted prisms.
12. Expression identical in every view and matching the FACE line (watch the brow angle).
13. No text except view labels and swatch labels; no watermark, no logo.
14. The TOP VIEW is a true top-down view of the SAME pose - not a 3/4 view.

FINAL SELF-CHECK BEFORE OUTPUT: count legs, antler points and crystal clusters in each of the 4 views and the TOP VIEW; verify the asymmetric parts in the
BACK view. Fix any mismatch before finishing.

QUALITY: highest detail, sharp edges, clean readable silhouettes, high resolution, 16:9 landscape.
```

**Schritt 2** – anhängen: `ansichten-eisrentier.webp` → speichern als `details-eisrentier.webp`

```
Create ONE detail reference sheet for the game pet shown in the attached turnaround sheet (ansichten-eisrentier.webp).
Keep the pet EXACTLY as in the attached sheet: same design, colours, proportions, accessories, counts and facial expression.
Do not redesign, do not add or remove anything.

STYLE (same as the attached sheet): chunky pet built from many small slightly tilted blocks, faceted crystals and claws,
thin dark ink outline, crisp edges, even soft studio light from the front-top, plain very light grey background.
No pedestal, no ground decoration, no particles, no sparkles, no glow haze, no motion lines.

LAYOUT: 16:9 landscape, highest resolution, 2 rows x 4 equal framed boxes with a small label under each box:
row 1: FACE FRONT | FACE SIDE | CRYSTAL ANTLER (one antler from the front) | NECK RUFF (from the front)
row 2: BACK + SHOULDER CRYSTALS (from above) | LOWER LEG CRYSTALS + HOOF | TAIL (from behind) | TOP VIEW (whole pet from above, head to the image bottom)
- close-ups are magnified, sharp and orthographic; every box shows only this pet
- nothing overlaps, nothing is cut off by the border

CONSISTENCY - CHECK BEFORE FINISHING:
1. Each close-up shows the SAME part as in the attached sheet with the SAME count (4 legs, 2 antlers with 5 crystal points each, 2 ears, 2 eyes, 4 leg crystal clusters).
2. Colours match the attached sheet exactly; no new colours.
3. Asymmetric details stay on the same body side: the pet's LEFT side is image RIGHT in FACE FRONT.
4. Expression in FACE FRONT and FACE SIDE is identical to the attached sheet.
```

## Yeti (Schnee)

**Schritt 1** – anhängen: `tiere-v2-schnee.webp` + `ansichten-kristallwolf-v2.webp` → speichern als `ansichten-yeti.webp`

```
Create ONE character design reference sheet for a 3D game pet that will be rebuilt by hand from this image.
Accuracy and consistency between the views matter more than beauty.

ATTACHED IMAGES:
- image 1 (tiere-v2-schnee.webp): the pet design. Use ONLY the RIGHT pet of the BOTTOM row (the big white-blue yeti). Keep its design, colours, pose,
  accessories and facial expression. Ignore all other pets, particles, sparkles, swirls and ground effects in that image.
- image 2 (ansichten-kristallwolf-v2.webp): the STYLE and LAYOUT to copy exactly (block style, line weight, light, background,
  box layout, labels, swatches). Do NOT copy the wolf itself.

SUBJECT: mythic snow pet - a huge white-blue furry yeti ape standing on its legs and knuckles (gorilla stance), very broad shoulders, long arms, small head with a roaring OPEN mouth, light blue face and chest, large icy blue crystal shards growing out of both shoulders, both forearms and both knees, white shaggy fur made of layered pointed fur blocks.

STYLE (must apply to every view, same as image 2):
- chunky blocky 3D game pet, collectible toy look, stylised 3D render, NOT pixel art, NOT voxel noise, NOT smooth
- body, head and legs built from MANY SMALL SLIGHTLY TILTED BLOCKS of 2-3 shades of one colour (like the wolf's fur),
  never one smooth blob and never a perfect voxel grid
- crystals, horns, claws, teeth and gems are sharp faceted prisms with light/mid/dark facets
- thin dark ink outline around every part, crisp edges with a tiny bevel, flat faces, no raised studs
- FACE: glowing blue eyes, heavy white brows angled down to the nose, open roaring mouth with 4 square fangs and a dark blue inside. Expression = angry roar: brows lowered, mouth wide open.
- palette of exactly these colours + glow, no other colours anywhere:
  MAIN snow white #EEF2FA ~50% (fur),
  SECOND pale blue #A9C4EE ~25% (face, chest, palms, fur shading),
  ACCENT ice blue #5EB8F0 ~15% (crystal shards), EXTRA dark blue #2A3E78 (mouth inside, nails),
  GLOW cyan #7FF4FF used ONLY on the eyes and the crystal tips - never on large surfaces; NO snow swirl

LAYOUT (one 16:9 landscape sheet, clean very light grey background, even soft studio light from the front-top,
soft contact shadows only, no dramatic shadows, no rim glow, NO pedestal, NO ground decoration):
- TOP ROW, same scale, same height, all standing on ONE shared ground line, orthographic, no perspective:
  FRONT view | SIDE view (shows the pet's LEFT side, head pointing to image LEFT) | BACK view | 3/4 view (turned to its right, ~10% larger)
- BOTTOM ROW, 6 framed boxes: FACE (head straight from the front) | HEAD SIDE | SHOULDER CRYSTALS | FOREARM + FIST | KNEE CRYSTALS + FOOT | TOP VIEW (the whole pet seen
  straight from above, orthographic, head pointing to the image BOTTOM - shows how far legs, arms and shoulder crystals stand away from the body)
- right of the bottom row: colour swatches labelled MAIN / SECOND / ACCENT / EXTRA / GLOW with their hex codes
- small text labels under each view and box

EXACT POSITIONS OF ASYMMETRIC PARTS (image terms; the pet's LEFT = image RIGHT in FRONT, image LEFT in BACK, near side in SIDE):
- no asymmetric parts.

FIXED STATES (identical in all views): knuckles on the ground, mouth OPEN roaring
COUNTS (identical in all views): 2 arms, 2 legs, 4 fangs, 2 eyes, 6 crystal clusters (2 shoulders, 2 forearms, 2 knees)

CONSISTENCY - KNOWN WEAKNESSES OF IMAGE AIs, AVOID THEM:
1. Every view shows the SAME pet with the COUNTS above - count them in every view.
2. Mirroring: follow the EXACT POSITIONS; the BACK view is a true rear view.
3. Fixed states never change between views.
4. Identical proportions in every view: head size, body length, leg length match exactly on the shared ground line.
5. Same colours in every view; nothing outside the palette.
6. The BACK view is fully designed (back fur layers, back of the shoulder crystals) - not a blank or a copy of the front.
7. The SIDE view shows real depth - a true 90 degree profile with only ONE eye visible, not a turned 3/4 view.
8. No perspective distortion in FRONT/SIDE/BACK: no foreshortening, no camera tilt, no wide angle.
9. Nothing cut off by the image border; generous margin; views never overlap; NO snowflakes, NO snow swirl.
10. No particles, sparkles, floating objects, magic swirls, mist, smoke or glow haze anywhere; glow only as small accents.
11. No smooth or rounded organic surfaces, no realistic fur/feathers/scales - only blocks and faceted prisms.
12. Expression identical in every view and matching the FACE line (watch the brow angle).
13. No text except view labels and swatch labels; no watermark, no logo.
14. The TOP VIEW is a true top-down view of the SAME pose - not a 3/4 view.

FINAL SELF-CHECK BEFORE OUTPUT: count arms, legs, fangs and crystal clusters in each of the 4 views and the TOP VIEW; verify the asymmetric parts in the
BACK view. Fix any mismatch before finishing.

QUALITY: highest detail, sharp edges, clean readable silhouettes, high resolution, 16:9 landscape.
```

**Schritt 2** – anhängen: `ansichten-yeti.webp` → speichern als `details-yeti.webp`

```
Create ONE detail reference sheet for the game pet shown in the attached turnaround sheet (ansichten-yeti.webp).
Keep the pet EXACTLY as in the attached sheet: same design, colours, proportions, accessories, counts and facial expression.
Do not redesign, do not add or remove anything.

STYLE (same as the attached sheet): chunky pet built from many small slightly tilted blocks, faceted crystals and claws,
thin dark ink outline, crisp edges, even soft studio light from the front-top, plain very light grey background.
No pedestal, no ground decoration, no particles, no sparkles, no glow haze, no motion lines.

LAYOUT: 16:9 landscape, highest resolution, 2 rows x 4 equal framed boxes with a small label under each box:
row 1: FACE FRONT (roar) | FACE SIDE | SHOULDER CRYSTALS (from the front) | FUR LAYERS (back close-up)
row 2: FOREARM + FIST (from the side) | KNEE CRYSTALS + FOOT | CHEST (from the front) | TOP VIEW (whole pet from above, head to the image bottom)
- close-ups are magnified, sharp and orthographic; every box shows only this pet
- nothing overlaps, nothing is cut off by the border

CONSISTENCY - CHECK BEFORE FINISHING:
1. Each close-up shows the SAME part as in the attached sheet with the SAME count (2 arms, 2 legs, 4 fangs, 2 eyes, 6 crystal clusters (2 shoulders, 2 forearms, 2 knees)).
2. Colours match the attached sheet exactly; no new colours.
3. Asymmetric details stay on the same body side: the pet's LEFT side is image RIGHT in FACE FRONT.
4. Expression in FACE FRONT and FACE SIDE is identical to the attached sheet.
```
