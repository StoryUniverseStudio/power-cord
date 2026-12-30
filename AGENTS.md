# Power cord: notes for AI agents

One adjustable power cord for Blender, with American plugs, that can lie on the floor, reach a socket or follow a curve. `README.md` explains it to people. This file covers what you need to use or change it.

## Files

| File | What it is |
|---|---|
| `Power cord.blend` | One adjustable object |
| `Power cord - *.blend` | The ready-made ones, as plain meshes |
| `source/power_cord.py` | The node group. **This is the master** |
| `source/build.py` | The ready-made list, and rebuilds every `.blend` here |
| `asset.json` | The version. [Format](https://github.com/StoryUniverseStudio/asset-format) |

## Use it from Python

```python
import bpy

with bpy.data.libraries.load("Power cord.blend", link=False) as (src, dst):
    dst.objects = ["Power cord"]
cord = dst.objects[0]
bpy.context.scene.collection.objects.link(cord)

modifier = cord.modifiers["Power cord"]
ids = {s.name: s.identifier for s in modifier.node_group.interface.items_tree if s.item_type == "SOCKET" and s.in_out == "INPUT"}
getattr(modifier.properties.inputs, ids["Route"]).value = 'Floor'
getattr(modifier.properties.inputs, ids["Reach"]).value = 1.0
cord.update_tag()
```

## What to rely on

- **Ready-made objects:** `Cord 1800`, `Cord 1800 with straight plug`, `Cord on the floor`, `Cord to a socket`, `Lamp cord 1800`, `Adapter cord 900`.
- **Origin:** the start of the cord. It leaves towards +Y, the floor is Drop below, and the plug is Reach along X.
- **Routes:** `Straight`, `Floor`, `Socket`, `Curve`. **Plugs:** `Straight`, `Flat`, `Two pin`, `None`. **Starts:** `Plain`, `Round plug`, `Appliance`.
- **Material slots:** `Cover`, `Metal`. **UVs:** `UVMap`, in metres. **Attributes:** `wear`, on points, 0 to 1.
- Units are metres.

## Known traps

- **Objects in the shared files sit in a row,** so set the location after appending.
- **Curve needs a curve inside the object.** The adjustable object is a mesh, so for Curve, put the modifier on a curve object of your own.
- **Start pieces stick out** behind the origin, by about 26 mm for the round plug and 37 mm for the appliance end.
- **It doesn't avoid other objects.** Leave room for the bend where it starts.
- **Length only works on Straight.** Other routes are as long as they need to be.

## Change it

1. Edit `source/power_cord.py`, or `READY_MADE` in `source/build.py`. New settings go last.
2. Run `blender -b --factory-startup --python-exit-code 1 -P source/build.py`. It stops if any surface has gaps.
3. Render every route, and every plug and start close up.
4. Keep object names, setting names and origins the same, because other models depend on them. If one has to change, make it a new major version.

## Rules for changes

- Keep everything CC0. Only add textures or models that are CC0 themselves, and link each one in the readme.
- Say in the readme that AI was used, and name the model.
- Don't put personal details, private project names or folder paths in any file. Blender writes your folder path into every `.blend` it saves, so search the uncompressed file for it before committing.
- Keep each file under 100 MB, which is GitHub's limit.
- Add a line to **Versions** in the readme, change `version` in `asset.json`, and tag the release to match.
- Keep the rest of `asset.json` true. After a rebuild, set each dependency to the version you built with. If you add or remove a texture, change `sources`.
