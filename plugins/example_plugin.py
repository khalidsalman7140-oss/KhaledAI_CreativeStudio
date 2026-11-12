# -*- coding: utf-8 -*-
"""إضافة نموذجية: تأثير ورود متساقطة."""
meta = {"name": "تأثير الورود المتساقطة", "version": "1.0", "author": "Khaled AI"}

def activate(ctx):
    # مثال: تسجيل أداة جديدة في لوحة الرسم عبر context
    reg = ctx.get("register_tool")
    if reg:
        reg("وردة متساقطة", "plugin:falling_rose")
