# Power cord: notes for AI agents

One adjustable power cord for Blender, with American plugs, that can lie on the floor, reach a socket or follow a curve. `README.md` explains it to people.

**Read the [shared guide](https://github.com/StoryUniverseStudio/asset-format/blob/main/AGENT_GUIDE.md) first.** It covers getting, linking, changing and releasing any of our assets. This file covers only what is special about this one.

## Files

| File | What it is |
|---|---|
| `Power cord.blend` | One adjustable object |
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

- **Origin:** the start of the cord. It leaves towards +Y, the floor is Drop below, and the plug is Reach along X.
- **Routes:** `Straight`, `Floor`, `Socket`, `Curve`. **Plugs:** `Straight`, `Flat`, `Two pin`, `None`. **Starts:** `Plain`, `Round plug`, `Appliance`.
- **Material slots:** `Cover`, `Metal`. **UVs:** `UVMap`, in metres. **Attributes:** `wear`, on points, 0 to 1.
- Units are metres.

## Known traps

- **Curve needs a curve inside the object.** The adjustable object is a mesh, so for Curve, put the modifier on a curve object of your own.
- **Start pieces stick out** behind the origin, by about 26 mm for the round plug and 37 mm for the appliance end.
- **It doesn't avoid other objects.** Leave room for the bend where it starts.
- **Length only works on Straight.** Other routes are as long as they need to be.

## Change it

The script is `power-cord/make.py` in [Asset authoring](https://github.com/StoryUniverseStudio/asset-authoring). Change it there, make the Blender file again with its `build.py`, then follow the shared guide. Common sizes are `presets` in `asset.json`. Render every route, and every plug and start close up, at all three detail levels.
