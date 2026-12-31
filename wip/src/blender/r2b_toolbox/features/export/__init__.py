# -*- coding: utf-8 -*-
"""Export：頂層 Collection 勾選匯出 USDZ。分物件（移到原點）與場景（保留原位）。"""
from __future__ import annotations

import os
import shutil
import tempfile
import time

import bpy

from mathutils import Vector

from ... import ai
from ...constants import PARENT_PANEL_ID

PROP_EXPORT_SELECTED = "loopflow_toolbox_export_selected"
PROP_EXPORT_SCENE_SELECTED = "loopflow_toolbox_export_scene_selected"

_GEO_TYPES = {"MESH", "CURVE", "SURFACE", "META", "FONT"}


def get_all_objects_in_collection(col):
    objs = list(col.objects)
    for child in col.children:
        objs.extend(get_all_objects_in_collection(child))
    return objs


def move_roots_to_origin_and_record(objs):
    history = {}
    roots = [obj for obj in objs if obj.parent is None or obj.parent not in objs]
    for root in roots:
        history[root.name] = root.matrix_world.translation.copy()
        root.matrix_world.translation = Vector((0.0, 0.0, 0.0))
    return history


def restore_roots_from_history(objs, history):
    roots = [obj for obj in objs if obj.parent is None or obj.parent not in objs]
    for root in roots:
        if root.name in history:
            root.matrix_world.translation = history[root.name]


def _walk_collections(col):
    yield col
    for child in col.children:
        yield from _walk_collections(child)


def _find_layer_collection(layer_col, collection):
    if layer_col.collection == collection:
        return layer_col
    for child in layer_col.children:
        found = _find_layer_collection(child, collection)
        if found is not None:
            return found
    return None


def _capture_target_visibility(context, target_col):
    """記下目標樹的視埠顯示，供 VIEWPORT 匯出暫時打開後還原。"""
    root = context.view_layer.layer_collection
    records = []
    for col in _walk_collections(target_col):
        layer = _find_layer_collection(root, col)
        records.append(
            {
                "collection": col,
                "hide_viewport": col.hide_viewport,
                "layer": layer,
                "eye": None if layer is None else layer.hide_viewport,
            }
        )
    return records


def _reveal_target(records):
    for item in records:
        item["collection"].hide_viewport = False
        layer = item["layer"]
        if layer is not None:
            layer.hide_viewport = False


def _restore_target(records):
    for item in records:
        item["collection"].hide_viewport = item["hide_viewport"]
        layer = item["layer"]
        if layer is not None and item["eye"] is not None:
            layer.hide_viewport = item["eye"]


def _ascii_usd_piece(text):
    """只留英文、數字與底線。中文、空白、`.` 與連字號改成 `_`，不刪底線。"""
    out = []
    for ch in str(text):
        if ("0" <= ch <= "9") or ("A" <= ch <= "Z") or ("a" <= ch <= "z") or ch == "_":
            out.append(ch)
        else:
            out.append("_")
    return "".join(out)


def usd_safe_name(name, fallback="unnamed"):
    """對齊 R2O `usd_xform_name`：數字開頭前面加 `_`。"""
    token = _ascii_usd_piece(name)
    if not token:
        token = fallback
    if token[0].isdigit():
        token = "_" + token
    return token


def _unique_name(desired, used):
    name = desired
    suffix = 2
    while name in used:
        name = "{}_{}".format(desired, suffix)
        suffix += 1
    used.add(name)
    return name


def _id_pool(block):
    id_type = getattr(block, "id_type", "")
    pools = {
        "COLLECTION": bpy.data.collections,
        "OBJECT": bpy.data.objects,
        "MATERIAL": bpy.data.materials,
        "MESH": bpy.data.meshes,
        "CURVE": bpy.data.curves,
        "SURFACE": bpy.data.curves,
        "META": bpy.data.metaballs,
        "FONT": bpy.data.fonts,
        "LATTICE": bpy.data.lattices,
        "CAMERA": bpy.data.cameras,
        "LIGHT": bpy.data.lights,
    }
    return pools.get(id_type)


def _collect_export_ids(target_col):
    collections = list(_walk_collections(target_col))
    objects = get_all_objects_in_collection(target_col)
    datas = []
    materials = []
    seen_data = set()
    seen_mat = set()
    for obj in objects:
        data = getattr(obj, "data", None)
        if data is not None and data not in seen_data:
            seen_data.add(data)
            datas.append(data)
        for slot in getattr(obj, "material_slots", []):
            mat = slot.material
            if mat is not None and mat not in seen_mat:
                seen_mat.add(mat)
                materials.append(mat)
    return collections, objects, datas, materials


def _plan_renames(blocks):
    """依資料塊種類規劃暫名。回傳 [(block, original, temp, final), ...]。"""
    grouped = {}
    for block in blocks:
        grouped.setdefault(block.id_type, []).append(block)

    planned = []
    serial = 0
    for _id_type, group in grouped.items():
        pool = _id_pool(group[0])
        used = {item.name for item in pool} if pool is not None else {item.name for item in group}
        for block in group:
            used.discard(block.name)
        for block in group:
            original = block.name
            desired = usd_safe_name(original)
            final = _unique_name(desired, used)
            serial += 1
            planned.append((block, original, "__LFEXP_{0}".format(serial), final))
    return planned


def _apply_export_names(target_col):
    collections, objects, datas, materials = _collect_export_ids(target_col)
    planned = _plan_renames(collections + objects + datas + materials)
    try:
        for block, _original, temp, _final in planned:
            block.name = temp
        for block, _original, _temp, final in planned:
            block.name = final
    except Exception:
        _restore_export_names(planned)
        raise
    return planned


def _restore_export_names(planned):
    if not planned:
        return
    for index, (block, _original, _temp, _final) in enumerate(planned, start=1):
        block.name = "__LFEXP_RESTORE_{0}".format(index)
    for block, original, _temp, _final in planned:
        block.name = original


def _publish_usdz(source, filepath, retries=3, delay_sec=0.2):
    """完整寫好的檔換成正式檔。回傳實際寫到的路徑。

    正式檔正被 Octane 使用時換不掉，改留成同一層的 `名稱_waiting.usdz`，
    由 R2O 的 `R2O_Update_Model.lua` 在 Octane 內換上。正式檔不受影響。
    """
    stem = os.path.splitext(filepath)[0]
    pending = stem + "_pending.usdz"
    waiting = stem + "_waiting.usdz"
    shutil.copyfile(source, pending)
    for attempt in range(retries):
        try:
            os.replace(pending, filepath)
        except PermissionError:
            time.sleep(delay_sec * (attempt + 1))
            continue
        if os.path.exists(waiting):
            os.remove(waiting)
        return filepath
    os.replace(pending, waiting)
    return waiting


def run_collection_export(context, target_col, output_dir, move_to_origin=True):
    """匯出單一頂層 Collection。不改其他集合的顯示。回傳 (成功, 路徑或原因)。

    正式檔使用中時仍算成功，路徑是 `名稱_waiting.usdz`。
    """
    all_objs = get_all_objects_in_collection(target_col)
    geo_objs = [obj for obj in all_objs if obj.type in _GEO_TYPES]
    if not geo_objs:
        return False, "Empty"

    original_col_name = target_col.name
    safe_name = usd_safe_name(original_col_name, fallback="collection")
    filepath = os.path.join(output_dir, "{0}.usdz".format(safe_name))
    visibility = _capture_target_visibility(context, target_col)
    pos_history = {}
    name_plan = []
    # 先寫到暫存資料夾：檔案寫完整才換上，USDZ 內部檔名也維持正式名稱。
    temp_dir = tempfile.mkdtemp(prefix="loopflow_toolbox_")
    temp_path = os.path.join(temp_dir, os.path.basename(filepath))
    try:
        # VIEWPORT 會略過視埠中隱藏的物件，只暫時打開目標樹。
        _reveal_target(visibility)
        context.view_layer.update()
        if move_to_origin:
            pos_history = move_roots_to_origin_and_record(all_objs)
            context.view_layer.update()
        name_plan = _apply_export_names(target_col)
        bpy.ops.wm.usd_export(
            filepath=temp_path,
            collection=target_col.name,
            export_animation=False,
            export_uvmaps=True,
            export_normals=True,
            export_materials=True,
            convert_world_material=False,  # 不把場景的環境貼圖包進每一份
            use_instancing=True,
            evaluation_mode="VIEWPORT",
        )
        if not os.path.isfile(temp_path):
            return False, "Blender did not write the USDZ"
        return True, _publish_usdz(temp_path, filepath)
    except Exception as exc:
        return False, str(exc)
    finally:
        _restore_export_names(name_plan)
        restore_roots_from_history(all_objs, pos_history)
        _restore_target(visibility)
        context.view_layer.update()
        shutil.rmtree(temp_dir, ignore_errors=True)


def _selected_collections(context, prop_name):
    master = context.scene.collection
    return [col for col in master.children if getattr(col, prop_name)]


def _run_exports(operator, context, collections, output_dir, move_to_origin):
    count = 0
    errors = []
    waiting = []
    for col in collections:
        success, info = run_collection_export(
            context, col, output_dir, move_to_origin=move_to_origin
        )
        if success:
            count += 1
            if info.endswith("_waiting.usdz"):
                waiting.append(os.path.basename(info))
        elif info != "Empty":
            errors.append("{0}: {1}".format(col.name, info))
    if errors:
        operator.report({"ERROR"}, "USD export failed: {0}".format("; ".join(errors)))
        return {"CANCELLED"}
    if waiting:
        operator.report(
            {"WARNING"},
            "Saved as {0} because the USDZ is in use. In Octane, run R2O_Update_Model.lua to switch to it, "
            "or close the USDZ there and export again".format(", ".join(waiting)),
        )
    return count


def _draw_collection_export(layout, context, prop_name, select_op, export_op, export_label):
    master = context.scene.collection
    box = layout.box()
    for col in master.children:
        box.prop(col, prop_name, text=col.name)
    if master.children:
        row = box.row(align=True)
        row.operator(select_op, text="All").action = "SELECT"
        row.operator(select_op, text="None").action = "DESELECT"
    col_btn = box.column()
    col_btn.scale_y = 1.3
    col_btn.operator(export_op, text=export_label, icon="EXPORT")


class LOOPFLOW_TOOLBOX_OT_export_selected_usd(bpy.types.Operator):
    bl_idname = "loopflow_toolbox.export_selected_usd"
    bl_label = "Export Selected to USD"
    bl_description = "Export checked Collections as objects at the world origin"
    bl_options = {"REGISTER", "UNDO"}

    directory: bpy.props.StringProperty(subtype="DIR_PATH")

    def invoke(self, context, _event):
        if not _selected_collections(context, PROP_EXPORT_SELECTED):
            self.report({"ERROR"}, "Please check at least one Collection!")
            return {"CANCELLED"}
        context.window_manager.fileselect_add(self)
        return {"RUNNING_MODAL"}

    def execute(self, context):
        output_dir = bpy.path.abspath(self.directory)
        os.makedirs(output_dir, exist_ok=True)
        selected_cols = _selected_collections(context, PROP_EXPORT_SELECTED)
        outcome = _run_exports(self, context, selected_cols, output_dir, move_to_origin=True)
        if outcome == {"CANCELLED"}:
            return {"CANCELLED"}
        self.report({"INFO"}, "Object export complete: {0} file(s)".format(outcome))
        return {"FINISHED"}


class LOOPFLOW_TOOLBOX_OT_export_selected_scene_usd(bpy.types.Operator):
    bl_idname = "loopflow_toolbox.export_selected_scene_usd"
    bl_label = "Export Selected to USD"
    bl_description = "Export checked Collections as a scene, keeping original locations"
    bl_options = {"REGISTER", "UNDO"}

    directory: bpy.props.StringProperty(subtype="DIR_PATH")

    def invoke(self, context, _event):
        if not _selected_collections(context, PROP_EXPORT_SCENE_SELECTED):
            self.report({"ERROR"}, "Please check at least one Collection!")
            return {"CANCELLED"}
        context.window_manager.fileselect_add(self)
        return {"RUNNING_MODAL"}

    def execute(self, context):
        output_dir = bpy.path.abspath(self.directory)
        os.makedirs(output_dir, exist_ok=True)
        selected_cols = _selected_collections(context, PROP_EXPORT_SCENE_SELECTED)
        outcome = _run_exports(self, context, selected_cols, output_dir, move_to_origin=False)
        if outcome == {"CANCELLED"}:
            return {"CANCELLED"}
        self.report({"INFO"}, "Scene export complete: {0} file(s)".format(outcome))
        return {"FINISHED"}


class LOOPFLOW_TOOLBOX_OT_select_all_cols(bpy.types.Operator):
    bl_idname = "loopflow_toolbox.select_all_cols"
    bl_label = "Select / Deselect All"
    bl_description = "Select or deselect all Collections"
    bl_options = {"REGISTER", "UNDO"}

    action: bpy.props.EnumProperty(
        items=[("SELECT", "Select All", ""), ("DESELECT", "Deselect All", "")]
    )

    def execute(self, context):
        state = self.action == "SELECT"
        for col in context.scene.collection.children:
            setattr(col, PROP_EXPORT_SELECTED, state)
        return {"FINISHED"}


class LOOPFLOW_TOOLBOX_OT_select_all_scene_cols(bpy.types.Operator):
    bl_idname = "loopflow_toolbox.select_all_scene_cols"
    bl_label = "Select / Deselect All"
    bl_description = "Select or deselect all Collections"
    bl_options = {"REGISTER", "UNDO"}

    action: bpy.props.EnumProperty(
        items=[("SELECT", "Select All", ""), ("DESELECT", "Deselect All", "")]
    )

    def execute(self, context):
        state = self.action == "SELECT"
        for col in context.scene.collection.children:
            setattr(col, PROP_EXPORT_SCENE_SELECTED, state)
        return {"FINISHED"}


class LOOPFLOW_TOOLBOX_PT_export(bpy.types.Panel):
    bl_label = "Export as Objects"
    bl_idname = "LOOPFLOW_TOOLBOX_PT_export"
    bl_space_type = "VIEW_3D"
    bl_region_type = "UI"
    bl_category = "LoopFlow"
    bl_parent_id = PARENT_PANEL_ID

    def draw(self, context):
        _draw_collection_export(
            self.layout,
            context,
            PROP_EXPORT_SELECTED,
            "loopflow_toolbox.select_all_cols",
            "loopflow_toolbox.export_selected_usd",
            "Export Selected to USD",
        )


class LOOPFLOW_TOOLBOX_PT_export_scene(bpy.types.Panel):
    bl_label = "Export as Scene"
    bl_idname = "LOOPFLOW_TOOLBOX_PT_export_scene"
    bl_space_type = "VIEW_3D"
    bl_region_type = "UI"
    bl_category = "LoopFlow"
    bl_parent_id = PARENT_PANEL_ID

    def draw(self, context):
        _draw_collection_export(
            self.layout,
            context,
            PROP_EXPORT_SCENE_SELECTED,
            "loopflow_toolbox.select_all_scene_cols",
            "loopflow_toolbox.export_selected_scene_usd",
            "Export Selected to USD",
        )


_CLASSES = (
    LOOPFLOW_TOOLBOX_OT_export_selected_usd,
    LOOPFLOW_TOOLBOX_OT_export_selected_scene_usd,
    LOOPFLOW_TOOLBOX_OT_select_all_cols,
    LOOPFLOW_TOOLBOX_OT_select_all_scene_cols,
    LOOPFLOW_TOOLBOX_PT_export,
    LOOPFLOW_TOOLBOX_PT_export_scene,
)


def register():
    ai.guard(_CLASSES)
    for cls in _CLASSES:
        bpy.utils.register_class(cls)
    setattr(
        bpy.types.Collection,
        PROP_EXPORT_SELECTED,
        bpy.props.BoolProperty(
            name="Export",
            description="Check to include in object export",
            default=False,
        ),
    )
    setattr(
        bpy.types.Collection,
        PROP_EXPORT_SCENE_SELECTED,
        bpy.props.BoolProperty(
            name="Export Scene",
            description="Check to include in scene export",
            default=False,
        ),
    )


def unregister():
    for cls in reversed(_CLASSES):
        bpy.utils.unregister_class(cls)
    if hasattr(bpy.types.Collection, PROP_EXPORT_SELECTED):
        delattr(bpy.types.Collection, PROP_EXPORT_SELECTED)
    if hasattr(bpy.types.Collection, PROP_EXPORT_SCENE_SELECTED):
        delattr(bpy.types.Collection, PROP_EXPORT_SCENE_SELECTED)
