"""Erzeugt Konzepte/prompts-welten-7-12/: je Welt ein Prompt (.txt) und ein Anhang-Bild (.png) fuer 7 Tiere,
dazu das Stil-Vorbild. Aufruf im Ordner Konzepte: python prompts_welten_7_12.py"""
import os
from PIL import Image, ImageDraw, ImageFont

HIER = os.path.dirname(os.path.abspath(__file__))
ZIEL = os.path.join(HIER, "prompts-welten-7-12")

VORLAGE = """You will create a SERIES of 7 images for me, ONE IMAGE PER REPLY, in the exact order of the JOB LIST below.
Create image 1 now. After each image write only one short line "Done: <file name> - next: <next file name>".
When I write "next", create the next image. Never skip a pet, never put two pets into one image, never change the order.
Each image is a character design reference sheet for a 3D game pet that will be rebuilt by hand from it.
Accuracy and consistency between the views matter more than beauty.

ATTACHED IMAGES:
- image A ({bild}): the pet DESIGNS of the world "{welt}". Top row "PETS" = 6 pets standing side by side, bottom "BOSS" = one big pet.
  Each pet below says which figure to use. Keep that figure's design idea, colours and mood. Ignore all loose sparks, smoke,
  floating cubes, swirls, lightning and glow haze around the figures.
- image B (stil-vorbild-kristallwolf.webp): the STYLE and LAYOUT to copy exactly (block style, line weight, light, background,
  box layout, labels, swatches). Do NOT copy the wolf itself.

JOB LIST:
{jobs}

RULES FOR EVERY IMAGE (one 16:9 landscape sheet, clean very light grey background, even soft studio light from the front-top,
soft contact shadows only, NO pedestal, NO ground decoration, NO scenery):
- TOP ROW, same scale, all on ONE shared ground line, orthographic, no perspective:
  FRONT | SIDE (the pet's LEFT side, head pointing to image LEFT, a true 90 degree profile) | BACK | 3/4 (turned to its right, ~10% larger)
- BOTTOM ROW, 6 framed boxes: FACE (head straight from the front) | HEAD SIDE | the 3 CALLOUTS of that pet | TOP VIEW (whole pet
  straight from above, orthographic, head pointing to the image BOTTOM, shows how far legs, wings and tail stand away from the body)
- right of the bottom row: colour swatches MAIN / SECOND / ACCENT / EXTRA / GLOW with their hex codes
- small text labels under each view and box

STYLE (same as image B):
- chunky blocky 3D game pet, collectible toy look, stylised 3D render, NOT pixel art, NOT voxel noise, NOT smooth
- body, head and legs built from MANY SMALL SLIGHTLY TILTED BLOCKS of 2-3 shades of one colour, never one smooth blob and never
  a perfect voxel grid
- horns, claws, teeth, crystals and spikes are sharp faceted prisms with light/mid/dark facets
- FLAMES, GHOST FIRE and LIGHTNING are SOLID faceted blades that grow out of the body, with crisp edges and an outline like the
  crystals of image B - never transparent, never loose, never glowing haze
- glowing cracks are thin clean lines or small squares BETWEEN the blocks, on less than 10% of the surface
- thin dark ink outline around every part, crisp edges with a tiny bevel, flat faces, no raised studs
- big toy proportions: head about 1/3 of the body height, strong readable silhouette, legs slightly apart and fully visible
- mood: {mood}. Fierce and cool, but still a pet for kids: no blood, no gore, no wounds
- only the palette colours listed for that pet; dark colours stay light enough that every single block is readable

CONSISTENCY - CHECK EVERY IMAGE BEFORE FINISHING IT:
1. Same pet in every view and box, with the COUNTS listed for it - count them in every view.
2. The pet is symmetric left/right unless ASYMMETRIC is listed. The pet's LEFT = image RIGHT in FRONT, image LEFT in BACK, near side in SIDE.
3. Same pose and same mouth, wing and tail state in every view. Identical proportions and heights in every view.
4. The outline of the BACK view is the exact MIRROR IMAGE of the outline of the FRONT view: same width, same height, tail, fins, wings and
   limbs at the same places. A tail or fin that is visible beside the body in BACK is also visible beside the body in FRONT.
   The BACK view is a true, fully designed rear view; the TOP VIEW is a true top-down view of the same pose, not a 3/4 view.
5. The SIDE view shows real depth and only the eyes of the near side.
6. No particles, sparks, bubbles, floating objects, swirls, mist or smoke anywhere.
7. Nothing cut off by the border, nothing overlaps; wings, horns and tails fit completely inside their view.
8. Same brow angle and same expression in every view. No text except view labels and swatch labels, no watermark.
9. Highest detail, sharp edges, clean readable silhouettes, high resolution.

THE 7 PETS:

{pets}
"""

R = ["common", "common", "uncommon", "rare", "epic", "legendary", "mythic"]
RD = ["Gewöhnlich", "Gewöhnlich", "Ungewöhnlich", "Selten", "Episch", "Legendär", "Mythisch"]
NEU = "NOT in image A - new design in the same style as the other pets of this world"


def reihe(n):
    return f"PETS row, figure {n} of 6 counted from the left"


BOSS = "the BOSS figure of image A"


def p(datei, name, en, quelle, subj, face, pal, call, fixed, counts, asym=""):
    return dict(datei=datei, name=name, en=en, quelle=quelle, subj=subj, face=face, pal=pal, call=call,
                fixed=fixed, counts=counts, asym=asym)


WELTEN = [
    dict(nr="07", id="vulkan", welt="Volcano", name="Vulkan", mood="hot, armoured, dangerous - black rock with lava inside", tiere=[
        p("lavasalamander", "Lava-Salamander", "LAVA SALAMANDER", reihe(1),
          "low, wide salamander on four short bent legs, body of dark basalt blocks, glowing lava cracks between the back plates, a row of 7 small flame blades along the spine from the head to the tail, wide flat head, medium long tail curving slightly up",
          "small angular glowing yellow eyes, angry brow ridge angled down to the nose, wide closed mouth with a glowing orange lip line and 2 small fangs",
          ("basalt #3A2E35", "lava orange #F2641C (lip line, toes, belly plates)", "flame yellow #FFC21A (flame tips, claws)", "dark red #8E2A1E (side blocks)", "#FFB347 (cracks, eyes)"),
          "BACK FLAMES (three blades from the side) | FRONT FOOT | TAIL", "mouth closed, all feet on the ground",
          "4 legs, 4 toes per foot, 2 eyes, 7 spine flames, 2 fangs"),
        p("magmakaefer", "Magma-Käfer", "MAGMA BEETLE", reihe(2),
          "stocky beetle with a big high domed shell made of dark basalt plates, large lava-orange patches between the plates, clear centre seam between two shell halves, small armoured head in front, two short antennae each ending in one flame blade",
          "two round glowing orange eyes under one heavy brow plate, two short curved mandibles, grim look",
          ("basalt #3A2E35", "lava orange #F2641C (shell patches)", "flame yellow #FFC21A (antenna flames, mandible tips)", "dark red #8E2A1E (legs)", "#FFB347 (eyes, shell seam)"),
          "SHELL (from above, both halves) | ANTENNA with flame | LEG", "shell closed, all legs on the ground",
          "6 legs (3 per side), 2 antennae, 2 mandibles, 2 eyes, 2 shell halves"),
        p("flammenschlange", "Flammenschlange", "FLAME SERPENT", reihe(5),
          "thick serpent, lower body lying in one flat coil on the ground, front body raised in a clean S, dark basalt back plates, big glowing yellow-orange belly plates running along the whole front, a short crest of 5 flame blades behind the head, pointed tail tip visible beside the coil",
          "angular yellow eyes, brows angled down, wide open mouth with 4 big fangs and a dark red inside",
          ("basalt #3A2E35", "belly amber #F59A23 (belly plates)", "lava red #D93A1C (side diamonds on the back)", "ivory #FFF0CF (fangs)", "#FFC94D (eyes, thin cracks)"),
          "HEAD CREST | BELLY PLATES (raised neck from the front) | TAIL TIP", "mouth OPEN, neck raised, exactly one coil",
          "1 head, 2 eyes, 4 fangs, 5 crest flames, 1 coil",
          "the tail tip lies on the pet's LEFT: FRONT = image right, BACK = image left, SIDE = near side"),
        p("feuerwolf", "Feuerwolf", "FIRE WOLF", reihe(3),
          "powerful wolf standing on four legs, dark rock-like fur blocks, a huge mane of flame blades in three layers (dark red outside, orange, yellow in the middle) around neck and shoulders, flame blades along the spine, bushy tail made of flame blades held up and away from the body, lava-orange paws",
          "narrow glowing yellow eyes, heavy brows angled down, snarling open mouth with white fangs, black nose, two pointed ears with orange inside",
          ("charred brown #43313A", "flame orange #F4711F (mane, tail)", "flame yellow #FFC93C (inner mane, claws)", "deep red #B3261E (outer mane)", "#FFE27A (eyes, thin leg cracks)"),
          "MANE (from the side) | TAIL | FRONT PAW", "mouth OPEN, tail up, all paws on the ground",
          "4 legs, 4 claws per paw, 2 ears, 2 eyes, 4 big fangs, 1 tail"),
        p("magmaraptor", "Magma-Raptor", "MAGMA RAPTOR", NEU,
          "fast, athletic raptor dinosaur standing upright on TWO long strong hind legs, body leaning slightly forward, long straight tail held out behind as a balance, two short arms held in front of the chest, slim body with a clear waist (NOT a bulky four-legged lizard), charred dark red-brown blocks on the back, bright ember-orange blocks on throat, chest and belly, wide yellow-orange tiger stripes across the back and tail, a tall crest of 5 flame blades swept back from the head, a small bundle of 3 flame blades at the tip of the tail, one oversized curved sickle claw on each foot",
          "long narrow snout, wide open mouth with sharp ivory teeth and a dark red inside, narrow glowing yellow eyes, brow ridge angled down to the nose, wild hunting look",
          ("charred red-brown #6B2A26 (head, back, tail, legs)", "ember orange #F4711F (throat, chest, belly)", "flame yellow #FFC93C (stripes, flame tips)", "ivory #FFF0CF (teeth, claws)", "#FFE27A (eyes, thin leg cracks)"),
          "FLAME CREST (from the side) | FOOT with sickle claw | TAIL FLAMES", "mouth OPEN, tail straight out behind, both feet flat on the ground, arms bent and not touching the ground",
          "2 legs, 3 toes per foot (one of them with the big sickle claw), 2 arms with 3 claws each, 2 eyes, 5 crest flames, 3 tail flames, 1 tail"),
        p("obsidiannashorn", "Obsidian-Nashorn", "OBSIDIAN RHINO", reihe(4),
          "massive heavy rhino, body covered by big faceted obsidian armour plates like a knight, one huge glowing lava horn on the nose and one smaller dark horn behind it, four short thick legs with lava-orange toenails, lava seams between the shoulder, back and hip plates, short tail with a stone tip",
          "small glowing orange eyes deep under a heavy forehead plate, closed grim mouth, two small ears between the plates",
          ("obsidian #2F2A3D", "stone violet-grey #5A5068 (legs, belly)", "lava orange #F2641C (nose horn, toenails)", "light facet #8C86A6 (plate edges)", "#FFB347 (seams, eyes, horn core)"),
          "HORNS (both, from the side) | SHOULDER PLATE | FRONT FOOT", "mouth closed, head slightly lowered, all feet on the ground",
          "4 legs, 3 toenails per foot, 2 horns (1 big, 1 small), 2 ears, 2 eyes"),
        p("phoenix", "Phönix", "PHOENIX", reihe(6),
          "majestic phoenix standing on two golden legs, chest out, two big wings raised in a V beside the body (red at the shoulder, orange, yellow feather tips), a crest of 5 flame feathers on the head, a long tail of 5 flame feathers hanging down behind and curving to the ground, golden collar of small feathers",
          "sharp glowing white-yellow eyes with dark brow feathers angled down, strong curved golden beak, closed, proud look",
          ("phoenix red #D7301F", "flame orange #F98A1E (wing middle, belly)", "gold #FFC21A (beak, legs, feather tips)", "dark crimson #8A1A1F (shoulders, brows)", "#FFF1A8 (eyes, tips of the tail feathers)"),
          "WING (one wing, front side) | TAIL FEATHER | FOOT with talons", "wings raised in a V, whole wingspan not wider than 1.4x the body height, beak closed, both feet on the ground",
          "2 wings with 8 long feathers each, 5 crest feathers, 5 tail feathers, 2 legs, 3 front toes + 1 back toe per foot, 2 eyes"),
    ]),
    dict(nr="08", id="gruselwald", welt="Haunted Forest", name="Gruselwald", mood="spooky, cursed, moonlit - old wood, bones and ghost fire", tiere=[
        p("kuerbisfledermaus", "Kürbis-Fledermaus", "PUMPKIN BAT", reihe(4),
          "hovering bat with a round ribbed pumpkin as its body, carved jack-o'-lantern face glowing from inside, two wide dark bat wings with orange membranes, two pointed ears, a short curled pumpkin stem with one green leaf on top, small dark feet with claws hanging down",
          "carved triangular glowing eyes angled down to the middle, wide zigzag carved grin with 6 square teeth",
          ("pumpkin orange #E8761C", "dark plum #3B2A40 (wings, ears, feet)", "membrane rust #B4501E (wing skin)", "leaf green #5E8F3A (stem, leaf)", "#FFD04A (carved eyes and mouth)"),
          "WING (front side) | STEM + LEAF | FEET", "wings spread flat, hovering at the same height in all views",
          "2 wings with 3 finger bones each, 2 ears, 2 feet with 3 claws, 2 eyes, 6 teeth"),
        p("laternenratte", "Laternen-Ratte", "LANTERN RAT", NEU,
          "sneaky hunched graveyard rat on four legs, grey-violet shaggy fur blocks, bone-white rib plates on both flanks like armour, two large torn-edged ears, long segmented tail curving up over the back that holds a small old iron lantern with green ghost light at its tip",
          "glowing green narrow eyes, brows angled down, long snout with a dark nose, two big front teeth, sly grin",
          ("grey violet #5F566E", "bone #E6DCC3 (rib plates, claws, teeth)", "iron #3A3B45 (lantern frame)", "dusty pink #B9788A (ears inside, tail)", "#7DFF8A (lantern light, eyes)"),
          "LANTERN on the tail tip | RIB PLATES (flank) | FRONT PAW", "mouth closed, lantern hangs centred above the back, all paws on the ground",
          "4 legs, 4 claws per paw, 2 ears, 2 eyes, 2 front teeth, 1 lantern, 3 rib plates per side"),
        p("geistereule", "Geister-Eule", "GHOST OWL", reihe(2),
          "upright ghostly owl, body of layered pale teal feather blocks, darker grey-green face disc, two feather horns, wings half opened at the sides, the lower body and wing tips end in pointed ghost-fire blades, two dark feet with talons",
          "huge round glowing mint eyes inside a dark face disc, sharp V-shaped brow feathers, small dark curved beak",
          ("pale teal #8FD6CF", "grey green #4F7477 (face disc, back)", "ghost mint #C9FFF0 (feather tips)", "dark slate #2E4148 (beak, feet, brows)", "#7DFFE0 (eyes)"),
          "FACE DISC | WING (front side) | FOOT", "wings half open and symmetric, standing on both feet, beak closed",
          "2 wings with 6 long feathers each, 2 feather horns, 2 eyes, 2 feet with 3 talons"),
        p("schattenwolf", "Schattenwolf", "SHADOW WOLF", reihe(1),
          "lean crouching wolf with two branching wooden antlers, dark violet-black shaggy fur blocks, a collar of dark leaves and moss, a row of thorn spikes along the spine, green glowing cracks on the shoulders, long tail ending in thorny leaf blades",
          "narrow glowing green eyes, heavy brows angled down, snarling half-open mouth with white fangs, black nose",
          ("shadow violet #40364F", "moss green #55783A (collar, spine moss)", "bark brown #5E4634 (antlers)", "light fur #7D7190 (muzzle, chest)", "#6BFF7A (eyes, cracks)"),
          "ANTLER | MOSS COLLAR | TAIL", "mouth half open, front body slightly lowered, all paws on the ground",
          "4 legs, 4 claws per paw, 2 antlers with 4 tips each, 2 ears, 2 eyes, 4 fangs"),
        p("fluchbaumbaer", "Fluch-Baumbär", "CURSED TREE BEAR", reihe(5),
          "huge bear made of old bark blocks standing upright on two short thick legs, very big arms hanging down with root claws, broad moss-covered shoulders, two branching wooden antlers, a dark hollow in the chest with a green glowing core behind three roots, small mushrooms on the shoulders",
          "glowing green eyes in dark hollows, bark brows angled down, bear muzzle with a jagged wooden mouth, slightly open",
          ("bark brown #6B4A32", "moss green #5C8038 (shoulders, back)", "dark wood #40302A (hollows, claws)", "pale mushroom #D9C7A0 (mushrooms, teeth)", "#72FF6E (eyes, chest core)"),
          "CHEST CORE | HAND with root claws | ANTLER", "standing upright, both arms hanging down away from the body, mouth slightly open",
          "2 arms, 2 legs, 4 claws per hand, 2 antlers with 5 tips each, 2 eyes, 4 shoulder mushrooms (2 per side)"),
        p("geisterpferd", "Geisterpferd", "GHOST HORSE", reihe(6),
          "tall proud ghost horse on four long legs, dark midnight-blue body blocks, bone-white armour plates on head, chest and shoulders, a mane and a long tail made of solid icy-blue ghost-fire blades, ghost-fire blades around all four hooves",
          "glowing icy-blue eyes, bone mask plate over the forehead and nose, brows angled down, closed mouth",
          ("midnight blue #2F4270", "ghost blue #4FC3F0 (mane, tail, hoof fire)", "bone #E8E1CF (mask, armour)", "pale ice #BDEFFF (blade tips)", "#8CF4FF (eyes, thin leg lines)"),
          "MANE (from the side) | HOOF with ghost fire | CHEST ARMOUR", "mouth closed, all four hooves on the ground, tail held away from the body",
          "4 legs, 2 ears, 2 eyes, 1 bone mask, 9 mane blades, 7 tail blades"),
        p("skeletthirsch", "Skelett-Hirsch", "SKELETON STAG KING", BOSS + " (take the slim deer legs and the bone colour hints of PETS row, figure 3)",
          "giant cursed forest king, a stag on four strong legs, body of dark bark and moss, a bone-white rib cage lying over the chest and flanks like armour, enormous branching antlers of old wood with solid green ghost-fire blades at the tips, a bone skull mask as the face, thorny roots around the lower legs, short tail of moss",
          "stag skull mask with blazing green eyes, brow bones angled down, closed jaw with square bone teeth",
          ("dark bark #54402F", "bone #E6DCC3 (skull mask, ribs)", "moss green #5C8038 (back, neck mane)", "root brown #7A5B3C (antlers, leg roots)", "#62FF7E (eyes, antler fire)"),
          "ANTLER (one, from the front) | RIB CAGE (from the side) | HOOF with roots", "mouth closed, head raised, all hooves on the ground, antler span not wider than the body length",
          "4 legs, 2 antlers with 6 tips each, 12 ghost-fire blades (1 per tip), 5 ribs per side, 2 ears, 2 eyes"),
    ]),
    dict(nr="09", id="gewitterberge", welt="Thunder Mountains", name="Gewitterberge", mood="stormy, electric, proud - blue armour, gold and lightning", tiere=[
        p("sturmfalke", "Sturmfalke", "STORM FALCON", reihe(1),
          "compact falcon standing on two strong yellow legs, dark blue back and wings, red-brown chest with a cream throat, silver swept-back head feathers, wings half opened to the sides with gold edges, short fan tail",
          "sharp glowing yellow eyes under heavy silver brow feathers angled down, big hooked golden beak, closed",
          ("storm blue #2E4796", "rust red #B5432E (chest)", "gold #FFC21A (beak, legs, wing edges)", "silver #D5DAE6 (head)", "#FFE95C (eyes, one zigzag line per wing)"),
          "WING (front side) | FOOT with talons | TAIL FAN", "wings half open and symmetric, beak closed, both feet on the ground",
          "2 wings with 7 long feathers each, 5 tail feathers, 2 legs, 3 front toes + 1 back toe per foot, 2 eyes"),
        p("blitzigel", "Blitz-Igel", "LIGHTNING HEDGEHOG", NEU,
          "sturdy little hedgehog on four short legs, slate-blue body, back covered with thick pointed spikes in neat rows: dark blue spikes, and between them golden zigzag lightning-shaped spikes, light grey face and belly, two copper armour bands around the front legs",
          "glowing yellow eyes, thick brows angled down, dark nose, cheeky closed mouth with one fang on each side",
          ("slate blue #3D5088", "cloud grey #C9D2E3 (face, belly)", "lightning gold #FFC933 (zigzag spikes)", "copper #B8703A (leg bands, claws)", "#FFF27A (eyes, tips of the zigzag spikes)"),
          "ZIGZAG SPIKE | BACK SPIKES (from above) | FRONT PAW with band", "mouth closed, all feet on the ground",
          "4 legs, 4 claws per foot, 2 ears, 2 eyes, 2 fangs, 7 golden zigzag spikes, 2 leg bands"),
        p("donnerwidder", "Donner-Widder", "THUNDER RAM", reihe(2),
          "strong ram on four sturdy legs, thick light grey cloud-like wool built from chunky blocks, two huge spiral horns in dark blue with golden lightning lines, golden breastplate, blue armour knees, dark hooves",
          "glowing cyan eyes, brows angled down, grey muzzle, closed stubborn mouth",
          ("cloud grey #CDD3E0", "thunder blue #3550B0 (horns, knees)", "gold #FFC21A (breastplate, horn rims)", "slate #4B5470 (face, hooves)", "#FFE95C (horn lines) and cyan #6FE8FF (eyes)"),
          "HORN (one spiral, from the side) | BREASTPLATE | HOOF + KNEE", "mouth closed, head level, all hooves on the ground",
          "4 legs, 2 spiral horns with 1.5 turns each, 2 ears, 2 eyes"),
        p("blitzpanther", "Blitz-Panther", "LIGHTNING PANTHER", reihe(3),
          "muscular panther in a low prowling stance, deep royal-blue body blocks, bold solid yellow lightning-bolt markings on shoulders, flanks and thighs, a short mane of dark blue spikes, long tail curving up and ending in a lightning-shaped golden tip",
          "narrow glowing yellow eyes, brows angled down, snarling open mouth with white fangs, dark nose, two rounded ears",
          ("royal blue #2450B8", "navy #1F2F66 (mane, legs)", "lightning yellow #FFD02E (bolt markings, tail tip)", "sky blue #69B4F5 (muzzle, chest)", "#FFF27A (eyes, core of the bolts)"),
          "SHOULDER BOLT | TAIL TIP | FRONT PAW", "mouth OPEN, body low, all paws on the ground, tail up",
          "4 legs, 4 claws per paw, 2 ears, 2 eyes, 4 fangs, 3 bolt markings per side, 1 tail"),
        p("sturmstier", "Sturm-Stier", "STORM BULL", reihe(5),
          "massive storm bull with a huge shoulder hump, dark slate shaggy fur blocks, two big upward-curved horns with solid golden lightning blades at the tips, blue glowing armour bands around all four legs, gold nose ring, heavy hooves, short tail with a tuft",
          "glowing yellow eyes under heavy fur brows angled down, wide dark muzzle, closed mouth, angry snort look",
          ("slate #4A4B5E", "dark brown-grey #332F3B (hump mane, face)", "gold #FFC21A (horn tips, nose ring)", "electric blue #3FA9F5 (leg bands)", "#FFE95C (horn blades, eyes)"),
          "HORN with lightning blade | LEG BAND + HOOF | SHOULDER MANE", "mouth closed, head slightly lowered, all hooves on the ground",
          "4 legs, 2 horns, 2 ears, 2 eyes, 4 leg bands, 1 nose ring, 1 tail"),
        p("donnerdrache", "Donnerdrache", "THUNDER DRAGON", reihe(6) + " (make it ONE head with ONE neck, even if image A looks like more)",
          "proud slim dragon standing on four legs, royal-blue scale plates, pale silver belly plates, long raised neck, two big wings raised in a V with violet-blue membranes and golden bones, a row of cyan crystal spikes along neck and back, long tail ending in a golden lightning-shaped blade",
          "glowing cyan eyes, two long swept-back cyan horns, brows angled down, open mouth with teeth, silver jaw",
          ("royal blue #2B47B5", "silver #D9DDEA (belly, jaw)", "gold #FFC21A (wing bones, tail blade, claws)", "membrane violet #5A4FC0 (wing skin)", "#7DEBFF (eyes, back crystals)"),
          "WING (front side) | TAIL BLADE | FRONT CLAW", "mouth OPEN, wings raised in a V, whole wingspan not wider than 1.5x the body height, all feet on the ground",
          "exactly 1 head, 4 legs, 2 wings with 4 bones each, 2 horns, 2 eyes, 4 claws per foot, 9 back crystals"),
        p("wolkengreif", "Wolken-Greif", "CLOUD GRIFFIN", BOSS,
          "majestic royal griffin on four legs, front legs with golden eagle talons, back legs with lion paws, thick white feather mane, navy-blue body with golden armour bands and shoulder plates, two huge wings raised in a V: navy feathers with blue crystal tips and golden leading edges, one bold golden lightning line on each wing, golden crown-like head crest with blue crystals, lion tail ending in blue feather blades",
          "glowing cyan eyes, golden brow plates angled down, big white-gold hooked beak, closed, royal look",
          ("navy blue #27397E", "cloud white #EEF1F8 (mane, face)", "gold #FFC21A (armour, crest, talons)", "crystal blue #3E8EF0 (feather tips, crest gems)", "#8CF0FF (eyes) and yellow #FFE95C (wing lightning)"),
          "WING (front side) | FRONT TALON + BAND | HEAD CREST", "beak closed, wings raised in a V, whole wingspan not wider than 1.6x the body height, all feet on the ground",
          "4 legs, 2 wings with 9 long feathers each, 2 eyes, 2 ear feathers, 4 leg bands, 3 crest gems, 1 tail"),
    ]),
    dict(nr="10", id="tiefsee", welt="Deep Sea Trench", name="Tiefsee-Graben", mood="deep, dark, alien - armoured sea monsters with bioluminescent dots", tiere=[
        p("stachelkugelfisch", "Stachel-Kugelfisch", "SPIKED PUFFERFISH", reihe(4),
          "ball-shaped pufferfish hovering just above the ground, violet-blue upper half, pale lilac belly, thick cone spikes in neat rows all over the body, two small side fins, one dorsal fin, one small tail fin",
          "big angry glowing cyan eyes, thick brows angled down, thick pouting lips with 2 square teeth",
          ("violet blue #4A55C8", "pale lilac #D9C9F2 (belly)", "spike pink #E07AC8 (spike tips)", "deep navy #28306E (fins, lips)", "#7DF3FF (eyes, 6 small dots per side)"),
          "SPIKES (close-up of one row) | SIDE FIN | TAIL FIN", "inflated round body, mouth closed, hovering at the same height in all views",
          "2 eyes, 2 side fins, 1 dorsal fin, 1 tail fin, 2 teeth, 6 glow dots per side"),
        p("leuchtkrabbe", "Leucht-Krabbe", "GLOW CRAB", NEU,
          "wide low deep-sea crab, dark teal armoured shell with a ridge of short spikes, two big heavy claws of the same size held in front, thin jointed legs, two short eye stalks, cyan glowing dots in a curved row on the shell",
          "eyes on short stalks: glowing cyan with small dark brow plates angled down, small dark mouth with two mouth plates",
          ("dark teal #1F6470", "deep navy #24305F (legs, shell rim)", "coral red #E8584F (claw tips, spikes)", "sand #E3CDA0 (belly, claw inside)", "#7DF3FF (eyes, shell dots)"),
          "CLAW (open, from the front) | SHELL (from above) | LEG", "both claws half OPEN and in front of the body, all legs on the ground",
          "2 claws, 6 walking legs (3 per side), 2 eye stalks, 7 shell dots, 6 shell spikes"),
        p("korallenschildkroete", "Korallen-Schildkröte", "CORAL TURTLE", reihe(5),
          "sturdy old sea turtle standing on four thick legs, green-teal skin blocks, brown shell with golden rim plates, a small coral reef growing on top of the shell: pink, violet and blue coral branches as solid blocks, armoured forehead",
          "calm but fierce glowing yellow eyes, heavy lids angled down, strong beak mouth, closed",
          ("sea green #3E9C82", "shell brown #6A4B3A (shell)", "coral pink #F0609A (corals)", "gold #E2B04A (shell rim) and coral violet #8A5BD0", "#7DF3FF (tips of the blue corals)"),
          "CORAL REEF (from the side) | SHELL RIM | FRONT FOOT", "mouth closed, all feet on the ground",
          "4 legs, 4 claws per foot, 2 eyes, 1 short tail, 7 coral branches (3 pink, 2 violet, 2 blue)"),
        p("riesenaal", "Riesenaal", "GIANT EEL", reihe(3),
          "long powerful electric eel, body resting on the ground in ONE clean S-curve, neck and head raised, dark blue back plates, pale yellow-green belly, a continuous spiky fin crest along the whole back, cyan zigzag line along each side, leaf-shaped tail fin",
          "narrow glowing cyan eyes, brow fins angled down, long open jaws with 8 sharp teeth",
          ("deep blue #24409C", "pale lime #DDE6A0 (belly)", "aqua #2FB8D6 (fin crest, tail fin)", "navy #1D2856 (back plates)", "#7DF3FF (eyes, side line)"),
          "FIN CREST | SIDE LINE (body segment from the side) | TAIL FIN", "mouth OPEN, one flat S-curve, head raised",
          "1 head, 2 eyes, 8 visible teeth, 2 small side fins behind the head, 1 tail fin",
          "the S-curve starts to the pet's LEFT: the TOP VIEW decides, all other views must match it"),
        p("seedrache", "Stachel-Seedrache", "SPIKED SEA DRAGON", NEU,
          "fierce armoured sea dragon in the shape of a giant seahorse, upright body hovering just above the ground, S-shaped neck, bulging chest of overlapping ring plates, thick tail curling FORWARD into one clean spiral below the body, two big side fins like small dragon wings made of solid pointed rays, a row of long back spikes from head to tail, two backward-pointing horns and a jagged fin crest on the head. NOT an eel, NOT a snake, NOT a cute seahorse",
          "narrow glowing cyan eyes, sharp brow plates angled down, long armoured snout like a dragon, mouth slightly open with 4 pointed fangs",
          ("deep crimson plum #9C2F5E", "dark violet #3C2458 (back plates, tail rings)", "orange #FF9A3C (fin rays, crest, spike tips)", "pale peach #F2C9A8 (chest plates, belly)", "#7DF3FF (eyes, 5 small dots per side of the body)"),
          "SIDE FIN | CHEST RING PLATES (from the front) | TAIL SPIRAL (from the side)", "upright, hovering at the same height in all views, mouth slightly open, tail spiral exactly on the centre line, side fins spread half open",
          "1 head, 2 horns, 2 eyes, 4 fangs, 2 side fins with 5 rays each, 7 back spikes, 5 glow dots per side, 1 tail with one spiral turn, no legs"),
        p("panzerhai", "Panzerhai", "ARMOURED SHARK", reihe(2),
          "stocky shark that stands on four short strong clawed fin-legs, steel-blue armour plates with rivets over head, back and shoulders, white belly, tall dorsal fin with an armour edge, strong upright tail fin, three gill slits per side",
          "small glowing cyan eyes under an armoured brow angled down, wide open jaws with two rows of white triangular teeth",
          ("steel blue #5F7FA8", "belly white #EEF2F6 (belly, lower jaw)", "dark armour #34435F (plates)", "brass #C9A04A (rivets, claw tips)", "#7DF3FF (eyes, gill slits)"),
          "JAWS (from the front) | DORSAL FIN | FRONT FIN-LEG", "mouth OPEN, all four fin-legs on the ground, tail fin upright",
          "4 fin-legs, 3 claws per foot, 1 dorsal fin, 1 tail fin, 2 eyes, 3 gill slits per side, 10 upper and 8 lower teeth"),
        p("krake", "Krake", "KRAKEN KING", "the BOSS figure of image A (the same kraken is figure 6 of the PETS row)",
          "colossal kraken king, the biggest and most dangerous pet of this world, about 1.5x bulkier than the other pets, tall armoured pointed head with overlapping deep blue plates and a dark centre ridge, heavy spiked armour collar around the tentacle roots, a high crown of 7 aqua crystal spikes, eight very thick tentacles spread like a star and standing on their curled tips, dark armour bands with one short spike on every tentacle, glowing cyan suckers on the inner side of the tentacles",
          "blazing orange-yellow slanted eyes, massive brow plates angled down toward the centre, dark open beak with sharp ivory edges between the front tentacles",
          ("ocean blue #2C4FB8", "dark navy #1E2A60 (head ridge, brows, collar, bands)", "aqua #35C4E0 (crystal crown, spikes)", "pale violet #A9A0E8 (inner side of the tentacles) and ivory #F0DDB4 (beak edges)", "#7DF3FF (suckers) and orange #FFB52E (eyes)"),
          "TENTACLE TIP with suckers | CRYSTAL CROWN | BEAK + TENTACLE ROOTS (from the front)", "head upright, beak open, tentacles in the same position in every view, clear gaps between all tentacles",
          "exactly 8 tentacles (4 per side), 1 armour band with 1 spike per tentacle, 2 eyes, 7 crown spikes, 8 suckers per tentacle, 1 beak"),
    ]),
    dict(nr="11", id="ruinen", welt="Ruined Temple", name="Verwüstete Ruinen", mood="ancient, heavy, cursed - weathered stone guardians with golden runes", tiere=[
        p("steinskarabaeus", "Stein-Skarabäus", "STONE SCARAB", reihe(2),
          "sturdy scarab, dark stone body, domed shell with big turquoise gem plates framed in gold, clear centre seam, small armoured head with a golden forehead shield, gold bands on the legs",
          "two glowing yellow eyes, golden brow plate angled down, two short golden mandibles",
          ("dark stone #4A463F", "turquoise #27A89A (shell plates)", "gold #E9B63A (frames, bands, mandibles)", "sandstone #A8936B (belly, joints)", "#FFD95C (eyes, shell seam)"),
          "SHELL (from above) | FOREHEAD SHIELD | LEG with band", "shell closed, all legs on the ground",
          "6 legs (3 per side), 2 shell halves with 4 gem plates each, 2 mandibles, 2 eyes"),
        p("tempelaffe", "Tempel-Affe", "TEMPLE MONKEY", NEU,
          "strong stone monkey guardian standing on its two short legs and leaning on its two long arms with the knuckles on the ground, weathered sandstone blocks, moss on the shoulders, golden headband with one turquoise gem, golden wrist bands, long stone-segment tail curling up behind the back",
          "glowing turquoise eyes, heavy stone brows angled down, broad muzzle with a wide closed grin and two fangs pointing up",
          ("sandstone #B49B70", "dark stone #5C564B (face, hands, feet)", "gold #E9B63A (headband, wrist bands)", "moss green #6B8A45 (shoulders, back)", "#5FF0DC (eyes, headband gem)"),
          "HEADBAND + GEM | HAND with wrist band | TAIL", "mouth closed, knuckles and feet on the ground, tail curled up",
          "2 arms, 2 legs, 4 fingers per hand, 2 round ears, 2 eyes, 2 fangs, 2 wrist bands, 1 tail"),
        p("mumienschakal", "Mumien-Schakal", "MUMMY JACKAL", reihe(1),
          "slim proud jackal guardian standing on four legs, black-blue stone body, neat cream bandages around legs, belly and tail, golden collar with turquoise plates, very tall pointed ears with gold tips, golden shoulder plates",
          "glowing turquoise eyes with a gold eyeliner mark, brows angled down, long narrow closed snout, stern look",
          ("night stone #39424F", "bandage cream #D9C8A0 (bandages)", "gold #E9B63A (collar, ear tips, shoulders)", "turquoise #27A89A (collar plates)", "#5FF0DC (eyes)"),
          "COLLAR | BANDAGED LEG | EAR", "mouth closed, all paws on the ground, no loose bandage ends",
          "4 legs, 4 claws per paw, 2 ears, 2 eyes, 1 tail, 5 turquoise collar plates"),
        p("gargoyle", "Gargoyle", "GARGOYLE", reihe(3),
          "crouching stone gargoyle on two bent legs, arms with big claws held beside the body, grey weathered stone blocks, two big bat wings raised in a V with stone bones and darker stone skin, two curved horns, golden rune plates on chest and forearms, thin tail with an arrow tip",
          "glowing golden eyes, thick stone brows angled down, flat nose, wide grin with 2 big fangs, pointed ears",
          ("weathered grey #8A8880", "dark grey #5A5A5E (wing skin, horns)", "gold #E9B63A (rune plates)", "light stone #BDB9AC (claws, fangs, facets)", "#FFD95C (eyes, runes)"),
          "WING (front side) | HAND with claws | CHEST RUNE", "wings raised in a V, whole wingspan not wider than 1.4x the body height, mouth closed with fangs visible, both feet on the ground",
          "2 arms, 2 legs, 2 wings with 3 bones each, 2 horns, 2 ears, 2 eyes, 3 claws per hand, 1 tail"),
        p("skelettschlachtross", "Skelett-Schlachtross", "SKELETON WARHORSE", reihe(5),
          "tall armoured skeleton warhorse on four long legs, bone body with visible ribs, heavy dark bronze armour on head, chest and hips with golden rims, a stiff mane of bronze blade plates, two short broken chains hanging from the chest armour, tail of bone segments with a golden tip",
          "horse skull with glowing green eyes, bronze forehead plate angled down over the eyes, square bone teeth, mouth closed",
          ("old bone #DCCDA4", "dark bronze #6B5638 (armour)", "gold #E9B63A (rims, mane tips)", "iron #4A4A50 (chains, joints)", "#7DFFA0 (eyes, chest core behind the ribs)"),
          "RIB CAGE (from the side) | HEAD ARMOUR | HOOF", "mouth closed, all hooves on the ground, chains hang straight down",
          "4 legs, 6 ribs per side, 2 ears, 2 eyes, 8 mane plates, 2 chains with 4 links each"),
        p("steinwaechtertitan", "Steinwächter-Titan", "STONE GUARDIAN TITAN", reihe(6),
          "gigantic temple golem standing on two short pillar legs, enormous arms with block fists reaching almost to the ground, broad shoulders made of ruined temple pillars, small head like a stone helmet, golden square spiral runes on chest, shoulders and fists, moss in the joints, glowing core in the chest",
          "narrow glowing golden eye slit pair under a massive helmet brow, no mouth, a stone chin plate with one rune",
          ("temple stone #8C8571", "dark stone #575246 (joints, helmet)", "gold #E9B63A (runes, bands)", "moss green #6B8A45 (joints, shoulders)", "#FFD95C (eyes, chest core)"),
          "CHEST CORE + RUNES | FIST | SHOULDER PILLAR", "both arms hanging down away from the body, standing upright, both feet on the ground",
          "2 arms, 2 legs, 2 fists with 4 fingers each, 2 eyes, 2 shoulder pillars, 5 square runes (1 chest, 2 shoulders, 2 fists)"),
        p("kettensteinloewe", "Ketten-Steinlöwe", "CHAINED STONE LION", BOSS,
          "colossal stone lion king on four massive legs, weathered grey temple blocks, a square mane of big stone slabs standing around the head, golden face mask with turquoise forehead stripes, golden square spiral runes on chest, shoulders and front legs, heavy golden-rusty chains lying across the shoulders and chest, moss and ivy on the back, stone tail with a slab tuft",
          "blazing golden eyes, massive stone brows angled down, broad golden lion nose, closed mouth with 2 big stone fangs",
          ("temple grey #8E8A7E", "dark stone #56534C (mane shadow slabs, paws)", "gold #E9B63A (mask, runes, chains)", "turquoise #2E8E96 (forehead stripes) and moss #6B8A45", "#FFD95C (eyes, runes)"),
          "MANE + MASK | CHAIN + CHEST RUNE | FRONT PAW", "mouth closed with fangs visible, all paws on the ground, chains symmetric and lying close to the body",
          "4 legs, 4 claws per paw, 2 eyes, 2 ears, 11 mane slabs, 2 chains (1 per side), 5 square runes, 1 tail"),
    ]),
    dict(nr="12", id="void", welt="The Void", name="Void", mood="otherworldly, cosmic, powerful - dark violet stone with magenta energy", tiere=[
        p("schattenkatze", "Schattenkatze", "SHADOW CAT", reihe(1),
          "sleek strong cat in a low stalking pose, dark violet fur blocks, magenta cracks on shoulders and thighs, a ridge of solid violet flame blades along the spine, long tail held up and ending in a violet flame blade, pointed ears",
          "narrow glowing magenta eyes, brows angled down, snarling mouth with 4 white fangs, small dark nose",
          ("void violet #4B3578", "deep indigo #2F2653 (legs, mask)", "flame violet #9B4DF0 (spine and tail blades)", "pale lilac #CDB8F5 (chest, claws)", "#FF6BF5 (eyes, cracks)"),
          "SPINE BLADES | TAIL TIP | FRONT PAW", "mouth OPEN, tail up, all paws on the ground",
          "4 legs, 4 claws per paw, 2 ears, 2 eyes, 4 fangs, 7 spine blades, 1 tail"),
        p("rissrochen", "Riss-Rochen", "RIFT RAY", NEU,
          "hovering manta ray, broad flat diamond-shaped body, wing fins curved slightly up at the tips, dark violet armour plates on top, lilac belly, one glowing zigzag crack down the middle of the back like a rift in space, long thin tail with a crystal stinger, two short horn fins at the front",
          "two slanted glowing magenta eyes on the front edge, brow plates angled down, wide thin mouth with small teeth",
          ("void violet #4B3578", "pale lilac #BFA8EE (belly, wing edges)", "crystal purple #8B4FE3 (stinger, horn fins)", "deep indigo #2F2653 (plate shadows)", "#FF6BF5 (eyes, back rift)"),
          "BACK RIFT (from above) | WING TIP | TAIL STINGER", "hovering flat at the same height in all views, wing tips slightly up, mouth closed",
          "2 wing fins, 2 horn fins, 2 eyes, 1 tail, 1 stinger, 1 rift line"),
        p("vielaugenspinne", "Vielaugen-Spinne", "MANY-EYED SPIDER", reihe(3),
          "stocky void spider, round armoured body with a separate big rear part, dark violet plates, eight strong jointed legs with high knees and pointed crystal tips, a row of short crystal spikes on the rear part",
          "one big round magenta eye in the middle and 4 smaller glowing eyes around it (2 per side), brow plate angled down, two short lilac fangs",
          ("void violet #4B3578", "deep indigo #2F2653 (legs)", "crystal purple #8B4FE3 (leg tips, spikes)", "pale lilac #CDB8F5 (fangs, eye rims)", "#FF6BF5 (eyes, plate seams)"),
          "EYES | LEG (from the side) | REAR SPIKES", "all eight leg tips on the ground, legs evenly spread with clear gaps",
          "exactly 8 legs (4 per side), exactly 5 eyes (1 big, 4 small), 2 fangs, 6 rear spikes"),
        p("voidwurm", "Void-Wurm", "VOID WURM", reihe(2),
          "thick armoured wurm, lower body resting on the ground in one short curve, front body raised upright, overlapping dark violet ring plates, a crown of 6 backward-pointing crystal horns around the head, lilac belly plates, pointed tail with a crystal tip",
          "two slanted glowing cyan eyes and one small magenta eye in the forehead, brow plates angled down, open jaws with 6 long fangs",
          ("void violet #4B3578", "pale lilac #BFA8EE (belly plates)", "crystal purple #8B4FE3 (horns, tail tip)", "deep indigo #2F2653 (ring shadows)", "#6FE8FF (two eyes) and #FF6BF5 (forehead eye, ring seams)"),
          "HORN CROWN | RING PLATES (from the side) | TAIL TIP", "mouth OPEN, front body raised, tail lying behind the body on the centre line",
          "1 head, 3 eyes (2 cyan, 1 magenta), 6 horns, 6 fangs, 10 ring plates"),
        p("voidhirsch", "Void-Hirsch", "VOID STAG", reihe(5),
          "elegant tall stag on four slim strong legs, dark violet fur blocks, a thick chest mane of indigo blades, two big antlers that turn from violet crystal into solid magenta flame blades at the tips, a line of small glowing star squares along the back, crystal hooves, short flame tail",
          "calm but dangerous glowing magenta eyes, brows angled down, closed mouth, pointed ears",
          ("void violet #553C88", "deep indigo #2F2653 (mane, lower legs)", "crystal purple #9B4DF0 (antlers, hooves)", "pale lilac #CDB8F5 (muzzle, belly)", "#FF6BF5 (eyes, antler tips, back stars)"),
          "ANTLER (one, from the front) | CHEST MANE | HOOF", "mouth closed, head raised, all hooves on the ground",
          "4 legs, 2 antlers with 5 tips each, 2 ears, 2 eyes, 6 back stars, 1 tail"),
        p("sternenfresserwal", "Sternenfresser-Wal", "STAR-EATER WHALE", reihe(4) + " (show it hovering level, not jumping)",
          "huge cosmic whale hovering level above the ground, back made of indigo-blue armour plates with small glowing star squares, pale lilac grooved belly, two long side fins, one small dorsal fin, broad crystal tail fluke slightly raised, magenta seams between the plates",
          "slanted glowing magenta eyes, brow plates angled down, wide slightly open mouth with a row of blunt white teeth",
          ("cosmic indigo #3A3F96", "pale lilac #C9BEF2 (belly)", "crystal violet #8B4FE3 (fluke, fin edges)", "dark violet #35265E (back ridge)", "#7FE3FF (stars) and #FF6BF5 (eyes, seams)"),
          "TAIL FLUKE (from above) | SIDE FIN | BELLY GROOVES", "body level, mouth slightly open, hovering at the same height in all views",
          "2 side fins, 1 dorsal fin, 1 tail fluke with 2 lobes, 2 eyes, 12 upper teeth, 8 star squares per side"),
        p("voidbehemoth", "Void-Behemoth", "VOID BEHEMOTH", BOSS,
          "colossal four-legged void beast, front body much bigger than the back, massive pillar legs of dark violet stone blocks, a round black hole in the middle of the chest framed by a bright magenta ring, two gigantic branching crystal horns, magenta energy bands around all four legs, crystal spikes on the shoulders, thick segmented tail",
          "blazing magenta slanted eyes, huge stone brows angled down, heavy closed jaw with 4 crystal fangs",
          ("void violet #4B3578", "deep indigo #2F2653 (legs, jaw)", "crystal purple #9B4DF0 (horns, shoulder spikes, fangs)", "black #120C1F (inside of the chest hole only)", "#FF6BF5 (chest ring, eyes, leg bands)"),
          "CHEST BLACK HOLE | HORN (one, from the front) | FRONT FOOT with band", "mouth closed with fangs visible, all feet on the ground, no floating stones, no swirl around the body",
          "4 legs, 3 toes per foot, 2 horns with 5 tips each, 2 eyes, 4 fangs, 1 chest hole, 4 leg bands, 3 shoulder spikes per side, 1 tail"),
    ]),
]

# Ausschnitte in tiere-welten-7-12.webp und tiere-bosse-7-12.webp
REIHE = {"07": (0, 15, 806, 318), "08": (806, 15, 1536, 325), "09": (0, 322, 792, 665), "10": (792, 340, 1536, 665),
         "11": (0, 675, 789, 1000), "12": (789, 675, 1536, 1000)}
CHEF = {"07": (0, 0, 530, 500), "08": (535, 0, 1012, 500), "09": (1006, 0, 1536, 505), "10": (0, 512, 499, 1005),
        "11": (499, 505, 1022, 1005), "12": (1020, 505, 1536, 1005)}


def bild(w, pfad):
    a = Image.open(os.path.join(HIER, "tiere-welten-7-12.webp")).convert("RGB").crop(REIHE[w["nr"]])
    b = Image.open(os.path.join(HIER, "tiere-bosse-7-12.webp")).convert("RGB").crop(CHEF[w["nr"]])
    a = a.resize((1500, round(a.height * 1500 / a.width)), Image.LANCZOS)
    if w["nr"] == "10":  # Krake ist der Boss (statt Anglerfisch): aus der Reihe ausgeschnitten, Schildkroete daneben weiss
        b = Image.open(os.path.join(HIER, "tiere-welten-7-12.webp")).convert("RGB").crop((1326, 366, 1532, 656))
        ImageDraw.Draw(b).polygon([(0, 0), (66, 0), (66, 160), (52, 164), (40, 179), (0, 179)], fill="white")
    b = b.resize((round(b.width * 620 / b.height), 620), Image.LANCZOS)
    aus = Image.new("RGB", (1540, a.height + b.height + 130), "white")
    d = ImageDraw.Draw(aus)
    f = ImageFont.truetype("arialbd.ttf", 34)
    d.text((20, 10), "PETS (1 to 6, from left to right)", fill="black", font=f)
    aus.paste(a, (20, 55))
    if w["nr"] == "10":
        d.line((40, 290, 300, 620), fill=(220, 30, 30), width=12)
        d.line((300, 290, 40, 620), fill=(220, 30, 30), width=12)
    d.line((20, a.height + 65, 1520, a.height + 65), fill=(170, 170, 170), width=2)
    d.text((20, a.height + 75), "BOSS", fill="black", font=f)
    aus.paste(b, ((1540 - b.width) // 2, a.height + 120))
    aus.save(pfad)


def main():
    os.makedirs(ZIEL, exist_ok=True)
    Image.open(os.path.join(HIER, "ansichten-kristallwolf-v2.webp")).save(
        os.path.join(ZIEL, "stil-vorbild-kristallwolf.webp"), quality=95)
    md = ["# Prompts: Tiere der Welten 7–12", "",
          "Erzeugt von `../prompts_welten_7_12.py` (dort ändern, dann neu ausführen).", "", "## So geht's", "",
          "1. Pro Welt **einen neuen Chat** in ChatGPT öffnen.",
          "2. **2 Bilder anhängen:** `vorlage-<nr>-<welt>.png` und `stil-vorbild-kristallwolf.webp`.",
          "3. Den ganzen Text aus `prompt-<nr>-<welt>.txt` einfügen. Nach jedem Bild `next` schreiben (7 Bilder pro Welt).",
          "4. Bild falsch? Den Fehler auf Englisch nennen, z. B. „the BACK view has 6 legs, make it 8, keep everything else“.",
          "5. Bilder unter dem Namen aus der Tabelle in `Konzepte/` speichern.", "",
          "„neu“ = Tier war in den alten Bildern nicht dabei, ist mein Vorschlag (jede Welt braucht 7).", ""]
    for w in WELTEN:
        assert len(w["tiere"]) == 7
        jobs, pets = [], []
        md += [f"## {int(w['nr'])} · {w['name']}", "", "| # | Tier | Seltenheit | Datei |", "|---|---|---|---|"]
        for i, t in enumerate(w["tiere"]):
            jobs.append(f"{i + 1}. ansichten-{t['datei']}.webp - PET {i + 1}, {t['en']}")
            m, s, a, e, g = t["pal"]
            z = [f"PET {i + 1} - {t['en']} ({R[i]})", f"- DESIGN SOURCE: {t['quelle']}.", f"- SUBJECT: {t['subj']}.",
                 f"- FACE: {t['face']}.",
                 f"- PALETTE: MAIN {m} ~55% | SECOND {s} ~25% | ACCENT {a} ~10% | EXTRA {e} | GLOW {g}, only there.",
                 f"- CALLOUTS: {t['call']}", f"- FIXED STATES: {t['fixed']}.", f"- COUNTS: {t['counts']}."]
            if t["asym"]:
                z.append(f"- ASYMMETRIC: {t['asym']}.")
            pets.append("\n".join(z))
            neu = " (neu)" if t["quelle"] == NEU else ""
            md.append(f"| {i + 1} | {t['name']}{neu} | {RD[i]} | `ansichten-{t['datei']}.webp` |")
        md.append("")
        name = f"{w['nr']}-{w['id']}"
        if w["nr"] == "10":
            pets.insert(0, "NOT USED: figure 1 of the PETS row (anglerfish, crossed out in red) is not part of this series. Do not draw it and do not mix its parts into other pets.")
        text = VORLAGE.format(bild=f"vorlage-{name}.png", welt=w["welt"], mood=w["mood"], jobs="\n".join(jobs), pets="\n\n".join(pets))
        with open(os.path.join(ZIEL, f"prompt-{name}.txt"), "w", encoding="utf-8", newline="\n") as fh:
            fh.write(text)
        bild(w, os.path.join(ZIEL, f"vorlage-{name}.png"))
        print(name, len(text), "Zeichen")
    with open(os.path.join(ZIEL, "ANLEITUNG.md"), "w", encoding="utf-8", newline="\n") as fh:
        fh.write("\n".join(md))


if __name__ == "__main__":
    main()
