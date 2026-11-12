@echo off
chcp 65001 >nul
title Khaled AI Creative Studio - تثبيت التبعيات
echo ============================================
echo   Khaled AI Creative Studio
echo   تثبيت تبعيات بيئة التطوير (للمطور فقط)
echo ============================================
echo.
python --version >nul 2>&1
if errorlevel 1 (
    echo [خطأ] Python غير مثبت. حمّله من https://python.org وفعّل خيار Add to PATH
    pause
    exit /b 1
)
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
if errorlevel 1 (
    echo.
    echo [خطأ] فشل التثبيت. راجع الرسائل أعلاه.
) else (
    echo.
    echo [نجاح] تم تثبيت كل التبعيات. شغّل التطبيق بأمر: python app.py
)
pause
