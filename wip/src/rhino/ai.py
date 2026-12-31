# -*- coding: utf-8 -*-
"""R2B 給 AI 用的入口。不開視窗：缺答案時不寫入，改回傳問題與選項。

使用方式寫在 `AI_GUIDE_TW.md`／`AI_GUIDE.md`，也可用 guide() 取得全文。
人用的指令（RBModels 等）不經過這裡。
"""
from __future__ import annotations

import contextlib
from pathlib import Path
from typing import List, Optional

from foundation import ai_core
from foundation.ai_core import Command, NeedsInput, question
from foundation.health import file_stamp
from foundation.light_payload import DEFAULT_LIGHT_LAYER
from foundation.paths import (
    camera_path,
    config_root_for_document,
    latest_objects_path,
    light_path,
    model_path,
)
from foundation.result import Result
from foundation.user_assets import documents_product_dir, find_templates, installed_version

PRODUCT = "LoopFlow R2B"
GUIDE_FOLDER = "ai"
HELP_TOPICS = {"overview": "USER_GUIDE", "commands": "COMMANDS", "toolbox": "TOOLBOX"}
_SRC = Path(__file__).resolve().parents[1]


# ── 指令 ────────────────────────────────────────────────────────────


def _kinds() -> dict:
    """答案用的類別名稱 → (預設勾選, 內部類別)。與 RBModels 視窗同一份清單。"""
    from rhino.commands.models import _TYPE_ROWS

    names = ("point", "curve", "surface", "mesh", "subd", "extrusion", "block", "other")
    return {name: (row[1], row[2]) for name, row in zip(names, _TYPE_ROWS)}


def _layer_options(exclude_token: str) -> List[dict]:
    """有物件的圖層（含子圖層的數量），上層在前。"""
    from rhino.platform.collect import layer_path_is_excluded
    from rhino.platform.live import open_session

    session = open_session()
    paths = [p for p in session.layer_paths() if not layer_path_is_excluded(p, exclude_token)]
    own = {path: len(session.objects_on_layer(path)) for path in paths}
    options = []
    for path in sorted(paths, key=lambda item: (item.count("::"), item)):
        total = sum(n for p, n in own.items() if p == path or p.startswith(path + "::"))
        if total:
            options.append({"value": path, "objects": total})
    return options


def _models(layer=None, exclude_token=None, kinds=None) -> Result:
    from foundation.paths import require_saved_document_path
    from rhino.commands import models
    from rhino.platform.live import open_session

    session = open_session()
    saved = require_saved_document_path(session.document_path())
    if not saved.ok:
        return saved
    token = models.DEFAULT_LAYER_EXCLUDE_TOKEN if exclude_token is None else str(exclude_token)
    if not layer or not session.has_layer(str(layer)):
        raise NeedsInput(
            question(
                "layer",
                "Which layer should be exported? Its sublayers are included."
                if not layer
                else "There is no layer named '{}'. Which layer should be exported?".format(layer),
                _layer_options(token),
                models._sticky().get(models._STICKY_LAST_LAYER),
            )
        )
    table = _kinds()
    chosen = [name for name, row in table.items() if row[0]] if kinds is None else kinds
    chosen = [chosen] if isinstance(chosen, str) else list(chosen)
    if not chosen or any(name not in table for name in chosen):
        raise NeedsInput(
            question(
                "kinds",
                "Which object kinds should be exported?",
                [{"value": name, "default": row[0]} for name, row in table.items()],
            )
        )
    include = set().union(*(table[name][1] for name in chosen))
    exclude = set().union(*(row[1] for name, row in table.items() if name not in chosen))
    return models.publish_models_once(
        layer=str(layer),
        include_kinds=include,
        exclude_kinds=exclude,
        exclude_token=token,
        interactive=False,
    )


def _objects(objects=None) -> Result:
    from rhino.commands.objects import _selected_ids, publish_objects_once

    ids = _selected_ids() if objects is None else objects
    ids = [ids] if isinstance(ids, str) else [str(item) for item in ids]
    if not ids:
        raise NeedsInput(
            question("objects", "Nothing is selected. Which object IDs should be exported?")
        )
    missing = [item for item in ids if not _exists(item)]
    if missing:
        return Result.fail("Object not found: {}".format(", ".join(missing[:10])))
    return publish_objects_once(ids)


def _exists(object_id: str) -> bool:
    import rhinoscriptsyntax as rs  # type: ignore

    try:
        return bool(rs.IsObject(object_id))
    except Exception:
        return False


def _switch(auto, turn_on, turn_off, subject: str) -> Result:
    if not isinstance(auto, bool):
        raise NeedsInput(
            question(
                "auto",
                "Start or stop sending the {} automatically?".format(subject),
                [{"value": True, "label": "start"}, {"value": False, "label": "stop"}],
            )
        )
    return turn_on() if auto else turn_off()


def _camera(auto=None) -> Result:
    from rhino.commands.camera import camera_auto_off, camera_auto_on

    return _switch(auto, camera_auto_on, camera_auto_off, "camera")


def _camera_push() -> Result:
    import scriptcontext as sc  # type: ignore

    from rhino.commands.camera import capture_active_camera, publish_camera_once

    captured = capture_active_camera(sc.doc)
    return publish_camera_once(captured.data) if captured.ok else captured


def _light(auto=None) -> Result:
    from rhino.commands.light import light_auto_off, light_auto_on

    return _switch(auto, light_auto_on, light_auto_off, "light positions")


def _light_push() -> Result:
    from rhino.commands.light import publish_light_once

    return publish_light_once()


COMMANDS = (
    Command(
        "RBModels",
        "Export the main model from one layer. In Blender, run Sync Models or Update Models.",
        _models,
        {
            "layer": "Full layer path. Sublayers are included.",
            "exclude_token": "Layers whose path contains this text are skipped. Default: //",
            "kinds": "List of point, curve, surface, mesh, subd, extrusion, block, other. "
            "Default: all except point and curve.",
        },
    ),
    Command(
        "RBObjects",
        "Export selected objects to a new 3dm. In Blender, run Import Objects.",
        _objects,
        {"objects": "List of object IDs. Default: the current selection."},
    ),
    Command("RBCameraPush", "Send the active view once.", _camera_push),
    Command(
        "RBCamera",
        "Start or stop sending the active view while it changes.",
        _camera,
        {"auto": "True starts, False stops."},
    ),
    Command("RBLightPush", "Send the light points once.", _light_push),
    Command(
        "RBLight",
        "Start or stop sending light points while they change.",
        _light,
        {"auto": "True starts, False stops."},
    ),
)


# ── 對外入口 ────────────────────────────────────────────────────────


@contextlib.contextmanager
def _document(doc):
    """讓內部的 scriptcontext 指到這份文件，結束後還原。"""
    import scriptcontext as sc  # type: ignore

    previous = sc.doc
    if doc is not None:
        sc.doc = doc
    try:
        yield sc.doc
    finally:
        sc.doc = previous


def prepare() -> None:
    """把說明與外掛放到「文件」資料夾。不開資料夾；失敗不影響操作。"""
    try:
        from foundation.user_assets import sync_user_assets

        sync_user_assets(src_root=_SRC, open_folder=False)
    except Exception:
        pass


def run(command: str, doc=None, **given) -> dict:
    """執行一個指令。doc 傳入目前文件；其餘具名參數是答案。"""
    with _document(doc):
        return ai_core.execute(COMMANDS, command, given)


def commands() -> dict:
    """指令、用途與可接受的答案。"""
    return ai_core.describe(COMMANDS)


def status(doc=None) -> dict:
    """只讀：版本、文件、交換檔時間、圖層與需要處理的事。"""
    with _document(doc) as current:
        return _status(current)


def _status(doc) -> dict:
    import Rhino  # type: ignore

    from rhino.commands.camera import camera_is_auto_on
    from rhino.commands.light import collect_light_points, light_is_auto_on
    from rhino.commands.objects import _selected_ids
    from rhino.platform.collect import DEFAULT_LAYER_EXCLUDE_TOKEN

    path = str(getattr(doc, "Path", None) or "")
    lights = collect_light_points()
    report = {
        "product": PRODUCT,
        "version": installed_version(_SRC),
        "rhino": str(Rhino.RhinoApp.Version),
        "document": path,
        "unsaved_changes": bool(doc.Modified),
        "units": str(doc.ModelUnitSystem),
        "layers": _layer_options(DEFAULT_LAYER_EXCLUDE_TOKEN)[: ai_core.MAX_ITEMS],
        "selected_objects": len(_selected_ids()),
        "light_layer": DEFAULT_LIGHT_LAYER,
        "light_points": len(lights.data) if lights.ok else 0,
        "camera_auto": camera_is_auto_on(),
        "light_auto": light_is_auto_on(),
        "documents_folder": str(documents_product_dir()),
        "issues": [],
    }
    if not path:
        report["issues"].append("Save the Rhino file first. Nothing can be exported yet.")
        return report
    root = config_root_for_document(path)
    latest = latest_objects_path(root)
    report["work_folder"] = str(Path(path).parent)
    report["config_root"] = str(root)
    report["files"] = {
        "models": _file(model_path(root)),
        "objects": _file(latest) if latest else None,
        "camera": _file(camera_path(root)),
        "light": _file(light_path(root)),
    }
    return report


def _file(path) -> Optional[dict]:
    return {"path": str(path), "updated": file_stamp(path)} if Path(path).is_file() else None


def guide(topic: Optional[str] = None, language: str = "zh-TW") -> str:
    """說明全文。不給 topic 是 AI 操作說明；topic 見 HELP_TOPICS。"""
    if topic is None:
        stem = "AI_GUIDE"
        names = ai_core.language_names("AI_GUIDE_TW.md", "AI_GUIDE.md", language)
    elif topic in HELP_TOPICS:
        stem = HELP_TOPICS[topic]
        names = ai_core.language_names(stem + "_zh-TW.md", stem + ".md", language)
    else:
        return "Unknown topic '{}'. Available: {}".format(topic, ", ".join(HELP_TOPICS))
    templates = find_templates(_SRC)
    folders = [templates, templates / "help"] if templates else []
    # 開發時直接讀 repo
    folders += [_SRC.parent / "docs" / GUIDE_FOLDER, _SRC.parent.parent / "docs"]
    path = ai_core.find_guide(names, folders)
    return path.read_text(encoding="utf-8") if path else "Guide not found: {}".format(stem)


# ── AI 用命令列執行指令時 ───────────────────────────────────────────


def called_by_ai() -> bool:
    """MCP 的 run_command 會先打開命令列擷取；人按按鈕或打指令時不會開。"""
    try:
        import Rhino  # type: ignore

        return Rhino.RhinoApp.CommandWindowCaptureEnabled is True
    except Exception:
        return False


def command_line_notice(command: str) -> str:
    """指令會開視窗，AI 無法回答；改給取得說明的程式碼。"""
    return (
        "{0} was not run. It opens windows that an AI cannot answer.\n"
        "Run this Python 3 code in Rhino to read the instructions, then use ai.run:\n\n"
        "import runpy\n"
        "ai = runpy.run_path({1!r})[\"ai\"]\n"
        "print(ai.guide())  # English: ai.guide(language=\"en\")"
    ).format(command, str(_SRC / "rhino" / "ai_connect.py"))
