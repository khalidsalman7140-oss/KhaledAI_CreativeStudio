# -*- coding: utf-8 -*-
"""لوحة الرسم ثنائية الأبعاد + محرك تصحيح الأشكال."""
import math
from PySide6.QtCore import Qt, QPointF, Signal
from PySide6.QtGui import QPainter, QPen, QColor, QPixmap, QPainterPath, QFont, QFontDatabase
from PySide6.QtWidgets import QWidget

def fit_circle(points):
    """أصغر مربعات: إرجاع (cx, cy, r) أو None."""
    if len(points) < 8: return None
    xs = [p.x() for p in points]; ys = [p.y() for p in points]
    mx, my = sum(xs)/len(xs), sum(ys)/len(ys)
    r = sum(math.hypot(x-mx, y-my) for x, y in zip(xs, ys))/len(xs)
    if r < 10: return None
    dev = sum(abs(math.hypot(x-mx, y-my)-r) for x, y in zip(xs, ys))/len(xs)
    return (mx, my, r) if dev/r < 0.25 else None

def fit_line(points):
    """هل النقاط خط مستقيم؟"""
    if len(points) < 6: return None
    p0, p1 = points[0], points[-1]
    d = math.hypot(p1.x()-p0.x(), p1.y()-p0.y())
    if d < 20: return None
    dev = 0
    for p in points[::max(1, len(points)//20)]:
        dev += abs((p1.x()-p0.x())*(p0.y()-p.y) - (p0.x()-p.x())*(p1.y()-p0.y()))/d
    return (p0, p1) if dev < 6 else None

class DrawingCanvas(QWidget):
    drawing_changed = Signal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setMinimumSize(400, 300)
        self.setMouseTracking(True)
        self.color = QColor(230, 57, 70)
        self.brush_size = 4
        self.tool = "pen"            # pen | line | rect | circle | heart | star | flower | house | text | erase
        self.strokes = []            # [{"points": [...], "color": QColor, "width": int, "shape": (kind, params)}]
        self._current = None
        self._start = None
        self.background_color = QColor(15, 18, 34)
        self.show_grid = False
        self._font_id = None

    # ---------- أدوات ----------
    def set_tool(self, t): self.tool = t
    def set_color(self, c): self.color = QColor(c)
    def undo(self):
        if self.strokes: self.strokes.pop(); self.update()
    def redo(self):
        # نسخة مبسطة: نعيد فقط إن لدينا سجل (يُخزن في الإصدارات القادمة)
        pass
    def clear(self): self.strokes.clear(); self.update()

    # ---------- مسار الشكل ----------
    @staticmethod
    def _heart_path(cx, cy, s):
        path = QPainterPath()
        for t in [i*0.05 for i in range(126)]:
            x = 16*math.sin(t)**3
            y = 13*math.cos(t)-5*math.cos(2*t)-2*math.cos(3*t)-math.cos(4*t)
            pt = QPointF(cx + x*s, cy - y*s)
            if t == 0: path.moveTo(pt)
            else: path.lineTo(pt)
        path.closeSubpath()
        return path

    @staticmethod
    def _star_path(cx, cy, r_out, r_in, n=5):
        path = QPainterPath()
        pts = []
        for i in range(2*n):
            r = r_out if i % 2 == 0 else r_in
            a = math.pi/2 + i*math.pi/n
            pts.append(QPointF(cx + r*math.cos(a), cy - r*math.sin(a)))
        path.moveTo(pts[0])
        for p in pts[1:]: path.lineTo(p)
        path.closeSubpath()
        return path

    @staticmethod
    def _flower_path(cx, cy, r, petals=8):
        path = QPainterPath()
        for k in range(petals):
            a = 2*math.pi*k/petals
            pc = QPointF(cx + 0.6*r*math.cos(a), cy + 0.6*r*math.sin(a))
            path.addEllipse(pc, 0.45*r, 0.22*r)
        path.addEllipse(QPointF(cx, cy), 0.22*r, 0.22*r)
        return path

    @staticmethod
    def _house_path(x, y, w, h):
        path = QPainterPath()
        path.addRect(x, y + h*0.35, w, h*0.65)
        path.moveTo(x - w*0.08, y + h*0.38)
        path.lineTo(x + w/2, y)
        path.lineTo(x + w*1.08, y + h*0.38)
        path.closeSubpath()
        path.addRect(x + w*0.4, y + h*0.6, w*0.2, h*0.4)   # باب
        path.addRect(x + w*0.1, y + h*0.5, w*0.18, h*0.2)  # نافذة
        path.addRect(x + w*0.72, y + h*0.5, w*0.18, h*0.2)
        return path

    # ---------- رسم ----------
    def _stroke_shape(self, start, end):
        tool = self.tool
        if tool == "line":
            return ("line", (start, end))
        if tool == "rect":
            return ("rect", (start, end))
        if tool == "circle":
            r = math.hypot(end.x()-start.x(), end.y()-start.y())/2
            c = QPointF((start.x()+end.x())/2, (start.y()+end.y())/2)
            return ("circle", (c, r))
        if tool == "heart":
            s = math.hypot(end.x()-start.x(), end.y()-start.y())/16
            return ("heart", (start.x(), start.y(), s))
        if tool == "star":
            r = math.hypot(end.x()-start.x(), end.y()-start.y())
            return ("star", (start.x(), start.y(), r, r*0.45))
        if tool == "flower":
            r = math.hypot(end.x()-start.x(), end.y()-start.y())
            return ("flower", (start.x(), start.y(), r))
        if tool == "house":
            return ("house", (start.x(), start.y(), abs(end.x()-start.x()) or 80, abs(end.y()-start.y()) or 80))
        return None

    def _draw_stroke(self, p, stroke):
        pen = QPen(stroke["color"], stroke["width"], Qt.SolidLine, Qt.RoundCap, Qt.RoundJoin)
        p.setPen(pen)
        shape = stroke.get("shape")
        pts = stroke["points"]
        if shape:
            kind, prm = shape
            if kind == "line": p.drawLine(prm[0], prm[1])
            elif kind == "rect": p.drawRect(QRectF(prm[0], prm[1]).normalized())
            elif kind == "circle": p.drawEllipse(prm[0], prm[1], prm[1])
            elif kind == "heart": p.drawPath(self._heart_path(*prm))
            elif kind == "star": p.drawPath(self._star_path(*prm))
            elif kind == "flower": p.drawPath(self._flower_path(*prm))
            elif kind == "house": p.drawPath(self._house_path(*prm))
            elif kind == "text":
                p.setFont(QFont("Arial", prm[2]))
                p.drawText(QPointF(prm[0], prm[1]), prm[3])
            return
        if stroke["tool"] == "erase":
            p.setPen(QPen(self.background_color, stroke["width"]*3, Qt.SolidLine, Qt.RoundCap))
        for i in range(1, len(pts)):
            p.drawLine(pts[i-1], pts[i])

    def paintEvent(self, e):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        p.fillRect(self.rect(), self.background_color)
        if self.show_grid:
            p.setPen(QPen(QColor(255,255,255,18), 1))
            for x in range(0, self.width(), 40): p.drawLine(x, 0, x, self.height())
            for y in range(0, self.height(), 40): p.drawLine(0, y, self.width(), y)
        for s in self.strokes:
            self._draw_stroke(p, s)
        if self._current:
            self._draw_stroke(p, self._current)
        p.end()

    # ---------- إدخال الماوس ----------
    def mousePressEvent(self, e):
        if e.button() != Qt.LeftButton: return
        pos = e.position()
        if self.tool == "text": return
        self._start = pos
        if self.tool in ("pen", "erase"):
            self._current = {"points":[pos], "color":QColor(self.color),
                             "width":self.brush_size, "tool":self.tool}
        else:
            self._current = {"points":[pos], "color":QColor(self.color),
                             "width":self.brush_size, "tool":self.tool,
                             "shape":self._stroke_shape(pos, pos)}
        self.update()

    def mouseMoveEvent(self, e):
        if self._current is None: return
        pos = e.position()
        if self.tool in ("pen", "erase"):
            self._current["points"].append(pos)
        else:
            self._current["shape"] = self._stroke_shape(self._start, pos)
            self._current["points"] = [self._start, pos]
        self.update()

    def mouseReleaseEvent(self, e):
        if self._current is None: return
        pos = e.position()
        if self.tool in ("pen", "erase"):
            self._current["points"].append(pos)
            c = fit_circle(self._current["points"])
            if self.tool == "pen" and c and len(self._current["points"]) > 25:
                self._current["shape"] = ("circle", (QPointF(c[0], c[1]), c[2]))
        else:
            self._current["shape"] = self._stroke_shape(self._start, pos)
        self.strokes.append(self._current)
        self._current = None
        self.drawing_changed.emit()
        self.update()

    # ---------- رسم من الكاميرا ----------
    def add_point_from_air(self, nx, ny):
        """إضافة نقطة من إيماءة الإصبع (إحداثيات نسبية 0..1)."""
        pos = QPointF(nx*self.width(), ny*self.height())
        if self._current is None:
            self._current = {"points":[pos], "color":QColor(self.color),
                             "width":self.brush_size, "tool":"pen"}
        else:
            self._current["points"].append(pos)
        self.update()

    def finish_air_stroke(self):
        if self._current:
            self.strokes.append(self._current)
            c = fit_circle(self._current["points"])
            if c and len(self._current["points"]) > 25:
                self.strokes[-1]["shape"] = ("circle", (QPointF(c[0], c[1]), c[2]))
            self._current = None
            self.drawing_changed.emit()
            self.update()

    def add_text(self, x, y, text, size=48):
        self.strokes.append({"points":[QPointF(x, y)], "color":QColor(self.color),
                             "width":1, "tool":"text",
                             "shape":("text", (x, y, size, text))})
        self.drawing_changed.emit()
        self.update()

    def export_png(self, path):
        pm = QPixmap(self.size())
        self.render(pm)
        pm.save(path, "PNG")
