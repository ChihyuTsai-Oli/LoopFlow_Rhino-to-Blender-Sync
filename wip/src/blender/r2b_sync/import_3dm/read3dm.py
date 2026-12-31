# MIT License

# Copyright (c) 2018-2024 Nathan Letwory, Joel Putnam, Tom Svilans, Lukas Fertig

# Permission is hereby granted, free of charge, to any person obtaining a copy
# of this software and associated documentation files (the "Software"), to deal
# in the Software without restriction, including without limitation the rights
# to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
# copies of the Software, and to permit persons to whom the Software is
# furnished to do so, subject to the following conditions:

# The above copyright notice and this permission notice shall be included in all
# copies or substantial portions of the Software.

# THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
# IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
# FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
# AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
# LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
# OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
# SOFTWARE.

import os.path
import bpy
import sys
import os
from pathlib import Path
from typing import Any, Dict, Set

from ._bootstrap_rhino3dm import ensure_rhino3dm

ensure_rhino3dm()

import rhino3dm as r3d
from . import converters
from .r2b_wipe import should_preserve_collection

# Lighting 集合不在 R2B 子樹內；若被掛成子集合也不清（ED-08）。


def wipe_collection_hierarchy(col, keep_name: str) -> None:
    """清空 collection 子樹（對齊 2.x delete_collection_hierarchy）。"""
    for child in list(col.children):
        if should_preserve_collection(child.name, keep_name):
            continue
        wipe_collection_hierarchy(child, keep_name)
    for obj in list(col.objects):
        data = obj.data
        try:
            bpy.data.objects.remove(obj, do_unlink=True)
        except Exception:
            continue
        if data is not None and getattr(data, "users", 1) == 0:
            try:
                if isinstance(data, bpy.types.Mesh):
                    bpy.data.meshes.remove(data)
                elif isinstance(data, bpy.types.Curve):
                    bpy.data.curves.remove(data)
            except Exception:
                pass
    if not should_preserve_collection(col.name, keep_name):
        try:
            bpy.data.collections.remove(col)
        except Exception:
            pass


def create_or_get_top_layer(context, filepath):
    top_collection_name = Path(filepath).stem
    if top_collection_name in context.blend_data.collections.keys():
        toplayer = context.blend_data.collections[top_collection_name]
        wipe_collection_hierarchy(toplayer, top_collection_name)
    else:
        toplayer = context.blend_data.collections.new(name=top_collection_name)
    return toplayer


def read_3dm(
        context : bpy.types.Context,
        filepath : str,
        options : Dict[str, Any]
    )   -> Set[str]:

    converters.initialize(context)

    # Parse options
    import_views = options.get("import_views", False)
    import_annotations = options.get("import_annotations", False)
    import_curves = options.get("import_curves", False)
    import_pointset = options.get("import_pointset", False)
    import_meshes = options.get("import_meshes", False)
    import_subd = options.get("import_subd", False)
    import_extrusions = options.get("import_extrusions", False)
    import_brep = options.get("import_brep", False)
    import_named_views = options.get("import_named_views", False)
    import_hidden_objects = options.get("import_hidden_objects", False)
    import_hidden_layers = options.get("import_hidden_layers", False)
    import_layers_as_empties = options.get("import_layers_as_empties", False)
    import_groups = options.get("import_groups", False)
    import_nested_groups = options.get("import_nested_groups", False)
    import_instances = options.get("import_instances",False)
    update_materials = options.get("update_materials", False)
    import_materials = options.get("import_materials", True)

    model = None

    try:
        model = r3d.File3dm.Read(filepath)
    except:
        print("Failed to import .3dm model: {}".format(filepath))
        return {'CANCELLED'}


    # place model in context so we can access it when we need to
    # find data from different tables, like for instance dimension
    # styles while working on annotation import.
    options["rh_model"] = model

    # container：預設用檔名當 top collection 並 wipe；Import Objects 改用暫存集合、不進 Scene 子集合
    container_name = options.get("container_name")
    wipe_container = bool(options.get("wipe_container", True))
    link_container = bool(options.get("link_container", True))
    if container_name:
        if container_name in context.blend_data.collections.keys():
            toplayer = context.blend_data.collections[container_name]
            if wipe_container:
                wipe_collection_hierarchy(toplayer, container_name)
        else:
            toplayer = context.blend_data.collections.new(name=container_name)
    else:
        toplayer = create_or_get_top_layer(context, filepath)
    # wipe 後重建 GUID 對照，避免指向已刪物件（對齊 2.x reset_all_dict）
    converters.utils.reset_all_dict(context)

    # Get proper scale for conversion
    scale = r3d.UnitSystem.UnitScale(model.Settings.ModelUnitSystem, r3d.UnitSystem.Meters) / context.scene.unit_settings.scale_length

    layerids = {}
    materials = {}

    # Import Views and NamedViews
    if import_views:
        converters.handle_views(context, model, toplayer, model.Views, "Views", scale)
    if import_named_views:
        converters.handle_views(context, model, toplayer, model.NamedViews, "NamedViews", scale)

    # Handle materials（Update 旗標只影響是否覆寫節點；Import Objects 不建材質）
    if import_materials:
        converters.handle_materials(context, model, materials, update_materials)

    # Handle layers
    layers_container_name = options.get("layers_container_name")
    converters.handle_layers(
        context,
        model,
        toplayer,
        layerids,
        materials,
        update_materials,
        import_hidden_layers,
        import_layers_as_empties,
        layers_container_name,
    )

    # wipe 後物件皆新：一律掛槽；節點覆寫仍由上面的 update_materials 決定（對齊 2.x）
    link_options = options.copy()
    link_options["update_materials"] = True

    #build skeletal hierarchy of instance definitions as collections (will be populated by object importer)
    if import_instances:
        converters.handle_instance_definitions(context, model, toplayer, "Instance Definitions")

    # Handle objects
    ob : r3d.File3dmObject = None
    for ob in model.Objects:
        og : r3d.GeometryBase = ob.Geometry

        # Skip unsupported object types early
        if og.ObjectType not in converters.RHINO_TYPE_TO_IMPORT and og.ObjectType != r3d.ObjectType.InstanceReference:
            if og.ObjectType == r3d.ObjectType.Point:
                continue  # 點位不進模型，屬正常
            print("Unsupported object type: {}".format(og.ObjectType))
            continue

        if not import_curves and og.ObjectType == r3d.ObjectType.Curve:
            continue
        if not import_annotations and og.ObjectType == r3d.ObjectType.Annotation:
            continue
        if not import_pointset and og.ObjectType == r3d.ObjectType.PointSet:
            continue
        if not import_brep and og.ObjectType == r3d.ObjectType.Brep:
            continue
        if not import_extrusions and og.ObjectType == r3d.ObjectType.Extrusion:
            continue
        if not import_subd and og.ObjectType == r3d.ObjectType.SubD:
            continue
        if not import_meshes and og.ObjectType == r3d.ObjectType.Mesh:
            continue


        # Check object visibility
        attr = ob.Attributes
        if not attr.Visible and not import_hidden_objects:
            continue

        # Check object layer visibility
        rhinolayer = model.Layers.FindIndex(attr.LayerIndex)
        if not rhinolayer.Visible and not import_hidden_layers:
            continue

        # Create object name if none exists or it is an empty string.
        # Otherwise use the name from the 3dm file.
        if attr.Name == "" or attr.Name is None:
            object_name = str(og.ObjectType).split(".")[1]+" " + str(attr.Id)
        else:
            object_name = attr.Name

        # Get render material, either from object. or if MaterialSource
        # is set to MaterialFromLayer, from the layer.
        if not import_materials:
            blender_material = None
        else:
            mat_index = attr.MaterialIndex
            if attr.MaterialSource == r3d.ObjectMaterialSource.MaterialFromLayer:
                mat_index = rhinolayer.RenderMaterialIndex
            rhino_material = model.Materials.FindIndex(mat_index)

            # Get material name. In case of the Rhino default material use
            # DEFAULT_RHINO_MATERIAL, otherwise compute a name from the material
            # so that it is fit for Blender usage.
            if mat_index == -1 or rhino_material is None or not getattr(rhino_material, "Name", ""):
                matname = converters.material.DEFAULT_RHINO_MATERIAL
            else:
                matname = rhino_material.Name

            # Get the corresponding Blender material based on the material name
            # from the material dictionary
            if matname not in materials or materials.get(matname) is None:
                matname = converters.material.DEFAULT_RHINO_MATERIAL
            blender_material = materials[matname]
            if og.ObjectType == r3d.ObjectType.Annotation:
                blender_material = materials[converters.material.DEFAULT_TEXT_MATERIAL]

        # Handle object view color
        if ob.Attributes.ColorSource == r3d.ObjectColorSource.ColorFromLayer:
            view_color = rhinolayer.Color
        else:
            view_color = ob.Attributes.ObjectColor

        # Fetch layer
        layer = layerids[str(rhinolayer.Id)][1]

        if og.ObjectType==r3d.ObjectType.InstanceReference and import_instances:
            object_name = model.InstanceDefinitions.FindId(og.ParentIdefId).Name

        # Convert object
        converters.convert_object(context, ob, object_name, layer, blender_material, view_color, scale, link_options)

        if import_groups:
            converters.handle_groups(context,attr,toplayer,import_nested_groups)

    if import_instances:
        converters.populate_instance_definitions(context, model, toplayer, "Instance Definitions", options, scale)

    # finally link in the container collection (top layer) into the main
    # scene collection.
    if link_container and toplayer.name not in context.scene.collection.children:
        context.scene.collection.children.link(toplayer)
    if bpy.app.version[0] < 4:
        bpy.ops.object.shade_smooth({'selected_editable_objects': toplayer.all_objects})
    else:
        # set the active object on the viewlayer to none as that is checked by shade smooth
        active_object = bpy.context.view_layer.objects.active
        bpy.context.view_layer.objects.active = None
        with context.temp_override(selected_editable_objects=toplayer.all_objects):
            bpy.ops.object.shade_smooth()
        bpy.context.view_layer.objects.active = active_object

    converters.cleanup()

    return {'FINISHED'}
