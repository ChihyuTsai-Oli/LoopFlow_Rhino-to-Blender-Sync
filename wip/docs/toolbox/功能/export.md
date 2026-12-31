# 功能：export

相依：無。卸載本模組後，Rename／Selection 仍可用。

## 按鈕（英文原文）

兩個子面板，由上到下：`Export as Objects`、`Export as Scene`。沒有 Export All。

| 面板 | 按鈕 | operator |
|---|---|---|
| Export as Objects | All／None | `loopflow_toolbox.select_all_cols` |
| Export as Objects | Export Selected to USD | `loopflow_toolbox.export_selected_usd` |
| Export as Scene | All／None | `loopflow_toolbox.select_all_scene_cols` |
| Export as Scene | Export Selected to USD | `loopflow_toolbox.export_selected_scene_usd` |

清單：場景頂層 Collection。物件勾選 `loopflow_toolbox_export_selected`；場景勾選 `loopflow_toolbox_export_scene_selected`。兩邊勾選分開。

## 行為

1. 選輸出資料夾。
2. 每個勾選的 Collection 各出一份 `{安全檔名}.usdz`（`wm.usd_export`：指定該 Collection、無動畫、含 UV／法線／材質、instancing、`evaluation_mode=VIEWPORT`。Blender 5.2 已無 `visible_objects_only`）。檔名與 USD 內 Collection／Object／Mesh／Material 名稱只留英文、數字與底線；其餘字元改成 `_`；以數字開頭前面加 `_`；撞名加 `_2`。寫完還原 Blender 原名。
3. 不改其他 Collection 的眼睛、Disable in Viewports、Disable in Renders。
4. `VIEWPORT` 會略過視埠中隱藏的物件，所以只暫時打開目標 Collection 及其子集合的視埠顯示；寫檔後一定還原，包含原本關著的眼睛。
5. **Export as Objects**：匯出前把該 Collection 內無父（或不在同一批裡）的根物件移到世界原點；寫檔後一定還原位置。
6. **Export as Scene**：不改物件位置，保留 Blender 原座標。
7. 無 MESH／CURVE／SURFACE／META／FONT 則略過該 Collection。
8. 兩種匯出寫進同一資料夾時，同名 `.usdz` 會被後寫的覆蓋。
9. 匯入 Octane 後，已接好的材質線跟材質名稱走。只改物件名稱再匯出，接線仍在。改材質名稱（含 ASCII 改寫後的名字）要重接。
10. 不匯出 World 的環境貼圖（`convert_world_material=False`），避免每份檔案都包進同一張。
11. 先寫到系統暫存資料夾，完整後拷成同層 `名稱_pending.usdz`，再換成正式檔；USDZ 內部檔名仍是正式名稱。
12. 正式檔正被 Octane 使用時，改留成 `名稱_waiting.usdz`，正式檔不動，以 WARNING 說明。由 R2O 的 `R2O_Update_Model.lua` 在 Octane 內換上（契約見 R2O `資料契約.md`）；沒有 R2O 就關檔再匯出。下次成功匯出會刪掉過期的 waiting。`run_collection_export` 仍回傳 (True, 實際路徑)。

## 失敗

- 未勾選任何 Collection：報錯，不開資料夾。
- Blender 沒寫出檔案：報錯，既有正式檔不動。
- 中途例外：位置、暫時打開的顯示與暫時改過的名稱仍會還原，並以英文報錯。Export 有 Undo。

## 卸載

必須 `del Collection.loopflow_toolbox_export_selected` 與 `del Collection.loopflow_toolbox_export_scene_selected`。
