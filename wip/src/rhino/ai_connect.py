# -*- coding: utf-8 -*-
"""AI 的連線起點。用 runpy.run_path 執行這個檔，回傳的 `ai` 就是操作入口。

R2B 與 R2O 的內部套件同名，所以每次都先清掉快取再載入這個產品的程式。
"""
import importlib.util
import os

_here = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location(
    "_loopflow_isolate", os.path.join(_here, "entrypoints", "_isolate.py")
)
_isolate = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_isolate)
_isolate.isolate_src(os.path.dirname(_here))

from rhino import ai  # noqa: E402

ai.prepare()
