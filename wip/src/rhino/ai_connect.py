# -*- coding: utf-8 -*-
"""AI 的連線起點。用 runpy.run_path 執行這個檔，回傳的 `ai` 就是操作入口。

R2B 與 R2O 的內部套件同名，所以每次都先清掉快取再載入這個產品的程式。
兩個產品可以在同一段程式交替使用：每次呼叫前會換回自己的模組。
"""
import functools
import importlib.util
import os
import sys

_here = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location(
    "_loopflow_isolate", os.path.join(_here, "entrypoints", "_isolate.py")
)
_isolate = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_isolate)
_isolate.isolate_src(os.path.dirname(_here))

from rhino import ai  # noqa: E402

ai.prepare()

_modules = {}


def _remember():
    _modules.clear()
    _modules.update(
        (name, module)
        for name, module in sys.modules.items()
        if name.split(".")[0] in ("rhino", "foundation")
    )


def _own_modules(function):
    @functools.wraps(function)
    def call(*args, **kwargs):
        if sys.modules.get("rhino.ai") is not ai:
            _isolate.isolate_src(os.path.dirname(_here))
            sys.modules.update(_modules)
        try:
            return function(*args, **kwargs)
        finally:
            _remember()

    return call


_remember()
for _name in ("run", "status", "commands", "guide"):
    setattr(ai, _name, _own_modules(getattr(ai, _name)))
