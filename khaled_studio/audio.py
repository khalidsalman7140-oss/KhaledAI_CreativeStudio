# -*- coding: utf-8 -*-
"""مدير الصوت الاختياري (أصوات خفيفة + تحكم كامل)."""
import os
from PySide6.QtMultimedia import QSoundEffect
from PySide6.QtCore import QUrl, QSettings

ASSETS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets")

class AudioManager:
    def __init__(self):
        self.enabled = True
        self.volume = 0.6
        self._sounds = {}

    def load(self):
        p = os.path.join(ASSETS, "sounds", "click.wav")
        if os.path.exists(p):
            s = QSoundEffect()
            s.setSource(QUrl.fromLocalFile(p))
            s.setVolume(self.volume)
            self._sounds["click"] = s

    def play(self, name="click"):
        if not self.enabled: return
        s = self._sounds.get(name)
        if s: s.play()

    def set_enabled(self, v): self.enabled = v
    def set_volume(self, v):
        self.volume = v
        for s in self._sounds.values(): s.setVolume(v)
