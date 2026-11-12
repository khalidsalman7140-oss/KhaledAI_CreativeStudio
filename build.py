#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
build.py - بناء التطبيق التنفيذي المستقل لنظام Windows.
ينتج مجلد dist/KhaledAI_CreativeStudio مع ملف KhaledAI.exe قابل للتشغيل دون Python.
ملف التثبيت Setup.exe يُبنى لاحقًا بـ Inno Setup باستخدام build/KhaledAI_Setup.iss
"""
import subprocess, sys, os, shutil

HERE = os.path.dirname(os.path.abspath(__file__))

def run(cmd):
    print(">>", " ".join(cmd))
    r = subprocess.run(cmd, cwd=HERE)
    if r.returncode != 0:
        raise SystemExit(f"فشل الأمر: {cmd[0]} (كود {r.returncode})")

def main():
    if shutil.which("pyinstaller") is None:
        run([sys.executable, "-m", "pip", "install", "pyinstaller"])
    run([
        sys.executable, "-m", "PyInstaller",
        "--noconfirm", "--clean", "--windowed", "--name", "KhaledAI",
        "--add-data", "assets;assets",
        "--add-data", "plugins;plugins",
        "--hidden-import", "mediapipe",
        "--hidden-import", "cv2",
        "--hidden-import", "pyqtgraph.opengl",
        "--icon", "assets/images/app_icon.ico",
        "app.py",
    ])
    print("تم البناء. المخرجات في dist/KhaledAI")
    print("لإنشاء Setup.exe: ثبّت Inno Setup ثم افتح build/KhaledAI_Setup.iss واضغط Compile")

if __name__ == "__main__":
    main()
