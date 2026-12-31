# LoopFlow R2B 使用說明總覽

Rhino 把模型、相機與燈光位置單向送到 Blender。各功能可以分開使用。安裝見 [專案主頁](../README_zh-TW.md)，操作見 [指令說明](./COMMANDS_zh-TW.md)。

先儲存 Rhino 的 .3dm，再把 Blender 的 **Work Folder** 指向該 .3dm 所在資料夾。

| 目的 | Rhino | Blender |
|---|---|---|
| 匯入或更新主模型 | `RBModels` | **Sync Models** 更新模型與基本材質；**Update Models** 更新幾何並保留已調整的同名材質 |
| 加入選取物件 | `RBObjects` | **Import Objects** 載入獨立的無材質 3dm |
| 同步視角 | `RBCamera` 或 `RBCameraPush` | Camera Auto 或 Push Once |
| 對齊燈具 | `RBLight` 或 `RBLightPush` | Light Auto 或 Sync Lights |
| 查看專案資料 | `RBOpen` | Open / Health |

Blender 的同步面板在 3D 視窗 **LoopFlow** 分頁。著色用的 Box Projection 在 Shader Editor；[R2B ToolBox](./TOOLBOX_zh-TW.md) 是另一個 add-on，隨 R2B 一起安裝。

想用問答方式了解功能，或請 AI 代為操作，把「文件\LoopFlow\Rhino to Blender Sync\AI_GUIDE_TW.md」交給 AI。

---

[LoopFlow R2B 導覽](./README.md) · 使用說明總覽 · [指令說明](./COMMANDS_zh-TW.md) · [R2B ToolBox](./TOOLBOX_zh-TW.md)
