"""Audio playback engine wrapping pygame.mixer with a queue and Qt signals."""

import os

import pygame

from PyQt6.QtCore import QObject, QTimer, pyqtSignal


class Player(QObject):
    """Controls playback via pygame.mixer.music and manages the song queue."""

    positionChanged = pyqtSignal(int)      # ms
    trackChanged = pyqtSignal(int)         # queue index
    stateChanged = pyqtSignal(str)         # playing | paused | stopped
    trackEnded = pyqtSignal()              # automatic advance

    def __init__(self, parent=None):
        super().__init__(parent)
        self._init_mixer()

        self.queue = []            # list of Song objects
        self.index = -1
        self.volume = 0.8
        self.shuffle = False
        self.repeat = False
        self.fade_ms = 800

        self._playing = False
        self._paused = False

        self._poll = QTimer(self)
        self._poll.timeout.connect(self._on_poll)
        self._poll.start(200)

    def _init_mixer(self):
        try:
            if not pygame.mixer.get_init():
                pygame.mixer.init()
        except Exception:
            pass

    # ----- queue helpers -----

    def set_queue(self, songs, start_index=0):
        self.queue = list(songs)
        self.index = start_index if songs else -1

    def clear_queue(self):
        self.queue = []
        self.index = -1

    def current_song(self):
        if 0 <= self.index < len(self.queue):
            return self.queue[self.index]
        return None

    def set_shuffle(self, enabled):
        self.shuffle = enabled

    def set_repeat(self, enabled):
        self.repeat = enabled

    # ----- playback -----

    def play_song(self, song):
        """Load and play a specific song, setting the queue index."""
        if song is None or not os.path.exists(song.file_path):
            return

        try:
            pygame.mixer.music.load(song.file_path)
        except Exception:
            return

        if song.id in [s.id for s in self.queue]:
            self.index = [s.id for s in self.queue].index(song.id)

        self._play()
        self.trackChanged.emit(self.index)
        self.trackEnded.emit()

    def play_queue(self, songs, start_index=0):
        self.set_queue(songs, start_index)
        if self.queue:
            self.play_song(self.queue[self.index])

    def play(self):
        if not self.queue:
            return
        if self.index < 0:
            self.index = 0
        self.play_song(self.queue[self.index])

    def _play(self):
        pygame.mixer.music.set_volume(self.volume)
        try:
            pygame.mixer.music.play(fade_ms=self.fade_ms)
        except TypeError:
            pygame.mixer.music.play()
        self._playing = True
        self._paused = False
        self.stateChanged.emit("playing")

    def pause(self):
        pygame.mixer.music.pause()
        self._paused = True
        self.stateChanged.emit("paused")

    def resume(self):
        pygame.mixer.music.unpause()
        self._paused = False
        self.stateChanged.emit("playing")

    def stop(self):
        try:
            pygame.mixer.music.fadeout(self.fade_ms)
        except Exception:
            pygame.mixer.music.stop()
        self._playing = False
        self._paused = False
        self.stateChanged.emit("stopped")

    def next_track(self, manual=True):
        if not self.queue:
            return
        if manual and self.shuffle:
            self._pick_random()
        else:
            if self.index + 1 >= len(self.queue):
                if self.repeat:
                    self.index = 0
                else:
                    self.stop()
                    return
            else:
                self.index += 1
        self.play_song(self.queue[self.index])

    def previous_track(self):
        if not self.queue:
            return
        self.index = (self.index - 1) % len(self.queue)
        self.play_song(self.queue[self.index])

    def _pick_random(self):
        import random
        if len(self.queue) > 1:
            new = random.randint(0, len(self.queue) - 1)
            while new == self.index:
                new = random.randint(0, len(self.queue) - 1)
            self.index = new

    # ----- controls -----

    def set_volume(self, value):
        self.volume = max(0.0, min(1.0, float(value)))
        pygame.mixer.music.set_volume(self.volume)

    def seek(self, ms):
        try:
            pygame.mixer.music.set_pos(ms / 1000.0)
        except Exception:
            pass

    def get_position_ms(self):
        pos = pygame.mixer.music.get_pos()
        return max(0, pos)

    def is_playing(self):
        return self._playing and not self._paused

    # ----- polling -----

    def _on_poll(self):
        if not self._playing or self._paused:
            return

        self.positionChanged.emit(self.get_position_ms())

        song = self.current_song()
        duration_ms = int((song.duration or 0) * 1000)
        if duration_ms > 0 and self.get_position_ms() >= duration_ms - 150:
            self.next_track(manual=False)