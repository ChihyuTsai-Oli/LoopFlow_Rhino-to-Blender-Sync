[繁體中文版](./README_zh-TW.md)

An open-source workflow automation tool developed by **蔡智聿 (Chihyu Tsai)**. [https://intro.chihyu-tsai.com](https://intro.chihyu-tsai.com)

---

# LoopFlow｜Rhino to Blender Sync

Push Rhino models, cameras, and light points one way into Blender. You stay in control of every step; LoopFlow only writes what you ask for.

Rhino installs as a single `.yak`. A formal product command copies the Blender Sync zip to `Documents\LoopFlow\Rhino to Blender Sync`.

## Features

- **Model sync** — Export a clean 3dm from the working Rhino file. Blender can rebuild geometry and keep materials you already tuned.
- **Selected objects** — Export the current selection as a separate untextured 3dm and add it to the scene like an FBX.
- **Camera sync** — Mirror the active Rhino viewport to Blender.
- **Light alignment** — Rhino Points on the lighting layers align lights and fixtures you prepared in Blender.
- **Box Projection** — Load PBR maps in the Shader Editor with world or object space. No UVs.

Each channel is independent. You do not have to run them in a fixed order.

Full command notes: [documentation](./docs/README.md).

## Quick start

- [Tutorial playlist](https://www.youtube.com/playlist?list=PLiJmu8T_uzJJTnDl6HLSOFZ3DimkI9bV8) (not every video is updated yet)

### Installation

**Rhino**

1. Open Rhino 8 or Rhino 9 and run `PackageManager`.
2. Search for **`loopflow Rhino to Blender Sync`** and install.
3. Or download `loopflow-rhino-to-blender-sync-3.1.3-rh8_0-win.yak` from [Releases](https://github.com/ChihyuTsai-Oli/LoopFlow_Rhino-to-Blender-Sync/releases) and install from file.
4. **Quit Rhino completely and reopen it.**
5. Use the **LoopFlow R2B** tab. If it does not appear: **Tools → Options → Plug-ins**, enable **LoopFlow R2B**. If it still does not show, type `RBOpen` once.

Any formal command (toolbar or `RBOpen`) copies the Blender zip to `Documents\LoopFlow\Rhino to Blender Sync`. If that default folder is missing (for example you moved it), the command copies it again. After you install a new version, that command empties this product folder and copies the official files from the package. The same version does nothing while the folder is still there.

**Blender**

Use **Edit → Preferences → Add-ons → Install from Disk** (legacy Add-ons). Do not use Get Extensions.

1. Remove or disable any leftover **import_3dm**, **LoopFlow Rhino to Blender Sync**, or **Rhino to Blender Sync**.
2. **Quit Blender completely.** If Portable Blender lives on Dropbox, pause Dropbox first.
3. Delete leftover folders if they exist (old names and the new ones):
   - `portable\extensions\user_default\loopflow_r2b_sync`
   - `portable\extensions\user_default\loopflow_r2b_sync@`
   - `portable\scripts\addons\loopflow_r2b_sync`
   - `portable\scripts\addons\loopflow_toolbox`
   - `portable\extensions\user_default\r2b_sync`
   - `portable\extensions\user_default\r2b_sync@`
   - `portable\scripts\addons\r2b_sync`
   - `portable\scripts\addons\r2b_toolbox`
4. Run any Rhino product command so the zip is copied to `Documents\LoopFlow\Rhino to Blender Sync`. Use that new zip, not an old one.
5. In Blender, open **Add-ons** (not Get Extensions) and **Install from Disk**. Pick the **zip** only.
6. Enable **Rhino to Blender Sync**. N-panel tab **LoopFlow**, bar **Rhino to Blender Sync**.
7. You do not need a separate Import Rhinoceros 3D add-on.

If Windows says the file is in use: quit Blender, pause Dropbox, delete the leftover folders, and install again.

## Basic workflow

1. Save the `.3dm` (unpublished files cannot publish).
2. Run `RBOpen` to check the config folder and last-good times.
3. For models, run `RBModels` (with materials) or `RBObjects` (selection, no materials). Another `RBModels` export keeps the previous file beside it as `R2B_YYMMDD_HHMMSS.3dm`. Blender still reads `R2B.3dm`. Times are in `r2b_models.log`.
4. For camera or lights, turn auto-sync on, or push once.
5. In Blender, point Work Folder at the same folder as the `.3dm`, then Sync / Update / Import.

Every step is started by you. If one channel fails, rerun that channel. You do not have to rebuild the whole scene.

## System requirements

- **Rhino 8 and Rhino 9** (Windows). Both install the same package. `rh8_0` in the filename is the package tag; Rhino 9 installs this file too.
- **Blender 5.2.1** (development target)

This page supports Windows only. For macOS, see the [Mac version by Ruslan F](https://github.com/guzel-hairdressers/LoopFlow-Mac-Port).

Rhino dialogs and the Blender panel are English. This page is English; a Traditional Chinese edition is linked above.

## What changed from older versions

Do not mix old toolbars, packages, or the Blender add-on in the same project.

## Support

- [Discussions](https://github.com/ChihyuTsai-Oli/LoopFlow_Rhino-to-Blender-Sync/discussions): ask questions and share your experience
- [Issues](https://github.com/ChihyuTsai-Oli/LoopFlow_Rhino-to-Blender-Sync/issues): report bugs or suggest improvements
- [Changelog](./CHANGELOG.md): review released changes

LoopFlow is a solo project by an architect and interior designer. AI assists with code and documentation; workflow, design decisions, and production checks stay with the author.

Response times vary with project workload.

## Related projects

- [LoopFlow｜Half-automatic 2D/3D Sync](https://github.com/ChihyuTsai-Oli/LoopFlow)
- [LoopFlow｜Rhino to Octane Sync](https://github.com/ChihyuTsai-Oli/LoopFlow_Rhino-to-Octane-Sync)
- [LoopFlow｜Rhino to MEP Sync](https://github.com/ChihyuTsai-Oli/LoopFlow_Rhino-to-MEP-Sync)
- [LoopFlow｜R2X Toolbar](https://github.com/ChihyuTsai-Oli/LoopFlow_R2X)
- [R2B ToolBox](./docs/TOOLBOX.md) (optional Blender tools; docs and download on that page)

## License and credits

Released under the [MIT License](./LICENSE). See [CREDITS](./CREDITS.md).
