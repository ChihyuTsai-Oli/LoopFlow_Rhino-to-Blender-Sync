# -*- coding: utf-8 -*-
"""正式模型換檔前，把舊檔留在同一層。log 只對照已留下的檔。"""
from __future__ import annotations

import os
from datetime import datetime
from pathlib import Path
from typing import Callable, List, Optional, Sequence, Tuple, Union

from foundation.atomic import _is_sharing_violation, replace_pending_with_retry
from foundation.result import Result

PathLike = Union[str, os.PathLike]
ValidateFn = Callable[[Path], Optional[str]]
ReplaceFn = Callable[[Path, Path], Optional[BaseException]]
Row = Tuple[str, str]

_STAMP = "%y%m%d_%H%M%S"


def format_export_stamp(when: datetime) -> str:
    """本機時間，與 Objects 相同：260829_200105。"""
    return when.strftime(_STAMP)


def parse_models_log(text: str) -> List[Row]:
    rows: List[Row] = []
    for raw in text.splitlines():
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        parts = line.split(None, 1)
        if len(parts) != 2:
            continue
        rows.append((parts[0], parts[1]))
    return rows


def stamp_of_current(rows: Sequence[Row], canonical_name: str) -> Optional[str]:
    """最後一次寫成正式檔名的匯出時間。"""
    for stamp, name in reversed(list(rows)):
        if name == canonical_name:
            return stamp
    return None


def allocate_backup(folder: Path, canonical: Path, stamp: str) -> Path:
    """R2B_260829_200105.3dm；同名已在就加 _2、_3。"""
    plain = folder / "{}_{}{}".format(canonical.stem, stamp, canonical.suffix)
    if not plain.exists():
        return plain
    for n in range(2, 1000):
        candidate = folder / "{}_{}_{}{}".format(canonical.stem, stamp, n, canonical.suffix)
        if not candidate.exists():
            return candidate
    raise RuntimeError("Could not allocate a backup filename")


def _read_rows(log_path: Path) -> List[Row]:
    if not log_path.is_file():
        return []
    return parse_models_log(log_path.read_text(encoding="utf-8"))


def _write_rows(log_path: Path, rows: Sequence[Row]) -> None:
    log_path.parent.mkdir(parents=True, exist_ok=True)
    text = "".join("{}  {}\n".format(stamp, name) for stamp, name in rows)
    with open(log_path, "w", encoding="utf-8", newline="\n") as handle:
        handle.write(text)


def _restore(backup: Path, final: Path) -> bool:
    try:
        os.replace(str(backup), str(final))
    except OSError:
        return False
    return final.is_file() and not backup.exists()


def publish_keeping_previous(
    final_path: PathLike,
    *,
    pending: PathLike,
    validate: Optional[ValidateFn] = None,
    history_log: PathLike,
    now: Optional[datetime] = None,
    retries: int = 10,
    delay_sec: float = 0.2,
    lock_hint: str = "",
    replace_fn: Optional[ReplaceFn] = None,
) -> Result:
    """
    驗證通過後，若正式檔已在，先改名留在同一層，再換上新檔。

    改名沒成功就不換新檔、也不改對照。換檔失敗則把舊檔改回原名，不寫對照。
    """
    final = Path(final_path)
    pending_path = Path(pending)
    log_path = Path(history_log)
    stage = "publish_models"
    when = now if now is not None else datetime.now()
    new_stamp = format_export_stamp(when)

    try:
        final.parent.mkdir(parents=True, exist_ok=True)
        if not pending_path.is_file():
            return Result.fail("pending not found: {}".format(pending_path), stage=stage)
        if final.exists() and not _same_volume(final, pending_path):
            return Result.fail("pending and target are on different volumes", stage=stage)

        if validate is not None:
            err = validate(pending_path)
            if err:
                try:
                    pending_path.unlink()
                except OSError:
                    pass
                return Result.fail(err, stage="validate")

        backup: Optional[Path] = None
        previous_stamp = ""
        if final.is_file():
            previous_stamp = stamp_of_current(_read_rows(log_path), final.name) or ""
            if not previous_stamp:
                previous_stamp = format_export_stamp(
                    datetime.fromtimestamp(final.stat().st_mtime)
                )
            try:
                backup = allocate_backup(final.parent, final, previous_stamp)
                os.replace(str(final), str(backup))
            except OSError as exc:
                return Result.fail(
                    "Could not keep the old model: {}".format(exc),
                    stage=stage,
                )
            if not backup.is_file() or final.exists():
                return Result.fail(
                    "Old model was not kept: {}".format(backup),
                    stage=stage,
                )

        if replace_fn is None:
            replace_err = replace_pending_with_retry(
                pending_path, final, retries=retries, delay_sec=delay_sec
            )
        else:
            replace_err = replace_fn(pending_path, final)
        if replace_err is not None:
            if backup is not None and backup.is_file():
                if not _restore(backup, final):
                    return Result.fail(
                        "Publish failed: {}. Old model remains at {}".format(
                            replace_err, backup
                        ),
                        stage=stage,
                    )
            hint = ""
            if lock_hint and _is_sharing_violation(replace_err):
                hint = lock_hint
            return Result.fail(
                "Publish failed: {} (pending kept: {}{})".format(
                    replace_err, pending_path, hint
                ),
                stage=stage,
            )

        if not final.is_file():
            return Result.fail("Published file is missing: {}".format(final), stage=stage)
        if backup is not None and not backup.is_file():
            return Result.fail(
                "Old model is missing after publish: {}".format(backup),
                stage=stage,
            )

        rows = _read_rows(log_path)
        if backup is not None:
            rewritten = False
            for index in range(len(rows) - 1, -1, -1):
                if rows[index][1] == final.name:
                    rows[index] = (rows[index][0], backup.name)
                    rewritten = True
                    break
            if not rewritten:
                rows.append((previous_stamp, backup.name))
        rows.append((new_stamp, final.name))
        _write_rows(log_path, rows)
        return Result.success(
            "Published: {}".format(final),
            stage=stage,
            data={"final": str(final), "backup": str(backup) if backup else ""},
        )
    except Exception as exc:
        return Result.fail("Publish failed: {}".format(exc), stage=stage)


def _same_volume(final: Path, pending: Path) -> bool:
    if os.name == "nt":
        return final.resolve().drive.lower() == pending.resolve().drive.lower()
    try:
        return os.stat(final.parent).st_dev == os.stat(pending.parent).st_dev
    except OSError:
        return True
