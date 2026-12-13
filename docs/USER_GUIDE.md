# LoopFlow R2B overview

Rhino sends models, cameras, and light positions one way to Blender. Each feature can be used separately. See the [homepage](../README.md) for installation and the [command guide](./COMMANDS.md) for controls.

Save the Rhino .3dm, then point Blender's **Work Folder** to the folder containing that file.

| Goal | Rhino | Blender |
|---|---|---|
| Import or update the main model | `RBModels` | **Sync Models** updates geometry and basic materials; **Update Models** updates geometry while preserving edited materials of the same name |
| Add selected objects | `RBObjects` | **Import Objects** loads a separate 3dm without materials |
| Match the view | `RBCamera` or `RBCameraPush` | Camera Auto or Push Once |
| Place lights | `RBLight` or `RBLightPush` | Light Auto or Sync Lights |
| View project information | `RBOpen` | Open / Health |

The sync panel is on Blender's **LoopFlow** tab in the 3D View. Box Projection is in the Shader Editor; the optional [R2B ToolBox](./TOOLBOX.md) is a separate add-on.

---

[Documentation index](./README.md) · Overview · [Commands](./COMMANDS.md) · [ToolBox](./TOOLBOX.md)
