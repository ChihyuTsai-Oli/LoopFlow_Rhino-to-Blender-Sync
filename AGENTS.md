# Rhino to Blender Sync Repository Instructions

範圍：本 repo。另須遵守上一層 `E:\_GitHub\AGENTS.md`。

## 開始作業前必讀

AI 必須依序完整讀取：

1. `wip/docs/實作總覽.md`
2. `wip/docs/資料契約.md`
3. `wip/docs/工作流程.md`
4. `wip/docs/開發任務與路徑.md`
5. `wip/docs/系統設定.md`
6. `wip/docs/重構進度.md`

契約細節未盤完或需追溯決策時另讀：`wip/docs/前期規劃/資料生態決策表_三家建議.md`、`wip/docs/rhino指令.md`。`前期規劃/` 其餘檔是原則／過程，不是日常實作規格；與六份正式文件衝突時以六份為準。

公開的 `README*.md` 與 `docs/USER_GUIDE*.md` 是使用者文件，不是重構權威。重構中的文件、原始碼、fixtures 與測試統一放在 `wip/`。Importer 上游參考在 repo 根 `import_3dm/import_3dm-0.0.18-windows_x64`（唯讀；實作時複製到 `wip/`）。Dropbox 工作檔路徑依上一層 `工作檔路徑.md` 解析，不得寫死單一電腦的絕對路徑。

## 分支與版本

- `main` 是已發布的 3.0（現行 `v3.1.3`；下一版 `v3.2.0`（含 `toolbox-1.3.0`）已備妥、待發布）。Rhino 8 與 Rhino 9 裝同一份 `rh8_0`，不發 `rh9_0`。只驗收 Rhino 9；Rhino 8 不再測試，收到問題回報再處理（2026-12-31 決定）。
- `v3-development` 是整合分支；後續改動從它建立 `codex/v3-<scope>` 短期分支，合入後再依授權合入 `main`。
- 既有 `v2.0.0`（2.x）、`v3.0.0`、`v3.0.1`、`v3.0.2`、`v3.0.3`、`v3.0.4`、`v3.0.5`、`v3.0.6`、`v3.0.7`、`v3.0.8`、`v3.0.9`、`v3.0.10`、`v3.1.0`、`v3.1.1`、`v3.1.2` 與 `v3.1.3` tag／Release 永不移動、覆寫或重用。
- 僅在使用者明確要求維護 2.x 時，才建立獨立 hotfix。
- `1.x` 歷史維護分支保持不動，除非使用者明確要求修補。

## 重構模式

- 3.0 採「新版乾淨重建、正式發布時一次切換」，不要求開發中的 v2／v3 指令互相相容。
- 2.x payload 與 fork 基準作為唯讀參考；後續改動仍在 `wip/src/`、同一套 yak 建置與測試資料上進行。
- **功能切片**：Rhino producer 與 Blender consumer 同一功能同批交付，才能測試。
- 新核心不長期保留 v2 alias、雙寫或 compatibility wrapper；升級集中於獨立 migration 工具。
- 建造過程仍分批提交並做自動／fixture 測試；Rhino→Blender 端到端實機測試在主鏈串接完成後集中進行。

## 文件與語言

- 維護、架構、設定、重構與進度文件一律使用繁體中文。
- 對外英文 README／使用指南是發布翻譯，可保留英文；功能事實改變時必須與繁中版本同步。
- 模組完整責任、流程、schema、副作用與 upstream／fork 邊界寫入 `wip/docs/` 六份正式文件，程式只保留必要說明。
- 新增或修改的 docstring、區塊註解與行內註解使用繁體中文；API、識別字、Blender／Rhino 名稱與第三方授權文字維持原文。

## AI 作業流程

**開發節奏：能做就做、需確認再停**（與 R2O 相同）。在已決契約與 `開發任務與路徑.md` 範圍內直接推進；僅在改已決 ED／ECO、凍結使用者可見名稱／檔名、破壞性操作、本機正式 runtime 安裝、或明顯契約衝突時停下來問使用者。細節見該檔「執行規則」。

1. 確認 repo、branch、origin、upstream 與乾淨工作樹；只用 fast-forward pull。
2. 讀取上述六份文件，從 `重構進度.md` 確認目前階段與限制。
3. 建立短期工作分支，一批只處理一個範圍；功能碼須兩端同批。
4. 每段完成後做自動／contract 測試；主鏈串接後使用隔離 Rhino、Blender profile 與測試 `.3dm` 做端到端驗證。
5. 同步更新六份正式文件中受影響者。
6. 檢查 diff、授權、binary、秘密與產物後提交、推送短期分支。

使用者不負責操作 Git 或自行推導技術步驟；AI 應直接完成安全、可逆的操作，並以簡短繁體中文回報結果。
