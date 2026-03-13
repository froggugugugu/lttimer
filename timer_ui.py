"""LTタイマー UIレイヤー.

GTK3による背景透過・最前面表示のタイマーウィンドウと設定ダイアログ。
背景のみ透過し、文字・ボタンは不透明で表示する。
"""

import gi

gi.require_version("Gtk", "3.0")
gi.require_version("Gdk", "3.0")

from pathlib import Path

from gi.repository import Gdk, GLib, Gtk

from timer_config import TimerConfig
from timer_core import Timer, TimerColor, TimerState, format_time

# 色マッピング (R, G, B)
COLOR_MAP = {
    TimerColor.NORMAL: "#FFFFFF",
    TimerColor.WARNING: "#FFD700",
    TimerColor.CRITICAL: "#FF3333",
    TimerColor.EXPIRED: "#FF3333",
}

# ボタン定義
_BTN_CSS = """
button.timer-btn {
    background: rgba(51, 51, 51, 0.9);
    color: #FFFFFF;
    border: none;
    border-radius: 4px;
    padding: 4px 10px;
    font-size: 14px;
    min-width: 32px;
}
button.timer-btn:hover {
    background: rgba(85, 85, 85, 0.9);
}
button.close-btn {
    background: rgba(51, 51, 51, 0.9);
    color: #FF6666;
    border: none;
    border-radius: 4px;
    padding: 4px 10px;
    font-size: 14px;
    min-width: 32px;
}
button.close-btn:hover {
    background: rgba(85, 85, 85, 0.9);
    color: #FF3333;
}
"""


class SettingsDialog(Gtk.Dialog):
    """設定ダイアログ."""

    def __init__(self, parent: Gtk.Window, config: TimerConfig) -> None:
        super().__init__(title="設定", transient_for=parent, modal=True)
        self.add_buttons("キャンセル", Gtk.ResponseType.CANCEL, "OK", Gtk.ResponseType.OK)
        self.set_resizable(False)
        self.config_result: TimerConfig | None = None

        box = self.get_content_area()
        box.set_spacing(10)
        box.set_margin_top(15)
        box.set_margin_bottom(10)
        box.set_margin_start(20)
        box.set_margin_end(20)

        grid = Gtk.Grid(column_spacing=15, row_spacing=10)
        box.add(grid)

        # フォント選択
        grid.attach(Gtk.Label(label="フォント:", halign=Gtk.Align.START), 0, 0, 1, 1)
        self.font_entry = Gtk.Entry(text=config.font_name)
        self.font_entry.set_width_chars(25)
        grid.attach(self.font_entry, 1, 0, 1, 1)

        # フォントサイズ
        grid.attach(Gtk.Label(label="サイズ:", halign=Gtk.Align.START), 0, 1, 1, 1)
        self.size_spin = Gtk.SpinButton.new_with_range(12, 200, 1)
        self.size_spin.set_value(config.font_size)
        grid.attach(self.size_spin, 1, 1, 1, 1)

        # タイマー値
        grid.attach(Gtk.Label(label="時間（分）:", halign=Gtk.Align.START), 0, 2, 1, 1)
        minutes_box = Gtk.Box(spacing=10)
        self.minutes_scale = Gtk.Scale.new_with_range(
            Gtk.Orientation.HORIZONTAL, 5, 60, 1
        )
        self.minutes_scale.set_value(config.timer_minutes)
        self.minutes_scale.set_size_request(200, -1)
        self.minutes_scale.set_digits(0)
        self.minutes_label = Gtk.Label(label=f"{config.timer_minutes}分")
        self.minutes_scale.connect("value-changed", self._on_minutes_changed)
        minutes_box.pack_start(self.minutes_scale, True, True, 0)
        minutes_box.pack_start(self.minutes_label, False, False, 0)
        grid.attach(minutes_box, 1, 2, 1, 1)

        # 背景透過
        grid.attach(Gtk.Label(label="背景透過:", halign=Gtk.Align.START), 0, 3, 1, 1)
        opacity_box = Gtk.Box(spacing=10)
        self.opacity_scale = Gtk.Scale.new_with_range(
            Gtk.Orientation.HORIZONTAL, 0.0, 1.0, 0.05
        )
        self.opacity_scale.set_value(config.opacity)
        self.opacity_scale.set_size_request(200, -1)
        self.opacity_scale.set_digits(2)
        self.opacity_label = Gtk.Label(label=f"{int(config.opacity * 100)}%")
        self.opacity_scale.connect("value-changed", self._on_opacity_changed)
        opacity_box.pack_start(self.opacity_scale, True, True, 0)
        opacity_box.pack_start(self.opacity_label, False, False, 0)
        grid.attach(opacity_box, 1, 3, 1, 1)

        self.show_all()

    def _on_minutes_changed(self, scale: Gtk.Scale) -> None:
        v = int(scale.get_value())
        self.minutes_label.set_text(f"{v}分")

    def _on_opacity_changed(self, scale: Gtk.Scale) -> None:
        v = scale.get_value()
        self.opacity_label.set_text(f"{int(v * 100)}%")

    def get_config(self) -> TimerConfig | None:
        """ダイアログを実行し、OKなら新しいTimerConfigを返す."""
        response = self.run()
        if response == Gtk.ResponseType.OK:
            try:
                return TimerConfig(
                    timer_minutes=int(self.minutes_scale.get_value()),
                    font_name=self.font_entry.get_text(),
                    font_size=int(self.size_spin.get_value()),
                    opacity=round(self.opacity_scale.get_value(), 2),
                )
            except ValueError:
                pass
        return None


class TimerWindow:
    """メインタイマーウィンドウ（GTK3 + RGBA透過）."""

    def __init__(
        self, config: TimerConfig | None = None, config_path: Path | None = None
    ) -> None:
        self.config = config or TimerConfig()
        self._config_path = config_path
        self.timer = Timer(self.config.to_seconds())

        # CSS適用
        css_provider = Gtk.CssProvider()
        css_provider.load_from_data(_BTN_CSS.encode())
        Gtk.StyleContext.add_provider_for_screen(
            Gdk.Screen.get_default(),
            css_provider,
            Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION,
        )

        # ウィンドウ作成
        self.window = Gtk.Window(title="LT Timer")
        self.window.set_decorated(False)
        self.window.set_keep_above(True)
        self.window.set_app_paintable(True)
        self.window.set_default_size(1, 1)
        self.window.move(100, 100)

        # RGBA visual（背景透過に必須）
        screen = self.window.get_screen()
        visual = screen.get_rgba_visual()
        if visual:
            self.window.set_visual(visual)

        # draw イベントで背景を描画
        self.window.connect("draw", self._on_draw)
        self.window.connect("destroy", Gtk.main_quit)

        # メインレイアウト
        self._vbox = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=0)
        self.window.add(self._vbox)

        # タイマーラベル
        self._timer_label = Gtk.Label()
        self._timer_label.set_margin_start(20)
        self._timer_label.set_margin_end(20)
        self._timer_label.set_margin_top(15)
        self._timer_label.set_margin_bottom(5)
        self._update_timer_font()
        self._vbox.pack_start(self._timer_label, False, False, 0)

        # ボタンバー（ホバー時のみ表示）
        self._button_bar = Gtk.Box(spacing=4, halign=Gtk.Align.CENTER)
        self._button_bar.set_margin_bottom(10)
        self._button_bar.set_no_show_all(True)

        self._play_btn = self._make_btn("▶", "timer-btn", self._on_play_stop)
        self._reset_btn = self._make_btn("↺", "timer-btn", self._on_reset)
        self._settings_btn = self._make_btn("⚙", "timer-btn", self._on_settings)
        self._close_btn = self._make_btn("✕", "close-btn", lambda _: self.window.destroy())

        for btn in (self._play_btn, self._reset_btn, self._settings_btn, self._close_btn):
            self._button_bar.pack_start(btn, False, False, 0)

        self._vbox.pack_start(self._button_bar, False, False, 0)

        # ホバー検出用イベントボックス
        event_box = Gtk.EventBox()
        event_box.set_above_child(False)
        event_box.set_visible_window(False)
        event_box.connect("enter-notify-event", self._on_enter)
        event_box.connect("leave-notify-event", self._on_leave)
        # EventBox でウィンドウ全体をラップ
        self.window.remove(self._vbox)
        event_box.add(self._vbox)
        self.window.add(event_box)

        # ドラッグ移動
        self._drag_x = 0
        self._drag_y = 0
        event_box.connect("button-press-event", self._on_drag_start)
        event_box.connect("motion-notify-event", self._on_drag_motion)
        event_box.set_events(
            event_box.get_events()
            | Gdk.EventMask.BUTTON_PRESS_MASK
            | Gdk.EventMask.POINTER_MOTION_MASK
            | Gdk.EventMask.ENTER_NOTIFY_MASK
            | Gdk.EventMask.LEAVE_NOTIFY_MASK
        )

        self._hide_timer_id: int | None = None
        self._update_display()

        # 1秒ごとの更新
        GLib.timeout_add(1000, self._tick)

    def _make_btn(self, label: str, css_class: str, callback) -> Gtk.Button:
        btn = Gtk.Button(label=label)
        btn.get_style_context().add_class(css_class)
        btn.connect("clicked", callback)
        return btn

    def _update_timer_font(self) -> None:
        """フォントと色を更新."""
        color = COLOR_MAP[self.timer.color]
        markup = (
            f'<span font_desc="{self.config.font_name} {self.config.font_size}" '
            f'foreground="{color}">'
            f"{format_time(self.timer.remaining_seconds)}</span>"
        )
        self._timer_label.set_markup(markup)

    def _on_draw(self, widget: Gtk.Widget, cr) -> bool:
        """ウィンドウ背景の描画. RGBA で背景のみ透過."""
        # opacity: 1.0 = 完全透過, 0.1 = ほぼ不透明
        alpha = 1.0 - self.config.opacity
        cr.set_source_rgba(0, 0, 0, alpha)
        cr.set_operator(2)  # cairo.OPERATOR_SOURCE
        cr.paint()
        return False

    def _tick(self) -> bool:
        """1秒ごとのタイマー更新."""
        self.timer.tick()
        self._update_display()
        return True  # 繰り返し

    def _update_display(self) -> None:
        self._update_timer_font()
        if self.timer.state == TimerState.RUNNING:
            self._play_btn.set_label("⏸")
        else:
            self._play_btn.set_label("▶")

    def _on_play_stop(self, _btn: Gtk.Button) -> None:
        if self.timer.state == TimerState.RUNNING:
            self.timer.stop()
        else:
            self.timer.start()
        self._update_display()

    def _on_reset(self, _btn: Gtk.Button) -> None:
        self.timer.reset()
        self._update_display()

    def _on_settings(self, _btn: Gtk.Button) -> None:
        dialog = SettingsDialog(self.window, self.config)
        new_config = dialog.get_config()
        dialog.destroy()
        if new_config is not None:
            self.apply_config(new_config)

    def apply_config(self, config: TimerConfig) -> None:
        """設定を適用し、設定ファイルに保存."""
        self.config = config
        self.timer = Timer(config.to_seconds())
        self._update_display()
        self.window.queue_draw()  # 背景透過度を再描画
        if self._config_path is not None:
            config.save(self._config_path)

    def _on_enter(self, _widget: Gtk.Widget, _event: Gdk.EventCrossing) -> bool:
        if self._hide_timer_id is not None:
            GLib.source_remove(self._hide_timer_id)
            self._hide_timer_id = None
        self._button_bar.show()
        for child in self._button_bar.get_children():
            child.show()
        return False

    def _on_leave(self, _widget: Gtk.Widget, event: Gdk.EventCrossing) -> bool:
        # 子ウィジェットへの移動は無視
        if event.detail == Gdk.NotifyType.INFERIOR:
            return False
        if self._hide_timer_id is not None:
            GLib.source_remove(self._hide_timer_id)
        self._hide_timer_id = GLib.timeout_add(200, self._hide_buttons)
        return False

    def _hide_buttons(self) -> bool:
        self._hide_timer_id = None
        self._button_bar.hide()
        return False  # ワンショット

    def _on_drag_start(self, _widget: Gtk.Widget, event: Gdk.EventButton) -> bool:
        if event.button == 1:
            self._drag_x = int(event.x_root)
            self._drag_y = int(event.y_root)
        return False

    def _on_drag_motion(self, _widget: Gtk.Widget, event: Gdk.EventMotion) -> bool:
        if event.state & Gdk.ModifierType.BUTTON1_MASK:
            x_root = int(event.x_root)
            y_root = int(event.y_root)
            win_x, win_y = self.window.get_position()
            self.window.move(
                win_x + x_root - self._drag_x,
                win_y + y_root - self._drag_y,
            )
            self._drag_x = x_root
            self._drag_y = y_root
        return False

    def run(self) -> None:
        self.window.show_all()
        self._button_bar.hide()  # 初期状態で非表示
        Gtk.main()
