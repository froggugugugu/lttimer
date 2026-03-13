#!/usr/bin/env python3
"""LTタイマー — 背景透過・最前面表示のカウントダウンタイマー.

Usage:
    python3 lt_timer.py
"""

from pathlib import Path

from timer_config import TimerConfig
from timer_ui import TimerWindow

CONFIG_PATH = Path(__file__).parent / "lt_timer_config.json"


def main() -> None:
    config = TimerConfig.load(CONFIG_PATH)
    window = TimerWindow(config, config_path=CONFIG_PATH)
    window.run()


if __name__ == "__main__":
    main()
