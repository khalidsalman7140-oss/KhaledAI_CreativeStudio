# -*- coding: utf-8 -*-
"""توليد تصاميم الأسماء المزخرفة (عربي/إنجليزي) على QPixmap."""
import math
from PySide6.QtCore import Qt, QPointF, QRectF
from PySide6.QtGui import QPixmap, QPainter, QFont, QColor, QPen, QRadialGradient, QLinearGradient, QPainterPath

PALETTES = {
    "gold":   [QColor("#FFD700"), QColor("#B8860B"), QColor("#FFF8DC")],
    "silver": [QColor("#E8E8E8"), QColor("#909090"), QColor("#FFFFFF")],
    "neon":   [QColor("#00F5FF"), QColor("#7B2FFF"), QColor("#FF2EC4")],
    "rose":   [QColor("#FF4D6D"), QColor("#C9184A"), QColor("#FFB3C1")],
    "space":  [QColor("#4361EE"), QColor("#7209B7"), QColor("#4CC9F0")],
}

def _glow(p, path, color, passes=6):
    for i in range(passes, 0, -1):
        p.setPen(QPen(color, 2 + i*3))
        p.setBrush(Qt.NoBrush)
        p.drawPath(path)

def render_name(name, style="gold", w=900, h=420):
    """يولّد تصميم الاسم بنمط معيّن. يدعم العربية عبر Qt (تشكيل تلقائي)."""
    pm = QPixmap(w, h)
    pm.fill(Qt.transparent)
    p = QPainter(pm)
    p.setRenderHint(QPainter.Antialiasing)

    if style == "space":
        g = QRadialGradient(w/2, h/2, w/2)
        g.setColorAt(0, QColor("#141b3d")); g.setColorAt(1, QColor("#05060f"))
        p.fillRect(pm.rect(), g)
        for _ in range(140):
            import random
            x, y = random.randint(0, w), random.randint(0, h)
            p.setPen(QPen(QColor(255,255,255, random.randint(60,220)), random.choice([1,1,2])))
            p.drawPoint(x, y)

    pal = PALETTES.get(style, PALETTES["gold"])
    grad = QLinearGradient(0, 0, w, h)
    grad.setColorAt(0, pal[0]); grad.setColorAt(0.5, pal[1]); grad.setColorAt(1, pal[2])

    font = QFont("Arial", 110, QFont.Black)
    font.setStyleHint(QFont.AnyStyle)
    path = QPainterPath()
    path.addText(QPointF(w/2, h/2), font, name)
    r = path.boundingRect()
    path.translate(-r.center() + QPointF(w/2, h/2))

    if style == "neon":
        _glow(p, path, pal[0], 8)
    elif style == "rose":
        p.setPen(QPen(pal[2], 14, Qt.SolidLine, Qt.RoundCap))
        p.drawPath(path)
    p.setPen(QPen(pal[1], 3))
    p.setBrush(grad)
    p.drawPath(path)

    if style in ("rose", "gold"):
        # قلوب وزخارف صغيرة حول الاسم
        col = pal[0] if style == "rose" else QColor("#FF4D6D")
        for k in range(8):
            a = 2*math.pi*k/8
            cx, cy = w/2 + 0.42*w*math.cos(a), h/2 + 0.42*h*math.sin(a)
            s = 3
            hp = QPainterPath()
            for t in [i*0.2 for i in range(32)]:
                x = 16*math.sin(t)**3; y = 13*math.cos(t)-5*math.cos(2*t)-2*math.cos(3*t)-math.cos(4*t)
                pt = QPointF(cx + x*s, cy - y*s)
                hp.moveTo(pt) if t == 0 else hp.lineTo(pt)
            p.fillPath(hp, col)
    p.end()
    return pm
