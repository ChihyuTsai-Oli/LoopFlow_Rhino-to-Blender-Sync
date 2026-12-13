# LoopFlow R2B Commands

[Overview](./USER_GUIDE.md) · [Installation](../README.md)

Save the Rhino .3dm and set Blender's **Work Folder** to its folder. Rhino commands are also available from the LoopFlow R2B toolbar.

## Rhino

| Command | Purpose |
|---|---|
| `RBOpen` | Open project settings, exchange folders, and documentation. |
| `RBModels` | Export selected layers as the main model for Sync Models or Update Models in Blender. |
| `RBObjects` | Export selected objects as a separate 3dm for Import Objects in Blender. |
| `RBCamera` | Turn continuous export of the active view on or off. |
| `RBCameraPush` | Export the current view once; right-click the camera button. |
| `RBLight` | Turn continuous export of light positions on or off. |
| `RBLightPush` | Export light positions once; right-click the light button. |

Place Rhino light Points on child layers of `R2B_LT_Points`. Put lights in Blender's `Lighting` collection and fixtures in `Lighting Fixtures`; object names should match the Rhino child-layer names.

## Blender sync panel

| Button | Purpose |
|---|---|
| **Sync Models** | Import or update the main model and basic materials. |
| **Update Models** | Update main-model geometry while preserving edited materials of the same name. |
| **Import Objects** | Choose an exported 3dm and add its objects without materials. |
| **Camera Auto On / Off / Push Once** | Apply the Rhino view automatically or once. |
| **Light Auto On / Off / Sync Lights** | Place lights and fixtures from Rhino points automatically or once. |
| **Open / Health** | View sync status and the project folder. |

**Box Projection** in the Shader Editor loads PBR textures with box mapping, without first creating UVs.

---

[LoopFlow R2B Navigation](./README.md) · [Overview](./USER_GUIDE.md) · Commands · [R2B ToolBox](./TOOLBOX.md)
