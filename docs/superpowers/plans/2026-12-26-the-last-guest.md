# The Last Guest Implementation Plan

**Goal:** Build the game in `horror-game/` as a Godot 4.8 project with reproducible Blender asset scripts.

**Architecture:** One Python file describes the house. Blender turns it into meshes and a JSON layout; a Godot tool script turns that into `house.tscn`. Game state lives in one autoload (`Game`) as plain data, so saving is writing one dictionary and every object restores itself from it. Puzzle logic is separate from its screens so it can be tested without a display.

**Tech Stack:** Godot 4.8 (GDScript, Forward+), Blender 5.3 (`bpy`), numpy/scipy for audio.

**Spec:** `docs/superpowers/specs/2026-12-26-the-last-guest-design.md`

## Global constraints
- Everything is CC0 or original; `CREDITS.md` lists sources.
- Assets are committed, so the project opens without running the tools.

## Review focus (each has a test)
1. Any random seed can be finished by every ending.
2. Save, quit and load at any point keeps every opened door and item.
3. A bulky item dropped anywhere can be picked up again.
4. Pell reaches every place he patrols and never catches through walls.
5. Being caught while hiding, in a puzzle screen or reading leaves the controls working.

## Tasks
- [x] 1. Asset pipeline: fetch, Blender conversion, own models, characters, audio. Check: contact-sheet renders.
- [x] 2. House: layout, architecture, scene builder, navigation mesh. Check: `tests/test_level.gd` (every room and patrol point connected).
- [x] 3. State and puzzles: `Game`, item placement, codes, solver. Check: `tests/test_logic.gd` over 3,000 seeds.
- [x] 4. Player, doors, drawers, pickups, hiding, HUD.
- [x] 5. Pell: patrol, hearing, sight, search, chase, catch, tea. Check: `tests/test_pell.gd`.
- [x] 6. Puzzle screens, endings, prologue, nights. Check: `tests/test_play.gd` and `tests/test_scenes.gd` finishes all endings through real interactions.
- [x] 7. Look and sound pass from screenshots; menus, settings, export for Windows and Linux.
