# LoopFlow R2B 指令說明

[使用說明總覽](./USER_GUIDE_zh-TW.md) · [安裝](../README_zh-TW.md)

先儲存 Rhino 的 .3dm，並在 Blender 將 **Work Folder** 設為該檔所在資料夾。Rhino 指令也可由 LoopFlow R2B 工具列執行。

## Rhino

| 指令 | 用途 |
|---|---|
| `RBOpen` | 開啟專案設定、交換檔資料夾與使用說明。 |
| `RBModels` | 選圖層匯出主模型，供 Blender 的 Sync Models 或 Update Models 使用。 |
| `RBObjects` | 將目前選取的物件匯成獨立 3dm，供 Blender 的 Import Objects 加入場景。 |
| `RBCamera` | 開啟或關閉作用視角的持續寫出。 |
| `RBCameraPush` | 將目前視角寫出一次；在相機按鈕上按右鍵。 |
| `RBLight` | 開啟或關閉燈光位置的持續寫出。 |
| `RBLightPush` | 將燈光位置寫出一次；在燈光按鈕上按右鍵。 |

燈光位置用 Rhino `R2B_LT_Points` 子圖層上的 Point。Blender 的 `Lighting` 放燈、`Lighting Fixtures` 放燈具；物件名稱需與 Rhino 子圖層名稱相同。

## Blender 同步面板

| 按鈕 | 用途 |
|---|---|
| **Sync Models** | 匯入或更新主模型及基本材質。 |
| **Update Models** | 更新主模型幾何，保留已調整的同名材質。 |
| **Import Objects** | 選一份匯出的 3dm，把物件加入場景；不帶材質。 |
| **Camera Auto On / Off / Push Once** | 自動或單次套用 Rhino 視角。 |
| **Light Auto On / Off / Sync Lights** | 自動或單次依 Rhino 點位對齊燈與燈具。 |
| **Open / Health** | 查看同步狀態與專案資料夾。 |

Shader Editor 的 **Box Projection** 可載入 PBR 貼圖並使用方盒投影，不必先製作 UV。

## 由 AI 操作

AI 不會按這些按鈕，而是依隨附的 AI 操作說明執行同樣的功能。AI 用 MCP 直接執行任一 `RB` 指令，或任一個 Blender 面板功能時，不會開視窗，也不會動到檔案，只會取得這份說明；你自己執行時不受影響。也可以直接問 AI 這頁的指令怎麼用。連線方式與提示句見 [可與 AI 協作](../README_zh-TW.md#可與-ai-協作)。

---

[LoopFlow R2B 導覽](./README.md) · [使用說明總覽](./USER_GUIDE_zh-TW.md) · 指令說明 · [R2B ToolBox](./TOOLBOX_zh-TW.md)
