#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Khaled AI Creative Studio - نقطة التشغيل الرئيسية (وضع التطوير)."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from khaled_studio.main import main
if __name__ == "__main__":
    raise SystemExit(main())
