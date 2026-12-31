[English Version](./README.md)

An open-source workflow automation tool developed by [**蔡智聿 (Chihyu Tsai)**](https://intro.chihyu-tsai.com).

---

# LoopFlow｜Rhino to Blender Sync

> 把 Rhino 的模型、相機與燈光點位，單向同步到 Blender。

Rhino 端裝一份 `.yak`（內含 Blender Sync zip）。跑正式指令後，zip 會拷到「文件\LoopFlow\Rhino to Blender Sync」。

[在 ATLAS 參閱設計理念與應用情境](https://chihyu-tsai.com/loopflow/r2b/)

## 主要功能

- **模型同步** — 從作業中的 Rhino 檔匯出乾淨 3dm；Blender 可更新幾何並維持既有材質
- **選取物件** — 把目前選取匯成另一份無材質 3dm，像 FBX 一樣累加進場景
- **相機同步** — 將 Rhino 作用視角同步到 Blender
- **燈光對齊** — Rhino 燈光圖層上的 Point 位置，用來對齊 Blender 裡預先準備的燈與燈具
- **Box Projection** — Shader Editor 裡載入 PBR 貼圖、世界／物件座標，不寫 UV

各通道彼此獨立，不必照固定順序一次做完。

完整步驟與按鈕說明見 [LoopFlow R2B 導覽](./docs/README.md)。

## 快速開始

在 Rhino 9 的 `PackageManager` 安裝 **loopflow Rhino to Blender Sync**，重新開啟 Rhino，執行一次 `RBOpen`。在 Blender 的 **Edit → Preferences → Add-ons → Install from Disk** 安裝「文件\LoopFlow\Rhino to Blender Sync」中的 `r2b_sync.zip`，並啟用 **Rhino to Blender Sync** 與 **R2B ToolBox**。

電腦上有多個 Blender 時，請在要使用的那一個（5.2.1 以上）裡安裝；每個版本各裝一次。更新 R2B 後也要在 Blender 重新安裝一次這個 zip，再重開 Blender。

也可從 [Releases](https://github.com/ChihyuTsai-Oli/LoopFlow_Rhino-to-Blender-Sync/releases/latest) 下載最新的 `.yak`，在 Package Manager 選擇從檔案安裝。

[使用說明總覽](./docs/USER_GUIDE_zh-TW.md) · [指令說明](./docs/COMMANDS_zh-TW.md) · [教學影片](https://www.youtube.com/playlist?list=PLiJmu8T_uzJJTnDl6HLSOFZ3DimkI9bV8)

## 可與 AI 協作

從 3.2.0 起，AI 可以透過 MCP 在 Rhino 9 執行 R2B 的功能，也能回答問題。連上 Blender 後，AI 還能替你把模型、相機與燈光位置更新到 Blender。

- **操作**：缺少資料時 AI 會先問你，不會跳出視窗，也不會自行決定
- **問答與教學**：直接問功能怎麼用、要注意什麼，或請 AI 用你的檔案一步一步教

開始使用：

1. 在 Rhino 9 的 `PackageManager` 安裝 McNeel 的 `Rhino-MCP-Platform`，依 [官方說明](https://mcneel.github.io/RhinoAI/) 連上你使用的 AI。要讓 AI 操作 Blender，也把 Blender 的 MCP 連上同一個 AI
2. 第一次請開啟專案副本，在 Rhino 執行 `MCPStart`
3. 對 AI 說下面這句

**每次開新的 AI 對話，都要先請 AI 執行任何一個 R2B 指令，或任一個 Blender 面板功能。** AI 連上 MCP 時不會自動讀到說明，執行後才會拿到。這時不會真的執行功能，也不會動到檔案。拿到說明後，就可以直接問問題，或請 AI 操作。你自己操作時不受影響。

> 請用 MCP 在我開著的 Rhino 執行 `RBOpen`，取得 LoopFlow R2B 的 AI 操作說明並照著做。先告訴我目前的專案狀態，不要修改任何東西。

只連上 Blender 時，把這句的「Rhino 執行 `RBOpen`」改成「Blender 執行 `bpy.ops.loopflow_r2b_dev.open_health()`」。只裝 ToolBox 時，改用 [ToolBox 說明](./docs/TOOLBOX_zh-TW.md#可與-ai-協作)的提示句。

AI 不能連線時，把「文件\LoopFlow\Rhino to Blender Sync\AI_GUIDE_TW.md」交給它，也能問功能。檔案不在時，按一次工具列的任一按鈕就會出現。

接著可以說：

- 「把 `Model` 圖層更新到 Blender，保留我調好的材質」
- 「Sync Models 和 Update Models 差在哪裡？」
- 「我在 Rhino 改了模型，為什麼 Blender 沒有變？」
- 「我第一次用 R2B，請從送出第一個模型開始教我」

## 系統需求

- **Rhino 9**（Windows）。Rhino 8 可以安裝同一份套件，但不再測試；遇到問題請到 Issues 回報。檔名裡的 `rh8_0` 是套件標記，Rhino 9 也裝這個檔。
- **Blender 5.2.1**（開發環境）

本頁只支援 Windows。若需要 macOS，歡迎參閱 [Ruslan F 建立的 Mac 版本](https://github.com/guzel-hairdressers/LoopFlow-Mac-Port)。

Rhino 對話框與 Blender 面板為英文；本說明為正體中文。

## 與舊版的差異

同一專案不要混用舊版的工具列、套件或 Blender add-on。

## 支援與回報

- [Discussions](https://github.com/ChihyuTsai-Oli/LoopFlow_Rhino-to-Blender-Sync/discussions)：提問與分享使用經驗
- [Issues](https://github.com/ChihyuTsai-Oli/LoopFlow_Rhino-to-Blender-Sync/issues)：回報錯誤或提出建議
- [Changelog](./CHANGELOG.md)：查看已發布版本內容

LoopFlow 是由建築及室內設計師從實際工作中發展的單人專案。程式開發與文件整理使用 AI 協助；工作流程需求、設計決策與實務驗證仍以作者本人的專業經驗為基礎。

維護與回覆速度會依工作狀況調整。

## 相關專案

- [LoopFlow｜Semi-automated Design](https://github.com/ChihyuTsai-Oli/LoopFlow/blob/main/README_zh-TW.md)
- [LoopFlow｜Rhino to Octane Sync](https://github.com/ChihyuTsai-Oli/LoopFlow_Rhino-to-Octane-Sync/blob/main/README_zh-TW.md)
- [LoopFlow｜Rhino to MEP Sync](https://github.com/ChihyuTsai-Oli/LoopFlow_Rhino-to-MEP-Sync/blob/main/README_zh-TW.md)
- [LoopFlow｜R2X Toolbar](https://github.com/ChihyuTsai-Oli/LoopFlow_R2X/blob/main/README_zh-TW.md)
- [R2B ToolBox](./docs/TOOLBOX_zh-TW.md)（Blender 匯出與整理工具，隨 R2B 一起安裝）

## 授權與致謝

本專案採用 [MIT License](./LICENSE) 發布。開發背景與致謝請參考 [CREDITS](./CREDITS.md)。
