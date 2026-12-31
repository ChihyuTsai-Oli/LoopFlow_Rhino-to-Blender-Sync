[繁體中文版](./README_zh-TW.md)

An open-source workflow automation tool developed by [**蔡智聿 (Chihyu Tsai)**](https://intro.chihyu-tsai.com).

---

# LoopFlow｜Rhino to Blender Sync

Push Rhino models, cameras, and light points one way into Blender. You stay in control of every step; LoopFlow only writes what you ask for.

Rhino installs as a single `.yak`. A formal product command copies the Blender Sync zip to `Documents\LoopFlow\Rhino to Blender Sync`.

[Explore the design concept and use cases on ATLAS](https://chihyu-tsai.com/loopflow/r2b/).

## Features

- **Model sync** — Export a clean 3dm from the working Rhino file. Blender can rebuild geometry and keep materials you already tuned.
- **Selected objects** — Export the current selection as a separate untextured 3dm and add it to the scene like an FBX.
- **Camera sync** — Mirror the active Rhino viewport to Blender.
- **Light alignment** — Rhino Points on the lighting layers align lights and fixtures you prepared in Blender.
- **Box Projection** — Load PBR maps in the Shader Editor with world or object space. No UVs.

Each channel is independent. You do not have to run them in a fixed order.

Full command notes: [LoopFlow R2B Navigation](./docs/README.md).

## Quick start

Install **loopflow Rhino to Blender Sync** through `PackageManager` in Rhino 9, restart Rhino, and run `RBOpen` once. In Blender, use **Edit → Preferences → Add-ons → Install from Disk** to install `r2b_sync.zip` from Documents\LoopFlow\Rhino to Blender Sync, then enable **Rhino to Blender Sync** and **R2B ToolBox**.

If you have several Blender versions, install it inside the one you use (5.2.1 or later), once per version. After updating R2B, install this zip again in Blender and restart Blender.

You can also download the latest `.yak` from [Releases](https://github.com/ChihyuTsai-Oli/LoopFlow_Rhino-to-Blender-Sync/releases/latest) and install from file.

[Overview](./docs/USER_GUIDE.md) · [Commands](./docs/COMMANDS.md) · [Tutorials](https://www.youtube.com/playlist?list=PLiJmu8T_uzJJTnDl6HLSOFZ3DimkI9bV8)

## Using AI

Give `Documents\LoopFlow\Rhino to Blender Sync\AI_GUIDE.md` to your AI and ask about features and concepts. An AI connected to Rhino and Blender through MCP can also send the model, camera and light positions for you. If something is missing, it asks you first. Use a copy of the project the first time.

After installation, click any toolbar button once and the guide appears.

## System requirements

- **Rhino 9** (Windows). Rhino 8 can install the same package but is no longer tested; report problems in Issues. `rh8_0` in the filename is the package tag; Rhino 9 installs this file too.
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

- [LoopFlow｜Semi-automated Design](https://github.com/ChihyuTsai-Oli/LoopFlow)
- [LoopFlow｜Rhino to Octane Sync](https://github.com/ChihyuTsai-Oli/LoopFlow_Rhino-to-Octane-Sync)
- [LoopFlow｜Rhino to MEP Sync](https://github.com/ChihyuTsai-Oli/LoopFlow_Rhino-to-MEP-Sync)
- [LoopFlow｜R2X Toolbar](https://github.com/ChihyuTsai-Oli/LoopFlow_R2X)
- [R2B ToolBox](./docs/TOOLBOX.md) (Blender tools for export and organizing, installed with R2B)

## License and credits

Released under the [MIT License](./LICENSE). See [CREDITS](./CREDITS.md).
