# LoopFlow R2B: instructions for AI

For an AI helping a user. You only need this file and an installed R2B, not the source code. With access to Rhino and Blender you can operate R2B directly. Without it, use sections 5 to 9 to answer questions and tell the user which button to press.

R2B sends models, the camera and light positions **one way**, from Rhino to Blender. The two programs are not connected directly. They share exchange files in `_LoopFlow_Config\loopflow_R2B\` next to the .3dm: Rhino writes, Blender reads. Every update therefore takes two steps: send in Rhino, then apply in Blender.

## 1. Ask the user first

1. Which .3dm and which .blend? Originals or copies? Use copies the first time.
2. What should be updated: the model, selected objects, the view, or light positions?
3. Should files be saved afterwards?

Skip what the user has already said. Without consent, do not save, delete or overwrite the user's files.

## 2. Working in Rhino

Run this in Rhino's Python 3. Include it every time. It keeps working after updates:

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

| Function | Purpose |
|---|---|
| `ai.status(doc)` | Read-only. Version, file, layers, selection count, exchange file times, `issues` |
| `ai.run("Command", doc, answer=value)` | Runs a command |
| `ai.commands()` | Commands and accepted answers |
| `ai.guide(language="en")` | This guide |
| `ai.guide("overview", "en")`, `"commands"`, `"toolbox"` | The user documentation |

| Command | Purpose | Answers |
|---|---|---|
| `RBModels` | Export one layer, with sublayers, as the main model | `layer` full layer path; `exclude_token` layers whose path contains this text are skipped, default `//`; `kinds` list of object kinds, by default without `point` and `curve` |
| `RBObjects` | Export objects to a separate 3dm | `objects` list of object IDs, default is the current selection |
| `RBCameraPush` | Send the current view once | none |
| `RBCamera` | Keep sending the view | `auto`: `True` starts, `False` stops |
| `RBLightPush` | Send the light points once | none |
| `RBLight` | Keep sending the light points | `auto`: `True` starts, `False` stops |

Example: `show(ai.run("RBModels", doc, layer="Model"))`

**Do not run `RB…` commands on the Rhino command line** (for example `RunScript` or `run_command`). They are for people: `run_command` does not run them and only returns how to get this guide; `RunScript` opens windows that wait for clicks, and MCP stops responding. If the user asks you to run `RBOpen` to get the guide, you have already read it, so do not run it again.

### Reading the reply

| `status` | Meaning | What to do |
|---|---|---|
| `ok` | Done | Continue in Blender |
| `needs_input` | An answer is missing. **Nothing was written** | Read `questions`: `message` is the question, `options` the choices, `suggested` the previous choice. Ask the user unless the answer is obvious, then run again with it |
| `blocked` | A condition is not met. Nothing was written | Follow `message`, for example save the file first |
| `failed` | An error occurred. The current exchange file is unchanged | Stop and tell the user the `message` |

R2B does not change Rhino objects and never saves for the user.

## 3. Working in Blender

Use Blender's Python. This `ai` belongs to the Blender add-on and is not the Rhino `ai` from section 2:

```python
import bpy
from r2b_sync import ai          # with only ToolBox installed: from r2b_toolbox import ai
bpy.context.scene.r2b_sync_folder = r"D:\Project"   # the folder of the .3dm, work_folder in the Rhino status
result = ai.run("update_models")
print(result)
```

`ai.status()` only reads the current file and sync state, `ai.commands()` lists every feature and its answers, and `ai.guide(language="en")` is this guide.

**Do not call `bpy.ops.loopflow_…` directly.** Those are for people clicking buttons. If you call one directly, it does not run and you only get this guide.

| Panel button | How to run | Purpose |
|---|---|---|
| Sync Models | `ai.run("import_models")` | Import or update the main model and **reset materials of the same name** |
| Update Models | `ai.run("update_models")` | Update the main model and **keep adjusted materials of the same name** |
| Import Objects | `ai.run("import_objects", filepath=path)` | Add a file from `RBObjects`. The path is in the reply's `data` |
| Camera Push Once | `ai.run("camera_push")` | Apply the view once |
| Camera Auto On / Off | `ai.run("camera_auto_on")` / `ai.run("camera_auto_off")` | Keep applying the view |
| Sync Lights | `ai.run("sync_lights")` | Apply the light points once |
| Light Auto On / Off | `ai.run("light_auto_on")` / `ai.run("light_auto_off")` | Keep applying the light points |

- Read `status` in the reply: `ok` means done, `failed` means not done and `message` gives the reason.
- If `r2b_sync` cannot be imported, the add-on is not installed or enabled in this Blender. See "Installing the add-ons" below.
- The camera is applied to the 3D viewport, not to a Camera object.
- Sync or Update? Use Sync the first time and Update after that. Do not use Sync once materials have been adjusted.

### Installing the add-ons

`r2b_sync.zip` in `Documents\LoopFlow\Rhino to Blender Sync` installs the sync add-on and ToolBox together. `r2b_toolbox.zip` contains only ToolBox.

- Each Blender version needs its own installation. If there are several, ask the user which one they use and install it inside that one. Blender 5.2.1 or later is required.
- By the user: Edit → Preferences → Add-ons → Install from Disk, choose `r2b_sync.zip`, then enable **Rhino to Blender Sync** and **R2B ToolBox**.
- By you: get the user's consent, then run this. It installs into the Blender you are connected to.

```python
import bpy, os
if bpy.app.version < (5, 2, 1): raise RuntimeError("Needs Blender 5.2.1 or later")
path = os.path.expanduser(r"~\Documents\LoopFlow\Rhino to Blender Sync\r2b_sync.zip")
bpy.ops.preferences.addon_install(filepath=path, overwrite=True)
for name in ("r2b_sync", "r2b_toolbox"): bpy.ops.preferences.addon_enable(module=name)
```

Install again after R2B is updated. When replacing an older version, ask the user to save and restart Blender so the new version takes full effect.

### ToolBox

ToolBox exports Blender collections as USDZ for Octane or other software. If `r2b_toolbox` cannot be imported, it is not installed.

```python
import bpy
from r2b_toolbox import ai
folder = r"D:\Project\USD"
for col in bpy.context.scene.collection.children:          # top-level collections only
    col.loopflow_toolbox_export_scene_selected = col.name in {"Seat", "Table"}
print(ai.run("export_selected_scene_usd", directory=folder))
```

| Export | Feature name and checkbox property | Position |
|---|---|---|
| Export as Scene | `export_selected_scene_usd`, `loopflow_toolbox_export_scene_selected` | Kept as in Blender |
| Export as Objects | `export_selected_usd`, `loopflow_toolbox_export_selected` | **Each** object without a parent moves to the origin |

- Each checked collection becomes one `CollectionName.usdz`. Positions in Blender are restored afterwards.
- For a component made of several parts, model it at the origin and use Export as Scene. Export as Objects would stack the parts, unless they share one parent.
- Names keep letters, digits and underscores. Everything else becomes `_`.
- The file is named after the collection. If the reference was updated before the detailed model was created, `R2B` already has a collection of that name, so Blender names the new one `Stool.001` and the file no longer matches. Use `collection.rename("Stool", mode="ALWAYS")` to give the name to the detailed model. Later updates of the reference will not change it.
- Build the detailed model at the origin. The origin matches the insertion point of the Rhino block, or the point itself. Axes are the same as in Rhino. Match the direction of the block definition before rotation, not the rotated references in the scene. Measure sizes from the block definition in Rhino and convert them to meters.
- If Octane is using the file, the new one is kept as `Name_waiting.usdz`. Run `R2O_Update_Model.lua` from LoopFlow R2O in Octane to switch.
- Material inputs in Octane follow the Blender material names. Keep the names when you update a detailed model and its connections stay.
- Check file times in the folder afterwards to confirm what was exported.

## 4. Common workflows

**First setup**: save the Rhino file → check that `issues` in `ai.status` is empty → set `r2b_sync_folder` in Blender.

**Update the model**: Rhino `RBModels` → Blender Update Models. Use Sync Models the first time.

**Add a few objects**: select them in Rhino → `RBObjects` → Blender Import Objects with `filepath` from the reply's `data`.

**Match the view**: switch Rhino to a perspective view → `RBCameraPush` → Blender Camera Push Once.

**Match lights**:
1. In Rhino, create sublayers of `R2B_LT_Points` named after each kind of light, such as `R2B_LT_Points::Down_Light`, and put Points on them. Points directly on `R2B_LT_Points` are not sent.
2. In Blender, put a light of the same name in a `Lighting` collection. A fixture model goes in `Lighting Fixtures` under the same name.
3. Rhino `RBLightPush` → Blender Sync Lights.

**All three programs** (needs [LoopFlow R2O](https://github.com/ChihyuTsai-Oli/LoopFlow_Rhino-to-Octane-Sync)):
- Change a detailed model: edit in Blender → export with ToolBox → run `R2O_Update_Model.lua` in Octane if the file is in use.
- Add a kind of component: simple model on a sublayer of `R2O` in Rhino → send it to Blender as reference (see below) → build the detailed model → export with ToolBox → send points from Rhino with R2O → apply the points in Octane and connect the USD.
- How to send the simple model: `RBModels` sends one layer at a time and replaces the previous main model in Blender. If Blender already has a main model, send the simple model with `RBObjects` and add it with Import Objects, so both stay. Use `RBModels layer="R2O"` only when you need just the components.

## 5. Concepts

| Question | Explanation |
|---|---|
| Why one way | Rhino is the source of the model. Changes in Blender never return to Rhino, so change shapes in Rhino |
| The `R2B` collection | Sync and Update both **delete and rebuild it completely**. Edits inside it are lost on the next update. Keep your own work in other collections |
| Sync and Update | Geometry is handled the same way. Only materials differ: Sync resets materials of the same name, Update keeps them. Adjust the existing material. If you assign a different material to an object in `R2B`, the assignment is lost because the object is rebuilt |
| Where materials come from | Rhino layers, named `Parent::Layer`. Renaming a Rhino layer creates a new material in Blender that has to be adjusted again |
| Why save first | Exchange files live next to the .3dm, so an unsaved file has no place for them. Saving once is enough. The current model on screen is exported |
| Work Folder | How Blender finds the exchange files. It is the folder of the .3dm, not `_LoopFlow_Config` |
| Blocks | Repeated blocks become copies that share one mesh in Blender |
| `RBModels` and `RBObjects` | The first is the main model, updated repeatedly and replaced each time. The second adds objects once, creates a new file each time and has no materials |
| Layers with `//` in the path | Not exported by default. Use them for drafts or reference geometry |
| Lights sync position only | Brightness, color and shape are set on the Blender light and are not overwritten |
| Old model files | Each export keeps the previous file in `models` with a date and time in its name. The user may delete them |

## 6. When users work themselves

- Rhino: the **LoopFlow R2B** toolbar, or type `RBModels` and so on. `RBOpen` shows status and folders.
- Blender: press `N` in the 3D viewport → **LoopFlow** tab. **Box Projection** for textures is in the same tab of the Shader Editor: select the PBR images once and the nodes are connected. No UVs needed.

## 7. Common problems

| Situation | Cause and fix |
|---|---|
| Nothing changes in Blender | Check `files.models.updated` in `ai.status`. Unchanged time: Rhino has not sent it. Changed time: check the Work Folder |
| Parts of the model are missing | Not under the chosen layer, `//` in the layer path, or the kind is not included (points and curves are off by default) |
| Adjusted materials turned gray | Sync Models was used. Undo cannot restore them. If Blender has not been saved, reopen the file without saving. Use Update Models from now on |
| Names end in `.001` | Blender does not allow duplicate names. A `.001` on references inside `R2B` is harmless. Collections to be exported need the exact name; see ToolBox in section 3 |
| A light does not appear | The Rhino sublayer and the Blender light have different names, or the point is on the parent layer |
| Sending lights is blocked | No points on sublayers of `R2B_LT_Points`. This protects the Blender lights from being removed by mistake |
| The model in Octane is not updated | If the folder has a `_waiting.usdz` file, run `R2O_Update_Model.lua` in Octane |

## 8. Rules

- Read the reply before reporting success. After updating a model, check in Blender that the objects changed.
- Do not delete or rename files in `_LoopFlow_Config`, and do not write exchange files yourself.
- Do not edit the contents of the `R2B` collection.
- If `RBCamera` or `RBLight` is still sending, ask the user whether to stop it before you finish.
- If this guide does not cover something, say you are not sure. Do not guess.

## 9. When the user asks how something works

The user may ask about a feature, a concept, or what to watch out for, or ask you to teach them. Read the matching manual before you answer:

- `ai.guide("overview", "en")`: the whole workflow and where files are
- `ai.guide("commands", "en")`: what each command and Blender panel button does
- `ai.guide("toolbox", "en")`: exporting, renaming, grouping, and material isolation in R2B ToolBox

`ai.guide` reads them in both Rhino and Blender.

When you answer:

- Start with these manuals and this guide. They match the version the user has installed. Without access to either program, answer from this guide only.
- If that is not enough, you may look at R2B on GitHub: <https://github.com/ChihyuTsai-Oli/LoopFlow_Rhino-to-Blender-Sync>. The website describes the latest version, so if it differs from the installed manuals, follow the manuals, and tell the user when an answer comes from the website.
- If nothing covers it, or you cannot go online, say you are not sure. Do not guess. Point the user to <https://github.com/ChihyuTsai-Oli/LoopFlow_Rhino-to-Blender-Sync/discussions> for questions, or <https://github.com/ChihyuTsai-Oli/LoopFlow_Rhino-to-Blender-Sync/issues> if it looks like a bug. Do not post for them.
- Describe steps for people with toolbar buttons, panel buttons, or command names. Do not tell the user to run `ai.run`.
- Do not modify files when the user is only asking. You may use `ai.status(doc)` to look at the current project and use it as the example.

If the user wants to learn the whole workflow, first ask what they want to do and how far they have got. Then teach one step at a time: why it is needed and what they will see afterward. Check that each step is done before moving on. For hands-on practice, confirm it is a copy as in section 1, and let the user choose whether to do it themselves or have you do it.
