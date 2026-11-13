
# -*- coding: utf-8 -*-
"""الواجهة الرئيسية: منطقتان - الكاميرا/أنا، ومساحة الإبداع."""

import os
import json

from PySide6.QtCore import Qt, QTimer, QSize, QSettings
from PySide6.QtGui import (
    QAction, QPixmap, QImage, QIcon, QPainter,
    QColor, QFont, QPalette
)
from PySide6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QSplitter, QHBoxLayout,
    QVBoxLayout, QToolBar, QPushButton, QColorDialog, QComboBox,
    QLabel, QSlider, QFileDialog, QMessageBox, QDialog,
    QLineEdit, QListWidget, QTabWidget, QCheckBox,
    QDialogButtonBox, QGraphicsView, QGraphicsScene
)

from .canvas import DrawingCanvas
from .camera import CameraThread
from .gestures import DEFAULT_BINDINGS
from .three_d import Scene3D
from .names import render_name
from .audio import AudioManager
from .plugins import PluginManager
from . import assets_manager


BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
APP_TITLE = "Khaled AI Creative Studio"


class VideoLabel(QLabel):
    def __init__(self):
        super().__init__("شغّل الكاميرا لبدء الرسم بالإيماءات")
        self.setAlignment(Qt.AlignCenter)
        self.setMinimumSize(320, 240)
        self.setStyleSheet(
            "background:#0a0e1a;color:#8aa;border-radius:10px;"
        )

    def show_frame(self, rgb):
        h, w, _ = rgb.shape
        img = QImage(rgb.data, w, h, 3 * w, QImage.Format_RGB888)
        pm = QPixmap.fromImage(img).scaled(
            self.size(),
            Qt.KeepAspectRatio,
            Qt.SmoothTransformation
        )
        self.setPixmap(pm)


class NameDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("الكتابة والزخرفة الذكية")
        self.setMinimumSize(760, 560)

        lay = QVBoxLayout(self)
        row = QHBoxLayout()

        self.name_edit = QLineEdit()
        self.name_edit.setPlaceholderText(
            "اكتب أي اسم (خالد، محمد، Khaled...)"
        )

        self.style_combo = QComboBox()
        self.style_combo.addItems([
            "gold: ذهبي فاخر",
            "silver: فضي",
            "neon: نيون مضيء",
            "rose: وردي رومانسي",
            "space: فضائي"
        ])

        gen = QPushButton("توليد التصميم")
        gen.clicked.connect(self.generate)

        row.addWidget(self.name_edit, 2)
        row.addWidget(self.style_combo, 1)
        row.addWidget(gen)
        lay.addLayout(row)

        self.preview = QLabel("")
        self.preview.setAlignment(Qt.AlignCenter)
        self.preview.setStyleSheet(
            "background:#11182b;border-radius:12px;"
        )
        lay.addWidget(self.preview, 1)

        btns = QDialogButtonBox(
            QDialogButtonBox.Ok | QDialogButtonBox.Cancel
        )
        btns.accepted.connect(self.accept)
        btns.rejected.connect(self.reject)
        lay.addWidget(btns)

        self._pm = None

    def generate(self):
        name = self.name_edit.text().strip()

        if not name:
            QMessageBox.warning(self, "تنبيه", "اكتب اسمًا أولًا")
            return

        style = self.style_combo.currentText().split(":")[0]
        self._pm = render_name(name, style)

        self.preview.setPixmap(
            self._pm.scaled(
                self.preview.size() * 0.95,
                Qt.KeepAspectRatio,
                Qt.SmoothTransformation
            )
        )


class AboutDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("الهوية والحقوق")
        self.setMinimumSize(520, 640)

        lay = QVBoxLayout(self)

        photo_path = os.path.join(BASE, "assets", "images", "khaled.jpg")

        if os.path.exists(photo_path):
            pm = QPixmap(photo_path).scaled(
                300, 300,
                Qt.KeepAspectRatioByExpanding,
                Qt.SmoothTransformation
            )

            lbl = QLabel()
            lbl.setPixmap(pm)
            lbl.setFixedSize(300, 300)
            lbl.setStyleSheet(
                "border-radius:150px;border:3px solid #e63946;"
            )
            lay.addWidget(lbl, alignment=Qt.AlignCenter)

        t = QLabel("Khaled AI Creative Studio")
        t.setStyleSheet(
            "font-size:26px;font-weight:900;color:#e63946;"
        )
        t.setAlignment(Qt.AlignCenter)

        sub = QLabel(
            "© 2026 جميع الحقوق محفوظة للمهندس خالد سلمان.\n"
            "رقم التواصل: 783701365"
        )
        sub.setAlignment(Qt.AlignCenter)
        sub.setStyleSheet(
            "font-size:15px;color:#dde;line-height:1.8;"
        )

        lay.addWidget(t)
        lay.addWidget(sub)


class GestureDialog(QDialog):
    def __init__(self, parent=None, bindings=None):
        super().__init__(parent)
        self.setWindowTitle("تخصيص الإيماءات")

        if bindings is None:
            bindings = DEFAULT_BINDINGS

        lay = QVBoxLayout(self)
        self.rows = {}

        gestures = [
            ("draw", "إصبع واحد = رسم"),
            ("pinch", "قرص الإصبع = تحديد"),
            ("peace", "إصبعان = تغيير اللون"),
            ("fist", "قبضة = مسح آخر خط"),
            ("palm", "كف مفتوح = تحريك")
        ]

        for g, label in gestures:
            e = QLineEdit(bindings.get(g, ""))
            self.rows[g] = e
            lay.addWidget(QLabel(label))
            lay.addWidget(e)

        btns = QDialogButtonBox(
            QDialogButtonBox.Ok | QDialogButtonBox.Cancel
        )
        btns.accepted.connect(self.accept)
        btns.rejected.connect(self.reject)
        lay.addWidget(btns)


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()

        self.setWindowTitle(APP_TITLE)
        self.resize(1400, 850)

        self.settings = QSettings(
            "KhaledSalman",
            "KhaledAICreativeStudio"
        )

        self.audio = AudioManager()
        self.audio.load()

        self.bindings = dict(DEFAULT_BINDINGS)
        self.cam = None
        self._air_drawing = False

        splitter = QSplitter(Qt.Horizontal)

        # الجهة الأولى: أنا والكاميرا
        left = QWidget()
        ll = QVBoxLayout(left)

        self.video = VideoLabel()
        self.cam_status = QLabel("الكاميرا متوقفة")
        self.cam_status.setStyleSheet("color:#ffb703;")

        btnrow = QHBoxLayout()
        self.btn_cam = QPushButton("تشغيل الكاميرا")
        self.btn_cam.clicked.connect(self.toggle_camera)
        btnrow.addWidget(self.btn_cam)

        ll.addWidget(self.video, 1)
        ll.addLayout(btnrow)
        ll.addWidget(self.cam_status)

        # الجهة الثانية: مساحة الإبداع
        right = QWidget()
        rl = QVBoxLayout(right)

        self.tabs = QTabWidget()
        self.canvas = DrawingCanvas()
        self.scene3d = Scene3D()
        self.library = self._build_library()

        self.tabs.addTab(self.canvas, "الرسم")
        self.tabs.addTab(self.scene3d, "المجسمات 3D")
        self.tabs.addTab(self.library, "المكتبة")

        rl.addWidget(self.tabs, 1)

        splitter.addWidget(left)
        splitter.addWidget(right)
        splitter.setSizes([480, 920])

        self.setCentralWidget(splitter)

        self._build_toolbar()
        self._build_menus()
        self._load_plugins()

    # ---------- المكتبة ----------
    def _build_library(self):
        w = QWidget()
        lay = QVBoxLayout(w)

        row = QHBoxLayout()

        self.search_edit = QLineEdit()
        self.search_edit.setPlaceholderText("ابحث في المكتبة...")
        self.search_edit.textChanged.connect(self._fill_library)

        self.cat_combo = QComboBox()
        self.cat_combo.addItem("كل الفئات")

        for c in assets_manager.CATEGORIES.values():
            self.cat_combo.addItem(c["title_ar"])

        self.cat_combo.currentIndexChanged.connect(
            self._fill_library
        )

        row.addWidget(self.search_edit, 2)
        row.addWidget(self.cat_combo, 1)

        self.listw = QListWidget()
        self.listw.itemDoubleClicked.connect(self._use_item)

        lay.addLayout(row)
        lay.addWidget(self.listw)

        self._fill_library()
        return w

    def _fill_library(self):
        self.listw.clear()

        items = assets_manager.search(self.search_edit.text())
        ci = self.cat_combo.currentIndex()

        if ci > 0:
            cat_ar = self.cat_combo.currentText()
            items = [
                i for i in items
                if i["category_ar"] == cat_ar
            ]

        count = len(items)

        for it in items:
            self.listw.addItem(
                f"🎨 [{it['category_ar']}] {it['name']}"
            )

        total = (
            assets_manager.count_items()
            + len(assets_manager.load_external_designs())
        )

        self.listw.addItem(
            f"— العدد المعروض: {count} | "
            f"الإجمالي الفعلي الحالي: {total} "
            f"(قابلة للتوسع دون حد) —"
        )

    def _use_item(self, item):
        txt = item.text()

        if "قلب" in txt:
            self.canvas.set_tool("heart")
            self.tabs.setCurrentWidget(self.canvas)

        elif "نجمة" in txt:
            self.canvas.set_tool("star")
            self.tabs.setCurrentWidget(self.canvas)

        elif (
            "ورد" in txt or "زهر" in txt
            or "ياسمين" in txt or "توليب" in txt
        ):
            self.canvas.set_tool("flower")
            self.tabs.setCurrentWidget(self.canvas)

        elif "منزل" in txt or "قصر" in txt:
            self.canvas.set_tool("house")
            self.tabs.setCurrentWidget(self.canvas)

        elif "كرة" in txt or "مكعب" in txt or "هرم" in txt:
            self.tabs.setCurrentWidget(self.scene3d)

        self.audio.play()

    # ---------- الشريط ----------
    def _build_toolbar(self):
        tb = QToolBar("أدوات")
        tb.setToolButtonStyle(Qt.ToolButtonTextOnly)
        self.addToolBar(tb)

        def add(txt, fn):
            a = QAction(txt, self)
            a.triggered.connect(fn)
            tb.addAction(a)
            return a

        add("قلم", lambda: self.canvas.set_tool("pen"))
        add("خط", lambda: self.canvas.set_tool("line"))
        add("مستطيل", lambda: self.canvas.set_tool("rect"))
        add("دائرة", lambda: self.canvas.set_tool("circle"))
        add("قلب", lambda: self.canvas.set_tool("heart"))
        add("نجمة", lambda: self.canvas.set_tool("star"))
        add("زهرة", lambda: self.canvas.set_tool("flower"))
        add("منزل", lambda: self.canvas.set_tool("house"))
        add("مسّاحة", lambda: self.canvas.set_tool("erase"))
        add("تراجع", self.canvas.undo)
        add("مسح الكل", self.canvas.clear)
        add("لون", self.pick_color)

        self.size_slider = QSlider(Qt.Horizontal)
        self.size_slider.setRange(1, 30)
        self.size_slider.setValue(4)
        self.size_slider.valueChanged.connect(
            lambda v: setattr(self.canvas, "brush_size", v)
        )
        tb.addWidget(self.size_slider)

    def _build_menus(self):
        m = self.menuBar()

        filem = m.addMenu("ملف")

        a = QAction("حفظ المشروع...", self)
        a.triggered.connect(self.save_project)
        filem.addAction(a)

        a = QAction("فتح مشروع...", self)
        a.triggered.connect(self.open_project)
        filem.addAction(a)

        a = QAction("تصدير PNG...", self)
        a.triggered.connect(self.export_png)
        filem.addAction(a)

        filem.addSeparator()

        a = QAction("خروج", self)
        a.triggered.connect(self.close)
        filem.addAction(a)

        toolm = m.addMenu("أدوات")

        a = QAction("كتابة اسم مزخرف...", self)
        a.triggered.connect(self.name_dialog)
        toolm.addAction(a)

        a = QAction("إضافة نص على اللوحة...", self)
        a.triggered.connect(self.add_text)
        toolm.addAction(a)

        setm = m.addMenu("الإعدادات")

        self.chk_sound = QCheckBox("تفعيل الأصوات")
        self.chk_sound.setChecked(True)
        self.chk_sound.toggled.connect(self.audio.set_enabled)

        setm.addAction("تفعيل الأصوات").triggered.connect(
            lambda: self.audio.set_enabled(not self.audio.enabled)
        )
        setm.addAction("مستوى الصوت").triggered.connect(self.set_volume)
        setm.addAction("تخصيص الإيماءات...").triggered.connect(
            self.gesture_dialog
        )
        setm.addAction("اختيار الكاميرا...").triggered.connect(
            self.pick_camera
        )

        helpm = m.addMenu("مساعدة")
        helpm.addAction("حول / الحقوق").triggered.connect(
            lambda: AboutDialog(self).exec()
        )

    # ---------- كاميرا ----------
    def toggle_camera(self):
        if self.cam and self.cam.isRunning():
            self.cam.stop()
            self.btn_cam.setText("تشغيل الكاميرا")
            return

        idx = int(self.settings.value("camera_index", 0))
        self.cam = CameraThread(idx)

        self.cam.frame_ready.connect(self.video.show_frame)

        self.cam.hand_detected.connect(
            lambda f: self.cam_status.setText(
                "اليد مرصودة - ارسم بإصبعك"
                if f else "أظهر يدك أمام الكاميرا"
            )
        )

        self.cam.gesture.connect(self.on_gesture)

        self.cam.error.connect(
            lambda msg: (
                self.cam_status.setText(msg),
                QMessageBox.warning(self, "الكاميرا", msg)
            )
        )

        self.cam.start()
        self.btn_cam.setText("إيقاف الكاميرا")

    def on_gesture(self, g):
        if g == "draw":
            self._air_drawing = True

        elif g == "fist":
            self.canvas.undo()
            self._air_drawing = False

        elif g == "peace":
            colors = [
                "#e63946", "#2a9d8f", "#e9c46a",
                "#4361ee", "#f72585", "#ffd700"
            ]

            current = self.canvas.color.name()

            i = (
                (colors.index(current) + 1) % len(colors)
                if current in colors else 0
            )

            self.canvas.set_color(colors[i])

        elif g == "pinch" or g == "palm":
            if self._air_drawing:
                self.canvas.finish_air_stroke()
                self._air_drawing = False

        if not self.cam:
            return

        try:
            self.cam.fingertip.disconnect()
        except Exception:
            pass

        self.cam.fingertip.connect(self._air_point)

    def _air_point(self, p):
        if self._air_drawing:
            self.canvas.add_point_from_air(*p)

    def pick_camera(self):
        from PySide6.QtWidgets import QInputDialog

        i, ok = QInputDialog.getInt(
            self,
            "الكاميرا",
            "رقم الكاميرا (0 = الافتراضية):",
            0, 0, 8
        )

        if ok:
            self.settings.setValue("camera_index", i)

    # ---------- وظائف ----------
    def pick_color(self):
        c = QColorDialog.getColor()
        if c.isValid():
            self.canvas.set_color(c)

    def set_volume(self):
        from PySide6.QtWidgets import QInputDialog

        v, ok = QInputDialog.getDouble(
            self, "الصوت", "المستوى (0-1):",
            self.audio.volume, 0, 1, 2
        )

        if ok:
            self.audio.set_volume(v)

    def gesture_dialog(self):
        d = GestureDialog(self, self.bindings)

        if d.exec():
            self.bindings = {
                g: e.text()
                for g, e in d.rows.items()
            }

    def name_dialog(self):
        d = NameDialog(self)

        if d.exec() and d._pm is not None:
            path, _ = QFileDialog.getSaveFileName(
                self,
                "حفظ تصميم الاسم",
                "name_art.png",
                "PNG (*.png)"
            )

            if path:
                d._pm.save(path)

    def add_text(self):
        from PySide6.QtWidgets import QInputDialog

        t, ok = QInputDialog.getText(
            self, "نص", "اكتب النص:"
        )

        if ok and t:
            self.canvas.set_color("#ffd700")
            self.canvas.add_text(80, 120, t)

    def save_project(self):
        path, _ = QFileDialog.getSaveFileName(
            self, "حفظ", "project.kai", "KAI (*.kai)"
        )

        if not path:
            return

        data = {
            "strokes": [
                {
                    "points": [
                        [p.x(), p.y()] for p in s["points"]
                    ],
                    "color": s["color"].name(),
                    "width": s["width"],
                    "tool": s["tool"],
                    "shape": None
                }
                for s in self.canvas.strokes
            ]
        }

        with open(path, "w", encoding="utf-8") as f:
            json.dump(data, f)

    def open_project(self):
        path, _ = QFileDialog.getOpenFileName(
            self, "فتح", "", "KAI (*.kai)"
        )

        if not path:
            return

        with open(path, encoding="utf-8") as f:
            data = json.load(f)

        from PySide6.QtCore import QPointF

        self.canvas.strokes = [
            {
                "points": [
                    QPointF(*p) for p in s["points"]
                ],
                "color": QColor(s["color"]),
                "width": s["width"],
                "tool": s["tool"]
            }
            for s in data["strokes"]
        ]

        self.canvas.update()

    def export_png(self):
        path, _ = QFileDialog.getSaveFileName(
            self, "تصدير", "artwork.png", "PNG (*.png)"
        )

        if path:
            self.canvas.export_png(path)

    def _load_plugins(self):
        pm = PluginManager(
            os.path.join(BASE, "plugins"),
            context={"register_tool": lambda name, key: None}
        )

        pm.load_all()
        self._plugins = pm

    def closeEvent(self, e):
        if self.cam and self.cam.isRunning():
            self.cam.stop()

        e.accept()


def main():
    import sys

    app = QApplication(sys.argv)
    app.setLayoutDirection(Qt.RightToLeft)
    app.setStyle("Fusion")

    pal = app.palette()
    pal.setColor(QPalette.Window, QColor("#0d1120"))
    pal.setColor(QPalette.WindowText, QColor("#e8ecf8"))
    pal.setColor(QPalette.Base, QColor("#131a2e"))
    pal.setColor(QPalette.Text, QColor("#e8ecf8"))
    pal.setColor(QPalette.Button, QColor("#1c2540"))
    pal.setColor(QPalette.ButtonText, QColor("#e8ecf8"))
    pal.setColor(QPalette.Highlight, QColor("#e63946"))

    app.setPalette(pal)

    w = MainWindow()
    w.show()

    return app.exec()


# تشغيل التطبيق عند استدعاء الملف كحزمة
if __name__ == "__main__":
    main()
