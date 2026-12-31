# R2B ToolBox

[繁體中文](./TOOLBOX_zh-TW.md)

Blender tools for export and organizing. They are installed together with `r2b_sync.zip` from R2B; just enable **R2B ToolBox** in the Add-ons list.

For ToolBox alone, install `r2b_toolbox.zip` from Documents\LoopFlow\Rhino to Blender Sync. On a computer without R2B, download `r2b_toolbox-1.3.0.zip` from the [ToolBox 1.3.0 release](https://github.com/ChihyuTsai-Oli/LoopFlow_Rhino-to-Blender-Sync/releases/tag/toolbox-1.3.0). Install with **Edit → Preferences → Add-ons → Install from Disk**. Do **not** use Get Extensions. If you have several Blender versions, install it inside the one you use (5.2.1 or later).

Find it under **LoopFlow → ToolBox** in the 3D View. Use **Object Mode**.

| Tool | Purpose |
|---|---|
| **Export as Objects** | Export each checked top-level Collection as a separate USDZ, with objects moved to the world origin. |
| **Export as Scene** | Export each checked top-level Collection as a separate USDZ, keeping the original locations. |
| **Rename Collections** | Rename selected Collections in a batch. |
| **Rename Objects by Collections** | Name objects from their Collection. |
| **Rename Objects** | Number selected objects by their positions in plan. |
| **Group** | Group objects around the last selected Mesh. |
| **Un-Group** | Remove parenting from a whole group while keeping positions. |
| **Re-Group** | Organize selected objects around the active Mesh. |
| **Select All in Group** | Select every object in the same group. |
| **Delete Objects From Group** | Delete the active parent while keeping its children. |
| **Material Isolator** | Give selected Meshes separate materials so instances can look different. |

The file is named after the collection. If a reference inside `R2B` already uses the name, Blender adds `.001` to yours. Rename the reference first, then give the collection you export its exact name.

After import, Octane material connections follow material names. Renaming a Blender object and exporting again does not break those connections. Renaming a material does, and the sockets must be reconnected.

You can export while the same USDZ is open in Octane. The new file is saved as `Name_waiting.usdz`; run `R2O_Update_Model.lua` from [LoopFlow R2O](https://github.com/ChihyuTsai-Oli/LoopFlow_Rhino-to-Octane-Sync) in Octane to switch to it. Without R2O, close the file in Octane and export again.

## Working with AI

An AI can run these tools for you or explain how they work. Connect the MCP of Blender to your AI and open a copy of your file. In every new AI conversation, start with this prompt:

> Use MCP to run `bpy.ops.loopflow_toolbox.select_all_cols()` in the Blender I have open, get the LoopFlow guide for AI, and follow it. Start by telling me the current file status. Do not change anything.

The feature itself does not run; the AI only gets the guide. This also works with only ToolBox installed. If you use R2B as well, see [its guide](../README.md#working-with-ai).

---

[LoopFlow R2B Navigation](./README.md) · [Overview](./USER_GUIDE.md) · [Commands](./COMMANDS.md) · R2B ToolBox
