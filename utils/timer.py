from PySide6.QtCore import QTimer, Signal, QObject


class Timer(QObject):
    time_updated = Signal(int)
    time_finished = Signal()

    def __init__(self, total_seconds: int = 10800):
        super().__init__()
        self.total_seconds = total_seconds
        self.remaining_seconds = total_seconds
        self._timer = QTimer()
        self._timer.timeout.connect(self._tick)
        self._is_running = False

    def _tick(self):
        self.remaining_seconds -= 1
        self.time_updated.emit(self.remaining_seconds)
        if self.remaining_seconds <= 0:
            self.stop()
            self.time_finished.emit()

    def start(self):
        if not self._is_running:
            self._timer.start(1000)
            self._is_running = True

    def stop(self):
        if self._is_running:
            self._timer.stop()
            self._is_running = False

    def pause(self):
        self.stop()

    def resume(self):
        self.start()

    def reset(self, total_seconds: int = None):
        self.stop()
        if total_seconds:
            self.total_seconds = total_seconds
        self.remaining_seconds = self.total_seconds
        self.time_updated.emit(self.remaining_seconds)

    @staticmethod
    def format_time(seconds: int) -> str:
        hours = seconds // 3600
        minutes = (seconds % 3600) // 60
        secs = seconds % 60
        return f"{hours:02d}:{minutes:02d}:{secs:02d}"

    @property
    def is_running(self) -> bool:
        return self._is_running

    @property
    def elapsed_seconds(self) -> int:
        return self.total_seconds - self.remaining_seconds
