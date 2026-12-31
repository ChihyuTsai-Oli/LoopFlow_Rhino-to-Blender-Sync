# -*- coding: utf-8 -*-
"""AI 入口：不開視窗、缺答案不寫入，說明檔與程式一致。"""
from __future__ import annotations

import sys
import unittest
from pathlib import Path

WIP = Path(__file__).resolve().parents[1]
SRC = WIP / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from foundation.ai_core import Command, NeedsInput, execute, question
from foundation.result import Result
from rhino import ai

GUIDES = [WIP / "docs" / "ai" / name for name in ("AI_GUIDE_TW.md", "AI_GUIDE.md")]


def _need(layer=None):
    if not layer:
        raise NeedsInput(question("layer", "Which layer?", ["A", "B"], suggested="B"))
    return Result.success("done " + layer, data="x.3dm")


def _boom():
    raise ValueError("bad")


CASES = (
    Command("RBNeed", "", _need, {"layer": ""}),
    Command("RBBlock", "", lambda: Result.blocked("Save first")),
    Command("RBBoom", "", _boom),
)


class ExecuteTests(unittest.TestCase):
    def test_missing_answer_returns_question(self):
        reply = execute(CASES, "RBNeed", {})
        self.assertEqual((reply["ok"], reply["status"]), (False, "needs_input"))
        self.assertEqual(
            reply["questions"],
            [{"answer": "layer", "message": "Which layer?", "options": ["A", "B"], "suggested": "B"}],
        )

    def test_success_ignores_case_and_returns_data(self):
        reply = execute(CASES, "rbneed", {"layer": "A"})
        self.assertEqual((reply["ok"], reply["status"], reply["data"]), (True, "ok", "x.3dm"))

    def test_unknown_names_run_nothing(self):
        self.assertIn("RBNeed", execute(CASES, "RBNope", {})["message"])
        reply = execute(CASES, "RBNeed", {"layr": "A"})
        self.assertEqual(reply["status"], "failed")
        self.assertIn("Nothing was run", reply["message"])

    def test_blocked_and_errors_never_raise(self):
        self.assertEqual(execute(CASES, "RBBlock", {})["status"], "blocked")
        self.assertEqual(execute(CASES, "RBBoom", {})["status"], "failed")


class GuideTests(unittest.TestCase):
    def test_guides_list_every_command_and_answer(self):
        for path in GUIDES:
            text = path.read_text(encoding="utf-8")
            for name, item in ai.commands().items():
                self.assertIn("| `{}` |".format(name), text, path.name)
                for answer in item["answers"]:
                    self.assertIn("`{}`".format(answer), text, path.name)

    def test_guides_have_matching_structure(self):
        shapes = []
        for path in GUIDES:
            lines = path.read_text(encoding="utf-8").splitlines()
            shapes.append(
                (
                    [line.split(" ")[0] for line in lines if line.startswith("#")],
                    sum(line.startswith("|") for line in lines),
                )
            )
        self.assertEqual(shapes[0], shapes[1])

    def test_guides_name_real_blender_operators(self):
        import re

        code = "".join(
            path.read_text(encoding="utf-8") for path in (SRC / "blender").rglob("*.py")
        )
        for path in GUIDES:
            text = path.read_text(encoding="utf-8")
            for name in set(re.findall(r"loopflow_(?:r2b_dev|toolbox)\.\w+", text)):
                self.assertIn('"{}"'.format(name), code, path.name)
            for name in set(re.findall(r'ai\.run\("([a-z_]+)"', text)):
                self.assertRegex(code, r'bl_idname = "loopflow_(r2b_dev|toolbox)\.{}"'.format(name))
            for name in set(re.findall(r"loopflow_toolbox_export\w+", text)):
                self.assertIn('"{}"'.format(name), code, path.name)

    def test_blender_operators_hand_the_guide_to_ai_first(self):
        """每個註冊 operator 的地方都要先加判斷；兩個外掛的 ai.py 相同，說明一起打包。"""
        blender = SRC / "blender"
        copies = [(blender / name / "ai.py").read_text(encoding="utf-8") for name in ("r2b_sync", "r2b_toolbox")]
        self.assertEqual(copies[0], copies[1])
        checked = 0
        for path in blender.rglob("*.py"):
            text = path.read_text(encoding="utf-8")
            if "for cls in _CLASSES:\n        bpy.utils.register_class(cls)" in text:
                self.assertIn("    ai.guard(_CLASSES)\n    for cls in _CLASSES:\n", text, str(path))
                checked += 1
        self.assertEqual(checked, 4)
        for script in ("packaging/g02-spike/build.ps1", "tools/pack_toolbox.ps1"):
            self.assertIn('"ai_docs"', (WIP / script).read_text(encoding="utf-8"))

    def test_guide_tells_ai_how_to_answer_questions(self):
        """使用者可以直接問 AI：說明要列出每個主題，README 要有取得說明的提示句。"""
        for path, heading in zip(GUIDES, ("## 9. 使用者問怎麼用時", "## 9. When the user asks")):
            text = path.read_text(encoding="utf-8")
            section = text[text.index(heading):]
            for topic in ai.HELP_TOPICS:
                self.assertIn('ai.guide("{}"'.format(topic), section)
            for page in ("discussions", "issues"):
                self.assertIn("LoopFlow_Rhino-to-Blender-Sync/" + page, section)
        for name in ("README_zh-TW.md", "README.md"):
            self.assertIn("`RBOpen`", (WIP.parent / name).read_text(encoding="utf-8").split("MCPStart")[1])

    def test_guide_topics_and_language(self):
        self.assertTrue(ai.guide().startswith("# LoopFlow R2B：給 AI"))
        self.assertTrue(ai.guide(language="en").startswith("# LoopFlow R2B: instructions"))
        for topic in ai.HELP_TOPICS:
            self.assertNotEqual(ai.guide(topic), ai.guide(topic, "en"))
            self.assertNotIn("not found", ai.guide(topic))
        self.assertIn("overview", ai.guide("nope"))


class CommandLineTests(unittest.TestCase):
    def test_guide_connects_to_the_lib_folder_the_build_ships(self):
        """Rhino 執行過指令才會解開 libs，所以說明不能依賴它。"""
        build = (WIP / "packaging" / "g02-spike" / "build.ps1").read_text(encoding="utf-8")
        self.assertIn('Join-Path $Stage "lib"', build)
        for name in ("AI_GUIDE_TW.md", "AI_GUIDE.md"):
            guide = (WIP / "docs" / "ai" / name).read_text(encoding="utf-8")
            self.assertIn('version, "lib", "rhino", "ai_connect.py"', guide)
            self.assertNotIn('"libs"', guide)

    def test_packaged_commands_open_no_error_window_for_ai(self):
        for path in sorted((WIP / "packaging" / "g02-spike" / "commands").glob("*.py")):
            text = path.read_text(encoding="utf-8")
            handler = text[text.index("err = traceback.format_exc()"):]
            self.assertLess(
                handler.index("CommandWindowCaptureEnabled"), handler.index("MessageBox"), path.name
            )

    def test_every_packaged_command_stops_for_ai_before_running(self):
        folder = WIP / "packaging" / "g02-spike" / "commands"
        files = sorted(folder.glob("RB*.py"))
        self.assertTrue(files)
        for path in files:
            text = path.read_text(encoding="utf-8")
            self.assertLess(text.index("if called_by_ai()"), text.index("sync_user_assets(src_root"))

    def test_people_are_not_stopped_outside_rhino(self):
        self.assertFalse(ai.called_by_ai())

    def test_notice_contains_runnable_code(self):
        notice = ai.command_line_notice("RBModels")
        code = notice.split("\n\n", 1)[1]
        compile(code, "notice", "exec")
        self.assertIn("ai_connect.py", code)


class TwoProductsTests(unittest.TestCase):
    """R2B 與 R2O 的模組同名；同一段程式交替呼叫時，各自要用自己的模組。"""

    def test_products_can_be_called_in_turn(self):
        import runpy
        import shutil
        import sys
        import tempfile

        def own_modules():
            return {
                name: module
                for name, module in sys.modules.items()
                if name.split(".")[0] in ("rhino", "foundation")
            }

        saved_modules, saved_path = own_modules(), list(sys.path)
        source = WIP / "src" / "rhino"
        with tempfile.TemporaryDirectory() as tmp:
            try:
                products = {}
                for name in ("one", "two"):
                    root = Path(tmp) / name / "rhino"
                    (root / "entrypoints").mkdir(parents=True)
                    (root / "commands").mkdir()
                    for folder in (root, root / "commands"):
                        (folder / "__init__.py").write_text("", encoding="utf-8")
                    shutil.copy(source / "ai_connect.py", root)
                    shutil.copy(source / "entrypoints" / "_isolate.py", root / "entrypoints")
                    (root / "commands" / "only_{}.py".format(name)).write_text(
                        "NAME = {!r}".format(name), encoding="utf-8"
                    )
                    (root / "ai.py").write_text(
                        "def prepare(): pass\n"
                        "def status(doc=None):\n"
                        "    from rhino.commands.only_{0} import NAME\n"
                        "    return NAME\n"
                        "run = commands = guide = status\n".format(name),
                        encoding="utf-8",
                    )
                    products[name] = runpy.run_path(str(root / "ai_connect.py"))["ai"]
                for name in ("one", "two", "one", "one", "two"):
                    self.assertEqual(products[name].status(), name)
                    self.assertEqual(products[name].run(), name)
            finally:
                for name in own_modules():
                    del sys.modules[name]
                sys.modules.update(saved_modules)
                sys.path[:] = saved_path


if __name__ == "__main__":
    unittest.main()
