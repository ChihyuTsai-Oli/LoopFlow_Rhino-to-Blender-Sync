# R2B ToolBox

[English](./TOOLBOX.md)

Blender 的匯出與整理工具。安裝 R2B 的 `r2b_sync.zip` 時會一起裝好，在 Add-ons 清單啟用 **R2B ToolBox** 即可。

只要 ToolBox 時，可以手動安裝「文件\LoopFlow\Rhino to Blender Sync」裡的 `r2b_toolbox.zip`；沒有安裝 R2B 的電腦，在 [ToolBox 1.3.0 Release](https://github.com/ChihyuTsai-Oli/LoopFlow_Rhino-to-Blender-Sync/releases/tag/toolbox-1.3.0) 下載 `r2b_toolbox-1.3.0.zip`。用 **Edit → Preferences → Add-ons → Install from Disk** 安裝，不要用 Get Extensions。電腦上有多個 Blender 時，在要使用的那一個（5.2.1 以上）裡安裝。

工具位於 3D 視窗 **LoopFlow → ToolBox**；請在 **Object Mode** 操作。

| 工具 | 用途 |
|---|---|
| **Export as Objects** | 勾選的頂層 Collection 各匯出一份 USDZ，物件會放到世界原點。 |
| **Export as Scene** | 勾選的頂層 Collection 各匯出一份 USDZ，物件留在原本位置。 |
| **Rename Collections** | 批次命名選取的 Collection。 |
| **Rename Objects by Collections** | 依 Collection 名稱命名其物件。 |
| **Rename Objects** | 依平面位置替選取物件編號。 |
| **Group** | 以最後選取的 Mesh 為中心建立群組。 |
| **Un-Group** | 解除整組物件的親子關係，保留位置。 |
| **Re-Group** | 將所選物件整理到以作用中 Mesh 為中心的新群組。 |
| **Select All in Group** | 選取同一群組的所有物件。 |
| **Delete Objects From Group** | 刪除作用中的父物件，保留子物件。 |
| **Material Isolator** | 為選取 Mesh 建立獨立材質，方便實例使用不同外觀。 |

檔名就是 Collection 名稱。名稱被 `R2B` 裡的參照占用時，Blender 會自動加上 `.001`；請先把參照改成別的名稱，再把要匯出的 Collection 改回正確名稱。

匯入 Octane 後，已接好的材質線跟材質名稱走。只改 Blender 物件名稱再匯出，不會拆掉這些接線。改了材質名稱，就要在 Octane 重接。

Octane 正開著同一份 USDZ 時也可以匯出。新檔會先存成 `名稱_waiting.usdz`，在 Octane 執行 [LoopFlow R2O](https://github.com/ChihyuTsai-Oli/LoopFlow_Rhino-to-Octane-Sync) 的 `R2O_Update_Model.lua` 就會換上。沒有安裝 R2O 時，請先在 Octane 關閉該檔，再匯出一次。

## 可與 AI 協作

可以請 AI 操作這些工具，或問它怎麼用。先把 Blender 的 MCP 連上你使用的 AI，並開啟檔案副本。每次開新的 AI 對話，先對 AI 說：

> 請用 MCP 在我開著的 Blender 執行 `bpy.ops.loopflow_toolbox.select_all_cols()`，取得 LoopFlow 的 AI 操作說明並照著做。先告訴我目前的檔案狀態，不要修改任何東西。

這時不會真的執行功能，AI 只會拿到說明。只裝 ToolBox 也適用。同時使用 R2B 時，見 [R2B 的說明](../README_zh-TW.md#可與-ai-協作)。

---

[LoopFlow R2B 導覽](./README.md) · [使用說明總覽](./USER_GUIDE_zh-TW.md) · [指令說明](./COMMANDS_zh-TW.md) · R2B ToolBox
