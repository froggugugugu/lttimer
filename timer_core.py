"""タイマーコアロジック.

UI非依存の純粋なクラス/関数として実装。
カウントダウンタイマーの状態管理と色判定を提供する。
"""

from enum import Enum


class TimerState(Enum):
    """タイマーの状態."""

    IDLE = "idle"
    RUNNING = "running"
    PAUSED = "paused"
    EXPIRED = "expired"


class TimerColor(Enum):
    """タイマーの色判定結果.

    残り3分超: NORMAL(白), 1分超~3分以下: WARNING(黄),
    0秒超~1分以下: CRITICAL(赤), 0秒: EXPIRED(赤).
    """

    NORMAL = "normal"
    WARNING = "warning"
    CRITICAL = "critical"
    EXPIRED = "expired"


class Timer:
    """カウントダウンタイマー.

    状態遷移:
        IDLE -> start() -> RUNNING -> stop() -> PAUSED
        RUNNING -> (time=0) -> EXPIRED
        PAUSED -> start() -> RUNNING
        RUNNING/PAUSED/EXPIRED -> reset() -> IDLE
    """

    def __init__(self, duration_seconds: int) -> None:
        self._duration = duration_seconds
        self._remaining = duration_seconds
        self._state = TimerState.IDLE

    @property
    def state(self) -> TimerState:
        """現在の状態."""
        return self._state

    @property
    def remaining_seconds(self) -> int:
        """残り秒数."""
        return self._remaining

    @property
    def color(self) -> TimerColor:
        """現在の残り時間に基づく色判定."""
        if self._remaining <= 0:
            return TimerColor.EXPIRED
        if self._remaining <= 60:
            return TimerColor.CRITICAL
        if self._remaining <= 180:
            return TimerColor.WARNING
        return TimerColor.NORMAL

    def start(self) -> None:
        """タイマーを開始/再開する."""
        if self._state in (TimerState.IDLE, TimerState.PAUSED):
            self._state = TimerState.RUNNING

    def stop(self) -> None:
        """タイマーを一時停止する."""
        if self._state == TimerState.RUNNING:
            self._state = TimerState.PAUSED

    def reset(self) -> None:
        """タイマーを初期状態にリセットする."""
        self._remaining = self._duration
        self._state = TimerState.IDLE

    def tick(self) -> None:
        """1秒経過を処理する. RUNNING状態でのみ有効."""
        if self._state != TimerState.RUNNING:
            return
        if self._remaining > 0:
            self._remaining -= 1
        if self._remaining == 0:
            self._state = TimerState.EXPIRED


def format_time(seconds: int) -> str:
    """秒数をMM:SS形式のゼロパディング文字列に変換する."""
    minutes = seconds // 60
    secs = seconds % 60
    return f"{minutes:02d}:{secs:02d}"
