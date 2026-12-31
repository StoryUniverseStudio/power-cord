# Power cord

One adjustable power cord for Blender, with American plugs, that can lie on the floor, reach a socket or follow a curve.

![Two black plugs, one flat and one straight](images/preview.jpg)

- **Finds its own way:** straight, down to the floor, up to a wall socket, or along a curve you draw
- **Three plugs:** a straight one, a flat one that sits close to the wall, and a small one with two pins for lamps
- **Two near ends:** a block that fits an appliance or power adapter, or a round plug for a laptop
- **Modelled, not painted on:** ribbed grip, two flat pins and a round earth pin
- **Three detail levels:** for 4K close-ups, normal shots and backgrounds
- **CC0:** free for anything, with no credit needed

## Quick start

1. **For an adjustable one,** open `Power cord.blend`, or append the **Power cord** object to your scene. Select it and change the settings in its **Power cord** modifier.
2. **For a common size,** use the settings under [Common sizes](#common-sizes).
3. Replace the placeholder materials: **Cover** goes with the soft plastics in [Plastic](https://github.com/StoryUniverseStudio/plastic), and **Metal** with [Zinc-plated steel](https://github.com/StoryUniverseStudio/zinc-plated-steel).

The origin is where the cord starts. Made and tested in Blender 5.3. Older versions haven't been tested.

![Two cords lying on the floor](images/close-up.jpg)

![A lamp plug, a three-pin plug, an appliance end and a round plug](images/ends.jpg)

## Settings

| Setting | What it does |
|---|---|
| Route | Straight, Floor, Socket, or Curve |
| Plug | Straight, Flat, Two pin, or None |
| Start | The near end: Plain, Round plug or Appliance |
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

## Common sizes

These are settings, not finished files. Each one is under `presets` in [asset.json](asset.json), so you can set the same numbers yourself, or have a finished shape made. For that you need [Asset format](https://github.com/StoryUniverseStudio/asset-format) in a folder beside this one:

```
blender -b --factory-startup --python-exit-code 1 -P ../asset-format/compile.py -- asset.json --library .. --make "cord-1800:Hero"
```

| Object | What it is |
|---|---|
| Cord 1800 | 1.8 m, straight, with a flat plug |
| Cord 1800 with straight plug | The same, with a straight plug |
| Cord on the floor | Drops 15 cm and lies on the floor |
| Cord to a socket | Drops to the floor and up to a socket |
| Lamp cord 1800 | 1.8 m, thin, with a two-pin plug |
| Adapter cord 900 | 90 cm, with an appliance end |

Names, sizes and origins match at every level, so you can swap one level for another.

## Where the design comes from

They're the common two-pin and three-pin plugs used in the United States. The measurements are estimates, so don't use it to make a real one. It's made to go with [Mini fridge](https://github.com/StoryUniverseStudio/mini-fridge), [Desk lamp](https://github.com/StoryUniverseStudio/desk-lamp) and [Power adapter](https://github.com/StoryUniverseStudio/power-adapter).

## Changing the design

You don't need any scripts to use this. The one that makes the Blender file is in [Asset authoring](https://github.com/StoryUniverseStudio/asset-authoring), with those for our other assets.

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

- **1.2.0:** finished files are no longer stored here. Their settings are under `presets` in `asset.json`, and [Asset format](https://github.com/StoryUniverseStudio/asset-format) makes them. The script has moved to [Asset authoring](https://github.com/StoryUniverseStudio/asset-authoring). The adjustable file is the same
- **1.1.0:** added a two-pin plug, no plug, and two kinds of near end. Cords are smoother on Curve
- **1.0.0:** first version
