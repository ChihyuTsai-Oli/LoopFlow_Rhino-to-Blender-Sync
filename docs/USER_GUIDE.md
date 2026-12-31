# LoopFlow R2B Overview

Rhino sends models, cameras, and light positions one way to Blender. Each feature can be used separately. See the [homepage](../README.md) for installation and [Commands](./COMMANDS.md) for controls.

Save the Rhino .3dm, then point Blender's **Work Folder** to the folder containing that file.

| Goal | Rhino | Blender |
|---|---|---|
| Import or update the main model | `RBModels` | **Sync Models** updates geometry and basic materials; **Update Models** updates geometry while preserving edited materials of the same name |
| Add selected objects | `RBObjects` | **Import Objects** loads a separate 3dm without materials |
| Match the view | `RBCamera` or `RBCameraPush` | Camera Auto or Push Once |
| Place lights | `RBLight` or `RBLightPush` | Light Auto or Sync Lights |
| View project information | `RBOpen` | Open / Health |

The sync panel is on Blender's **LoopFlow** tab in the 3D View. Box Projection is in the Shader Editor; [R2B ToolBox](./TOOLBOX.md) is a separate add-on installed together with R2B.

To ask questions or let an AI work for you, give it `Documents\LoopFlow\Rhino to Blender Sync\AI_GUIDE.md`.

---

[LoopFlow R2B Navigation](./README.md) · Overview · [Commands](./COMMANDS.md) · [R2B ToolBox](./TOOLBOX.md)
