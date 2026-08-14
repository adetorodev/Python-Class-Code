"""Equalizer presets and band-gain management (numpy DSP helpers)."""

import numpy as np

from database.models import EQ_BANDS, EQ_PRESETS


class Equalizer:
    """Five-band equalizer with presets."""

    BANDS = EQ_BANDS
    PRESETS = EQ_PRESETS

    def __init__(self):
        self.band_gains = [0.0, 0.0, 0.0, 0.0, 0.0]
        self.preset_name = "Flat"
        self.enabled = False

    def apply_preset(self, name):
        preset = self.PRESETS.get(name)
        if preset is None:
            return
        self.preset_name = preset.name
        self.band_gains = list(preset.gains)
        self.enabled = True
        return self.band_gains

    def set_band_gain(self, band_index, gain_db):
        if 0 <= band_index < len(self.band_gains):
            self.band_gains[band_index] = float(gain_db)
            self.enabled = any(abs(g) > 0.05 for g in self.band_gains)

    def reset(self):
        self.band_gains = [0.0] * len(self.BANDS)
        self.preset_name = "Flat"
        self.enabled = False

    def overall_gain(self):
        """A single 0..1 factor derived from the band gains (playback hint)."""
        avg_db = sum(self.band_gains) / len(self.band_gains) if self.band_gains else 0.0
        factor = 10 ** (avg_db / 20.0)
        return float(np.clip(factor, 0.0, 2.0))

    @staticmethod
    def process_audio(samples, band_gains, sample_rate=44100):
        """
        Apply band gains to a mono numpy float array using an FFT filter bank.
        Returns the processed samples (float32). This is a real DSP pass that
        can be used to render an equalized copy of a WAV stream.
        """
        if samples is None or len(samples) == 0:
            return samples

        spectrum = np.fft.rfft(samples)
        freqs = np.fft.rfftfreq(len(samples), 1.0 / sample_rate)

        n = len(band_gains)
        edges = Equalizer._band_edges(EQ_BANDS, sample_rate)

        for i in range(n):
            lo, hi = edges[i]
            mask = (freqs >= lo) & (freqs < hi)
            gain = 10 ** (band_gains[i] / 20.0)
            spectrum[mask] *= gain

        processed = np.fft.irfft(spectrum, n=len(samples))
        peak = np.max(np.abs(processed)) or 1.0
        if peak > 1.0:
            processed = processed / peak * 0.98
        return processed.astype(np.float32)

    @staticmethod
    def _band_edges(bands, sample_rate):
        center = bands + [sample_rate / 2.0]
        edges = []
        for i in range(len(bands)):
            lo = 0 if i == 0 else (bands[i - 1] * bands[i]) ** 0.5
            hi = (bands[i] * center[i + 1]) ** 0.5
            edges.append((lo, hi))
        return edges