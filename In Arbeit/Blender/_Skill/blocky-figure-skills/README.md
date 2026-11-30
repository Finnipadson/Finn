# blocky-figure-skills

Skill pack (5 skills) for building stud-style block figures in Blender with an AI agent - reconstructed
from screenshots of an existing skill set (see `reconstruction/`). Operative files are English,
reconstruction reports are German.

| Skill | Triggers on | Main file |
|---|---|---|
| `stud-style` | any blocky / toy-brick / Roblox-look model; base of all others | `stud-style/SKILL.md` + `scripts/blocky_kit.py` |
| `plan-first` | building or changing a blocky model (workflow + look-fix loop) | `plan-first/SKILL.md` + `scripts/build_template.py` |
| `blocky-animals` | blocky creatures, pets, bosses | `blocky-animals/SKILL.md` |
| `showcase` | loop clip, turntable, glow presets, calm↔wild | `showcase/SKILL.md` |
| `roblox-export` | getting the model into Roblox Studio | `roblox-export/SKILL.md` |
| `/blockfigur` (command only) | `konzept` → detailed image-AI prompt for a multi-view concept sheet; `bau` → build from that sheet | `blockfigur/SKILL.md` |
| `/blockclip` (command only) | looping showcase video: preset, calm/wild, length, format, static/turntable | `blockclip/SKILL.md` |

## Install (Claude Code)
Copy the seven skill folders (keep them siblings - the others load `../stud-style/scripts/blocky_kit.py`)
into `~/.claude/skills/` or a project's `.claude/skills/`. `tests/` and `reconstruction/` are documentation only.

## Quick test (headless)
```
blender -b --factory-startup --python plan-first/scripts/build_template.py -- <out_dir> all sunset 0.5
```
Produces `LanternOwl_sheet.png`, `LanternOwl_hero.png`, `LanternOwl_loop.mp4`, `roblox/LanternOwl.fbx` + manifest.

## Requirements
Blender 4.2+ (tested 5.3.0), EEVEE, numpy (bundled with Blender). Optional: Blender MCP, Roblox Studio MCP.
