# 開発パターン集

## 1. tkinter固有の注意点

### 1.1 背景透過

Linux X11環境では `wm_attributes('-transparentcolor', color)` でキーカラー透過を実現。Waylandでは動作しない場合があるため、`-alpha` によるフォールバックを実装済み。

### 1.2 最前面表示

`root.attributes('-topmost', True)` と `root.overrideredirect(True)` を併用。`overrideredirect(True)` によりタイトルバーが消えるため、ドラッグ移動を独自実装している。

### 1.3 タイマー更新

`root.after(1000, callback)` で1秒間隔のコールバックを実現。`time.sleep()` はGUIスレッドをブロックするため使用禁止。

## 2. 状態管理

タイマー状態（TimerState）はUIから独立した `timer_core.py` で管理。UIは状態を参照して表示を更新する単方向フロー。

## 3. 過去の問題事例

| 問題 | 原因 | 対策 |
| ---- | ---- | ---- |
