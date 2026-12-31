# Changelog

## [3.2.0] - 2026-12-31

可以請 AI 協助使用 R2B。AI 透過 MCP 連上 Rhino 或 Blender，執行任何 R2B 功能都會先取得操作說明，之後可以回答問題、教你使用，或替你送出模型、相機與燈光位置（更新到 Blender 時，也要連上 Blender）。缺少資料時，AI 會先問你。連線方式與提示句見 README 的「可與 AI 協作」。

R2B ToolBox 更新為 `1.3.0`，並改為隨 R2B 一起安裝。`r2b_sync.zip` 內含 **Rhino to Blender Sync** 與 **R2B ToolBox**，在 Add-ons 清單各自啟用。只要 ToolBox 時，另有 `r2b_toolbox.zip`。

Octane 開著同一份 USDZ 時，ToolBox 也可以匯出。新檔先存成 `名稱_waiting.usdz`，在 Octane 執行 LoopFlow R2O 的 `R2O_Update_Model.lua` 就會換上。匯出失敗時不會再損壞原本的檔案。

修正：匯出後 Rhino 視窗被改名成 `R2B_Active`；自己的 Collection 與 Rhino 圖層同名時會被放進參照；ToolBox 匯出的 USDZ 帶有環境貼圖。

更新後請完全關閉再開 Rhino，執行一次 `RBOpen`，再到 Blender 重新安裝 `r2b_sync.zip` 並重開 Blender。電腦上有多個 Blender 時，每個版本各裝一次。Rhino 8 可以安裝，但不再測試。

An AI can now help you use R2B. When it connects to Rhino or Blender through MCP and runs any R2B feature, it gets its guide first, and can then answer questions, teach you, or send the model, camera, and light positions for you (connect Blender as well to update it there). It asks you first when information is missing. For setup and what to say, see "Working with AI" in the README.

R2B ToolBox is updated to `1.3.0` and now installs together with R2B. `r2b_sync.zip` contains both **Rhino to Blender Sync** and **R2B ToolBox**; enable each one in the Add-ons list. For ToolBox alone, use `r2b_toolbox.zip`.

ToolBox can export while Octane has the same USDZ open. The new file is saved as `Name_waiting.usdz`, and running `R2O_Update_Model.lua` from LoopFlow R2O in Octane switches to it. A failed export no longer damages the existing file.

Fixed: exporting renamed the Rhino viewport to `R2B_Active`; your own collection received references when it had the same name as a Rhino layer; USDZ files from ToolBox contained the environment image.

After updating, quit Rhino completely and reopen it, run `RBOpen` once, then install `r2b_sync.zip` in Blender again and restart Blender. If you have more than one Blender, install it in each version. Rhino 8 can install this package but is no longer tested.

## [toolbox-1.2.0] - 2026-12-26

這次更新修正匯出後 Collection 無法重新顯示的問題。

匯出改成兩種：Export as Objects 會把物件放到世界原點；Export as Scene 會保留原本位置。可勾選多個 Collection，每個各出一份 USDZ。已取消 Export All。

若要把 USDZ 匯入 Octane：已接好的材質跟材質名稱走。只改物件名稱再匯出，接線不會斷；改了材質名稱，就要重新接線。若 Octane 正開著同一份 USDZ，請先關閉該檔再匯出，然後重新載入。

下載 `r2b_toolbox-1.2.0.zip`，在 Blender 以 Install from Disk 安裝。

This update fixes Collections that could not be shown again after export.

Export now has two modes: Export as Objects moves objects to the world origin, and Export as Scene keeps the original locations. You can check more than one Collection; each one writes its own USDZ. Export All is removed.

If you import the USDZ into Octane, material connections follow material names. Renaming an object and exporting again does not break those connections. Renaming a material does, and you need to reconnect. If Octane already has that USDZ open, close the file first, then export and load it again.

Download `r2b_toolbox-1.2.0.zip` and install it in Blender with Install from Disk.

## [3.1.3] - 2026-11-30

`RBModels` keeps the previous `R2B.3dm` in the same folder as `R2B_YYMMDD_HHMMSS.3dm`. Blender still reads the file without a stamp. Do not overwrite `v3.1.2`. Quit Rhino completely after install.

## [3.1.0] - 2026-11-15

Rhino 8 and Rhino 9 install the same `rh8_0` package. On Rhino 9, `RBModels` lists only the top layer, then opens a centered checklist. Choosing that layer still exports its sublayers. Objects on a turned-off layer are included and show up in the Blender scene. The first Rhino 9 command looks in `packages\9.0`. Do not overwrite `v3.0.10`. Quit Rhino completely after install.

## [3.0.10] - 2026-11-10

Toolbar buttons now have dedicated light and dark SVG artwork for Rhino 8 themes. Do not overwrite `v3.0.9`. Quit Rhino completely after install.

## [toolbox-1.1.1] - 2026-11-03

ToolBox Export USD uses `collection` and `evaluation_mode=VIEWPORT`. Blender 5.2 removed `visible_objects_only`. This does not change R2B `v3.0.9`. Do not overwrite `toolbox-1.1.0`, and do not mark this tag as the repository latest.

## [3.0.9] - 2026-10-12

The toolbar group in Rhino's toolbar list is **LoopFlow R2B**, the same name as the tab. The plug-in checkbox uses that name too. Blender's list name stays **Rhino to Blender Sync**. Do not overwrite `v3.0.8`.

## [3.0.8] - 2026-10-12

The Rhino tab **LoopFlow R2B** is included again and opens on install. **LoopFlow R2X** stays an optional extra toolbar. Do not overwrite `v3.0.7`.

## [3.0.7] - 2026-10-12

This package no longer opens its own Rhino tab. Use the shared **LoopFlow R2X** tab from `loopflow-R2X-Toolbar`. A tab already loaded in Rhino stays until you close it. Do not overwrite `v3.0.6`.

## [3.0.6] - 2026-10-12

The Rhino toolbar tab is LoopFlow R2B again. The plug-in checkbox stays Rhino to Blender Sync. Do not overwrite `v3.0.5`.

## [3.0.5] - 2026-10-12

The main add-on is named Rhino to Blender Sync. Its Blender folder is `r2b_sync`. The optional add-on stays R2B ToolBox, in folder `r2b_toolbox` (zip 1.1.0). Remove the old `loopflow_r2b_sync` and `loopflow_toolbox` folders before installing. Do not overwrite `v3.0.4` or `toolbox-1.0.0`.

## [3.0.4] - 2026-08-31

Patch release.

- Prefer Package Manager install src over stale `.rhinocode/libs` cache when resolving foundation.
- Formal commands use `find_templates` (not a new import) so an old cache cannot ImportError.

## [3.0.3] - 2026-08-31

Patch release.

- Formal Rhino commands pass package `src_root` into Documents sync and show a MessageBox when yak `templates` are missing (e.g. Script Editor / Git button instead of Package Manager toolbar).

## [1.0.0] - 2026-04-28

First public release.

### Rhino-Side Scripts
- **LiveLink_R2B_Models** — One-click 3DM export with auto scene cleanup, material standardisation, and Box Mapping
- **LiveLink_R2B_Camera** — Toggle-based live camera sync; writes viewport data to JSON on every rotation/zoom
- **LiveLink_R2B_Light** — Scans Point objects and exports light position data for Blender auto-alignment
- **LiveLink_R2B_Open** — Quick open utility for config file, data folder, and debug log

### Blender Side — LoopFlow_import_3dm (Required)
- **Import Models / Update Models** — First-time import and seamless geometry updates preserving all layer, hide, exclude, and Bounds states
- **Start / Stop Camera Sync** — Background polling of `R2B_Camera_Sync.json` for real-time viewport sync
- **Sync Rhino Lights** — One-click fixture alignment from `R2B_Light_Sync.json` with orphan cleanup

### Blender Side — LoopFlow Toolkit (Optional)
- **Export Tools** — Batch and selective USDZ export for Collections
- **Rename Tools** — Sequential naming for Collections and Objects with instance dual-counter
- **Selection Tools** — Group, Un-Group, Re-Group, Select All in Group, Delete From Group, Material Isolator
