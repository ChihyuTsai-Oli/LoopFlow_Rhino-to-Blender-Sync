# R2B ToolBox

[English](./TOOLBOX.md)

選配的 Blender add-on，與 R2B 同步分開安裝。在 [ToolBox 1.2.0 Release](https://github.com/ChihyuTsai-Oli/LoopFlow_Rhino-to-Blender-Sync/releases/tag/toolbox-1.2.0) 下載 `r2b_toolbox-1.2.0.zip`，以 **Edit → Preferences → Add-ons → Install from Disk** 安裝並啟用 **R2B ToolBox**。不要用 Get Extensions。工具位於 3D 視窗 **LoopFlow → ToolBox**；請在 **Object Mode** 操作。

| 工具 | 用途 |
|---|---|
| **Export as Objects** | 勾選的頂層 Collection 各匯出一份 USDZ，物件會放到世界原點。檔名與 USD 內名稱會改成英文、數字與底線，方便匯入 Octane。 |
| **Export as Scene** | 勾選的頂層 Collection 各匯出一份 USDZ，物件留在原本位置。檔名與 USD 內名稱同樣改成英文、數字與底線。 |
| **Rename Collections** | 批次命名選取的 Collection。 |
| **Rename Objects by Collections** | 依 Collection 名稱命名其物件。 |
| **Rename Objects** | 依平面位置替選取物件編號。 |
| **Group** | 以最後選取的 Mesh 為中心建立群組。 |
| **Un-Group** | 解除整組物件的親子關係，保留位置。 |
| **Re-Group** | 將所選物件整理到以作用中 Mesh 為中心的新群組。 |
| **Select All in Group** | 選取同一群組的所有物件。 |
| **Delete Objects From Group** | 刪除作用中的父物件，保留子物件。 |
| **Material Isolator** | 為選取 Mesh 建立獨立材質，方便實例使用不同外觀。 |

匯入 Octane 後，已接好的材質線跟材質名稱走。只改 Blender 物件名稱再匯出，不會拆掉這些接線。改了材質名稱，就要在 Octane 重接。Octane 看到的是改寫後的名稱，例如 `25中文` 會變成 `_25__`。

若 Octane 正開著同一路徑的 USDZ，請先在 Octane 關閉該檔，再從 Blender 匯出，然後重新載入。否則 Windows 會鎖住檔案，匯出會失敗。

---

[LoopFlow R2B 導覽](./README.md) · [使用說明總覽](./USER_GUIDE_zh-TW.md) · [指令說明](./COMMANDS_zh-TW.md) · R2B ToolBox
