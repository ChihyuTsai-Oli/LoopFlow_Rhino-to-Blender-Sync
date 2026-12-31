# -*- coding: utf-8 -*-
"""給 AI 用的入口。`r2b_sync` 與 `r2b_toolbox` 各有一份相同的檔案（ToolBox 可以單獨安裝），測試會核對。

AI 經 MCP 直接呼叫任何 LoopFlow operator 時不執行，改為印出操作說明；照說明改用 run() 才執行。
人按面板按鈕、選單或自己寫的腳本不受影響。
"""
from __future__ import annotations

import functools
import sys
from pathlib import Path

import bpy

OPERATOR_MODULES = ("loopflow_r2b_dev", "loopflow_toolbox")
HELP_TOPICS = {"overview": "USER_GUIDE", "commands": "COMMANDS", "toolbox": "TOOLBOX"}
_PACKAGE = __package__ or "r2b_sync"
_HERE = Path(__file__).resolve().parent


def called_by_ai() -> bool:
    """由內往外看呼叫來源：先遇到 run() 就放行，遇到 MCP 外掛就是 AI 直接呼叫。"""
    frame = sys._getframe(1)
    while frame is not None:
        if frame.f_code.co_name == "_loopflow_ai_call":
            return False
        owner = type(frame.f_locals.get("self")).__name__
        source = "{} {} {}".format(
            frame.f_globals.get("__name__"), Path(frame.f_code.co_filename).name, owner
        )
        if "mcp" in source.lower():
            return True
        frame = frame.f_back
    return False


def guide(topic=None, language="zh-TW") -> str:
    """說明全文。不給 topic 是 AI 操作說明；topic 見 HELP_TOPICS。"""
    if topic is not None and topic not in HELP_TOPICS:
        return "Unknown topic '{}'. Available: {}".format(topic, ", ".join(HELP_TOPICS))
    stem, tail = ("AI_GUIDE", "_TW.md") if topic is None else (HELP_TOPICS[topic], "_zh-TW.md")
    folders = [_HERE / "ai_docs"]
    if len(_HERE.parents) > 3:  # 開發時直接讀 repo
        folders += [_HERE.parents[2] / "docs" / "ai", _HERE.parents[3] / "docs"]
    english = str(language).lower().startswith("en")
    for name in (stem + ".md", stem + tail) if english else (stem + tail, stem + ".md"):
        for folder in folders:
            if (folder / name).is_file():
                return (folder / name).read_text(encoding="utf-8")
    return "Guide not found: {}".format(stem)


def _notice(command: str) -> str:
    return (
        "{0} was not run and nothing was changed. An AI called it directly through MCP. "
        "Read the LoopFlow guide first: from {1} import ai; print(ai.guide()). "
        'Then use ai.run("{0}", ...).'
    ).format(command, _PACKAGE)


def _stop(operator):
    command = type(operator).bl_idname
    if "_OT_" in command:  # 註冊後 Blender 會改寫成 LOOPFLOW_R2B_DEV_OT_update_models
        command = command.lower().replace("_ot_", ".")
    print(guide() + '\n\n(English: ai.guide(language="en"))\n\n' + _notice(command))
    operator.report({"ERROR"}, _notice(command))
    return {"CANCELLED"}


def _guard_method(cls, name):
    original = getattr(cls, name)
    if name == "execute":

        @functools.wraps(original)
        def method(self, context):
            return _stop(self) if called_by_ai() else original(self, context)

    else:

        @functools.wraps(original)
        def method(self, context, event):
            return _stop(self) if called_by_ai() else original(self, context, event)

    setattr(cls, name, method)


def _has(cls, name) -> bool:
    """由外掛或 ImportHelper 之類的混入類別定義；不算 Blender 自己的 Operator。"""
    return any(name in base.__dict__ for base in cls.__mro__ if base.__module__ != "bpy_types")


def _guard_poll(cls):
    original = cls.poll

    def poll(_cls, context):
        # 條件不符時 AI 只會看到 Blender 的錯誤；先放行，讓 execute 交出說明
        return True if called_by_ai() else original(context)

    cls.poll = classmethod(poll)


def guard(classes) -> None:
    """註冊前呼叫。每個 operator 都加上判斷，之後新增的也一樣。"""
    for cls in classes:
        if not issubclass(cls, bpy.types.Operator) or cls.__dict__.get("_loopflow_guarded"):
            continue
        for name in ("execute", "invoke"):
            if _has(cls, name):
                _guard_method(cls, name)
        if _has(cls, "poll"):
            _guard_poll(cls)
        cls._loopflow_guarded = True


def _operators() -> dict:
    return {
        "{}.{}".format(module, name): getattr(getattr(bpy.ops, module), name)
        for module in OPERATOR_MODULES
        for name in dir(getattr(bpy.ops, module))
        if name != "stub"
    }


def commands() -> dict:
    """可執行的功能、面板上的名稱與可用的參數。"""
    report = {}
    for name, operator in _operators().items():
        rna = operator.get_rna_type()
        report[name] = {
            "label": rna.name,
            "answers": [p.identifier for p in rna.properties if p.identifier != "rna_type"],
        }
    return report


def _loopflow_ai_call(operator, answers):
    return operator(**answers)


def run(command: str, **answers) -> dict:
    """執行一個功能，例如 run("update_models")。名稱可以省略前面的模組。"""
    found = [
        (name, operator)
        for name, operator in _operators().items()
        if command in (name, name.split(".")[1])
    ]
    if not found:
        return {
            "command": command,
            "ok": False,
            "status": "failed",
            "message": "Unknown command. Available: {}".format(", ".join(_operators())),
        }
    name, operator = found[0]
    try:
        outcome = _loopflow_ai_call(operator, answers)
    except (RuntimeError, TypeError) as exc:
        return {"command": name, "ok": False, "status": "failed", "message": str(exc).strip()}
    done = "FINISHED" in outcome
    return {"command": name, "ok": done, "status": "ok" if done else "cancelled", "message": ""}


def status() -> dict:
    """只讀目前的 Blender 檔案與同步狀態。"""
    scene = bpy.context.scene
    folder = bpy.path.abspath(getattr(scene, "r2b_sync_folder", "") or "")
    report = {
        "blender": bpy.app.version_string,
        "document": bpy.data.filepath,
        "unsaved_changes": bool(bpy.data.is_dirty),
        "work_folder": folder,
        "collections": [item.name for item in scene.collection.children],
        "commands": sorted(_operators()),
    }
    if folder:
        try:
            from r2b_sync import health_sync

            report["sync_files"] = health_sync.health_report_for_work_folder(folder)
        except ImportError:
            pass
    return report
