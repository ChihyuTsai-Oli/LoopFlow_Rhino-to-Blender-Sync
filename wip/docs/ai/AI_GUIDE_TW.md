# LoopFlow R2B：給 AI 的操作說明

這份說明給協助使用者的 AI 閱讀。只需要這份檔案與已安裝的 R2B，不需要原始碼。能連到 Rhino、Blender 時可以直接操作；不能連線時，用第 5～9 節回答問題並教使用者按哪個按鈕。

R2B 把 Rhino 的模型、相機與燈光位置**單向**送到 Blender。兩邊不直接連線，靠 .3dm 旁邊 `_LoopFlow_Config\loopflow_R2B\` 裡的交換檔溝通：Rhino 寫入，Blender 讀取。所以每次都是兩步，先在 Rhino 送出，再到 Blender 套用。

## 1. 開始前先問使用者

1. 要操作哪一份 .3dm、哪一份 .blend？是正本還是副本？第一次請用副本。
2. 這次要更新什麼：模型、選取的物件、視角，還是燈光位置？
3. 做完要不要存檔？

已經說清楚的不必再問。沒有得到同意，不存檔、不刪除、不覆蓋使用者的檔案。

## 2. 在 Rhino 操作

在 Rhino 的 Python 3 執行。每次都帶上這一段，換版本後不用修改：

```python
import json, os, runpy
import Rhino
doc = globals().get("__rhino_doc__") or Rhino.RhinoDoc.ActiveDoc
root = os.path.join(os.environ["APPDATA"], "McNeel", "Rhinoceros", "packages",
                    "{}.0".format(Rhino.RhinoApp.ExeVersion), "loopflow-rhino-to-blender-sync")
with open(os.path.join(root, "manifest.txt"), encoding="utf-8-sig") as f:
    version = f.read().strip()
ai = runpy.run_path(os.path.join(root, version, "lib", "rhino", "ai_connect.py"))["ai"]

def show(value):
    print(json.dumps(value, ensure_ascii=False, indent=1))

show(ai.status(doc))
```

| 函式 | 用途 |
|---|---|
| `ai.status(doc)` | 只讀。版本、檔案、圖層、選取數量、交換檔更新時間、`issues` |
| `ai.run("指令", doc, 答案=值)` | 執行指令 |
| `ai.commands()` | 指令與可用的答案 |
| `ai.guide()` | 這份說明 |
| `ai.guide("overview")`、`"commands"`、`"toolbox"` | 給使用者看的說明，可加 `language="en"` |

| 指令 | 用途 | 答案 |
|---|---|---|
| `RBModels` | 匯出一個圖層（含子圖層）成主模型 | `layer` 圖層完整路徑；`exclude_token` 路徑含此文字的圖層不匯出，預設 `//`；`kinds` 物件類別清單，預設不含 `point`、`curve` |
| `RBObjects` | 把物件匯出成一份獨立的 3dm | `objects` 物件 ID 清單，預設用目前選取 |
| `RBCameraPush` | 送出目前視角一次 | 無 |
| `RBCamera` | 持續送出視角 | `auto`：`True` 開始，`False` 停止 |
| `RBLightPush` | 送出燈光點位一次 | 無 |
| `RBLight` | 持續送出燈光點位 | `auto`：`True` 開始，`False` 停止 |

例：`show(ai.run("RBModels", doc, layer="Model"))`

**不要用 Rhino 命令列執行 `RB…` 指令**（例如 `RunScript`、`run_command`）。那是給人用的：`run_command` 不會執行，只會回傳怎麼取得這份說明；`RunScript` 會開視窗等人點選，MCP 會停住。使用者請你用 `RBOpen` 取得說明時，你已經讀到這份，不必再執行。

### 讀懂回傳

| `status` | 意思 | 要做的事 |
|---|---|---|
| `ok` | 完成 | 接著到 Blender 套用 |
| `needs_input` | 缺答案，**什麼都沒寫入** | 看 `questions`：`message` 是問題，`options` 是選項，`suggested` 是上次的選擇。答案不明顯時問使用者，再帶著答案執行一次 |
| `blocked` | 條件不符，沒有寫入 | 照 `message` 處理，例如先存檔 |
| `failed` | 發生錯誤，正式的交換檔維持原樣 | 停下，把 `message` 告訴使用者 |

R2B 不會改 Rhino 的物件，也不會替使用者存檔。

## 3. 在 Blender 操作

用 Blender 的 Python 執行。這裡的 `ai` 是 Blender 外掛裡的，和第 2 節 Rhino 的 `ai` 不同：

```python
import bpy
from r2b_sync import ai          # 只裝 ToolBox 時改成 from r2b_toolbox import ai
bpy.context.scene.r2b_sync_folder = r"D:\專案資料夾"   # .3dm 所在的資料夾，也就是 Rhino 端 status 的 work_folder
result = ai.run("update_models")
print(result)
```

`ai.status()` 只讀目前的檔案與同步狀態，`ai.commands()` 列出全部功能與參數，`ai.guide()` 是這份說明。

**不要直接呼叫 `bpy.ops.loopflow_…`。** 那是給人按按鈕用的；你直接呼叫時不會執行，只會印出這份說明。

| 面板按鈕 | 執行方式 | 用途 |
|---|---|---|
| Sync Models | `ai.run("import_models")` | 匯入或更新主模型，**同名材質重設為基本材質** |
| Update Models | `ai.run("update_models")` | 更新主模型，**保留已調整的同名材質** |
| Import Objects | `ai.run("import_objects", filepath=路徑)` | 加入 `RBObjects` 匯出的檔案，路徑在回傳的 `data` |
| Camera Push Once | `ai.run("camera_push")` | 套用視角一次 |
| Camera Auto On／Off | `ai.run("camera_auto_on")`／`ai.run("camera_auto_off")` | 持續套用視角 |
| Sync Lights | `ai.run("sync_lights")` | 套用燈光點位一次 |
| Light Auto On／Off | `ai.run("light_auto_on")`／`ai.run("light_auto_off")` | 持續套用燈光點位 |

- 看回傳的 `status`：`ok` 是完成；`failed` 是沒有完成，原因在 `message`。
- 找不到 `r2b_sync`＝這個 Blender 還沒安裝或啟用外掛，見下方「安裝外掛」。
- 相機套用在 3D 視窗，不會改場景裡的 Camera 物件。
- 不確定要用 Sync 還是 Update 時：第一次匯入用 Sync，之後用 Update。材質已經調過就不要用 Sync。

### 安裝外掛

「文件\LoopFlow\Rhino to Blender Sync」的 `r2b_sync.zip` 一次裝好同步外掛與 ToolBox；`r2b_toolbox.zip` 只有 ToolBox，供單獨安裝。

- 每個 Blender 版本要各裝一次。電腦上有多個 Blender 時，先問使用者用哪一個，並在那一個裡面安裝。需要 5.2.1 以上。
- 使用者自己裝：Edit → Preferences → Add-ons → Install from Disk，選 `r2b_sync.zip`，再啟用 **Rhino to Blender Sync** 與 **R2B ToolBox**。
- 由你代裝：先得到使用者同意，再執行下面這段。它會裝進目前連線的這個 Blender。

```python
import bpy, os
if bpy.app.version < (5, 2, 1): raise RuntimeError("Needs Blender 5.2.1 or later")
path = os.path.expanduser(r"~\Documents\LoopFlow\Rhino to Blender Sync\r2b_sync.zip")
bpy.ops.preferences.addon_install(filepath=path, overwrite=True)
for name in ("r2b_sync", "r2b_toolbox"): bpy.ops.preferences.addon_enable(module=name)
```

R2B 更新後要重裝一次。取代舊版時，請使用者存檔並重開 Blender，新版才會完整生效。

### ToolBox

ToolBox 把 Blender 的 Collection 匯出成 USDZ 給 Octane 或其他軟體。找不到 `r2b_toolbox` 就是沒安裝。

```python
import bpy
from r2b_toolbox import ai
folder = r"D:\專案資料夾\USD"
for col in bpy.context.scene.collection.children:          # 只能匯出最上層的 Collection
    col.loopflow_toolbox_export_scene_selected = col.name in {"Seat", "Table"}
print(ai.run("export_selected_scene_usd", directory=folder))
```

| 匯出方式 | 功能名稱與勾選屬性 | 位置 |
|---|---|---|
| Export as Scene | `export_selected_scene_usd`、`loopflow_toolbox_export_scene_selected` | 保留在 Blender 的位置 |
| Export as Objects | `export_selected_usd`、`loopflow_toolbox_export_selected` | 沒有父物件的**每個**物件各自移到原點 |

- 每個勾選的 Collection 輸出一份 `Collection名稱.usdz`，匯出後 Blender 裡的位置會還原。
- 一個構件由多個零件組成時，在原點建模並用 Export as Scene。用 Export as Objects 會讓零件疊在一起，除非先把零件掛到同一個父物件。
- 名稱只留英文、數字與底線，其他字元變成 `_`。
- 檔名就是 Collection 名稱。先更新過參照再建高模時，`R2B` 裡已經有同名的 Collection，Blender 會把新的改成 `Stool.001`，檔名就對不上。用 `collection.rename("Stool", mode="ALWAYS")` 把名稱讓給高模，之後更新參照也不會再改變。
- 高模放在原點製作。原點對應 Rhino 裡 Block 的插入點，或點的位置。方向與 Rhino 的 X、Y、Z 相同，高模的方向要和 Block 定義本身一致（還沒旋轉時的樣子），不是照場景裡已旋轉的參照。尺寸從 Rhino 的 Block 定義量，換算成公尺。
- Octane 正在使用同一份檔案時，新檔會存成 `名稱_waiting.usdz`。到 Octane 執行 LoopFlow R2O 的 `R2O_Update_Model.lua` 就會換上。
- Octane 的材質接口跟 Blender 的材質名稱走。更新高模時保持材質名稱不變，接線才會保留。
- 執行後看資料夾裡的檔案時間，確認匯出了哪些檔案。

## 4. 常見流程

**第一次設定**：Rhino 存檔 → `ai.status` 確認 `issues` 是空的 → Blender 設定 `r2b_sync_folder`。

**更新模型**：Rhino `RBModels` → Blender Update Models。第一次用 Sync Models。

**加入幾個物件**：Rhino 選取物件 → `RBObjects` → Blender Import Objects，`filepath` 用回傳的 `data`。

**對齊視角**：Rhino 切到透視視角 → `RBCameraPush` → Blender Camera Push Once。

**對齊燈光**：
1. Rhino 在 `R2B_LT_Points` 底下建子圖層，名稱是燈的種類，例如 `R2B_LT_Points::Down_Light`，把 Point 放在子圖層。直接放在 `R2B_LT_Points` 的點不會送出。
2. Blender 在 `Lighting` Collection 放一盞同名的燈；有燈具模型就放在 `Lighting Fixtures`，也用同名。
3. Rhino `RBLightPush` → Blender Sync Lights。

**三個軟體一起用**（需要 [LoopFlow R2O](https://github.com/ChihyuTsai-Oli/LoopFlow_Rhino-to-Octane-Sync)）：
- 改一個高模：Blender 修改 → ToolBox 匯出 → Octane 執行 `R2O_Update_Model.lua`（檔案正在使用時）。
- 新增一種構件：Rhino 在 `R2O` 底下建子圖層並放低模 → 送到 Blender 當參照（見下方）→ 建高模 → ToolBox 匯出 → Rhino 用 R2O 送出點位 → Octane 套用點位並接上 USD。
- 低模怎麼送：`RBModels` 每次只送一個圖層，並取代 Blender 裡上一次的主模型。Blender 已經有主模型時，用 `RBObjects` 送低模，再用 Import Objects 加入，兩邊都會保留。只需要構件時，才用 `RBModels layer="R2O"`。

## 5. 觀念

| 問題 | 說明 |
|---|---|
| 為什麼是單向 | Rhino 是模型的來源。Blender 的修改不會回到 Rhino，形狀要改就回 Rhino 改 |
| `R2B` Collection | Sync 與 Update 都會**整個刪掉重建**。直接改裡面的物件，下次更新就不見。自己做的內容放在其他 Collection |
| Sync 與 Update | 幾何的處理完全相同，差別只在材質：Sync 重設同名材質，Update 保留。要調整的是原本那個材質；另外指定別的材質給 `R2B` 裡的物件，更新後物件重建，指定就會不見 |
| 材質從哪裡來 | 依 Rhino 圖層建立，名稱是「父圖層::圖層」。改了 Rhino 圖層名稱，Blender 就會出現新材質，要重新調整 |
| 為什麼要先存檔 | 交換檔放在 .3dm 旁邊，沒存檔就沒有位置可放。只需要存過一次，匯出的是目前畫面上的模型 |
| Work Folder | Blender 靠它找到交換檔。設成 .3dm 所在的資料夾，不是 `_LoopFlow_Config` |
| Block | 重複的 Block 在 Blender 是共用網格的複製品，不會重複佔用 |
| `RBModels` 與 `RBObjects` | 前者是會反覆更新的主模型，每次取代上一份；後者是一次性加入，每次多一份，不帶材質 |
| 路徑有 `//` 的圖層 | 預設不匯出，用來放草稿或參考線 |
| 燈光只同步位置 | 亮度、顏色與形狀在 Blender 的燈上調整，不會被覆蓋 |
| 舊模型檔 | 每次匯出會把上一份改名留在 `models`，檔名有日期時間。不需要時可由使用者自行刪除 |

## 6. 使用者自己操作時

- Rhino：**LoopFlow R2B** 工具列，或輸入 `RBModels` 等指令。`RBOpen` 查看狀態與資料夾。
- Blender：3D 視窗按 `N` → **LoopFlow** 分頁。貼圖用的 **Box Projection** 在 Shader Editor 的同名分頁：一次選好 PBR 貼圖就會接好節點，不需要 UV。

## 7. 常見問題

| 情況 | 原因與處理 |
|---|---|
| Blender 更新後沒變化 | 看 `ai.status` 的 `files.models.updated`。時間沒變＝Rhino 沒有送出；有變＝檢查 Work Folder |
| 模型少了東西 | 不在選的圖層底下、圖層路徑含 `//`，或類別沒選（點與曲線預設不匯出） |
| 調好的材質變回灰色 | 用了 Sync Models，不能用復原救回。Blender 還沒存檔的話，不存檔重新開啟就會回到之前。之後改用 Update Models |
| 名稱多了 `.001` | Blender 不允許同名。`R2B` 裡的參照多出 `.001` 不影響使用；要匯出的 Collection 必須用正確名稱，改法見第 3 節 ToolBox |
| 燈沒有出現 | Rhino 子圖層名稱與 Blender 的燈不同名，或點放在上層圖層 |
| 點位送出被擋下 | `R2B_LT_Points` 子圖層裡沒有點。這是保護，避免誤刪 Blender 的燈 |
| Octane 裡的模型沒更新 | 資料夾裡有 `_waiting.usdz` 時，在 Octane 執行 `R2O_Update_Model.lua` |

## 8. 規則

- 先讀回傳，再說完成。更新模型後，到 Blender 確認物件確實改變。
- 不要刪除或改名 `_LoopFlow_Config` 裡的檔案，也不要自己寫交換檔。
- 不要改 `R2B` Collection 裡的內容。
- 開著 `RBCamera` 或 `RBLight` 持續送出時，結束前問使用者要不要停止。
- 遇到這份說明沒寫的行為，直接說不確定，不要猜。

## 9. 使用者問怎麼用時

使用者可以直接問功能、觀念、注意事項，或請你教他。先讀對應的使用說明再回答：

- `ai.guide("overview")`：完整流程與檔案位置
- `ai.guide("commands")`：每個指令與 Blender 面板按鈕的用途
- `ai.guide("toolbox")`：R2B ToolBox 的匯出、命名、群組與材質獨立功能

在 Rhino 或 Blender 都可以用 `ai.guide` 讀到。

回答時：

- 先根據這些說明與本說明回答，它們和使用者安裝的版本一致。兩個軟體都連不到時，只用本說明回答。
- 還不夠時，可以上網查 R2B 的 GitHub：<https://github.com/ChihyuTsai-Oli/LoopFlow_Rhino-to-Blender-Sync>。網站寫的是最新版，和隨附說明不同時以隨附說明為準，並告訴使用者答案來自網站。
- 都沒寫到，或你不能上網，就說不確定，不要猜。請使用者到 <https://github.com/ChihyuTsai-Oli/LoopFlow_Rhino-to-Blender-Sync/discussions> 提問；像是錯誤的，到 <https://github.com/ChihyuTsai-Oli/LoopFlow_Rhino-to-Blender-Sync/issues> 回報。不要替他張貼。
- 給人的步驟用工具列、按鈕或指令名稱說明，不要叫使用者執行 `ai.run`。
- 只問問題時不修改檔案。可以用 `ai.status(doc)` 看目前的專案，用他自己的檔案舉例。

使用者想學整個流程時：先問他想做什麼、做到哪裡，再一次教一個步驟，說明為什麼要做、做完會看到什麼。每一步確認他完成後再往下教。要實際操作時，照第 1 節先確認是副本，並讓使用者選擇自己做或由你做。
