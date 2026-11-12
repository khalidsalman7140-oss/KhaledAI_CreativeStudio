# -*- coding: utf-8 -*-
"""خيط الكاميرا: التقاط الإطارات + تتبع اليد عبر MediaPipe."""
import os
import numpy as np
from PySide6.QtCore import QThread, Signal

class CameraThread(QThread):
    frame_ready = Signal(object)      # إطار معالج (RGB numpy)
    gesture = Signal(str)             # اسم الإيماءة المكتشفة
    fingertip = Signal(tuple)         # (x, y) نسبي [0..1] لرأس الإصبع
    hand_detected = Signal(bool)
    error = Signal(str)

    def __init__(self, camera_index=0, parent=None):
        super().__init__(parent)
        self._running = True
        self.camera_index = camera_index
        self._smooth = None
        self._mp_hands = None
        self._hands = None

    def _smooth_point(self, p, alpha=0.35):
        if self._smooth is None:
            self._smooth = np.array(p)
        else:
            self._smooth = alpha*np.array(p) + (1-alpha)*self._smooth
        return tuple(self._smooth)

    def run(self):
        try:
            import cv2
            from mediapipe import solutions as mp
        except ImportError as e:
            self.error.emit(f"مكتبات الكاميرا غير مثبتة: {e}")
            return
        self._mp_hands = mp
        cap = cv2.VideoCapture(self.camera_index)
        if not cap.isOpened():
            self.error.emit("تعذر فتح الكاميرا. تأكد من توصيلها وعدم استخدامها بتطبيق آخر.")
            return
        self._hands = mp.Hands(max_num_hands=1, min_detection_confidence=0.6,
                               min_tracking_confidence=0.5)
        from .gestures import detect_gesture, TIP
        while self._running:
            ok, frame = cap.read()
            if not ok:
                continue
            frame = cv2.flip(frame, 1)
            rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            res = self._hands.process(rgb)
            found = res.multi_hand_landmarks is not None
            self.hand_detected.emit(found)
            if found:
                lm = res.multi_hand_landmarks[0].landmark
                tip = lm[TIP["index"]]
                sx, sy = self._smooth_point((tip.x, tip.y))
                self.fingertip.emit((sx, sy))
                g = detect_gesture(lm)
                if g:
                    self.gesture.emit(g)
                for l in res.multi_hand_landmarks:
                    self._mp_hands.drawing_utils.draw_landmarks(
                        rgb, l, self._mp_hands.HAND_CONNECTIONS)
            self.frame_ready.emit(rgb)
        cap.release()
        self._hands.close()

    def stop(self):
        self._running = False
        self.wait(2000)
