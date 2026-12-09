"""Erzeugt prompt-seltene-pets.md: je Pet (Episch/Legendaer/Mythisch der Welten 1-5) ein Ansichten- und ein Detail-Prompt
im Format von ansichten-/details-kristallwolf-v2.webp (Stil-Vorbild der fertigen Kristallpets).
python prompt_seltene_pets.py"""
import os

ANSICHT = """Create ONE character design reference sheet for a 3D game pet that will be rebuilt by hand from this image.
Accuracy and consistency between the views matter more than beauty.

ATTACHED IMAGES:
- image 1 ({bild}): the pet design. Use ONLY the {pos} pet of the BOTTOM row ({kurz}). Keep its design, colours, pose,
  accessories and facial expression. Ignore all other pets, particles, sparkles, swirls and ground effects in that image.
- image 2 (ansichten-kristallwolf-v2.webp): the STYLE and LAYOUT to copy exactly (block style, line weight, light, background,
  box layout, labels, swatches). Do NOT copy the wolf itself.

SUBJECT: {subject}

STYLE (must apply to every view, same as image 2):
- chunky blocky 3D game pet, collectible toy look, stylised 3D render, NOT pixel art, NOT voxel noise, NOT smooth
- body, head and legs built from MANY SMALL SLIGHTLY TILTED BLOCKS of 2-3 shades of one colour (like the wolf's fur),
  never one smooth blob and never a perfect voxel grid
- crystals, horns, claws, teeth and gems are sharp faceted prisms with light/mid/dark facets
- thin dark ink outline around every part, crisp edges with a tiny bevel, flat faces, no raised studs
- FACE: {face}
- palette of exactly these colours + glow, no other colours anywhere:
{palette}

LAYOUT (one 16:9 landscape sheet, clean very light grey background, even soft studio light from the front-top,
soft contact shadows only, no dramatic shadows, no rim glow, NO pedestal, NO ground decoration):
- TOP ROW, same scale, same height, all standing on ONE shared ground line, orthographic, no perspective:
  FRONT view | SIDE view (shows the pet's LEFT side, head pointing to image LEFT) | BACK view | 3/4 view (turned to its right, ~10% larger)
- BOTTOM ROW, 6 framed boxes: FACE (head straight from the front) | HEAD SIDE | {callouts} | TOP VIEW (the whole pet seen
  straight from above, orthographic, head pointing to the image BOTTOM - shows how far legs, {spread} stand away from the body)
- right of the bottom row: colour swatches labelled MAIN / SECOND / ACCENT / EXTRA / GLOW with their hex codes
- small text labels under each view and box

EXACT POSITIONS OF ASYMMETRIC PARTS (image terms; the pet's LEFT = image RIGHT in FRONT, image LEFT in BACK, near side in SIDE):
{asym}

FIXED STATES (identical in all views): {fixed}
COUNTS (identical in all views): {counts}

CONSISTENCY - KNOWN WEAKNESSES OF IMAGE AIs, AVOID THEM:
1. Every view shows the SAME pet with the COUNTS above - count them in every view.
2. Mirroring: follow the EXACT POSITIONS; the BACK view is a true rear view.
3. Fixed states never change between views.
4. Identical proportions in every view: head size, body length, leg length match exactly on the shared ground line.
5. Same colours in every view; nothing outside the palette.
6. The BACK view is fully designed ({back}) - not a blank or a copy of the front.
7. The SIDE view shows real depth - a true 90 degree profile with only ONE eye visible, not a turned 3/4 view.
8. No perspective distortion in FRONT/SIDE/BACK: no foreshortening, no camera tilt, no wide angle.
9. Nothing cut off by the image border; generous margin; views never overlap; {platz}
10. No particles, sparkles, floating objects, magic swirls, mist, smoke or glow haze anywhere; glow only as small accents.
11. No smooth or rounded organic surfaces, no realistic fur/feathers/scales - only blocks and faceted prisms.
12. Expression identical in every view and matching the FACE line (watch the brow angle).
13. No text except view labels and swatch labels; no watermark, no logo.
14. The TOP VIEW is a true top-down view of the SAME pose - not a 3/4 view.

FINAL SELF-CHECK BEFORE OUTPUT: count {check} in each of the 4 views and the TOP VIEW; verify the asymmetric parts in the
BACK view. Fix any mismatch before finishing.

QUALITY: highest detail, sharp edges, clean readable silhouettes, high resolution, 16:9 landscape."""

DETAIL = """Create ONE detail reference sheet for the game pet shown in the attached turnaround sheet ({datei}).
Keep the pet EXACTLY as in the attached sheet: same design, colours, proportions, accessories, counts and facial expression.
Do not redesign, do not add or remove anything.

STYLE (same as the attached sheet): chunky pet built from many small slightly tilted blocks, faceted crystals and claws,
thin dark ink outline, crisp edges, even soft studio light from the front-top, plain very light grey background.
No pedestal, no ground decoration, no particles, no sparkles, no glow haze, no motion lines.

LAYOUT: 16:9 landscape, highest resolution, 2 rows x 4 equal framed boxes with a small label under each box:
{boxen}
- close-ups are magnified, sharp and orthographic; every box shows only this pet
- nothing overlaps, nothing is cut off by the border

CONSISTENCY - CHECK BEFORE FINISHING:
1. Each close-up shows the SAME part as in the attached sheet with the SAME count ({counts}).
2. Colours match the attached sheet exactly; no new colours.
3. Asymmetric details stay on the same body side: the pet's LEFT side is image RIGHT in FACE FRONT.
4. Expression in FACE FRONT and FACE SIDE is identical to the attached sheet."""

POS = {1: "LEFT", 2: "MIDDLE", 3: "RIGHT"}

PETS = [
    dict(datei="bluetenhirsch", name="Blütenhirsch", welt="wiese", pos=1, kurz="the deer with blossom antlers",
         subject="cute epic meadow pet - a slender golden-brown deer standing calmly on all four legs, head raised and turned to the front, "
                 "cream chest, belly, inner legs and muzzle, white spots on the back, big branching antlers (each antler 5 tines) overgrown with "
                 "small pink and white blossoms and green leaves, a garland of pink and white flowers and leaves around the neck that continues "
                 "along the back to the hip, short cream tail, dark brown hooves.",
         face="big friendly blue eyes with a white highlight, no brows, small dark nose, closed gentle smile, ears sideways with cream inside. "
              "Expression = calm and friendly: eyes wide, mouth corners slightly up.",
         palette="  MAIN golden brown #C8873C ~60% (body, legs, head),\n  SECOND cream #F4E3C3 ~20% (chest, belly, muzzle, spots),\n"
                 "  ACCENT blossom pink #F28DB6 ~10% (blossoms), EXTRA leaf green #64B046 (leaves) and antler brown #7A4E2A (antlers, hooves),\n"
                 "  GLOW none - this pet does not glow (eyes blue #4AB4F0)",
         callouts="ANTLER (one antler with its blossoms) | GARLAND (neck and back flowers) | HOOF",
         spread="antlers and tail", asym="- the flower garland is symmetric; the white back spots are symmetric (no asymmetric parts).",
         fixed="head raised, mouth closed, all four hooves on the ground", counts="4 legs, 2 antlers with 5 tines each, 2 ears, 2 eyes",
         back="back spots, garland along the spine, tail", platz="the antlers fit completely inside each view.",
         check="legs, antler tines and ears",
         boxen="row 1: FACE FRONT | FACE SIDE | ANTLER (one antler from the side, count the tines and blossoms) | GARLAND (neck flower garland from the front)\n"
               "row 2: BACK FLOWERS (flowers along the spine from above) | FRONT LEG + HOOF | TAIL (from behind) | TOP VIEW (whole pet from above, head to the image bottom)"),
    dict(datei="rosenpfau", name="Rosenpfau", welt="wiese", pos=2, kurz="the blue peacock with the open tail fan",
         subject="cute legendary meadow pet - a proud royal-blue peacock standing on two legs, body facing the front, a HUGE open tail fan "
                 "standing up behind it like a wheel (11 long feathers, teal with a pink-magenta gem eye in a gold rim at each tip), "
                 "light blue wing feathers folded at the sides, a crown of pink roses and leaves on the head, a collar of pink roses around the neck, "
                 "short head crest, small orange-yellow beak, dark navy legs with gold anklets.",
         face="big blue eyes with a white highlight and a thin white ring, no brows, small yellow-orange beak, calm proud look. "
              "Expression = proud: eyes half-open, head held high.",
         palette="  MAIN royal blue #2E5AD0 ~45% (body, neck, head),\n  SECOND teal #2EC2BE ~35% (tail fan, wing tips),\n"
                 "  ACCENT rose pink #F06A9E ~10% (roses, gem eyes), EXTRA gold #FFC21A (gem rims, anklets) and leaf green #5DAE47,\n"
                 "  GLOW magenta #FF6FD8 used ONLY on the 11 gem eyes of the tail - never on large surfaces",
         callouts="TAIL FEATHER (one feather with its gem eye) | ROSE CROWN | FOOT",
         spread="the tail fan and the wings", asym="- no asymmetric parts; the tail fan is symmetric with its middle feather on the centre line.",
         fixed="tail fan fully OPEN behind the body, wings folded, beak closed", counts="2 legs, 11 tail feathers, 11 gem eyes, 2 wings, 2 eyes",
         back="back of the tail fan with the feather shafts, wing backs", platz="the tail fan fits completely inside each view.",
         check="tail feathers, gem eyes and legs",
         boxen="row 1: FACE FRONT | FACE SIDE | ROSE CROWN (from the front) | TAIL FEATHER (one feather tip flat from the front: gem eye, gold rim)\n"
               "row 2: TAIL FAN FROM BEHIND | WING (folded, from the side) | FOOT + ANKLET | TOP VIEW (whole pet from above, head to the image bottom)"),
    dict(datei="fruehlingseinhorn", name="Frühlings-Einhorn", welt="wiese", pos=3, kurz="the pastel unicorn",
         subject="cute mythic meadow pet - a lavender-white unicorn pony standing on all four legs, head turned to the front, a golden spiral horn, "
                 "a flowing pastel rainbow mane (pink, yellow, mint, light blue bands) falling to one side of the neck, a matching rainbow tail, "
                 "a crown of pink and peach flowers on the head, a thick garland of flowers and leaves around the neck, golden hooves.",
         face="big light-blue eyes with long dark lashes and a white highlight, no brows, small pink nostrils, closed sweet smile, "
              "pink ears. Expression = sweet and happy: eyes wide, mouth corners up.",
         palette="  MAIN lavender white #EDE2F6 ~55% (body, head, legs),\n  SECOND pastel pink #F7A8D2 ~20% (mane band, flowers, ears),\n"
                 "  ACCENT gold #FFC21A ~10% (horn, hooves), EXTRA rainbow bands mint #8EE8C8, yellow #FFE27A, light blue #9AD4FF and leaf green #6DBA52,\n"
                 "  GLOW soft gold #FFE58A used ONLY on the horn tip - never on large surfaces",
         callouts="HORN + FLOWER CROWN | MANE | HOOF",
         spread="mane and tail", asym="- the mane falls on the pet's RIGHT side of the neck: FRONT = image left | BACK = image right | SIDE = far side, only its top edge visible",
         fixed="mouth closed, all four hooves on the ground, tail hanging down in a soft S", counts="4 legs, 1 horn, 2 ears, 2 eyes, 5 mane colour bands",
         back="mane from behind, tail, garland bow", platz="no rainbow trails, the mane and tail are solid blocks, not effects.",
         check="legs, ears and the horn",
         boxen="row 1: FACE FRONT | FACE SIDE | HORN + FLOWER CROWN (from the front) | NECK GARLAND (from the front)\n"
               "row 2: MANE (from the side, show the colour bands) | TAIL (from the side) | HOOF | TOP VIEW (whole pet from above, head to the image bottom)"),
    dict(datei="glimmereule", name="Glimmer-Eule", welt="pilzwald", pos=1, kurz="the owl with mushrooms and twig antlers",
         subject="cute epic mushroom-forest pet - a round chunky owl standing upright on two feet, brown-purple feathers, cream face disc and chest, "
                 "two small twig antlers on the head with moss and two tiny red white-dotted toadstools, moss and leaves on the shoulders, "
                 "small red toadstools on both wings, wings folded at the sides with purple feather tips ending in small glowing yellow dots, yellow talons.",
         face="HUGE round yellow-orange eyes with black pupils and a white highlight, dark purple brows angled slightly down to the beak, "
              "small hooked yellow beak. Expression = wise and alert: eyes wide open, brows slightly lowered.",
         palette="  MAIN warm brown #7A5236 ~40% (body, head),\n  SECOND purple #7B4FA0 ~25% (wings, brows),\n"
                 "  ACCENT cream #F0DDBE ~15% (face disc, chest), EXTRA moss green #5E9E3A and toadstool red #E0352B with white dots,\n"
                 "  GLOW warm yellow #FFD84A used ONLY on the eyes and the 6 wing-tip dots - never on large surfaces",
         callouts="TWIG ANTLERS + TOADSTOOLS | WING | TALONS",
         spread="wings and twig antlers", asym="- no asymmetric parts (mushrooms are mirrored on both sides).",
         fixed="wings folded at the sides, beak closed, both feet on the ground", counts="2 eyes, 2 twig antlers, 2 head toadstools, 2 wings, 6 glowing wing dots, 2 feet with 4 talons each",
         back="back feathers, moss and toadstools on the back, short tail feathers", platz="",
         check="eyes, toadstools, wing dots and talons",
         boxen="row 1: FACE FRONT | FACE SIDE | TWIG ANTLERS (head from above-front, toadstools) | WING (folded, from the side, feather tips with glow dots)\n"
               "row 2: SHOULDER MOSS + TOADSTOOL | TALONS (from the front) | BACK (from behind) | TOP VIEW (whole pet from above, head to the image bottom)"),
    dict(datei="pilzkoenigbaer", name="Pilzkönig-Bär", welt="pilzwald", pos=2, kurz="the brown bear with crown and mushroom cape",
         subject="legendary mushroom-forest pet - a big strong brown bear standing on all four legs, a golden crown with three red white-dotted "
                 "toadstools on its head, a royal cape draped over the back that looks like a red toadstool cap (red with white dots, cream fur trim "
                 "with dark spots) reaching down to the hind legs, a gold clasp with an orange-yellow gem on the chest, moss and leaves on the "
                 "shoulders, dark brown paws with green moss bands around the wrists.",
         face="small golden-yellow eyes with a highlight, thick dark brows angled down to the nose, tan muzzle with a black nose, mouth closed. "
              "Expression = stern and royal: brows lowered, mouth a straight line.",
         palette="  MAIN bear brown #6B4228 ~45% (body, head, legs),\n  SECOND toadstool red #D7322A ~30% (cape, toadstools),\n"
                 "  ACCENT gold #FFC21A ~10% (crown, clasp), EXTRA cream #F2E2C8 (cape trim, dots, muzzle) and moss green #5C9C38,\n"
                 "  GLOW amber #FFB43A used ONLY on the chest gem and the eyes - never on large surfaces",
         callouts="CROWN + TOADSTOOLS | CAPE (from behind) | PAW",
         spread="the cape", asym="- no asymmetric parts.",
         fixed="cape draped over the back, mouth closed, all four paws on the ground", counts="4 legs, 3 crown toadstools, 1 chest gem, 2 ears, 2 eyes",
         back="the whole cape with its dots and fur trim", platz="",
         check="legs, crown toadstools and cape dots",
         boxen="row 1: FACE FRONT | FACE SIDE | CROWN (from the front, 3 toadstools) | CHEST CLASP + GEM\n"
               "row 2: CAPE FROM BEHIND (dots, fur trim) | SHOULDER MOSS | FRONT PAW + MOSS BAND | TOP VIEW (whole pet from above, head to the image bottom)"),
    dict(datei="wurzelgeistelch", name="Wurzelgeist-Elch", welt="pilzwald", pos=3, kurz="the wooden elk spirit with glowing veins",
         subject="mythic mushroom-forest pet - a big elk made of dark bark and wood blocks, glowing yellow vein cracks running over body, legs and head, "
                 "huge branching root antlers (each antler 4 branches) with two small glowing lanterns hanging from them, moss, leaves and three small "
                 "red toadstools on the back and neck, a beard of moss under the chin, stepping forward with its LEFT front leg raised.",
         face="glowing yellow eyes without pupils, heavy bark brows angled down to the nose, dark muzzle, mouth closed. "
              "Expression = ancient and stern: brows lowered, eyes narrow and glowing.",
         palette="  MAIN bark brown #5A3A22 ~55% (body, legs, head),\n  SECOND moss green #5E9A34 ~25% (moss, leaves),\n"
                 "  ACCENT antler brown #7B5434 ~10% (antlers), EXTRA toadstool red #D8352A with cream #F2E4C8 dots,\n"
                 "  GLOW warm yellow #FFD447 used ONLY on the thin vein cracks, the eyes and the 2 lanterns - never on large surfaces",
         callouts="ANTLER + LANTERN | GLOWING VEINS (leg close-up) | HOOF",
         spread="antlers and the raised leg", asym="- raised front leg = the elk's LEFT front leg: FRONT = image right | BACK = image left | SIDE = near side, fully visible | 3/4 = image right\n"
                                                    "- lanterns: one on each antler (symmetric)",
         fixed="LEFT front leg raised, mouth closed, the other three hooves on the ground", counts="4 legs, 2 antlers with 4 branches each, 2 lanterns, 3 toadstools, 2 eyes",
         back="moss and toadstools on the back, veins, short tail", platz="the antlers fit completely inside each view.",
         check="legs, antler branches, lanterns and toadstools",
         boxen="row 1: FACE FRONT | FACE SIDE | ANTLER (one antler with its lantern, from the front) | BACK MOSS + TOADSTOOLS (from above)\n"
               "row 2: GLOWING VEINS (side of the body) | RAISED FRONT LEG + HOOF | TAIL (from behind) | TOP VIEW (whole pet from above, head to the image bottom)"),
    dict(datei="seerosenkrokodil", name="Seerosen-Krokodil", welt="sumpf", pos=1, kurz="the green crocodile with the lily pad",
         subject="epic swamp pet - a long low green crocodile standing on four short bent legs, head facing the front, WIDE OPEN jaws with many white "
                 "triangle teeth and a pink mouth inside, cream belly and lower jaw, a ridged back of raised dark green scale blocks, a big lily pad "
                 "with one pink lotus flower lying on its back between the shoulders, moss patches on the back, long tail with a row of ridges.",
         face="yellow eyes with a black slit pupil set on top of the head, dark green brow ridges angled down to the snout. "
              "Expression = hungry and grumpy: brows lowered, jaws wide open.",
         palette="  MAIN crocodile green #4E9A3A ~55% (body, head, legs, tail),\n  SECOND dark green #2F6B2A ~20% (back ridges, scales),\n"
                 "  ACCENT cream #EEE2B8 ~15% (belly, lower jaw, teeth), EXTRA mouth pink #E6747E and lotus pink #F49AC8,\n"
                 "  GLOW yellow #FFE45A used ONLY on the eyes - never on large surfaces",
         callouts="OPEN JAWS (from the side) | LILY PAD + LOTUS | FOOT",
         spread="legs and tail", asym="- no asymmetric parts (the lotus sits on the centre line).",
         fixed="jaws WIDE OPEN, tail straight back with a slight curve", counts="4 legs with 4 claws each, 1 lily pad, 1 lotus, 2 eyes, 10 teeth per jaw side",
         back="back ridges, lily pad from behind, tail ridges", platz="the long tail fits completely inside each view.",
         check="legs, teeth and back ridges",
         boxen="row 1: FACE FRONT (open jaws) | FACE SIDE (open jaws, count the teeth) | LILY PAD + LOTUS (from above) | BACK RIDGES (from the side)\n"
               "row 2: TAIL (from above) | FRONT FOOT (from the front) | BELLY (from below) | TOP VIEW (whole pet from above, head to the image bottom)"),
    dict(datei="irrlichtreiher", name="Irrlicht-Reiher", welt="sumpf", pos=2, kurz="the grey-blue heron",
         subject="legendary swamp pet - a tall elegant heron standing on two long thin dark legs, white neck in an S-curve and white chest, "
                 "grey-blue back, long blue-teal wings folded at the sides with glowing cyan feather edges, three dark crest feathers at the back "
                 "of the head, a long pointed yellow-grey beak, two small glowing cyan wisp lights hanging from the crest feathers (attached, not floating).",
         face="yellow eye with a black pupil and a thin dark eye stripe, no brows, long beak closed. "
              "Expression = calm and watchful: eye open, head level.",
         palette="  MAIN heron grey-blue #7E98B0 ~40% (back, wings top),\n  SECOND white #EEF2F6 ~30% (neck, chest),\n"
                 "  ACCENT teal #2E9AB0 ~15% (wing feathers), EXTRA beak yellow-grey #C9B76A and leg dark #2E3440,\n"
                 "  GLOW cyan #6FF0FF used ONLY on the wing feather edges and the 2 wisp lights - never on large surfaces",
         callouts="HEAD + CREST + WISPS | WING (folded) | FOOT",
         spread="wings and beak", asym="- no asymmetric parts.",
         fixed="wings folded, beak closed, standing on both legs", counts="2 legs, 3 toes forward + 1 back per foot, 3 crest feathers, 2 wisp lights, 2 wings",
         back="back feathers, wing backs, tail feathers", platz="the long legs and the beak fit completely inside each view; no cattails, no water.",
         check="legs, toes, crest feathers and wisps",
         boxen="row 1: FACE FRONT | FACE SIDE (beak, crest, wisps) | NECK S-CURVE (from the side) | WING (folded, glowing edges)\n"
               "row 2: TAIL FEATHERS (from behind) | LEG + FOOT (count toes) | CHEST (from the front) | TOP VIEW (whole pet from above, head to the image bottom)"),
    dict(datei="nebelschlange", name="Nebelschlange", welt="sumpf", pos=3, kurz="the giant coiled teal serpent",
         subject="mythic swamp pet - a giant serpent coiled in one round flat ring on the ground, the front third of the body rising up in a tall "
                 "S-curve, head at the top facing the front with an OPEN mouth and two long white fangs, teal-green scale blocks on top, pale mint "
                 "belly plates in horizontal bands on the raised neck, moss patches and one pink lotus on the coil, a small fin-crest along the back of the head.",
         face="glowing cyan eyes with a dark slit pupil, heavy teal brow scales angled down to the snout, forked pink tongue. "
              "Expression = threatening: brows lowered, mouth open, fangs visible.",
         palette="  MAIN serpent teal #2E7E78 ~50% (body scales),\n  SECOND mint #BFE8D6 ~25% (belly plates),\n"
                 "  ACCENT moss green #5E9E3A ~10% (moss), EXTRA dark teal #1E4F4C (scale edges) and lotus pink #F49AC8,\n"
                 "  GLOW cyan #6FF0FF used ONLY on the eyes - never on large surfaces; NO mist",
         callouts="OPEN MOUTH + FANGS (from the side) | BELLY PLATES | COIL + LOTUS",
         spread="the coil", asym="- the lotus sits on the coil at the serpent's LEFT front: FRONT = image right | BACK = image left | SIDE = near side",
         fixed="body coiled in one ring, neck raised in an S, mouth OPEN", counts="2 fangs, 2 eyes, 1 lotus, 1 coil ring",
         back="the raised neck from behind with the back scales and head crest, the coil", platz="NO mist, NO water, NO smoke - only the serpent.",
         check="eyes, fangs and the lotus",
         boxen="row 1: FACE FRONT (open mouth) | FACE SIDE (fangs, tongue, head crest) | BELLY PLATES (neck from the front) | BACK SCALES (neck from behind)\n"
               "row 2: COIL (from the side) | LOTUS + MOSS on the coil | TAIL TIP | TOP VIEW (whole pet from above, head to the image bottom)"),
    dict(datei="karakal", name="Karakal", welt="wueste", pos=1, kurz="the caracal cat with ear tufts",
         subject="epic desert pet - a lean caracal cat standing on all four legs, head turned to the front, orange-tan fur, cream chest, belly and "
                 "muzzle, very tall pointed ears with long black ear tufts, white whiskers, dark brown paws and lower legs, a short tail with a dark tip, "
                 "a small red scar mark on its LEFT hind leg.",
         face="narrow yellow eyes with a black pupil, dark tear lines from the eyes to the muzzle, dark brows angled down to the nose, mouth closed. "
              "Expression = fierce and focused: brows lowered, eyes narrow.",
         palette="  MAIN caracal orange-tan #C47A3A ~55% (body, head, legs),\n  SECOND cream #F1DDBA ~20% (chest, belly, muzzle),\n"
                 "  ACCENT dark brown #4A2E1E ~10% (ear tufts, paws, tail tip, tear lines), EXTRA red scar #C8383A and whisker white #FFFFFF,\n"
                 "  GLOW yellow #FFD447 used ONLY on the eyes - never on large surfaces",
         callouts="EARS + TUFTS | SCAR (hind leg) | PAW",
         spread="ears, legs and tail", asym="- scar = on the caracal's LEFT hind leg: FRONT = hidden | BACK = image left | SIDE = near side, fully visible | 3/4 = visible on the near hind leg",
         fixed="mouth closed, all four paws on the ground, tail held slightly up", counts="4 legs, 2 ears, 2 ear tufts, 2 eyes, 3 whiskers per side, 1 scar",
         back="tail with dark tip, back of the ears with tufts", platz="",
         check="legs, ears, tufts and the scar position",
         boxen="row 1: FACE FRONT | FACE SIDE | EAR (from the front, tuft) | SCAR (left hind leg close-up)\n"
               "row 2: FRONT PAW (from the front) | TAIL (from the side) | BACK (from behind) | TOP VIEW (whole pet from above, head to the image bottom)"),
    dict(datei="panzerskorpion", name="Panzer-Skorpion", welt="wueste", pos=2, kurz="the armoured brown scorpion",
         subject="legendary desert pet - a big armoured scorpion standing on 8 legs (4 per side), two large pincers held forward and open, "
                 "dark maroon-brown armour plates with tan-gold bands on every segment, a segmented tail (6 segments) curled up and forward over "
                 "the back, ending in a glowing amber stinger, small head with glowing yellow eyes.",
         face="two glowing yellow eyes on the front of the head, heavy armour brows angled down to the centre, small mandibles. "
              "Expression = aggressive: brows lowered, pincers raised.",
         palette="  MAIN maroon brown #6A3424 ~55% (armour plates),\n  SECOND tan gold #C8913A ~25% (bands, pincer insides),\n"
                 "  ACCENT dark brown #3A2018 ~10% (joints, legs), EXTRA pincer tip ivory #F2DDB0,\n"
                 "  GLOW amber #FFB33A used ONLY on the stinger and the eyes - never on large surfaces",
         callouts="PINCER (open, from above) | TAIL + STINGER (from the side) | LEG",
         spread="pincers, legs and tail", asym="- no asymmetric parts (both pincers open the same way).",
         fixed="both pincers OPEN and held forward, tail curled up over the back", counts="8 legs (4 per side), 2 pincers, 6 tail segments, 1 stinger, 2 eyes",
         back="tail from behind, armour plate bands", platz="the tail fits completely inside each view.",
         check="legs per side, tail segments and pincers",
         boxen="row 1: FACE FRONT | FACE SIDE | PINCER (open, from above) | STINGER (close-up)\n"
               "row 2: TAIL SEGMENTS (from the side) | LEG (from the side, count the segments) | BACK ARMOUR (from above) | TOP VIEW (whole pet from above, head to the image bottom)"),
    dict(datei="sphinxkatze", name="Sphinx-Katze", welt="wueste", pos=3, kurz="the golden sphinx cat with pharaoh headdress",
         subject="mythic desert pet - a big golden lion-cat sitting upright like a sphinx on its hind legs with both front legs straight, "
                 "a royal blue-and-gold striped pharaoh headdress (nemes) with a cyan gem on the forehead, gold armour bands on all four legs, "
                 "a gold collar, a long tail with blue-gold rings curled to one side, a small red scar on its LEFT cheek.",
         face="glowing golden-yellow eyes with a black pupil and dark eyeliner, dark brows angled down to the nose, small dark nose, mouth closed. "
              "Expression = noble and stern: brows lowered, mouth straight.",
         palette="  MAIN lion gold #D6A23E ~55% (body, head, legs),\n  SECOND royal blue #2E4FA8 ~20% (headdress stripes, tail rings),\n"
                 "  ACCENT gold #FFC21A ~15% (headdress stripes, armour bands, collar), EXTRA dark brown #5A3A1E (brows, nose) and scar red #C8383A,\n"
                 "  GLOW cyan #5FF0E8 used ONLY on the forehead gem and small gems in the armour bands - never on large surfaces",
         callouts="HEADDRESS + GEM | LEG ARMOUR | TAIL RINGS",
         spread="tail and headdress", asym="- scar = on the cat's LEFT cheek: FRONT = image right | BACK = hidden | SIDE = near side, fully visible | 3/4 = image right\n"
                                            "- tail curls around the cat's RIGHT side: FRONT = image left | BACK = image right | SIDE = far side, tip visible",
         fixed="sitting upright, front legs straight, mouth closed", counts="4 legs, 4 armour bands, 1 forehead gem, 5 tail rings, 2 eyes, 1 scar",
         back="headdress from behind with its braid, back, tail", platz="NO sand swirl, NO floating cubes.",
         check="legs, armour bands, tail rings and the scar position",
         boxen="row 1: FACE FRONT | FACE SIDE | HEADDRESS (from behind, braid) | FOREHEAD GEM (close-up)\n"
               "row 2: FRONT LEG ARMOUR BAND | TAIL RINGS (from the side) | COLLAR | TOP VIEW (whole pet from above, head to the image bottom)"),
    dict(datei="schneeleopard", name="Schneeleopard", welt="schnee", pos=1, kurz="the spotted snow leopard",
         subject="epic snow pet - a crouching snow leopard on all four legs ready to pounce, head low and facing the front, snarling OPEN mouth "
                 "with white fangs, white-grey fur with black-grey rosette spots, a row of icy blue crystal spikes along the spine from the neck "
                 "to the hip, a very long thick spotted tail curled up in a loop with an ice crystal at the tip, white whiskers.",
         face="yellow eyes with a black pupil, dark brows angled down to the nose, pink nose, open snarl with 4 fangs. "
              "Expression = fierce: brows lowered, mouth open snarling.",
         palette="  MAIN snow white-grey #E4E6EC ~55% (body, head, legs),\n  SECOND dark grey #3E424C ~20% (rosette spots),\n"
                 "  ACCENT ice blue #6EC8F0 ~10% (crystal spikes), EXTRA light grey #B8BCC6 and mouth pink #D9607A,\n"
                 "  GLOW cyan-white #BFF6FF used ONLY on the crystal tips - never on large surfaces",
         callouts="SPINE CRYSTALS | TAIL + CRYSTAL TIP | PAW",
         spread="legs and the curled tail", asym="- no asymmetric parts (spots may vary but keep them similar on both sides).",
         fixed="crouching low, mouth OPEN, tail curled up in a loop", counts="4 legs, 4 fangs, 2 ears, 7 spine crystals, 1 tail crystal, 2 eyes",
         back="spine crystals from behind, tail loop", platz="the tail fits completely inside each view.",
         check="legs, spine crystals and fangs",
         boxen="row 1: FACE FRONT (snarl) | FACE SIDE | SPINE CRYSTALS (from the side) | FUR SPOTS (close-up)\n"
               "row 2: TAIL LOOP + CRYSTAL TIP | FRONT PAW (from the front) | BACK (from behind) | TOP VIEW (whole pet from above, head to the image bottom)"),
    dict(datei="eisrentier", name="Eis-Rentier", welt="schnee", pos=2, kurz="the reindeer with ice crystal antlers",
         subject="legendary snow pet - a sturdy brown reindeer standing on all four legs, head facing the front, a thick cream neck ruff, "
                 "huge antlers made of icy blue crystals (each antler 5 crystal points), clusters of ice crystals on the shoulders, along the back "
                 "and around the lower legs, dark hooves, short cream tail.",
         face="glowing cyan eyes with a white highlight, dark brown brows angled down to the nose, dark nose, mouth closed. "
              "Expression = proud and cold: brows lowered, head high.",
         palette="  MAIN reindeer brown #6A4A34 ~45% (body, head, legs),\n  SECOND cream #EDE3D2 ~20% (neck ruff, muzzle, tail),\n"
                 "  ACCENT ice blue #6EC8F0 ~25% (antlers, crystals), EXTRA dark brown #3A2A20 (hooves, nose),\n"
                 "  GLOW cyan #7FF4FF used ONLY on the eyes and the crystal tips - never on large surfaces; NO frost breath",
         callouts="CRYSTAL ANTLER | SHOULDER CRYSTALS | LEG CRYSTALS + HOOF",
         spread="antlers and legs", asym="- no asymmetric parts.",
         fixed="mouth closed, all four hooves on the ground", counts="4 legs, 2 antlers with 5 crystal points each, 2 ears, 2 eyes, 4 leg crystal clusters",
         back="back crystals, neck ruff from behind, tail", platz="the antlers fit completely inside each view; no frost cloud.",
         check="legs, antler points and crystal clusters",
         boxen="row 1: FACE FRONT | FACE SIDE | CRYSTAL ANTLER (one antler from the front) | NECK RUFF (from the front)\n"
               "row 2: BACK + SHOULDER CRYSTALS (from above) | LOWER LEG CRYSTALS + HOOF | TAIL (from behind) | TOP VIEW (whole pet from above, head to the image bottom)"),
    dict(datei="yeti", name="Yeti", welt="schnee", pos=3, kurz="the big white-blue yeti",
         subject="mythic snow pet - a huge white-blue furry yeti ape standing on its legs and knuckles (gorilla stance), very broad shoulders, "
                 "long arms, small head with a roaring OPEN mouth, light blue face and chest, large icy blue crystal shards growing out of both "
                 "shoulders, both forearms and both knees, white shaggy fur made of layered pointed fur blocks.",
         face="glowing blue eyes, heavy white brows angled down to the nose, open roaring mouth with 4 square fangs and a dark blue inside. "
              "Expression = angry roar: brows lowered, mouth wide open.",
         palette="  MAIN snow white #EEF2FA ~50% (fur),\n  SECOND pale blue #A9C4EE ~25% (face, chest, palms, fur shading),\n"
                 "  ACCENT ice blue #5EB8F0 ~15% (crystal shards), EXTRA dark blue #2A3E78 (mouth inside, nails),\n"
                 "  GLOW cyan #7FF4FF used ONLY on the eyes and the crystal tips - never on large surfaces; NO snow swirl",
         callouts="SHOULDER CRYSTALS | FOREARM + FIST | KNEE CRYSTALS + FOOT",
         spread="arms and shoulder crystals", asym="- no asymmetric parts.",
         fixed="knuckles on the ground, mouth OPEN roaring", counts="2 arms, 2 legs, 4 fangs, 2 eyes, 6 crystal clusters (2 shoulders, 2 forearms, 2 knees)",
         back="back fur layers, back of the shoulder crystals", platz="NO snowflakes, NO snow swirl.",
         check="arms, legs, fangs and crystal clusters",
         boxen="row 1: FACE FRONT (roar) | FACE SIDE | SHOULDER CRYSTALS (from the front) | FUR LAYERS (back close-up)\n"
               "row 2: FOREARM + FIST (from the side) | KNEE CRYSTALS + FOOT | CHEST (from the front) | TOP VIEW (whole pet from above, head to the image bottom)"),
]

WELT = {"wiese": "Wiese", "pilzwald": "Pilzwald", "sumpf": "Sumpf", "wueste": "Wüste", "schnee": "Schnee"}
out = ["# Prompts: Vorlagen für die 15 seltenen Pets (Episch / Legendär / Mythisch, Welten 1–5)", "",
       "Erzeugt von `prompt_seltene_pets.py`. Gleiches Format wie die Kristallwolf-Vorlage (`ansichten-kristallwolf-v2.webp`, `details-kristallwolf-v2.webp`).",
       "Pro Pet 2 Schritte im selben Chat (ChatGPT / Gemini):",
       "1. Ansichten-Blatt: **2 Bilder anhängen** – `tiere-v2-<welt>.webp` (Design) und `ansichten-kristallwolf-v2.webp` (Stil + Aufbau). Speichern als `ansichten-<pet>.webp`.",
       "2. Detail-Blatt: das Ergebnis aus Schritt 1 anhängen. Speichern als `details-<pet>.webp`.",
       "Ist eine Ansicht falsch, der Bild-KI genau den Fehler auf Englisch schreiben (z. B. „the SIDE view shows both eyes – make it a true 90 degree profile“).", ""]
for p in PETS:
    a = ANSICHT.format(bild=f"tiere-v2-{p['welt']}.webp", pos=POS[p["pos"]], **{k: v for k, v in p.items() if k not in ("pos",)})
    d = DETAIL.format(datei=f"ansichten-{p['datei']}.webp", boxen=p["boxen"], counts=p["counts"])
    out += [f"## {p['name']} ({WELT[p['welt']]})", "",
            f"**Schritt 1** – anhängen: `tiere-v2-{p['welt']}.webp` + `ansichten-kristallwolf-v2.webp` → speichern als `ansichten-{p['datei']}.webp`", "",
            "```", a, "```", "",
            f"**Schritt 2** – anhängen: `ansichten-{p['datei']}.webp` → speichern als `details-{p['datei']}.webp`", "",
            "```", d, "```", ""]
open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "prompt-seltene-pets.md"), "w", encoding="utf-8").write("\n".join(out))
print(len(PETS), "Pets geschrieben")

# --- Serien-Prompt: EIN Prompt pro Welt, die Bild-KI erstellt alle 6 Blaetter (3 Pets x Ansichten + Details) nacheinander ---
SERIE = """You will create a SERIES of {n} images for me, ONE IMAGE PER REPLY, in the exact order of the JOB LIST below.
Create image 1 now. After each image, write only one short line "Done: <file name> - next: <next file name>" and then
IMMEDIATELY continue with the next image in the same reply if you can; if you have to stop, continue with the next image
as soon as I write "next". Never skip an image, never merge two images into one, never change the order.

ATTACHED IMAGES:
- image A ({bild}): the pet designs. The 3 pets of the BOTTOM row are the pets of this series (left, middle, right).
  Keep their design, colours, pose, accessories and facial expression. Ignore the top row and all particles, sparkles,
  swirls, mist and ground effects in that image.
- image B (ansichten-kristallwolf-v2.webp): the STYLE and LAYOUT of every TURNAROUND sheet. Copy the block style, line weight,
  light, background, box layout, labels and swatches exactly. Do NOT copy the wolf itself.
- image C (details-kristallwolf-v2.webp): the STYLE and LAYOUT of every DETAIL sheet (2 rows x 4 framed boxes). Do NOT copy the wolf.

JOB LIST:
{jobs}

RULES FOR EVERY TURNAROUND SHEET (one 16:9 landscape image per pet):
- TOP ROW, same scale, all on ONE shared ground line, orthographic, no perspective:
  FRONT | SIDE (the pet's LEFT side, head pointing to image LEFT, a true 90 degree profile with only ONE eye visible) | BACK | 3/4 (turned to its right, ~10% larger)
- BOTTOM ROW, 6 framed boxes: FACE (head straight from the front) | HEAD SIDE | the 3 callouts of that pet | TOP VIEW (whole pet straight from above,
  orthographic, head pointing to the image BOTTOM)
- right of the bottom row: colour swatches MAIN / SECOND / ACCENT / EXTRA / GLOW with their hex codes; small labels under each view and box
- clean very light grey background, even soft studio light from the front-top, soft contact shadows only, NO pedestal, NO ground decoration

RULES FOR EVERY DETAIL SHEET (one 16:9 landscape image per pet, made from the turnaround sheet you just created for that pet):
- 2 rows x 4 equal framed boxes as listed for that pet, small label under each box, magnified, sharp, orthographic close-ups
- the pet EXACTLY as in its turnaround sheet: same design, colours, proportions, counts and expression - no redesign

STYLE FOR ALL IMAGES (same as image B):
- chunky blocky 3D game pet, collectible toy look, stylised 3D render, NOT pixel art, NOT voxel noise, NOT smooth
- body, head and legs built from MANY SMALL SLIGHTLY TILTED BLOCKS of 2-3 shades of one colour, never one smooth blob and never a perfect voxel grid
- crystals, horns, claws, teeth and gems are sharp faceted prisms with light/mid/dark facets
- thin dark ink outline around every part, crisp edges with a tiny bevel, flat faces, no raised studs
- only the palette colours of that pet; glow only as small accents where listed

CONSISTENCY - CHECK EVERY IMAGE BEFORE FINISHING IT:
1. Same pet in every view and box, with the COUNTS listed for it - count them in every view.
2. Asymmetric parts: the pet's LEFT = image RIGHT in FRONT, image LEFT in BACK, near side in SIDE; follow the positions listed.
3. Fixed states never change between views. Identical proportions in every view.
4. The BACK view is a true, fully designed rear view; the TOP VIEW is a true top-down view of the same pose.
5. No particles, sparkles, floating objects, magic swirls, mist, smoke, water or glow haze anywhere.
6. Nothing cut off by the border, nothing overlaps, no text except view labels and swatch labels, no watermark.
7. Highest detail, sharp edges, clean readable silhouettes, high resolution.

THE 3 PETS:
{pets}"""

PET_KURZ = """PET {i} - {name_en} ({pos} pet of the bottom row: {kurz})
- SUBJECT: {subject}
- FACE: {face}
- PALETTE:
{palette}
- TURNAROUND CALLOUTS: {callouts}
- ASYMMETRIC PARTS:
{asym}
- FIXED STATES: {fixed}
- COUNTS: {counts}
- BACK VIEW shows: {back}. Extra: {platz}
- DETAIL SHEET BOXES:
{boxen}"""

serie = ["# Serien-Prompts: alle Blätter einer Welt in EINEM Chat", "",
         "Pro Welt **ein** neuer Chat (ChatGPT / Gemini). **3 Bilder anhängen:** `tiere-v2-<welt>.webp`, `ansichten-kristallwolf-v2.webp`, `details-kristallwolf-v2.webp`.",
         "Dann den Prompt der Welt einfügen. Die KI macht 6 Bilder nacheinander (je Pet Ansichten + Details). Hört sie nach einem Bild auf: `next` schreiben.",
         "Ist ein Bild falsch: den Fehler auf Englisch nennen (z. B. „the SIDE view shows both eyes – redo it as a true 90 degree profile“), danach `next`.",
         "Speichern unter den Dateinamen aus der JOB LIST in `Konzepte/`.", ""]
for w in WELT:
    ps = [p for p in PETS if p["welt"] == w]
    jobs, pets = [], []
    for i, p in enumerate(ps, 1):
        jobs += [f"{2 * i - 1}. ansichten-{p['datei']}.webp - TURNAROUND sheet of PET {i}",
                 f"{2 * i}. details-{p['datei']}.webp - DETAIL sheet of PET {i}"]
        pets.append(PET_KURZ.format(i=i, name_en=p["datei"].upper(), pos=POS[p["pos"]], **{k: v for k, v in p.items() if k != "pos"}))
    txt = SERIE.format(n=2 * len(ps), bild=f"tiere-v2-{w}.webp", jobs="\n".join(jobs), pets="\n\n".join(pets))
    serie += [f"## {WELT[w]}: " + ", ".join(p["name"] for p in ps), "", "```", txt, "```", ""]
open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "prompt-seltene-pets-serie.md"), "w", encoding="utf-8").write("\n".join(serie))
print("Serie geschrieben")
