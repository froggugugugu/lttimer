"""LTタイマーの設定データモデル."""

import json
from dataclasses import asdict, dataclass
from pathlib import Path


@dataclass
class TimerConfig:
    """タイマー設定を管理するデータクラス.

    Attributes:
        timer_minutes: タイマー値（分）。5〜60の範囲。
        font_name: 表示フォント名。
        font_size: フォントサイズ。正の整数。
    """

    timer_minutes: int = 5
    font_name: str = "monospace"
    font_size: int = 48
    opacity: float = 0.8

    def __post_init__(self) -> None:
        if not (5 <= self.timer_minutes <= 60):
            msg = "timer_minutes は 5〜60 の範囲で指定してください"
            raise ValueError(msg)
        if self.font_size <= 0:
            msg = "font_size は正の整数で指定してください"
            raise ValueError(msg)
        if not (0.1 <= self.opacity <= 1.0):
            msg = "opacity は 0.1〜1.0 の範囲で指定してください"
            raise ValueError(msg)

    def to_seconds(self) -> int:
        """タイマー値を秒に変換する."""
        return self.timer_minutes * 60

    def save(self, path: Path) -> None:
        """設定をJSONファイルに保存する."""
        path.write_text(json.dumps(asdict(self), indent=2, ensure_ascii=False))

    @classmethod
    def load(cls, path: Path) -> "TimerConfig":
        """JSONファイルから設定を読み込む. ファイルが無い/不正な場合はデフォルト値を返す."""
        try:
            data = json.loads(path.read_text())
            return cls(**data)
        except (FileNotFoundError, json.JSONDecodeError, TypeError, ValueError):
            return cls()
