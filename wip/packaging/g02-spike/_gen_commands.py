# -*- coding: utf-8 -*-
"""Generate yak command wrappers with embedded package locate (not imported at runtime)."""
from __future__ import annotations

from pathlib import Path

HERE = Path(__file__).resolve().parent
COMMANDS = HERE / "commands"

PLUGIN_ID = "860a0589-cda5-46a6-97ef-d538db8e0db3"
PLUGIN_NAME = "LoopFlow R2B"
YAK_NAME = "loopflow-rhino-to-blender-sync"
MARKER = '("rhino", "entrypoints", "RBModels.py")'

PREFIX = r'''#! python 3
# -*- coding: utf-8 -*-
"""Yak 指令 %(cmd)s。開發入口仍是 entrypoints/%(cmd)s.py。"""
from __future__ import annotations

import os
import sys
import traceback
from pathlib import Path

PLUGIN_ID = "%(plugin_id)s"
PLUGIN_NAME = "%(plugin_name)s"
YAK_NAME = "%(yak_name)s"
MARKER = %(marker)s
_CMD = "%(cmd)s"
_started = False


def _has_src(root):
    try:
        return (root / "foundation").is_dir() and root.joinpath(*MARKER).is_file()
    except Exception:
        return False


def _from_package_dir(package_dir):
    if package_dir is None:
        return None
    try:
        package_dir = Path(str(package_dir))
        if not package_dir.is_dir():
            return None
        package_dir = package_dir.resolve()
    except Exception:
        return None
    candidates = [package_dir / "src", package_dir / "lib", package_dir]
    libs = package_dir / "libs"
    try:
        if libs.is_dir():
            for child in libs.iterdir():
                candidates.append(child / "src")
                candidates.append(child)
    except Exception:
        pass
    for candidate in candidates:
        if _has_src(candidate):
            return candidate
    return None


def _from_rhp(rhp):
    if not rhp:
        return None
    try:
        path = Path(str(rhp))
        if path.is_file():
            return _from_package_dir(path.resolve().parent)
        return _from_package_dir(path)
    except Exception:
        return None


def _from_script(script_file):
    raw = str(script_file)
    if raw.startswith("file:"):
        from urllib.parse import unquote

        raw = unquote(raw.replace("file:///", "").replace("file://", ""))
        if os.name == "nt":
            raw = raw.replace("/", os.sep)
    try:
        here = Path(raw)
        if not here.is_file():
            here = Path(str(script_file))
    except Exception:
        return None
    for parent in here.parents:
        # 略過 RhinoCode 快取；否則會抓到舊版 .rhinocode/libs
        if any(part.lower() == ".rhinocode" for part in parent.parts):
            continue
        found = _from_package_dir(parent)
        if found:
            return found
    return None


def _version_key(name):
    parts = []
    for bit in name.split("."):
        try:
            parts.append((0, int(bit)))
        except ValueError:
            parts.append((1, bit))
    return parts


def _rhino_major():
    try:
        import Rhino

        return int(Rhino.RhinoApp.Version.Major)
    except Exception:
        return 0


def _package_folders(preferred_major):
    ordered = []
    try:
        major = int(preferred_major or 0)
    except (TypeError, ValueError):
        major = 0
    if major >= 8:
        ordered.append("{}.0".format(major))
    for extra in ("9.0", "8.0"):
        if extra not in ordered:
            ordered.append(extra)
    return ordered


def _newest_in_folder(roots):
    found = []
    for root in roots:
        try:
            if not root.is_dir():
                continue
            for version_dir in root.iterdir():
                if not version_dir.is_dir():
                    continue
                hit = _from_package_dir(version_dir)
                if hit:
                    found.append((version_dir.name, hit))
        except Exception:
            continue
    if not found:
        return None
    found.sort(key=lambda item: _version_key(item[0]))
    return found[-1][1]


def _from_yak_install():
    bases = []
    for key in ("APPDATA", "LOCALAPPDATA"):
        base = str(os.environ.get(key) or "").strip()
        if base:
            bases.append(Path(base) / "McNeel" / "Rhinoceros" / "packages")
    for folder in _package_folders(_rhino_major()):
        roots = [base / folder / YAK_NAME for base in bases]
        hit = _newest_in_folder(roots)
        if hit:
            return hit
    return None


def _plugin_rhps():
    paths = []
    try:
        import Rhino
        from System import Guid
    except Exception:
        return paths
    try:
        paths.append(Rhino.PlugIns.PlugIn.PathFromId(Guid(PLUGIN_ID)))
    except Exception:
        pass
    try:
        paths.append(Rhino.PlugIns.PlugIn.PathFromName(PLUGIN_NAME))
    except Exception:
        pass
    return paths


def _product_src():
    # Package Manager 安裝路徑優先，避免 .rhinocode/libs 舊快取
    hit = _from_yak_install()
    if hit:
        return hit
    hit = _from_script(__file__)
    if hit:
        return hit
    for rhp in _plugin_rhps():
        hit = _from_rhp(rhp)
        if hit:
            return hit
    raise RuntimeError("Cannot find {} package src.".format(YAK_NAME))


def _prepare_src():
    src = str(_product_src())
    doomed = [
        name
        for name in list(sys.modules)
        if name == "rhino"
        or name.startswith("rhino.")
        or name == "foundation"
        or name.startswith("foundation.")
    ]
    for name in doomed:
        del sys.modules[name]
    while src in sys.path:
        sys.path.remove(src)
    sys.path.insert(0, src)
    return src


def _run():
    global _started
    try:
        src = Path(_prepare_src())
        from rhino.ai import called_by_ai, command_line_notice

        if called_by_ai():
            print(command_line_notice(_CMD))
            return
        from foundation.user_assets import find_templates, sync_user_assets

        templates = find_templates(src)
        if templates is None or not any(templates.glob("*.zip")):
            import rhinoscriptsyntax as rs  # type: ignore

            rs.MessageBox(
                "Could not copy LoopFlow files to Documents\\LoopFlow\\Rhino to Blender Sync.\n\n"
                "Use the Package Manager toolbar (! _RBOpen / ! _RBModels / …), "
                "not a Script Editor or Git button.\n"
                "Confirm the package is installed, quit Rhino fully, and reopen.",
                title=_CMD,
            )
        else:
            sync_user_assets(src_root=src)
        if _started:
            return
        _started = True
%(body)s
    except Exception:
        err = traceback.format_exc()
        print(err)
        try:
            import Rhino  # type: ignore
            import rhinoscriptsyntax as rs  # type: ignore

            if Rhino.RhinoApp.CommandWindowCaptureEnabled:
                return  # AI 執行：錯誤已印出，開視窗會讓它停住

            rs.MessageBox(err[-1500:], title=_CMD)
        except Exception:
            pass


def RunCommand(is_interactive):
    _run()


_run()
'''

BODIES = {
    "RBModels": """        import rhinoscriptsyntax as rs  # type: ignore

        from rhino.commands.models import publish_models_once

        result = publish_models_once(interactive=True)
        msg = "{} [{}] {}".format(_CMD, result.status, result.message)
        print(msg)
        if result.ok:
            rs.MessageBox("Models export succeeded\\n\\n{}".format(result.message), title=_CMD)
        elif result.status in ("blocked", "fail"):
            rs.MessageBox(result.message, title=_CMD)""",
    "RBObjects": """        import rhinoscriptsyntax as rs  # type: ignore

        from rhino.commands.objects import publish_objects_once

        result = publish_objects_once()
        msg = "{} [{}] {}".format(_CMD, result.status, result.message)
        print(msg)
        if result.ok:
            rs.MessageBox("Objects export succeeded\\n\\n{}".format(result.message), title=_CMD)
        elif result.status in ("blocked", "fail"):
            rs.MessageBox(result.message, title=_CMD)""",
    "RBCamera": """        import rhinoscriptsyntax as rs  # type: ignore

        from rhino.commands.camera import camera_toggle_auto

        result = camera_toggle_auto()
        msg = "{} [{}] {}".format(_CMD, result.status, result.message)
        print(msg)
        if not result.ok and result.status == "blocked":
            rs.MessageBox(result.message)""",
    "RBCameraPush": """        import rhinoscriptsyntax as rs  # type: ignore

        from rhino.commands.camera import publish_camera_once

        result = publish_camera_once()
        msg = "{} [{}] {}".format(_CMD, result.status, result.message)
        print(msg)
        if not result.ok and result.status == "blocked":
            rs.MessageBox(result.message)""",
    "RBLight": """        import rhinoscriptsyntax as rs  # type: ignore

        from rhino.commands.light import light_toggle_auto

        result = light_toggle_auto()
        msg = "{} [{}] {}".format(_CMD, result.status, result.message)
        print(msg)
        if not result.ok and result.status == "blocked":
            rs.MessageBox(result.message)""",
    "RBLightPush": """        import rhinoscriptsyntax as rs  # type: ignore

        from rhino.commands.light import publish_light_once

        result = publish_light_once()
        msg = "{} [{}] {}".format(_CMD, result.status, result.message)
        print(msg)
        if not result.ok and result.status in ("blocked", "fail"):
            rs.MessageBox(result.message)""",
    "RBOpen": """        from rhino.commands.open import run_open

        result = run_open()
        print("{} [{}]".format(_CMD, result.status))
        if result.message:
            print(result.message)""",
}


def main():
    for cmd, body in BODIES.items():
        text = PREFIX % {
            "cmd": cmd,
            "plugin_id": PLUGIN_ID,
            "plugin_name": PLUGIN_NAME,
            "yak_name": YAK_NAME,
            "marker": MARKER,
            "body": body,
        }
        path = COMMANDS / "{}.py".format(cmd)
        path.write_text(text, encoding="utf-8", newline="\n")
        print(path)


if __name__ == "__main__":
    main()
