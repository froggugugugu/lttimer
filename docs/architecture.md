# アーキテクチャ

## エントリーポイント

`lt_timer.py` — `python3 lt_timer.py` で起動

## ディレクトリ構成

```
lttimer/
├── lt_timer.py           # エントリーポイント
├── timer_core.py         # タイマーコアロジック（状態管理・色判定）
├── timer_config.py       # 設定データモデル・バリデーション
├── timer_ui.py           # UIレイヤー（tkinterウィンドウ・ダイアログ）
├── tests/
│   ├── __init__.py
│   ├── test_timer_core.py
│   └── test_timer_config.py
├── project-config.md
└── docs/
    ├── project.md
    ├── architecture.md
    ├── data-model.md
    └── development-patterns.md
```

## 依存関係

```
lt_timer.py → timer_ui.py → timer_core.py
                           → timer_config.py
```

## テスト構成

テストは `tests/` ディレクトリに配置。

| テストファイル | 対象 | テスト数 |
| -------------- | ---- | -------- |
| tests/test_timer_core.py | タイマー状態遷移・色判定・フォーマット | 26 |
| tests/test_timer_config.py | 設定バリデーション・デフォルト値 | 16 |

## ドキュメント責務

| ファイル | 責務 |
| -------- | ---- |
| docs/project.md | 技術スタック・コマンド・モジュール構成 |
| docs/architecture.md | ディレクトリ構成・テスト一覧 |
| docs/data-model.md | TimerConfig スキーマ定義 |
| docs/development-patterns.md | tkinter固有の注意点 |
