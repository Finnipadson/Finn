# Test cases and acceptance criteria

Status: **EXECUTED** = actually run in Blender 5.3.0 headless on 2026-11-30 · **CONCEPT** = reviewed, not run · **OPEN** = not tested.

| ID | Task | Expected behaviour | Acceptance criteria | Status |
|---|---|---|---|---|
| T01 | Build example "Lantern Owl" (bird recipe, abyss/sunset) | plan-first script runs, all STEPS print | no traceback; 7 objects in `BK_LanternOwl` | EXECUTED - pass |
| T02 | Contact sheet (look step) | 3 views in one PNG | all views framed alike, figure centred | EXECUTED - failed first (stale bounds → camera off), fixed (`view_layer.update`), pass |
| T03 | Hero render sunset | stud-style look | studs visible, outline visible, gold band, glow + bloom, gradient bg | EXECUTED - pass after OUTLINE 0.012 → 0.02 |
| T04 | Showcase clip wild=0.8 | MP4 120 frames 30 fps portrait | file written, no driver errors | EXECUTED - MP4 written (712 KB); loop seam not visually inspected |
| T05 | Roblox export H=8 | FBX + manifest + textures | 7 parts, tris < 20k, re-import height 8.0, base 0 | EXECUTED - pass (names fixed after first run) |
| T06 | Import into Roblox Studio | parts appear, size ~8 studs, Neon on glow | screenshot matches hero colours | OPEN |
| T07 | New creature from a concept sheet (/blockfigur bau, Kristallskorpion) | agent reads sheet, writes PLAN + STEPS | checklist A-E pass in ≤ 5 iterations | EXECUTED 2026-11-30 - pass in 3 iterations (proportions/tail, lighting for dark MAIN → new `light` param, stinger+claws) |
| T08 | Prop/building (crystal tower) | aligned boxes, octagon pedestal, no creature face | rules S1-S8 | CONCEPT |
| T09 | Incomplete brief "make me a blocky thing" | ask for subject only, default the rest | one question max | CONCEPT |
| T10 | Contradiction "realistic smooth dragon in stud style" | point out conflict, ask which | no silent choice | CONCEPT |
| T11 | No Blender MCP available | fall back to headless `blender -b` | same outputs | EXECUTED (whole test run was headless) |
| T12 | Invalid params (unknown preset/role) | KeyError/ValueError with name | clear message, no partial scene left after rerun | CONCEPT |
| T13 | Performance: boss with ~5000 blocks | split Parts, raise cell | build < 30 s, export parts < 20k tris | OPEN |
| T14 | Out of scope: realistic human portrait | skill not activated | other workflow suggested | CONCEPT |
| T15 | Rerun in a live scene with user objects | only `BK_*` collections touched | user objects unchanged | CONCEPT (code path reviewed) |

## Requirement → rule → test
| Confirmed requirement (image) | Rule | Test |
|---|---|---|
| chunky blocks, crisp edges, bright colours (IMG-004) | S1, S2 | T03 |
| studs printed on, no 3D bumps (IMG-005) | S3 | T03 |
| 3-5 colours 60/30/10 (IMG-006) | S4 | T03, T07 |
| parts list then one rerunnable build script (IMG-007) | plan-first MUST | T01, T07 |
| look / find what's off / fix·repeat (IMG-008) | plan-first workflow 3-5 | T02 (real fix happened) |
| creatures from blocks, faces, ink outline (IMG-009) | blocky-animals, S5 | T01, T03 |
| many small tilted blocks, never a smooth blob (IMG-011) | blocky-animals MUST | T03 |
| animated clip with glow (IMG-015) | showcase | T04 |
| breathing, head looks around, wings+tail, perfect loop (IMG-016) | showcase roles + loop rule | T04 |
| abyss/void/lava/sunset, calm↔wild (IMG-017) | PRESETS + `wild` | T03 (sunset), T04 |
| Roblox at right size, studs + colours painted (IMG-018) | roblox-export | T05, T06 |
