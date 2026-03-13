# データモデル

## スキーマ配置

`timer_config.py` — `TimerConfig` dataclass

## スキーマ詳細

### TimerConfig

| フィールド | 型 | デフォルト | 備考 |
| ---------- | -- | ---------- | ---- |
| timer_minutes | int | 5 | 5〜60の範囲 |
| font_name | str | "monospace" | システムフォント名 |
| font_size | int | 48 | 正の整数 |

メソッド:
- `to_seconds() -> int` — タイマー値を秒に変換

### TimerState (Enum)

| 値 | 説明 |
| -- | ---- |
| IDLE | 初期状態 |
| RUNNING | カウントダウン中 |
| PAUSED | 一時停止中 |
| EXPIRED | 時間切れ |

### TimerColor (Enum)

| 値 | 条件 | 表示色 |
| -- | ---- | ------ |
| NORMAL | 残り3分超 | 白 (#FFFFFF) |
| WARNING | 残り1分超〜3分以下 | 黄 (#FFD700) |
| CRITICAL | 残り0秒超〜1分以下 | 赤 (#FF3333) |
| EXPIRED | 残り0秒 | 赤 (#FF3333) |

## バリデーションルール

| 対象 | ルール |
| ---- | ------ |
| timer_minutes | 5 ≤ n ≤ 60（ValueError） |
| font_size | n > 0（ValueError） |
