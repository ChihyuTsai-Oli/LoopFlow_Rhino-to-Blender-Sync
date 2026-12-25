# R2B ToolBox

[繁體中文](./TOOLBOX_zh-TW.md)

An optional Blender add-on installed separately from R2B Sync. Download `r2b_toolbox-1.2.0.zip` from the [ToolBox 1.2.0 release](https://github.com/ChihyuTsai-Oli/LoopFlow_Rhino-to-Blender-Sync/releases/tag/toolbox-1.2.0), install it through **Edit → Preferences → Add-ons → Install from Disk**, and enable **R2B ToolBox**. Do **not** use Get Extensions. Find it under **LoopFlow → ToolBox** in the 3D View. Use **Object Mode**.

| Tool | Purpose |
|---|---|
| **Export as Objects** | Export each checked top-level Collection as a separate USDZ, with objects moved to the world origin. File and USD names are rewritten to letters, digits, and underscores for Octane import. |
| **Export as Scene** | Export each checked top-level Collection as a separate USDZ, keeping the original locations. File and USD names use the same ASCII rewrite. |
| **Rename Collections** | Rename selected Collections in a batch. |
| **Rename Objects by Collections** | Name objects from their Collection. |
| **Rename Objects** | Number selected objects by their positions in plan. |
| **Group** | Group objects around the last selected Mesh. |
| **Un-Group** | Remove parenting from a whole group while keeping positions. |
| **Re-Group** | Organize selected objects around the active Mesh. |
| **Select All in Group** | Select every object in the same group. |
| **Delete Objects From Group** | Delete the active parent while keeping its children. |
| **Material Isolator** | Give selected Meshes separate materials so instances can look different. |

After import, Octane material connections follow material names. Renaming a Blender object and exporting again does not break those connections. Renaming a material does, and the sockets must be reconnected. Octane sees the rewritten name, so `25中文` becomes `_25__`.

If Octane already has that USDZ open at the same path, close the file in Octane first, then export from Blender and load it again. Otherwise Windows keeps the file locked and the export fails.

---

[LoopFlow R2B Navigation](./README.md) · [Overview](./USER_GUIDE.md) · [Commands](./COMMANDS.md) · R2B ToolBox
