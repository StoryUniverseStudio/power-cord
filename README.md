# Power cord

One adjustable power cord for Blender, with a three-pin American plug, that can lie on the floor or reach a socket.

![Two black plugs, one flat and one straight](images/preview.jpg)

- **Finds its own way:** straight, down to the floor, up to a wall socket, or along a curve you draw
- **Two plugs:** a straight one, or a flat one that sits close to the wall
- **Modelled, not painted on:** ribbed grip, two flat pins and a round earth pin
- **Three detail levels:** for 4K close-ups, normal shots and backgrounds
- **CC0:** free for anything, with no credit needed

## Quick start

1. **For an adjustable one,** open `Power cord.blend`, or append the **Power cord** object to your scene. Select it and change the settings in its **Power cord** modifier.
2. **For a ready-made one,** append it from the Hero, Standard or Background file.
3. Replace the placeholder materials: **Cover** goes with the soft plastics in [Plastic](https://github.com/StoryUniverseStudio/plastic), and **Metal** with [Zinc-plated steel](https://github.com/StoryUniverseStudio/zinc-plated-steel).

The origin is where the cord starts. Made and tested in Blender 5.3. Older versions haven't been tested.

![Two cords lying on the floor](images/close-up.jpg)

## Settings

| Setting | What it does |
|---|---|
| Route | Straight, Floor, Socket, or Curve |
| Plug | Straight or Flat |
| Length | For a straight cord |
| Drop | From the start of the cord down to the floor |
| Reach | Sideways to the plug. Less than 0 goes the other way |
| Wall | Forwards to the wall |
| Socket height | Above the floor |
| Thickness | Of the cord |
| Slack | Bends in the part on the floor |
| Seed | Slightly different wear for each number |
| Edge wear | Marks rubbed edges, for materials that show wear |
| Cover, Metal | The materials |
| Detail | Hero, Standard or Background |

## Ready-made

| Object | What it is |
|---|---|
| Cord 1800 | 1.8 m, straight, with a flat plug |
| Cord 1800 with straight plug | The same, with a straight plug |
| Cord on the floor | Drops 15 cm and lies on the floor |
| Cord to a socket | Drops to the floor and up to a socket |

Names, sizes and origins match in every file, so you can swap one level for another.

## Where the design comes from

It's the common three-pin plug used in the United States. The measurements are estimates, so don't use it to make a real one. It's made to go with [Mini fridge](https://github.com/StoryUniverseStudio/mini-fridge).

## Rebuilding it

From this folder, run:

```
blender -b --factory-startup --python-exit-code 1 -P source/build.py
```

Notes for AI agents are in [AGENTS.md](AGENTS.md). The version and other details are in [asset.json](asset.json), in a [format](https://github.com/StoryUniverseStudio/asset-format) that programs can read.

## Textures

None. Nothing here uses any image files.

The pictures use [Plastic](https://github.com/StoryUniverseStudio/plastic) and [Zinc-plated steel](https://github.com/StoryUniverseStudio/zinc-plated-steel).

## Made with AI assistance

This was made with AI assistance, using **Claude Opus 5.6** by [Anthropic](https://www.anthropic.com/) (model ID `claude-opus-5-6`) in [Claude Code](https://claude.com/claude-code).

- **What the AI did:** wrote the Blender Python scripts that generate the models and materials, rendered the previews and wrote this readme.
- **What a person did:** directed the work, set the quality target and reviewed the results.

## Licence

[CC0 1.0 Universal](https://creativecommons.org/publicdomain/zero/1.0/). You can copy, change and use this for anything, including commercial work, without asking or giving credit. The full text is in [LICENSE](LICENSE).

## Versions

- **1.0.0:** first version
