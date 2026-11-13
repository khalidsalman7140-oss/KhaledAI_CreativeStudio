
# -*- coding: utf-8 -*-
"""خيط الكاميرا: التقاط الإطارات وتتبع اليد عبر MediaPipe."""

import time
import numpy as np
from PySide6.QtCore import QThread, Signal


class CameraThread(QThread):
    frame_ready = Signal(object)
    gesture = Signal(str)
    fingertip = Signal(tuple)
    hand_detected = Signal(bool)
    error = Signal(str)

    def __init__(self, camera_index=0, parent=None):
        super().__init__(parent)
        self._running = True
        self.camera_index = camera_index
        self._smooth = None
        self._hands = None
        self._capture = None

    def _smooth_point(self, point, alpha=0.35):
        current = np.array(point, dtype=float)

        if self._smooth is None:
            self._smooth = current
        else:
            self._smooth = (
                alpha * current
                + (1 - alpha) * self._smooth
            )

        return tuple(self._smooth.tolist())

    def run(self):
        cap = None
        hands = None

        try:
            import cv2
            import mediapipe as mp

            # واجهة MediaPipe الصحيحة
            hands_api = mp.solutions.hands
            drawing_utils = mp.solutions.drawing_utils

            from .gestures import detect_gesture, TIP

            # فتح الكاميرا
            cap = cv2.VideoCapture(self.camera_index, cv2.CAP_DSHOW)

            if not cap.isOpened():
                cap.release()
                cap = cv2.VideoCapture(self.camera_index)

            if not cap.isOpened():
                self.error.emit(
                    "تعذر فتح الكاميرا. تأكد من توصيلها "
                    "وعدم استخدامها في تطبيق آخر."
                )
                return

            self._capture = cap

            # تقليل حجم الإطارات لتحسين الأداء
            cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
            cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)

            hands = hands_api.Hands(
                static_image_mode=False,
                max_num_hands=1,
                model_complexity=1,
                min_detection_confidence=0.6,
                min_tracking_confidence=0.5
            )

            self._hands = hands
            self._smooth = None

            while self._running:
                ok, frame = cap.read()

                if not ok:
                    time.sleep(0.02)
                    continue

                frame = cv2.flip(frame, 1)
                rgb = cv2.cvtColor(
                    frame,
                    cv2.COLOR_BGR2RGB
                )

                # معالجة اليد
                result = hands.process(rgb)

                found = bool(result.multi_hand_landmarks)

                self.hand_detected.emit(found)

                if found:
                    landmarks = (
                        result.multi_hand_landmarks[0].landmark
                    )

                    # تتبع رأس السبابة
                    tip = landmarks[TIP["index"]]

                    smooth_x, smooth_y = self._smooth_point(
                        (tip.x, tip.y)
                    )

                    self.fingertip.emit(
                        (smooth_x, smooth_y)
                    )

                    # اكتشاف الإيماءة
                    detected = detect_gesture(landmarks)

                    if detected:
                        self.gesture.emit(detected)

                    # رسم نقاط اليد واتصالاتها
                    for hand_landmarks in result.multi_hand_landmarks:
                        drawing_utils.draw_landmarks(
                            rgb,
                            hand_landmarks,
                            hands_api.HAND_CONNECTIONS
                        )

                else:
                    self._smooth = None

                self.frame_ready.emit(rgb)

        except Exception as exc:
            self.error.emit(
                f"حدث خطأ أثناء تشغيل الكاميرا: "
                f"{type(exc).__name__}: {exc}"
            )

        finally:
            if hands is not None:
                try:
                    hands.close()
                except Exception:
                    pass

            if cap is not None:
                try:
                    cap.release()
                except Exception:
                    pass

            self._hands = None
            self._capture = None

    def stop(self):
        self._running = False

        if self.isRunning():
            self.wait(3000)
