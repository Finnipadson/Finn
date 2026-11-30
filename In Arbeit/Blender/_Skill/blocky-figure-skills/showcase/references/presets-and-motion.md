# Presets and motion details

## Presets (`bk.PRESETS`, linear RGB)
| Preset | Background (top → bottom) | Glow | Floor | Rim light | Bloom | Fits |
|---|---|---|---|---|---|---|
| sunset | dark red-brown → orange | cyan | stone grey | warm orange | 0.45 | golems, earth, warm heroes |
| abyss | near black → deep teal | cyan | deep blue | cyan | 0.8 | water, ice, storm, sea bosses |
| void | near black → purple | pink | dark violet | magenta | 0.7 | shadow, kraken, magic |
| lava | near black → dark purple | orange | lava orange | orange | 0.7 | fire dragons, volcano |
| studio | light grey → white | cyan | sand | white | 0.3 | product shots, export previews |

Add a preset: copy an entry in `PRESETS`, keep `accent` gold unless the theme says otherwise, choose
glow complementary to the model's main colour, set bloom 0.3 (light bg) to 0.8 (dark bg).
Switching preset on an existing model also means re-colouring glow materials (`glow_mat(name, P["glow"])`).

## Motion amplitudes (amp = 1, w = 0.5)
breathe ±2.5% z · look ±0.31 rad yaw · flap ±0.36 rad · sway ±0.27 rad · bob ±0.054 BU · pulse 5 → 8 strength.
Scale `amp` per part when a creature is very large/small.

## Camera options
- Static 3/4 (default, best for loops).
- Turntable: parent camera to an empty and add `spin` with turns=1 - still a perfect loop.
- Slow push-in breaks the loop - only for non-loop trailers.

## Troubleshooting
| Symptom | Fix |
|---|---|
| Visible jump at loop point | non-integer cycles or rendering frame frames+1 - check expressions, frame_end = frames |
| Driver shows error / no motion | property `wild` became INT → set `float(w)`; call `ctrl.update_tag()` |
| Wing flaps into body | lower amp or move pivot to the shoulder edge |
| Clip too dark / glow too weak | raise emission strength (pulse base) or preset bloom |
| No MP4 written | FFMPEG not in this Blender build → PNG sequence fallback is used |
