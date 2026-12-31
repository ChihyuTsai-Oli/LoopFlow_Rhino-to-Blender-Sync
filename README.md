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

## Working with AI

Starting with 3.2.0, an AI can run R2B features in Rhino 9 through MCP and answer questions. When it is also connected to Blender, it can update the model, camera, and light positions there for you.

- **Operating**: when information is missing, the AI asks you first. It does not open windows or decide for you
- **Questions and lessons**: ask how a feature works or what to watch out for, or have the AI teach you step by step with your own file

To get started:

1. In Rhino 9, install McNeel's `Rhino-MCP-Platform` from `PackageManager`, then follow the [official instructions](https://mcneel.github.io/RhinoAI/) to connect your AI. To let the AI operate Blender, connect the MCP of Blender to the same AI as well.
2. Open a copy of your project the first time, and run `MCPStart` in Rhino.
3. Give the AI the prompt below.

**In every new AI conversation, first have the AI run any R2B command, or any Blender panel feature.** Connecting through MCP does not give the AI the guide. Running one does. The feature itself does not run and your files are not touched. Once the AI has the guide, ask your questions or have it work for you. Your own work is not affected.

> Use MCP to run `RBOpen` in the Rhino I have open, get the LoopFlow R2B guide for AI, and follow it. Start by telling me the current project status. Do not change anything.

If the AI is only connected to Blender, replace "run `RBOpen` in the Rhino I have open" with "run `bpy.ops.loopflow_r2b_dev.open_health()` in Blender". With only ToolBox installed, use the prompt in the [ToolBox guide](./docs/TOOLBOX.md#working-with-ai) instead.

If your AI cannot connect at all, give it `Documents\LoopFlow\Rhino to Blender Sync\AI_GUIDE.md` and you can still ask about features. If the file is missing, click any toolbar button once and it appears.

You can then say:

- "Update the `Model` layer in Blender and keep the materials I adjusted."
- "What is the difference between Sync Models and Update Models?"
- "I changed the model in Rhino. Why is Blender still the same?"
- "I am new to R2B. Teach me, starting with sending my first model."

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
