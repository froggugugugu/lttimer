"""タイマーコアロジックのユニットテスト."""

import pytest

from timer_core import TimerState, TimerColor, Timer, format_time


class TestTimerInitialization:
    """初期状態のテスト."""

    def test_initial_state_is_idle(self):
        """初期状態でタイマーの状態が IDLE である."""
        timer = Timer(300)
        assert timer.state == TimerState.IDLE

    def test_initial_remaining_seconds(self):
        """初期状態でタイマー値が正しく設定される."""
        timer = Timer(300)
        assert timer.remaining_seconds == 300

    def test_initial_remaining_seconds_custom(self):
        """任意の秒数で初期化できる."""
        timer = Timer(600)
        assert timer.remaining_seconds == 600


class TestStateTransitions:
    """状態遷移のテスト."""

    def test_start_transitions_idle_to_running(self):
        """start() で状態が IDLE -> RUNNING に遷移."""
        timer = Timer(300)
        timer.start()
        assert timer.state == TimerState.RUNNING

    def test_stop_transitions_running_to_paused(self):
        """stop() で状態が RUNNING -> PAUSED に遷移."""
        timer = Timer(300)
        timer.start()
        timer.stop()
        assert timer.state == TimerState.PAUSED

    def test_start_from_paused_transitions_to_running(self):
        """PAUSED 状態から start() で RUNNING に遷移."""
        timer = Timer(300)
        timer.start()
        timer.stop()
        timer.start()
        assert timer.state == TimerState.RUNNING

    def test_reset_from_running(self):
        """reset() で初期タイマー値に戻り状態が IDLE になる."""
        timer = Timer(300)
        timer.start()
        timer.tick()
        timer.reset()
        assert timer.state == TimerState.IDLE
        assert timer.remaining_seconds == 300

    def test_reset_from_paused(self):
        """PAUSED 状態から reset() で IDLE に戻る."""
        timer = Timer(300)
        timer.start()
        timer.tick()
        timer.stop()
        timer.reset()
        assert timer.state == TimerState.IDLE
        assert timer.remaining_seconds == 300

    def test_reset_from_expired(self):
        """EXPIRED 状態から reset() で IDLE に戻る."""
        timer = Timer(1)
        timer.start()
        timer.tick()
        assert timer.state == TimerState.EXPIRED
        timer.reset()
        assert timer.state == TimerState.IDLE
        assert timer.remaining_seconds == 1


class TestTick:
    """tick() のテスト."""

    def test_tick_decrements_remaining_seconds(self):
        """tick() で残り時間が1秒減少."""
        timer = Timer(300)
        timer.start()
        timer.tick()
        assert timer.remaining_seconds == 299

    def test_tick_at_zero_becomes_expired(self):
        """残り1秒で tick() すると 0 になり EXPIRED になる."""
        timer = Timer(1)
        timer.start()
        timer.tick()
        assert timer.remaining_seconds == 0
        assert timer.state == TimerState.EXPIRED

    def test_tick_does_not_go_below_zero(self):
        """残り0秒で tick() しても負にならない."""
        timer = Timer(1)
        timer.start()
        timer.tick()
        timer.tick()
        assert timer.remaining_seconds == 0

    def test_tick_ignored_when_idle(self):
        """IDLE 状態では tick() が無視される."""
        timer = Timer(300)
        timer.tick()
        assert timer.remaining_seconds == 300

    def test_tick_ignored_when_paused(self):
        """PAUSED 状態では tick() が無視される."""
        timer = Timer(300)
        timer.start()
        timer.stop()
        timer.tick()
        assert timer.remaining_seconds == 300


class TestColorJudgment:
    """色判定ロジックのテスト."""

    def test_normal_when_above_180_seconds(self):
        """残り181秒で NORMAL."""
        timer = Timer(181)
        assert timer.color == TimerColor.NORMAL

    def test_warning_at_180_seconds(self):
        """残り180秒で WARNING."""
        timer = Timer(180)
        assert timer.color == TimerColor.WARNING

    def test_warning_at_61_seconds(self):
        """残り61秒で WARNING."""
        timer = Timer(61)
        assert timer.color == TimerColor.WARNING

    def test_critical_at_60_seconds(self):
        """残り60秒で CRITICAL."""
        timer = Timer(60)
        assert timer.color == TimerColor.CRITICAL

    def test_critical_at_1_second(self):
        """残り1秒で CRITICAL."""
        timer = Timer(1)
        assert timer.color == TimerColor.CRITICAL

    def test_expired_at_0_seconds(self):
        """残り0秒で EXPIRED."""
        timer = Timer(1)
        timer.start()
        timer.tick()
        assert timer.color == TimerColor.EXPIRED


class TestFormatTime:
    """format_time() のテスト."""

    def test_format_5_minutes(self):
        """300秒 -> '05:00'."""
        assert format_time(300) == "05:00"

    def test_format_0_seconds(self):
        """0秒 -> '00:00'."""
        assert format_time(0) == "00:00"

    def test_format_61_seconds(self):
        """61秒 -> '01:01'."""
        assert format_time(61) == "01:01"

    def test_format_9_seconds(self):
        """9秒 -> '00:09' (ゼロパディング)."""
        assert format_time(9) == "00:09"

    def test_format_599_seconds(self):
        """599秒 -> '09:59'."""
        assert format_time(599) == "09:59"

    def test_format_3600_seconds(self):
        """3600秒 -> '60:00'."""
        assert format_time(3600) == "60:00"
