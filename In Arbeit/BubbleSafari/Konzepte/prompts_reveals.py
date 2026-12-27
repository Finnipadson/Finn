# Baut die 5 Prompts fuer die Tierenthuellungen (gemeinsamer Teil + Szene) und schneidet die Stilbilder aus dem Storyboard.
# Aufruf: python prompts_reveals.py <Storyboard.png>
import sys, pathlib
from PIL import Image
ZIEL = pathlib.Path(__file__).parent / "prompts-reveals"

BASIS = """You are a senior Roblox VFX artist and Luau developer. Build ONE finished pet reveal intro for my Roblox game "Bubble Safari".
Only this scene: "@TITEL@". The attached picture shows the target look in three key frames. Match its mood, light and impact with real Roblox effects. The stone golem in it is only an example: in your scene it is the dark silhouette, and the finished pet in the last frame is added by my game.

THE GAME
Players blow a soap bubble, it flies through a valley and lands. The bubble hides a blocky toy-style pet. The game already has its own reveal system with animated pets (they walk, roar and blink), a result card, a skip button and a HUD. Your scene is only the special opening. The game takes over at the moment the pet comes out.

WHAT WAS WRONG WITH THE LAST VERSION - FIX ALL OF IT
1. It looked cheap: flat single-colour parts and thin lines, no smoke, no sparks, no real glow. Build every big moment from layers: core shape + glow + particles + smoke or dust + light + camera reaction.
2. The pet was a stiff statue. Do NOT show, clone, move or animate the real pet. Show only the dark silhouette I pass in, then hand over.
3. Every pet was scaled to one size, so a huge pet looked normal. NEVER scale to a fixed size. Read ctx.petHeight, ctx.petWidth and ctx.petLength and scale cracks, props, effects and camera distance to them. Pets are about 3 to 40 studs tall. A huge pet must FEEL huge.
4. It was too long (8 to 12 s). The handover to the pet happens at @HANDOVER@ s. Effects may fade out for up to 1.2 s after that.
5. @SCHWAECHE@

STORY, SECOND BY SECOND
@ABLAUF@

LOOK
@LOOK@

SOUND CUES (names and times in M.Cues)
@TON@

INTERFACE - KEEP EXACTLY
One self-contained client ModuleScript named "@MODUL@".
M.Handover = @HANDOVER@        -- seconds until the real pet appears
M.Duration = @DAUER@        -- seconds until all effects are gone
M.Exit = "@EXIT@"        -- how the pet comes out, used by my game
M.Cues = { {time, "name"}, ... }
M.new(ctx) returns an object with:
  :step(t, dt)  called by my game every frame, t = seconds since start. Returns a table:
     camera (CFrame), fov, dark (0-1), flash (0-1), shake (studs), bubble (0-1, visibility of my real bubble), exit (CFrame on the spot where the pet comes out)
  :destroy()    removes everything, safe to call twice and at any time
ctx contains: parent (Folder for all your instances), stage (CFrame on the ground, the camera stands on its local +Z side), petHeight, petWidth, petLength (studs), bubbleCenter (Vector3), bubbleSize (studs), silhouette (dark Model at true size, may be nil), color, color2, eyeColor (Color3), quality (0.3-1), calm (boolean), aspect (screen width / height), short (boolean).

RULES
- My game owns the camera, lighting, sounds, HUD, input and skipping. Do not set CurrentCamera, do not change Lighting, do not create sounds or UI, do not bind to RenderStepped, do not use RemoteEvents. Only return the values.
- From the handover on, my game also moves the camera. Your returned camera then only has to stay calm, and your remaining effects must look right from any angle in front.
- My game skips by calling step with t running up to 6 times faster. Every pose must depend on t, and one-time bursts must still fire exactly once when a frame jumps over their time.
- Rarity colours come only from ctx.color and ctx.color2, because I will use this scene for different rarities. Theme colours (@THEMA@) may stay fixed.
- If silhouette is nil, use only glowing eyes in ctx.eyeColor.
- ctx.short = true: the same story in half the time, for players who already know the scene. Return the matching Handover and Duration on the object too.
- ctx.calm = true: no shake, flash at most 0.15, slower camera.
- Never more than 3 bright flashes per second.
- The camera moves smoothly, starts at a wide view of the bubble, never cuts and never goes below the ground. Keep the subject in frame in 16:9 and in tall phone format.
- Keep the area between camera and stage free. My game hides trees near the stage.

PERFORMANCE
- 60 FPS on a mid-range phone. At quality 1: at most 120 parts, 350 living particles, 2 PointLights without shadows, 6 Beams. Scale the amounts with ctx.quality.
- Create all parts, emitters and beams once in M.new and reuse them. Create nothing per frame. All parts anchored, no collision, no touch, no query, no cast shadow.
- Avoid large see-through surfaces stacked behind each other.
- Use only textures that ship with Roblox, for example rbxasset://textures/particles/smoke_main.dds, fire_main.dds, fire_sparks_main.dds, sparkles_main.dds, explosion01_core_main.dds, explosion01_shockwave_main.dds, explosion01_smoke_main.dds, explosion01_implosion_main.dds, forcefield_glow_main.dds and forcefield_vortex_main.dds. Do not invent asset ids. Use current Roblox APIs only.

DELIVER AS ONE ZIP
1. @MODUL@.luau and the same module as @MODUL@.rbxmx
2. @MODUL@-Test.rbxlx: an empty test place with a neutral ground, a soap bubble and a simple blocky dummy pet. Buttons: Play, Short, Calm, Low quality, Phone format, pet height 4 / 12 / 35 studs. In the test place the dummy pet appears at the handover and lands, so I can judge the whole flow.
3. One short WAV per sound cue instead of one long track. Self-made, no copyrighted sound.
4. README.md, at most one page, in simple German: how to open the test, what every cue is, what you really tested and what you could NOT test.

CHECK BEFORE YOU DELIVER
- Test pet heights 4, 12 and 35, short, calm, low quality, tall phone format, destroy in the middle and a 6x fast run.
- Nothing is left over after destroy.
- Compare your key frames with the attached picture. If they still look like flat parts and thin lines, add the missing layers first.
- Do not claim tests you did not run.
"""

SZENEN = [
dict(datei="1-dimensionsbruch", TITEL="Dimension Break", MODUL="IntroDimensionBreak", HANDOVER="4.4", DAUER="5.6", EXIT="leap", THEMA="deep violet darkness behind the crack",
SCHWAECHE="This scene: the rift was a flat purple star that looked like a paper fan, and the same two eyes were always shown.",
ABLAUF="""0.0-0.8  The bubble floats calmly. Then its reflections freeze. Silence.
0.8-1.6  A small bright crack appears in the AIR behind the bubble. The bubble is sucked in and vanishes with a tiny pop.
1.6-2.8  The crack grows in three hard jolts, like thick glass breaking. Each jolt: new branches, small shards jump out, the camera shakes a little. The world around it loses colour (dark up to 0.6).
2.8-3.7  The rift is open. Behind it you see real depth: dark violet space, slow swirling fog, floating shards. The silhouette steps close from far behind. Its eyes light up in ctx.eyeColor.
3.7-4.1  Everything holds its breath. The eyes narrow, the cracks glow brighter, dust is pulled into the rift.
4.1-4.4  One huge hit from inside: the surface bulges towards the camera and bursts.
4.4  HANDOVER. The pet leaps through the hole. Big shards fly past the camera left and right, never through the middle. The rift closes behind it until 5.6.""",
LOOK="""- The rift is an opening with an irregular broken edge and thick glass shards at several depths, not a flat star. Bright thin core line plus a softer wide glow on every crack.
- Depth inside: at least three layers (fog, far shards, silhouette) that shift against each other when the camera moves.
- Shards have thickness, a bright edge and different sizes. They tumble with weight.
- The rift is at least 1.5 times the pet height, so a huge pet tears open the whole sky.""",
TON="freeze, crack1, crack2, crack3 (each deeper), presence (low breathing hum), inhale (rising pull), break (heavy glass burst)"),

dict(datei="2-meteoriteneinschlag", TITEL="Meteor Impact", MODUL="IntroMeteorImpact", HANDOVER="4.6", DAUER="5.8", EXIT="rise", THEMA="orange fire, dark rock, grey smoke",
SCHWAECHE="This scene: the meteor was a plain lump with a few stripes, the sky stayed bright blue and empty, and the impact had no weight.",
ABLAUF="""0.0-0.5  The bubble trembles and presses down like a spring.
0.5-1.4  It shoots straight up with a white steam trail. The camera tilts up after it until it is only a dot in the sky.
1.4-1.9  Silence. The dot blinks once. The sky darkens to a warm dusk (dark up to 0.45).
1.9-2.4  A flash high up. The dot has become a small burning spark with a tail.
2.4-3.9  The meteor falls towards us and grows faster and faster. Fire, sparks and a long smoke trail. An orange glow on the ground marks the landing spot and gets brighter. Small stones on the ground start to jump.
3.9-4.1  Last moment: the camera is low at the ground and the meteor fills the picture.
4.1  IMPACT. One white-orange flash of 0.1 s, strong shake, shockwave ring, a wall of dust, rocks fly outwards.
4.1-4.6  Dust hides everything. Inside it glows a cracked rock shell and the eyes light up in ctx.eyeColor. The shell bursts.
4.6  HANDOVER. The pet rises out of the glowing crater. Dust and embers settle until 5.8.""",
LOOK="""- The meteor is a rough cluster of 10 to 16 tilted dark rock blocks around a glowing core, with glowing cracks, slowly turning. Around it flames, sparks and a heat glow, behind it a thick tail of fire turning into dark smoke.
- The impact has layers in this order: flash, shockwave, dust wall, flying rocks with small smoke trails, falling small stones, floating embers.
- A temporary crater: a ring of tilted rock slabs with glowing cracks on the ground. It lies on top of the ground and fades away, never change the map.
- Meteor and crater width about 1.3 times the pet width.""",
TON="charge, launch, silence (nothing plays), ignite, fall (rising roar that ends exactly at 4.1), impact (deep hit), crack (shell bursts), embers (soft crackle)"),

dict(datei="3-eingefrorene-zeit", TITEL="Frozen Time", MODUL="IntroFrozenTime", HANDOVER="4.2", DAUER="5.4", EXIT="step", THEMA="clear water, cyan light",
SCHWAECHE="This scene was the weakest: only some circles, a thin clock and scattered balls. You could not understand what happened. It must read instantly as: bubble bursts -> time stops -> time runs backwards -> pet is there.",
ABLAUF="""0.0-0.6  The bubble wobbles. The camera moves closer.
0.6-0.8  The bubble bursts at full speed into hundreds of water drops flying to all sides, also towards the camera.
0.8  TIME STOPS. Everything freezes in the air in one single frame, with one deep "tock". The colours of the world fade (dark 0.4), only water and eyes keep their colour.
0.8-2.4  The only thing still moving is the camera. It glides in one calm arc through the frozen drops. Big drops pass close to the lens. In the largest drop in the middle of the picture you see the silhouette inside, tiny, with glowing eyes.
2.4-2.7  Everything is frozen, but the eyes in the drop move and look straight at us.
2.7-3.0  "tick... tick... tick". The drops tremble with every tick.
3.0-3.9  TIME RUNS BACKWARDS. All drops fly back to the middle on their old paths, faster and faster, and form the outline of the pet out of water, at its true size.
3.9-4.2  The water figure stands complete for a moment and glows. Then it bursts in one ring-shaped splash.
4.2  HANDOVER. The pet stands there and takes a step forward. Drops fall to the ground in normal time until 5.4.""",
LOOK="""- No clock and no clock hands. Time is shown only by the freeze, the ticks and the reverse.
- Drops: 40 to 60 blobs in three clear size classes. Few very large ones near the camera, many small ones far away. Stretched in flight direction, each with a bright highlight and a darker rim, so they look like water and not like plastic balls.
- At the freeze the sheets and splash crowns of the burst bubble also stay in the air, not only balls.
- The largest drop is the clear centre of the picture and at least a quarter of the screen height.
- If silhouette exists, the drops gather on points on its surface. If it is nil, they gather in a tall upright body shape of petHeight, petWidth and petLength.""",
TON="burst, stop (one deep tock, then real silence), gaze (very soft high tone), tick (3 times), reverse (rising backwards rush), splash"),

dict(datei="4-beschwoerung-der-goetter", TITEL="Summoning of the Gods", MODUL="IntroSummoning", HANDOVER="5.0", DAUER="6.2", EXIT="descend", THEMA="old light stone, warm gold",
SCHWAECHE="This scene: the light beam was only a cage of thin lines, the crown was a wire, the pillars were plain boxes, and it took 11 seconds.",
ABLAUF="""0.0-0.5  The bubble rises a little and starts to glow gold.
0.5-1.7  Six ancient stone pillars shoot up out of the ground around it, quickly one after the other, each with dust and a heavy stop. Taller ones at the back. Evening light falls over the scene (dark up to 0.35).
1.7-2.7  The signs on the pillars light up one by one, each with a higher tone. From each a stream of light flows into the bubble.
2.7-3.0  The bubble is full of light, contracts and shoots up as one ray into the sky. Short silence.
3.0-3.4  High above, the light opens in rings. A wide golden pillar of light comes down and hits the ground in a soft wave.
3.4-4.6  The silhouette floats down slowly inside the light, big and calm, with a bright rim. Golden dust rises. The camera looks up from below, so it feels mighty.
4.6-5.0  Shortly above the ground its eyes light up in ctx.eyeColor. The pillars crack.
5.0  HANDOVER about half a pet height above the ground. The pet lands with weight. In my game the shockwave of the landing follows, so let the pillars break outwards from 5.2 on. A crown of light appears above the pet, turns once and dissolves into golden dust until 6.2.""",
LOOK="""- Light pillar: a soft wide glow built from 3 to 5 Beams that always face the camera, bright in the middle and soft at the edge, with slowly moving streaks, floating dust and a light circle on the ground. No visible single lines and no hard cylinder.
- Pillars: weathered stone with base, shaft, head plate, gold bands, a few missing corners and some moss. One glowing angular sign per pillar, designed by you.
- Crown: a solid glowing crown with 8 points and small gems, not a wire.
- Pillar height about 1.4 times the pet height and never closer to the middle than 1.2 times the pet width, so big pets do not touch them. The two front pillars must not cover the pet.""",
TON="rise (6 times, stone), sign (6 times, rising notes of one chord), beam_up, silence (nothing plays), heaven (warm choir-like pad), eyes, crumble, crown (soft shimmer)"),

dict(datei="5-falsche-enthuellung", TITEL="The Fake Reveal", MODUL="IntroFakeReveal", HANDOVER="5.0", DAUER="6.2", EXIT="drop", THEMA="yellow chick",
SCHWAECHE="This scene: 12 seconds were too long, the joke was the same every time, the monster shadow was always the same shape, and the landing did not hit the joke.",
ABLAUF="""0.0-0.6  The bubble shakes, wobbles cheerfully and pops with a small "plop".
0.6-1.5  A tiny round chick drops out, lands on its bottom, shakes itself and looks proudly into the camera. "Ta-daa", three pieces of confetti fall. It looks as if this was your pet.
1.5-2.2  Awkward pause. The chick blinks. One piece of confetti lands on its head.
2.2-3.2  It gets dark (dark up to 0.7). A huge shadow grows behind it. It uses the silhouette I pass in, so it has the true shape and size of the pet. Dust falls, the ground shakes twice. The chick has not noticed anything.
3.2-3.7  Two eyes light up in ctx.eyeColor high above. The chick freezes, its eyes slowly look up.
3.7-4.4  The chick panics and plays ONE of the endings below.
4.4-5.0  The silhouette crouches and jumps up out of the picture. Short silence. A shadow on the ground gets quickly bigger.
5.0  HANDOVER high above the stage. My game lets the pet crash down. Until 6.2 only dust and one last small chick joke at the edge of the picture.
FOUR ENDINGS, choose with ctx.seed % 4, so the joke stays fresh:
  0: runs in place with spinning legs, then shoots off to the side in a dust cloud
  1: puts up a tiny white flag, then sneaks away backwards
  2: faints stiffly to the side, then rolls out of the picture
  3: jumps into the ground like into water, only the tail feathers stick out and tremble
ctx.seed is an additional integer in ctx.""",
LOOK="""- The chick is a small blocky toy figure, built from about 14 parts: body, head tuft, beak in two pieces, big eyes with pupils and lids, small wings and feet. All parts move on their own: blinking, looking, opening the beak, flapping, stretching and squashing when landing. The humour comes from clear poses and short pauses.
- It is always about 2 studs tall, no matter how big the pet is. The difference in size is the joke.
- The shadow monster is dark and soft at the edge, with fog at its feet and a thin rim of light, not a flat black block.
- The camera first stays close at the height of the chick, then pulls back and up to reveal the shadow.
- The chick must look harmless and funny, never hurt. It always gets away safely.""",
TON="plop, land (small squeak), tada (tiny trumpet), awkward (one cricket), rumble (2 times), eyes, panic (fast peeping), jump, silence (nothing plays), chick_end"),
]

ZIEL.mkdir(exist_ok=True)
for s in SZENEN:
    t = BASIS
    for k, v in s.items(): t = t.replace("@%s@" % k, v)
    assert "@" not in t, s["datei"]
    (ZIEL / (s["datei"] + ".txt")).write_text(t, encoding="utf-8")
    print(s["datei"], len(t.split()), "Woerter")
if len(sys.argv) > 1:
    b = Image.open(sys.argv[1]).convert("RGB")
    for s, (o, u) in zip(SZENEN, [(35, 279), (315, 558), (595, 835), (871, 1101), (1137, 1402)]):
        b.crop((0, o, b.width, u)).resize((b.width * 2, (u - o) * 2), Image.LANCZOS).save(ZIEL / (s["datei"] + ".jpg"), quality=92)
