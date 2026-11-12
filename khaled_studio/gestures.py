# -*- coding: utf-8 -*-
"""تعريف الإيماءات ومعالجتها.

كل إيماءة = دالة تأخذ نتائج MediaPipe Hands وتعيد حدثًا (اسم الأمر).
يمكن للمستخدم إعادة ربط الإيماءات من شاشة الإعدادات.
"""
import math

# فهارس أصابع MediaPipe
TIP = {"thumb":4, "index":8, "middle":12, "ring":16, "pinky":20}
PIP = {"thumb":3, "index":6, "middle":10, "ring":14, "pinky":18}

def _dist(a, b):
    return math.hypot(a.x - b.x, a.y - b.y)

def finger_extended(lm, finger):
    return lm[TIP[finger]].y < lm[PIP[finger]].y - 0.02

def detect_gesture(lm):
    """يعيد اسم الإيماءة من 21 نقطة لاند مارك."""
    ext = {f: finger_extended(lm, f) for f in ("index", "middle", "ring", "pinky")}
    idx_tip, thb_tip = lm[TIP["index"]], lm[TIP["thumb"]]
    pinch = _dist(idx_tip, thb_tip) < 0.05
    only_index = ext["index"] and not (ext["middle"] or ext["ring"] or ext["pinky"])
    peace = ext["index"] and ext["middle"] and not (ext["ring"] or ext["pinky"])
    fist = not any(ext.values())
    open_palm = all(ext.values())

    if pinch:            return "pinch"        # التقاط / تحديد
    if peace:            return "peace"        # تغيير اللون
    if fist:             return "fist"         # محو
    if open_palm:        return "palm"         # تحريك الشكل
    if only_index:       return "draw"         # رسم
    return None

# ربط افتراضي قابل للتخصيص: إيماءة -> أمر
DEFAULT_BINDINGS = {
    "draw":  "أداة الرسم الحر",
    "pinch": "تحديد/التقاط",
    "peace": "تغيير اللون",
    "fist":  "مسح آخر خط",
    "palm":  "تحريك الشكل",
}
