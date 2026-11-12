# -*- coding: utf-8 -*-
"""نظام الإضافات: تحميل ملفات Python من مجلد plugins/ مع واجهة موحدة.

كل إضافة تحدّد: meta = {"name":..., "version":...} ودالة activate(app_context).
"""
import os, importlib.util, traceback

class PluginManager:
    def __init__(self, plugins_dir, context=None):
        self.dir = plugins_dir
        self.ctx = context or {}
        self.loaded = []
        self.errors = []

    def load_all(self):
        if not os.path.isdir(self.dir): return
        for fn in sorted(os.listdir(self.dir)):
            if not fn.endswith(".py") or fn.startswith("_"): continue
            path = os.path.join(self.dir, fn)
            name = fn[:-3]
            try:
                spec = importlib.util.spec_from_file_location(f"khaled_plugin_{name}", path)
                mod = importlib.util.module_from_spec(spec)
                spec.loader.exec_module(mod)
                meta = getattr(mod, "meta", {"name": name, "version": "0.1"})
                if hasattr(mod, "activate"):
                    mod.activate(self.ctx)
                self.loaded.append({"file": fn, "name": meta.get("name", name),
                                    "version": meta.get("version", "?")})
            except Exception:
                self.errors.append({"file": fn, "trace": traceback.format_exc()})
