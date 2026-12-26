# The Last Guest: design

## Intent
A first-person horror game with the grainy, realistic look of Fears to Fathom (slightly sharper) and Granny's play: locked in a house, one hunter who listens, linked puzzles, a limited number of nights. Under 3 hours. Original story and characters. Windows and Linux, keyboard and mouse.

## Approaches considered
- **Granny-style house with a quiet, story-led first night (approved).** Both references in one game; most of the work goes into one dense house.
- Several short linear episodes. Closer to Fears to Fathom, but little puzzle or replay value and far more locations.
- Pure Granny clone with no build-up. Fastest to make, but loses the realistic tone that was asked for.

## Story (approved: "The Last Guest")
Sam Harrow's car dies in the rain near **Pell House**, an almost empty guesthouse. The owner, Ambrose Pell, is kind and a little wrong. In the night Sam finds their own name in the guest book, dated 1998. Sam stayed here once, aged seven, with their mother Ruth, who never checked out. Pell's wife Edith and children Clara and Thomas died in their sleep from a boiler leak he had put off fixing. Since then he has been filling the empty chairs at his table with guests. Sam is meant to be Thomas. Another guest, Ines Calder (Room 4), is alive in the cellar.

## Play
- Prologue (about 15 min): arrive, check in, dinner with dialogue choices, texts from Jo, bed, the guest book.
- Five nights. Being caught costs a night; progress is kept. The house changes: tripwire bells (night 2+), a boarded door and nailed wardrobe (3+), dead lights and a faster Pell (4+), Pell stops humming (5).
- Pell patrols, hums, takes tea, hears noise, sees, searches hiding places and remembers where he last saw you.
- Pockets hold small things; bulky tools are carried one at a time.
- Hiding: wardrobes, under beds. Throwing objects makes a distraction.
- Three difficulties, autosave, hints in a journal.

## Puzzle chain
Codes, times, the melody and loose-item locations are randomised per game.

| # | Puzzle | Needs | Gives |
|---|---|---|---|
| 1 | Loose floorboard, Room 3 | none | Room 3 key |
| 2 | Hall clock: set the time the clocks stopped | minute hand, newspaper | cellar key |
| 3 | Fuse box: load exactly the main fuse | 3 fuses, cellar | power for lift, garage, attic |
| 4 | Music box, then piano | crank | attic key |
| 5 | Slide projector | power, attic | the three ages (safe code) |
| 6 | Ruth's suitcase | attic | Room 2 key, letter |
| 7 | Dumbwaiter | power | the nursery: back door key, Clara's card |
| 8 | Table places | three cards, portrait | office key |
| 9 | Safe | office, ages | front door key |
| 10 | Shed padlock | code in Room 4 (key in office) | bolt cutters, petrol |
| 11 | Boiler valves | valve wheel | cell corridor: crowbar |
| 12 | Well | winch handle | cell key |
| 13 | Pell's tea | cabinet key, sleeping drops | car key |

## Endings
Front door (key, bolt cutters, crowbar); car (battery, petrol, key, garage power); either one with Ines freed (the best ending); or caught on the last night, seated at the table.

## Not included
Multiplayer, combat, voice acting, controller support, consoles.

## Must not happen
- A game that cannot be finished because an item is behind what it opens.
- Losing progress after being caught or quitting.
- Pell getting stuck, or catching the player through a wall.

## Builder's calls
- Models: Poly Haven furniture and materials (CC0) plus own Blender models for the house, puzzles and characters. Characters start from Blender Studio's CC0 human base meshes. All audio is synthesised.
- Godot 4.8, Forward+.
