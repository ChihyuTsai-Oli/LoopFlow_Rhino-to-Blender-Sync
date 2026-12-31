# -*- coding: utf-8 -*-
"""ToolBox 獨立 add-on：清單、bl_info、不進 yak（不依賴 Blender GUI）。"""
from __future__ import annotations

import ast
import compileall
import os
import tempfile
import unittest
from pathlib import Path

WIP = Path(__file__).resolve().parents[1]
SRC = WIP / "src"
ADDON = SRC / "blender" / "r2b_toolbox"
FEATURES_PY = ADDON / "features" / "__init__.py"
DOCS = WIP / "docs" / "toolbox"
YAK_BUILD = WIP / "packaging" / "g02-spike" / "build.ps1"

EXPECTED_FEATURES = ("export", "rename", "selection")
EXPECTED_OPS = (
    "loopflow_toolbox.export_selected_usd",
    "loopflow_toolbox.export_selected_scene_usd",
    "loopflow_toolbox.select_all_cols",
    "loopflow_toolbox.select_all_scene_cols",
    "loopflow_toolbox.rename_collections",
    "loopflow_toolbox.rename_objects_by_collections",
    "loopflow_toolbox.rename_objects",
    "loopflow_toolbox.group",
    "loopflow_toolbox.un_group",
    "loopflow_toolbox.re_group",
    "loopflow_toolbox.select_all_in_group",
    "loopflow_toolbox.delete_objects_from_group",
    "loopflow_toolbox.material_isolator",
)


def _features_tuple():
    tree = ast.parse(FEATURES_PY.read_text(encoding="utf-8"))
    for node in tree.body:
        if isinstance(node, ast.Assign):
            for target in node.targets:
                if isinstance(target, ast.Name) and target.id == "FEATURES":
                    return ast.literal_eval(node.value)
    raise AssertionError("FEATURES not found")


class ToolboxAddonTests(unittest.TestCase):
    def test_features_match_packages_and_docs(self):
        names = _features_tuple()
        self.assertEqual(names, EXPECTED_FEATURES)
        for name in names:
            self.assertTrue((ADDON / "features" / name / "__init__.py").is_file(), name)
            self.assertTrue((DOCS / "功能" / "{0}.md".format(name)).is_file(), name)

    def test_feature_docs_exist_only_for_listed(self):
        listed = set(_features_tuple())
        on_disk = {p.stem for p in (DOCS / "功能").glob("*.md")}
        self.assertEqual(on_disk, listed)

    def test_bl_info_without_importing_bpy(self):
        tree = ast.parse((ADDON / "__init__.py").read_text(encoding="utf-8"))
        bl_info = None
        for node in tree.body:
            if isinstance(node, ast.Assign):
                for target in node.targets:
                    if isinstance(target, ast.Name) and target.id == "bl_info":
                        bl_info = ast.literal_eval(node.value)
        self.assertIsNotNone(bl_info)
        self.assertEqual(bl_info["name"], "R2B ToolBox")
        self.assertEqual(bl_info["author"], "Chihyu Tsai")
        self.assertEqual(bl_info["blender"], (5, 2, 1))
        self.assertEqual(bl_info["version"], (1, 3, 0))
        self.assertIn("ToolBox", bl_info["location"])

    def test_parent_panel_and_operator_prefix(self):
        root = (ADDON / "__init__.py").read_text(encoding="utf-8")
        self.assertIn('bl_label = "ToolBox"', root)
        self.assertIn('bl_category = "LoopFlow"', root)
        constants = (ADDON / "constants.py").read_text(encoding="utf-8")
        self.assertIn('PARENT_PANEL_ID = "LOOPFLOW_TOOLBOX_PT_root"', constants)
        blob = "\n".join(
            p.read_text(encoding="utf-8") for p in ADDON.rglob("*.py") if p.name != "ai.py"
        )
        self.assertNotIn("exporttools.", blob)
        self.assertNotIn("lighthouse.", blob)
        self.assertNotIn("r2b_export_selected", blob)
        self.assertIn("loopflow_toolbox_export_selected", blob)
        self.assertIn("loopflow_toolbox_export_scene_selected", blob)
        for op in EXPECTED_OPS:
            self.assertIn('bl_idname = "{0}"'.format(op), blob)
        self.assertNotIn("loopflow_toolbox.export_all_usd", blob)
        self.assertNotIn("r2b_sync", blob)
        self.assertNotIn("from foundation", blob)
        self.assertNotIn("import_3dm", blob)
        self.assertNotIn("visible_objects_only", blob)
        self.assertIn("collection=target_col.name", blob)
        self.assertIn('evaluation_mode="VIEWPORT"', blob)
        export_py = (ADDON / "features" / "export" / "__init__.py").read_text(encoding="utf-8")
        self.assertNotIn("set_collection_visible", export_py)
        self.assertNotIn("hide_render", export_py)
        self.assertIn("finally:", export_py)
        self.assertIn('"UNDO"', export_py)
        self.assertIn('bl_label = "Export as Objects"', export_py)
        self.assertIn('bl_label = "Export as Scene"', export_py)
        self.assertIn("move_to_origin=True", export_py)
        self.assertIn("move_to_origin=False", export_py)
        self.assertNotIn("Export All to USD", export_py)
        self.assertIn("def _ascii_usd_piece", export_py)
        self.assertIn("def usd_safe_name", export_py)
        self.assertIn("_restore_export_names", export_py)
        self.assertIn("__LFEXP_", export_py)
        self.assertFalse((ADDON / "blender_manifest.toml").is_file())

    def test_usd_safe_name_matches_r2o_rules(self):
        export_py = (ADDON / "features" / "export" / "__init__.py").read_text(encoding="utf-8")
        start = export_py.index("def _ascii_usd_piece")
        end = export_py.index("def _unique_name")
        ns = {}
        exec(export_py[start:end], ns)
        self.assertEqual(ns["usd_safe_name"]("Sphere3中文"), "Sphere3__")
        self.assertEqual(ns["usd_safe_name"]("2"), "_2")
        self.assertEqual(ns["usd_safe_name"]("Shader Ball"), "Shader_Ball")
        self.assertEqual(ns["usd_safe_name"]("Cube"), "Cube")
        self.assertEqual(ns["usd_safe_name"](""), "unnamed")

    def _publish_fn(self):
        import os, shutil, time

        export_py = (ADDON / "features" / "export" / "__init__.py").read_text(encoding="utf-8")
        start = export_py.index("def _publish_usdz")
        end = export_py.index("def run_collection_export")
        ns = {"os": os, "shutil": shutil, "time": time}
        exec(export_py[start:end], ns)
        return ns["_publish_usdz"]

    def test_publish_replaces_file_and_clears_waiting(self):
        with tempfile.TemporaryDirectory() as tmp:
            source = Path(tmp) / "temp.usdz"
            source.write_bytes(b"new")
            out = Path(tmp) / "out"
            out.mkdir()
            final = out / "Chair.usdz"
            final.write_bytes(b"old")
            (out / "Chair_waiting.usdz").write_bytes(b"stale")
            self.assertEqual(self._publish_fn()(str(source), str(final)), str(final))
            self.assertEqual(final.read_bytes(), b"new")
            self.assertEqual([p.name for p in out.iterdir()], ["Chair.usdz"])

    @unittest.skipUnless(os.name == "nt", "Windows file locks")
    def test_publish_waits_when_file_is_in_use(self):
        import ctypes
        from ctypes import wintypes

        with tempfile.TemporaryDirectory() as tmp:
            source = Path(tmp) / "temp.usdz"
            source.write_bytes(b"new")
            out = Path(tmp) / "out"
            out.mkdir()
            final = out / "Chair.usdz"
            final.write_bytes(b"old")
            create = ctypes.windll.kernel32.CreateFileW
            create.restype = wintypes.HANDLE
            # 與 Octane 相同：別人可讀，不能換掉
            handle = create(str(final), 0x80000000, 1, None, 3, 0x80, None)
            try:
                result = self._publish_fn()(str(source), str(final), delay_sec=0.01)
            finally:
                ctypes.windll.kernel32.CloseHandle(wintypes.HANDLE(handle))
            self.assertEqual(result, str(out / "Chair_waiting.usdz"))
            self.assertEqual(final.read_bytes(), b"old")
            self.assertEqual((out / "Chair_waiting.usdz").read_bytes(), b"new")
            self.assertFalse((out / "Chair_pending.usdz").exists())

    def test_addon_compiles(self):
        self.assertTrue(compileall.compile_dir(str(ADDON), quiet=1))

    def test_yak_build_ships_toolbox_with_sync_and_alone(self):
        text = YAK_BUILD.read_text(encoding="utf-8")
        self.assertIn('Join-Path $ZipTmp "r2b_toolbox"', text)
        self.assertIn('Join-Path $Templates "r2b_toolbox.zip"', text)
        self.assertIn("r2b_sync.zip", text)

    def test_pack_and_link_scripts(self):
        pack = (WIP / "tools" / "pack_toolbox.ps1").read_text(encoding="utf-8")
        self.assertIn("r2b_toolbox-1.3.0.zip", pack)
        self.assertIn("Install from Disk", pack)
        self.assertNotIn("yak.exe", pack)
        self.assertNotIn("templates", pack)
        link = (WIP / "tools" / "link_dev_toolbox.ps1").read_text(encoding="utf-8")
        self.assertIn("r2b_toolbox", link)
        self.assertIn("R2B ToolBox", link)


if __name__ == "__main__":
    unittest.main()
