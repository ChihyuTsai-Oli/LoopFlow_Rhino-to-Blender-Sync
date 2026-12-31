# -*- coding: utf-8 -*-
"""Rhino 選取組件通道：只匯出目前選取 → models/R2B_Objects_時戳.3dm。"""
from __future__ import annotations

from typing import List, Optional, Sequence

from foundation.atomic import atomic_publish_from_pending
from foundation.log import append_log
from foundation.model_payload import validate_model_3dm
from foundation.paths import (
    config_root_for_document,
    ensure_config_layout,
    objects_path,
    pending_path_for,
    require_saved_document_path,
)
from foundation.result import Result
from rhino.commands.model_export import BLOCK_MODE_EXPLODE_ALL, export_ids_to_3dm
from rhino.commands.models import _ensure_visible_for_export
from rhino.platform.guard import run_guarded
from rhino.platform.live import open_session


def _selected_ids() -> List[str]:
    import rhinoscriptsyntax as rs  # type: ignore

    try:
        ids = rs.SelectedObjects(include_lights=False, include_grips=False) or []
    except TypeError:
        ids = rs.SelectedObjects() or []
    except Exception:
        return []
    return [str(oid) for oid in ids]


def publish_objects_once(object_ids: Optional[Sequence[str]] = None) -> Result:
    """發布指定物件，未指定則用目前選取；Block 各自展開成獨立幾何。沒選取＝擋住。"""
    session = open_session()
    saved = require_saved_document_path(session.document_path())
    if not saved.ok:
        return saved

    root = ensure_config_layout(config_root_for_document(saved.data))
    try:
        final = objects_path(root)
    except RuntimeError as exc:
        return Result.fail(str(exc), stage="objects_name")
    pending = pending_path_for(final)

    def _action() -> Result:
        ids = _selected_ids() if object_ids is None else list(object_ids)
        if not ids:
            return Result.blocked("Select objects to export first", stage="objects_select")

        _ensure_visible_for_export(session, ids)
        exported = export_ids_to_3dm(
            ids,
            pending,
            exclude_token="",
            block_mode=BLOCK_MODE_EXPLODE_ALL,
            assign_layer_materials=False,
        )
        if not exported.ok:
            try:
                if pending.exists():
                    pending.unlink()
            except OSError:
                pass
            return exported

        published = atomic_publish_from_pending(
            final, pending_path=pending, validate=validate_model_3dm
        )
        append_log(
            root,
            "Objects publish: {} ({}); count={}".format(
                published.status, published.message, len(ids)
            ),
        )
        if published.ok:
            return Result.success(
                "Published {} selected objects → {}".format(len(ids), final),
                stage="publish_objects",
                data=str(final),
            )
        return published

    return run_guarded(session, _action)
