# The Last Guest

A first-person horror game made with Godot 4.8 and Blender 5.3.

Your car dies on a closed road. The only light for miles belongs to a guest house, and its owner, Mr Pell, is glad to see you. He has kept your place at the table for a long time.

You have five nights to get out. Mr Pell walks the house, humming. When the humming stops, he has heard you.

A first game should take about two hours, and no more than three. That is a design target, not a measured average.

## Play

Open this folder in Godot 4.8 or newer and press F5. The first import takes a minute or two.

| Key | What it does |
| --- | --- |
| W A S D | Walk |
| Shift | Run. Loud, and you tire |
| Ctrl or C | Crouch. Nearly silent, and it unhooks bell wires |
| E or left mouse | Use, take, hide. Hold to search |
| F | Torch |
| Q | Put down what you carry |
| Right mouse | Throw a bottle |
| Tab or J | Journal |
| Esc | Pause, or step back from a puzzle |

The game saves by itself during the nights. The first evening is not saved, and you can skip it from the New game screen.

If it runs slowly, set Graphics quality to Low in Settings.

## Build it

With the 4.8 export templates installed:

```bash
mkdir -p build/windows build/linux
godot --headless --path . --export-release "Windows"
godot --headless --path . --export-release "Linux"
```

## Where things are

| Folder | Contents |
| --- | --- |
| `scripts/rules.gd` | The puzzle chain and the random placement of items |
| `scripts/data.gd` | All names, notes and endings |
| `scripts/pell.gd` | Mr Pell's senses and behaviour |
| `scripts/director.gd` | The first evening, the nights, being caught, the endings |
| `scripts/usable/` | One script for each kind of object |
| `scripts/ui/` | Screens, menus and the HUD |
| `level/house.tscn` | The house, which you can edit in Godot |
| `level/build_level.gd` | Rebuilds `house.tscn` from `layout.json`. This replaces edits made by hand |
| `tools/` | The Blender and Python scripts that made the models, textures and sounds |
| `tests/` | Automated checks |

## Check it

```bash
tests/run.sh
```

This checks 3,000 random games for being finishable, tests Mr Pell's behaviour, and has a bot walk through the whole game to each ending.

## Remake the assets

You only need this to change the models, textures or sounds. It needs Python 3.13, `pip install bpy numpy scipy pillow`, and ffmpeg. From `tools/`, in this order: `fetch_assets.py` (about 580 MB), `convert_models.py`, `textures.py`, `wallpaper.py`, `papers.py`, `layout.py`, `build_house.py`, `build_models.py`, `build_people.py pell`, `build_people.py ines`, `portrait.py`, `audio.py`. Then run `level/build_level.tscn`.

See [CREDITS.md](CREDITS.md) for sources and licences.
