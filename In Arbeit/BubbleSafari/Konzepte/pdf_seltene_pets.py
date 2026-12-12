"""Baut EINE PDF fuer ChatGPT: Auftrag + alle Vorlagenbilder + alle Pet-Beschreibungen -> 28 Bilder (14 Pets x Ansichten + Details).
python pdf_seltene_pets.py   (braucht reportlab; Pets aus prompt_seltene_pets.py, fertige Pets in FERTIG werden ausgelassen)"""
import os, io
from PIL import Image
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Image as RLImage, PageBreak, Preformatted

HERE = os.path.dirname(os.path.abspath(__file__))
ns = {"__file__": os.path.join(HERE, "prompt_seltene_pets.py")}
exec(open(ns["__file__"], encoding="utf-8").read(), ns)
PETS, WELT, POS = ns["PETS"], ns["WELT"], ns["POS"]
FERTIG = {"bluetenhirsch"}
pets = [p for p in PETS if p["datei"] not in FERTIG]
WELTEN = [w for w in WELT if any(p["welt"] == w for p in pets)]
FIG = {w: f"FIGURE {i + 3}" for i, w in enumerate(WELTEN)}

jobs = []
for p in pets:
    jobs += [(f"ansichten-{p['datei']}.png", f"TURNAROUND sheet of {p['datei'].upper()}"), (f"details-{p['datei']}.png", f"DETAIL sheet of {p['datei'].upper()}")]

AUFTRAG = f"""TASK FOR YOU (ChatGPT): create {len(jobs)} images, one after another, fully on your own.

This PDF contains everything you need: the instructions (this page), the STYLE examples (FIGURE 1 and FIGURE 2),
the pet DESIGNS (FIGURE 3 to FIGURE {len(WELTEN) + 2}) and one description per pet.

HOW TO WORK:
1. Create the images in the exact order of the JOB LIST. One image per step, never two pets in one image.
2. After each image write only one short line: "Done {{n}}/{len(jobs)}: <file name>". Then IMMEDIATELY create the next image
   without asking me anything and without waiting for an answer. Never ask "shall I continue?" - always continue.
3. If you have to stop because of a limit, continue with the next missing image as soon as I write "weiter" or "next".
4. Before each image, re-read the description of that pet and the RULES below. Each DETAIL sheet is made from the
   TURNAROUND sheet you created just before it for the same pet (same pet, same colours, same counts).
5. Use the pet design from the FIGURE named in its description: the pet sits in the BOTTOM row of that figure
   (left / middle / right pet). Ignore the top row and all particles, sparkles, swirls, mist, water and ground effects.

JOB LIST:
""" + "\n".join(f"{i + 1:2d}. {f}  -  {t}" for i, (f, t) in enumerate(jobs))

REGELN = """RULES FOR EVERY TURNAROUND SHEET (copy layout and style of FIGURE 1 exactly, but NOT the wolf):
- one 16:9 landscape image per pet
- TOP ROW, same scale, all on ONE shared ground line, orthographic, no perspective:
  FRONT | SIDE (the pet's LEFT side, head pointing to image LEFT, a true 90 degree profile with only ONE eye visible) | BACK | 3/4 (turned to its right, ~10% larger)
- BOTTOM ROW, 6 framed boxes: FACE (head straight from the front) | HEAD SIDE | the 3 callouts of that pet | TOP VIEW
  (whole pet straight from above, orthographic, head pointing to the image BOTTOM)
- right of the bottom row: colour swatches MAIN / SECOND / ACCENT / EXTRA / GLOW with hex codes; small labels under each view and box
- clean very light grey background, even soft studio light from the front-top, soft contact shadows only, NO pedestal, NO ground decoration

RULES FOR EVERY DETAIL SHEET (copy layout and style of FIGURE 2 exactly, but NOT the wolf):
- one 16:9 landscape image per pet, 2 rows x 4 equal framed boxes as listed for that pet, small label under each box
- magnified, sharp, orthographic close-ups; the pet EXACTLY as in its turnaround sheet - no redesign

STYLE FOR ALL IMAGES (same as FIGURE 1 and 2):
- chunky blocky 3D game pet, collectible toy look, stylised 3D render, NOT pixel art, NOT voxel noise, NOT smooth
- body, head and legs built from MANY SMALL SLIGHTLY TILTED BLOCKS of 2-3 shades of one colour, never one smooth blob, never a perfect voxel grid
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
7. Highest detail, sharp edges, clean readable silhouettes, high resolution."""

def pet_text(i, p):
    return (f"PET {i} - {p['datei'].upper()} ({p['name']})\n"
            f"- DESIGN: {FIG[p['welt']]}, {POS[p['pos']]} pet of the BOTTOM row ({p['kurz']})\n"
            f"- FILES: ansichten-{p['datei']}.png (turnaround), then details-{p['datei']}.png (detail sheet)\n"
            f"- SUBJECT: {p['subject']}\n- FACE: {p['face']}\n- PALETTE:\n{p['palette']}\n"
            f"- TURNAROUND CALLOUTS: {p['callouts']}\n- ASYMMETRIC PARTS:\n{p['asym']}\n- FIXED STATES: {p['fixed']}\n"
            f"- COUNTS: {p['counts']}\n- BACK VIEW shows: {p['back']}. {p['platz']}\n- DETAIL SHEET BOXES:\n{p['boxen']}")

st = getSampleStyleSheet()
H = ParagraphStyle("h", parent=st["Heading2"], spaceAfter=4)
PRE = ParagraphStyle("pre", fontName="Helvetica", fontSize=8.2, leading=10.2)
W = A4[0] - 30 * mm

def bild(path, max_h=150 * mm):
    im = Image.open(path).convert("RGB"); buf = io.BytesIO(); im.save(buf, "JPEG", quality=88); buf.seek(0)
    w = W; h = w * im.height / im.width
    if h > max_h: h = max_h; w = h * im.width / im.height
    return RLImage(buf, w, h)

def text(t): return Preformatted(t, PRE, maxLineLength=118)

story = [Paragraph("Bubble Safari - pet reference sheets (read everything, then start)", st["Title"]), text(AUFTRAG), PageBreak(),
         Paragraph("RULES", H), text(REGELN), PageBreak(),
         Paragraph("FIGURE 1 - STYLE + LAYOUT of every TURNAROUND sheet (do not copy the wolf)", H), bild(os.path.join(HERE, "ansichten-kristallwolf-v2.webp")),
         Spacer(1, 6 * mm),
         Paragraph("FIGURE 2 - STYLE + LAYOUT of every DETAIL sheet (do not copy the wolf)", H), bild(os.path.join(HERE, "details-kristallwolf-v2.webp")), PageBreak()]
for w in WELTEN:
    story += [Paragraph(f"{FIG[w]} - pet designs world '{WELT[w]}': use ONLY the BOTTOM row (left, middle, right)", H),
              bild(os.path.join(HERE, f"tiere-v2-{w}.webp"), 200 * mm), PageBreak()]
story.append(Paragraph("PET DESCRIPTIONS (in job order)", H))
for i, p in enumerate(pets, 1):
    story += [text(pet_text(i, p)), Spacer(1, 5 * mm)]
story += [Spacer(1, 6 * mm), text(f"START NOW with image 1 of {len(jobs)} and continue on your own until all {len(jobs)} images are done.")]

out = os.path.join(HERE, "ChatGPT-Auftrag-seltene-Pets.pdf")
SimpleDocTemplate(out, pagesize=A4, leftMargin=15 * mm, rightMargin=15 * mm, topMargin=12 * mm, bottomMargin=12 * mm,
                  title="Bubble Safari pet sheets").build(story)
print(out, len(jobs), "Bilder", os.path.getsize(out) // 1024, "KB")
