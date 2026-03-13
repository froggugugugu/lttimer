"""TimerConfig データモデルのユニットテスト."""

import json

import pytest

from timer_config import TimerConfig


class TestTimerConfigDefaults:
    """デフォルト値のテスト."""

    def test_default_timer_minutes(self):
        config = TimerConfig()
        assert config.timer_minutes == 5

    def test_default_font_name(self):
        config = TimerConfig()
        assert config.font_name == "monospace"

    def test_default_font_size(self):
        config = TimerConfig()
        assert config.font_size == 48

    def test_default_opacity(self):
        config = TimerConfig()
        assert config.opacity == 0.8


class TestTimerConfigValidation:
    """バリデーションのテスト."""

    def test_timer_minutes_below_minimum_raises(self):
        with pytest.raises(ValueError, match="timer_minutes"):
            TimerConfig(timer_minutes=4)

    def test_timer_minutes_at_minimum(self):
        config = TimerConfig(timer_minutes=5)
        assert config.timer_minutes == 5

    def test_timer_minutes_above_maximum_raises(self):
        with pytest.raises(ValueError, match="timer_minutes"):
            TimerConfig(timer_minutes=61)

    def test_timer_minutes_at_maximum(self):
        config = TimerConfig(timer_minutes=60)
        assert config.timer_minutes == 60

    def test_font_size_zero_raises(self):
        with pytest.raises(ValueError, match="font_size"):
            TimerConfig(font_size=0)

    def test_font_size_negative_raises(self):
        with pytest.raises(ValueError, match="font_size"):
            TimerConfig(font_size=-1)

    def test_font_size_positive(self):
        config = TimerConfig(font_size=1)
        assert config.font_size == 1

    def test_opacity_below_minimum_raises(self):
        with pytest.raises(ValueError, match="opacity"):
            TimerConfig(opacity=0.05)

    def test_opacity_above_maximum_raises(self):
        with pytest.raises(ValueError, match="opacity"):
            TimerConfig(opacity=1.1)

    def test_opacity_at_minimum(self):
        config = TimerConfig(opacity=0.1)
        assert config.opacity == 0.1

    def test_opacity_at_maximum(self):
        config = TimerConfig(opacity=1.0)
        assert config.opacity == 1.0


class TestTimerConfigMutation:
    """設定値の変更テスト."""

    def test_change_timer_minutes(self):
        config = TimerConfig()
        config.timer_minutes = 30
        assert config.timer_minutes == 30

    def test_change_font_name(self):
        config = TimerConfig()
        config.font_name = "Arial"
        assert config.font_name == "Arial"

    def test_change_font_size(self):
        config = TimerConfig()
        config.font_size = 72
        assert config.font_size == 72


class TestTimerConfigToSeconds:
    """秒変換メソッドのテスト."""

    def test_default_to_seconds(self):
        config = TimerConfig()
        assert config.to_seconds() == 300

    def test_custom_to_seconds(self):
        config = TimerConfig(timer_minutes=10)
        assert config.to_seconds() == 600

    def test_max_to_seconds(self):
        config = TimerConfig(timer_minutes=60)
        assert config.to_seconds() == 3600


class TestTimerConfigPersistence:
    """設定ファイルの保存・読み込みテスト."""

    def test_save_and_load(self, tmp_path):
        path = tmp_path / "config.json"
        config = TimerConfig(timer_minutes=10, font_name="Arial", font_size=72, opacity=0.5)
        config.save(path)
        loaded = TimerConfig.load(path)
        assert loaded.timer_minutes == 10
        assert loaded.font_name == "Arial"
        assert loaded.font_size == 72
        assert loaded.opacity == 0.5

    def test_load_missing_file_returns_default(self, tmp_path):
        path = tmp_path / "nonexistent.json"
        config = TimerConfig.load(path)
        assert config.timer_minutes == 5
        assert config.font_name == "monospace"
        assert config.font_size == 48
        assert config.opacity == 0.8

    def test_load_invalid_json_returns_default(self, tmp_path):
        path = tmp_path / "bad.json"
        path.write_text("not json")
        config = TimerConfig.load(path)
        assert config.timer_minutes == 5

    def test_load_invalid_values_returns_default(self, tmp_path):
        path = tmp_path / "bad_values.json"
        path.write_text(json.dumps({"timer_minutes": 999, "font_name": "x", "font_size": 10, "opacity": 0.5}))
        config = TimerConfig.load(path)
        assert config.timer_minutes == 5

    def test_saved_file_is_valid_json(self, tmp_path):
        path = tmp_path / "config.json"
        TimerConfig().save(path)
        data = json.loads(path.read_text())
        assert "timer_minutes" in data
        assert "opacity" in data
