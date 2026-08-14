"""Real-time audio spectrum visualizer (numpy FFT + Qt painting)."""

import math
import random

import numpy as np

from PyQt6.QtCore import Qt, QTimer
from PyQt6.QtGui import QPainter, QColor, QLinearGradient
from PyQt6.QtWidgets import QWidget


class Visualizer(QWidget):
    """Draws animated frequency bars using FFT data (or simulated bars)."""

    BAR_COUNT = 48

    def __init__(self, parent=None):
        super().__init__(parent)
        self.samples = None
        self.sample_rate = 44100
        self.band_gains = [0.0] * 5
        self.mode = "spectrum"  # spectrum | waveform
        self._phase = 0

        self._levels = [0.02] * self.BAR_COUNT

        self.timer = QTimer(self)
        self.timer.timeout.connect(self._tick)
        self.timer.start(40)  # ~25 fps

        self.setMinimumHeight(120)

    # ----- public API -----

    def set_samples(self, samples, sample_rate):
        self.samples = samples
        self.sample_rate = sample_rate or 44100

    def set_gains(self, band_gains):
        self.band_gains = list(band_gains or [0.0] * 5)

    def set_mode(self, mode):
        self.mode = mode

    # ----- internal -----

    def _tick(self):
        self._phase += 1
        self.update()

    def _compute_spectrum(self):
        """Return a float array (BAR_COUNT) of magnitudes from FFT or simulation."""
        if self.samples is not None and len(self.samples) > 1024:
            n = min(len(self.samples), self.sample_rate // 2)
            chunk = self.samples[self._phase % max(1, len(self.samples) - n):][:n]
            spectrum = np.abs(np.fft.rfft(chunk * np.hanning(len(chunk))))
            freqs = np.fft.rfftfreq(len(chunk), 1.0 / self.sample_rate)
            log_freqs = np.logspace(
                math.log10(20), math.log10(max(freqs[-1], 1000)), self.BAR_COUNT + 1
            )
            out = []
            for i in range(self.BAR_COUNT):
                mask = (freqs >= log_freqs[i]) & (freqs < log_freqs[i + 1])
                val = spectrum[mask].mean() if mask.any() else 0.0
                out.append(min(1.0, (val * 1e5) ** 0.4))
            return out
        return self._simulate()

    def _simulate(self):
        out = []
        avg_gain = sum(self.band_gains) / 5.0 if self.band_gains else 0.0
        for i in range(self.BAR_COUNT):
            t = self._phase * 0.15
            base = abs(math.sin(t + i * 0.35)) * 0.5 + 0.2
            wobble = random.uniform(0.6, 1.2)
            boost = 1.0 + max(0.0, avg_gain) * 0.15
            out.append(min(1.0, base * wobble * boost))
        return out

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        rect = self.rect()
        painter.fillRect(rect, QColor(10, 16, 26))

        if self.mode == "waveform" and self.samples is not None:
            self._paint_waveform(painter, rect)
        else:
            self._paint_bars(painter, rect)
        painter.end()

    def _paint_bars(self, painter, rect):
        levels = self._compute_spectrum()
        width = rect.width()
        height = rect.height()
        pad = 2
        bar_w = (width - pad * (self.BAR_COUNT + 1)) / self.BAR_COUNT

        for i, level in enumerate(levels):
            target = level
            self._levels[i] += (target - self._levels[i]) * 0.35
            bar_h = self._levels[i] * (height - 8)
            x = pad + i * (bar_w + pad)
            y = rect.y() + height - bar_h

            gradient = QLinearGradient(0, y, 0, rect.y() + height)
            gradient.setColorAt(0, QColor(99, 102, 241))
            gradient.setColorAt(1, QColor(34, 211, 238))
            painter.setBrush(gradient)
            painter.setPen(Qt.PenStyle.NoPen)
            painter.drawRoundedRect(int(x), int(y), int(bar_w), int(bar_h), 2, 2)

    def _paint_waveform(self, painter, rect):
        if self.samples is None:
            return
        mid = rect.y() + rect.height() / 2
        step = max(1, len(self.samples) // rect.width())
        painter.setPen(QColor(52, 211, 153))
        points = []
        for x in range(rect.width()):
            idx = self._phase + x * step
            idx %= len(self.samples)
            points.append((x, mid - self.samples[idx] * (rect.height() - 10) / 2))
        for i in range(1, len(points)):
            painter.drawLine(int(points[i - 1][0]), int(points[i - 1][1]),
                             int(points[i][0]), int(points[i][1]))