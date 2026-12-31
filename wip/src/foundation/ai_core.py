# -*- coding: utf-8 -*-
"""AI 入口的共用部分：指令清單、回傳格式、說明檔。不依賴 Rhino。R2B 與 R2O 各有一份相同內容。"""
from __future__ import annotations

import traceback
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Callable, Dict, Iterable, List, Mapping, Optional

from foundation.result import Result

MAX_ITEMS = 200
_STATUS = {
    "success": "ok",
    "waiting": "waiting",
    "blocked": "blocked",
    "cancel": "cancelled",
    "fail": "failed",
}


@dataclass(frozen=True)
class Command:
    """run 收到具名答案，回傳 Result。答案以外的名稱會被拒絕。"""

    name: str
    summary: str
    run: Callable[..., Result]
    answers: Mapping[str, str] = field(default_factory=dict)


class NeedsInput(Exception):
    """缺答案：什麼都還沒寫入。"""

    def __init__(self, *questions: dict):
        super().__init__("needs input")
        self.questions = list(questions)


def question(
    answer: str,
    message: str,
    options: Optional[Iterable[Any]] = None,
    suggested: Any = None,
) -> dict:
    item: Dict[str, Any] = {"answer": answer, "message": message}
    if options is not None:
        values = list(options)
        item["options"] = values[:MAX_ITEMS]
        if len(values) > MAX_ITEMS:
            item["options_total"] = len(values)
    if suggested is not None:
        item["suggested"] = suggested
    return item


def _reply(command: str, status: str, message: str, **extra: Any) -> dict:
    reply = {"command": command, "ok": status == "ok", "status": status, "message": message}
    reply.update({key: value for key, value in extra.items() if value})
    return reply


def execute(commands: Iterable[Command], name: str, given: Mapping[str, Any]) -> dict:
    """執行一個指令。任何情況都回傳 dict，不丟例外、不開視窗。"""
    known = {spec.name.lower(): spec for spec in commands}
    spec = known.get(str(name).lower())
    if spec is None:
        return _reply(
            str(name),
            "failed",
            "Unknown command '{}'. Available: {}".format(
                name, ", ".join(item.name for item in known.values())
            ),
        )
    unknown = sorted(set(given) - set(spec.answers))
    if unknown:
        return _reply(
            spec.name,
            "failed",
            "Unknown answer(s): {}. Accepted: {}. Nothing was run.".format(
                ", ".join(unknown), ", ".join(spec.answers) or "none"
            ),
        )
    try:
        result = spec.run(**given)
    except NeedsInput as exc:
        return _reply(
            spec.name,
            "needs_input",
            "Answers are needed. Nothing was written.",
            questions=exc.questions,
        )
    except Exception as exc:
        return _reply(
            spec.name, "failed", "Unexpected error: {}".format(exc), trace=traceback.format_exc()
        )
    return _reply(
        spec.name,
        _STATUS.get(result.status, "failed"),
        result.message,
        data=result.data,
    )


def describe(commands: Iterable[Command]) -> dict:
    return {
        spec.name: {"summary": spec.summary, "answers": dict(spec.answers)} for spec in commands
    }


def find_guide(names: Iterable[str], folders: Iterable[Path]) -> Optional[Path]:
    roots: List[Path] = list(folders)
    for name in names:
        for folder in roots:
            path = folder / name
            if path.is_file():
                return path
    return None


def language_names(stem_tw: str, stem_en: str, language: str) -> List[str]:
    """要的語言在前，沒有就用另一種。"""
    names = [stem_tw, stem_en]
    return names if str(language).lower().startswith("zh") else names[::-1]
