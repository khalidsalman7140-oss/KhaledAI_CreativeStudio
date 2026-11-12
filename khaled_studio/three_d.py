# -*- coding: utf-8 -*-
"""مساحة العمل ثلاثية الأبعاد باستخدام pyqtgraph/OpenGL (حقيقي 3D)."""
import numpy as np
from PySide6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QComboBox, QColorDialog, QLabel, QSlider
from PySide6.QtCore import Qt
from PySide6.QtGui import QColor

SHAPES = {"مكعب": "cube", "كرة": "sphere", "هرم": "pyramid", "أسطوانة": "cylinder", "مخروط": "cone", "مجرّة": "galaxy"}

class Scene3D(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self._items = []
        lay = QVBoxLayout(self)
        bar = QHBoxLayout()
        self.shape_combo = QComboBox(); self.shape_combo.addItems(list(SHAPES))
        add_btn = QPushButton("إضافة للمشهد")
        add_btn.clicked.connect(self.add_current)
        color_btn = QPushButton("لون المجسم")
        color_btn.clicked.connect(self.pick_color)
        bg_btn = QPushButton("خلفية")
        bg_btn.clicked.connect(self.pick_bg)
        self.rot_slider = QSlider(Qt.Horizontal); self.rot_slider.setRange(0, 360); self.rot_slider.setValue(30)
        self.rot_slider.valueChanged.connect(self.rotate_all)
        bar.addWidget(QLabel("المجسم:")); bar.addWidget(self.shape_combo)
        bar.addWidget(add_btn); bar.addWidget(color_btn); bar.addWidget(bg_btn)
        bar.addWidget(QLabel("تدوير:")); bar.addWidget(self.rot_slider)
        lay.addLayout(bar)
        self.view_container = QWidget(); lay.addWidget(self.view_container, 1)
        self._view = None
        self._try_make_view()
        self._bg = QColor("#0a0e1a")

    # ننشئ GLViewWidget فعليًا؛ إن غابت المكتبة نعرض بديلًا صادقًا
    def _try_make_view(self):
        try:
            from pyqtgraph.opengl import GLViewWidget
            from PySide6.QtWidgets import QVBoxLayout as _V
            v = GLViewWidget()
            v.setCameraPosition(distance=30)
            _V(self.view_container).addWidget(v)
            self._view = v
        except Exception:
            from PySide6.QtWidgets import QLabel
            QLabel("مكتبة OpenGL غير متاحة - ثبّت PyOpenGL وpyqtgraph لتفعيل المعاينة ثلاثية الأبعاد",
                   self.view_container)

    def add_current(self):
        if self._view is None: return
        from pyqtgraph.opengl import MeshData, GLMeshItem
        from pyqtgraph.opengl.MeshData import cylinder, sphere
        kind = SHAPES[self.shape_combo.currentText()]
        try:
            if kind == "cube":
                md = MeshData.cube(rows=4, cols=4, sizes=(3, 3, 3))
            elif kind == "sphere":
                md = sphere(rows=24, cols=24, radius=2.2)
            elif kind == "cylinder":
                md = cylinder(rows=24, cols=24, radius=[2.0, 2.0], length=5)
            elif kind == "pyramid":
                v = np.array([[0,0,3],[2,0,-2],[-2,0,-2],[0,2,-2],[0,-2,-2]], float)
                f = np.array([[0,1,3],[0,3,2],[0,2,4],[0,4,1],[1,4,2],[1,2,3]])
                md = MeshData(vertexes=v, faces=f)
            elif kind == "cone":
                md = cylinder(rows=24, cols=24, radius=[0.1, 2.2], length=5)
            else:  # galaxy = حلزون نقطي
                pts = []
                for i in range(1200):
                    t = i*0.12
                    r = 0.12*t
                    pts.append([r*math_cos(t), r*math_sin(t), 0.05*(i%7-3)])
                from pyqtgraph.opengl import GLScatterPlotItem
                it = GLScatterPlotItem(pos=np.array(pts, float),
                                       color=(1, 0.8, 0.4, 1), size=3)
                self._view.addItem(it); self._items.append(it); return
            it = GLMeshItem(meshdata=md, smooth=True, color=(0.8, 0.3, 0.35, 1),
                            shader="shaded", glOptions="opaque")
            self._view.addItem(it)
            self._items.append(it)
        except Exception:
            pass

    def pick_color(self):
        c = QColorDialog.getColor()
        if c.isValid() and self._items:
            try:
                self._items[-1].setColor((c.redF(), c.greenF(), c.blueF(), 1))
            except Exception:
                pass

    def pick_bg(self):
        c = QColorDialog.getColor(self._bg)
        if c.isValid():
            self._bg = c
            if self._view is not None:
                try: self._view.setBackgroundColor((c.redF(), c.greenF(), c.blueF()))
                except Exception: pass

    def rotate_all(self, deg):
        import math
        for it in self._items:
            try: it.rotate(2, 0, 1, 0)
            except Exception: pass

def math_cos(x): return __import__("math").cos(x)
def math_sin(x): return __import__("math").sin(x)
