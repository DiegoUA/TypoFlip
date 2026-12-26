import os
from pathlib import Path
from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.floatlayout import FloatLayout
from kivy.uix.gridlayout import GridLayout
from kivy.uix.modalview import ModalView
from kivy.uix.scrollview import ScrollView
from kivy.core.clipboard import Clipboard
from kivy.clock import Clock
from kivy.metrics import dp
from kivy.core.window import Window
from kivy.utils import platform, platform as kivy_platform

from kivy.logger import Logger

from data.character_maps import FLIP_MODE, KEYBOARD_MAPS, LAYOUT_LABELS
from engines.layout_converter import LayoutConverterEngine
from engines.privacy import (
    load_layout_mode,
    load_privacy_mode,
    save_layout_mode,
    save_privacy_mode,
    should_mask,
)
from theme import MaterialButton, MaterialTextInput, MaterialTheme, ThemeManager

COPY_LABEL = 'Copy to Clipboard'
CLIPBOARD_CLEAR_SECONDS = 60
PASSWORD_MASK = '\u2022'


def _set_android_flag_secure(enable: bool) -> None:
    if platform != 'android':
        return
    try:
        from android.runnable import run_on_ui_thread
        from jnius import autoclass

        @run_on_ui_thread
        def _apply_flag_secure(secure_enabled):
            PythonActivity = autoclass('org.kivy.android.PythonActivity')
            LayoutParams = autoclass('android.view.WindowManager$LayoutParams')
            window = PythonActivity.mActivity.getWindow()
            if secure_enabled:
                window.addFlags(LayoutParams.FLAG_SECURE)
            else:
                window.clearFlags(LayoutParams.FLAG_SECURE)

        _apply_flag_secure(bool(enable))
    except Exception:
        Logger.exception('TypoFlip: failed to update FLAG_SECURE')

# Android 16 style: let the system manage safe-area and resize with keyboard.
ThemeManager.set_mode('dark')
Window.softinput_mode = 'resize'
Window.clearcolor = MaterialTheme.background()


class AndroidInsetsWatcher:
    """Polls the current system-bar insets (status bar + navigation/gesture
    bar) from Kivy's own thread and forwards changes to a callback.

    This deliberately does NOT implement a Java
    View.OnApplyWindowInsetsListener via pyjnius' PythonJavaClass. That
    pattern registers a callback that Android invokes on the Activity's own
    UI thread -- which is a *different* thread than the one running Kivy's
    SDL2 game loop on Android. A JNI up-call landing in the Python
    interpreter from that foreign thread, especially in the middle of a
    touch-driven layout pass (e.g. exactly when the on-screen keyboard
    opens after tapping a text field), is a known source of hard crashes
    in Kivy/python-for-android apps -- which is what was happening here.

    Polling sidesteps that class of bug entirely: every read happens on
    Kivy's own thread via Clock.schedule_interval, so there is no foreign
    -thread callback into the interpreter at all, only a plain getter call.
    """

    POLL_INTERVAL = 0.1

    def __init__(self, on_change):
        self._on_change = on_change
        self._last = (None, None)
        self._decor_view = None
        self._sdk_int = 0
        self._insets_type = None

    def start(self):
        if kivy_platform != 'android':
            return
        try:
            from jnius import autoclass

            PythonActivity = autoclass('org.kivy.android.PythonActivity')
            Version = autoclass('android.os.Build$VERSION')
            self._sdk_int = Version.SDK_INT
            if self._sdk_int >= 30:
                self._insets_type = autoclass('android.view.WindowInsets$Type')
            activity = PythonActivity.mActivity
            self._decor_view = activity.getWindow().getDecorView()
        except Exception:
            Logger.exception(
                'TypoFlip: could not obtain the Android decor view; '
                'system-bar padding will stay at its default fallback.'
            )
            return

        # Poll continuously: insets change on rotation, when the gesture/
        # 3-button nav bar toggles, and when the keyboard opens/closes.
        Clock.schedule_interval(self._poll, self.POLL_INTERVAL)
        self._poll(0)  # run once immediately so the first frame is correct

    def _poll(self, dt):
        try:
            insets = self._decor_view.getRootWindowInsets()
            if insets is None:
                return  # not laid out yet -- try again next tick
            if self._sdk_int >= 30 and self._insets_type is not None:
                mask = self._insets_type.systemBars() | self._insets_type.ime()
                rect = insets.getInsets(mask)
                top_px = rect.top
                bottom_px = rect.bottom
            else:
                top_px = insets.getSystemWindowInsetTop()
                bottom_px = insets.getSystemWindowInsetBottom()
        except Exception:
            Logger.exception('TypoFlip: failed to read window insets')
            return

        if (top_px, bottom_px) != self._last:
            self._last = (top_px, bottom_px)
            self._on_change(top_px, bottom_px)



class TypoFlipApp(App):
    _reset_event = None
    _clear_event = None

    def _settings_path(self) -> Path:
        return Path(self.user_data_dir) / 'settings.json'

    def build(self):
        self.title = 'TypoFlip - Layout Converter'
        self.converter = LayoutConverterEngine()
        settings = self._settings_path()
        self.privacy_mode = load_privacy_mode(settings)
        self.layout_mode = load_layout_mode(settings, KEYBOARD_MAPS)
        self.input_revealed = False
        self.output_revealed = False

        theme = MaterialTheme.current()
        self.base_padding = [dp(10), dp(10), dp(10), dp(10)]
        root = BoxLayout(
            orientation='vertical',
            padding=list(self.base_padding),
            spacing=dp(8),
            size_hint=(1, 1),
        )
        self.root_layout = root

        top_bar = BoxLayout(
            size_hint=(0.98, None),
            height=dp(40),
            spacing=dp(6),
            pos_hint={'center_x': 0.5},
        )
        self.layout_btn = MaterialButton(
            text=self._layout_short_label(self.layout_mode),
            size_hint=(0.45, 1),
            on_press=self.open_layout_picker,
            font_size=dp(13),
            theme_color=theme.surface_muted,
        )
        self.flip_btn = MaterialButton(
            text='<->',
            size_hint=(0.15, 1),
            on_press=self.flip_layout_direction,
            font_size=dp(14),
            theme_color=theme.surface_muted,
        )
        self.privacy_btn = MaterialButton(
            text='Privacy: OFF',
            size_hint=(0.40, 1),
            on_press=self.toggle_privacy_mode,
            font_size=dp(13),
            theme_color=theme.surface_muted,
        )
        top_bar.add_widget(self.layout_btn)
        top_bar.add_widget(self.flip_btn)
        top_bar.add_widget(self.privacy_btn)

        input_container = FloatLayout(size_hint_y=0.48)
        self.input_field = MaterialTextInput(
            multiline=True,
            size_hint=(1, 1),
            pos_hint={'x': 0, 'y': 0},
            hint_text='Enter or paste text here',
            font_size=theme.input_font_size,
            foreground_color=theme.text,
            hint_text_color=theme.hint_text,
            cursor_color=theme.text,
            background_color=(0, 0, 0, 0),
            fill_color=theme.surface,
            halign='left',
            password_mask=PASSWORD_MASK,
        )
        self.input_reveal_btn = MaterialButton(
            text='Show',
            size_hint=(None, None),
            size=(dp(68), dp(34)),
            pos_hint={'right': 0.98, 'top': 0.96},
            on_press=self.toggle_input_reveal,
            font_size=dp(13),
            theme_color=theme.surface_muted,
        )
        input_container.add_widget(self.input_field)
        input_container.add_widget(self.input_reveal_btn)

        action_bar = BoxLayout(
            size_hint=(0.98, None),
            height=dp(46),
            spacing=dp(8),
            pos_hint={'center_x': 0.5},
        )

        self.copy_btn = MaterialButton(
            text='Copy to Clipboard',
            size_hint_x=0.5,
            on_press=self.copy_to_clipboard,
            font_size=dp(15),
            theme_color=theme.surface_muted,
        )
        clear_btn = MaterialButton(
            text='Clear',
            size_hint_x=0.5,
            on_press=self.clear_input,
            font_size=dp(15),
            theme_color=theme.surface_muted,
        )
        action_bar.add_widget(self.copy_btn)
        action_bar.add_widget(clear_btn)

        output_container = FloatLayout(size_hint_y=0.36)
        self.output_field = MaterialTextInput(
            multiline=True,
            readonly=True,
            size_hint=(1, 1),
            pos_hint={'x': 0, 'y': 0},
            font_size=theme.output_font_size,
            foreground_color=theme.text,
            background_color=(0, 0, 0, 0),
            fill_color=theme.surface_alternate,
            halign='left',
            password_mask=PASSWORD_MASK,
        )
        self.output_reveal_btn = MaterialButton(
            text='Show',
            size_hint=(None, None),
            size=(dp(68), dp(34)),
            pos_hint={'right': 0.98, 'top': 0.96},
            on_press=self.toggle_output_reveal,
            font_size=dp(13),
            theme_color=theme.surface_muted,
        )
        output_container.add_widget(self.output_field)
        output_container.add_widget(self.output_reveal_btn)

        self.input_field.bind(text=self._on_text_changed)

        root.add_widget(top_bar)
        root.add_widget(input_container)
        root.add_widget(action_bar)
        root.add_widget(output_container)

        self._apply_privacy_state()

        self._insets_watcher = AndroidInsetsWatcher(self._apply_system_insets)
        self._insets_watcher.start()

        return root

    def _layout_short_label(self, mode: str) -> str:
        return mode.replace('_TO_', ' -> ')

    def _set_layout_mode(self, mode: str) -> None:
        if mode not in KEYBOARD_MAPS:
            return
        self.layout_mode = mode
        save_layout_mode(self._settings_path(), mode)
        self.layout_btn.text = self._layout_short_label(mode)
        self._on_text_changed(self.input_field, self.input_field.text)

    def flip_layout_direction(self, instance):
        flipped = FLIP_MODE.get(self.layout_mode, self.layout_mode)
        self._set_layout_mode(flipped)

    def open_layout_picker(self, instance):
        theme = MaterialTheme.current()
        modal = ModalView(
            size_hint=(0.9, 0.78),
            background='',
            background_color=(0, 0, 0, 0.65),
        )
        container = BoxLayout(
            orientation='vertical',
            padding=dp(12),
            spacing=dp(8),
        )
        scroll = ScrollView(size_hint=(1, 1))
        grid = GridLayout(cols=1, spacing=dp(8), size_hint_y=None)
        grid.bind(minimum_height=grid.setter('height'))

        for mode, label in LAYOUT_LABELS.items():
            btn_color = (
                theme.surface_alternate
                if mode == self.layout_mode
                else theme.surface_muted
            )
            btn = MaterialButton(
                text=label,
                size_hint_y=None,
                height=dp(44),
                font_size=dp(14),
                theme_color=btn_color,
            )
            btn.bind(
                on_press=lambda _inst, m=mode: (
                    self._set_layout_mode(m),
                    modal.dismiss(),
                )
            )
            grid.add_widget(btn)

        scroll.add_widget(grid)
        close_btn = MaterialButton(
            text='Close',
            size_hint_y=None,
            height=dp(42),
            font_size=dp(14),
            theme_color=theme.surface_muted,
            on_press=lambda _inst: modal.dismiss(),
        )
        container.add_widget(scroll)
        container.add_widget(close_btn)
        modal.add_widget(container)
        modal.open()

    def _apply_privacy_state(self):
        self.privacy_btn.text = (
            'Privacy: ON' if self.privacy_mode else 'Privacy: OFF'
        )
        self.input_field.password = should_mask(
            self.privacy_mode, self.input_revealed
        )
        self.output_field.password = should_mask(
            self.privacy_mode, self.output_revealed
        )
        for btn, revealed in (
            (self.input_reveal_btn, self.input_revealed),
            (self.output_reveal_btn, self.output_revealed),
        ):
            btn.opacity = 1 if self.privacy_mode else 0
            btn.disabled = not self.privacy_mode
            btn.text = 'Hide' if revealed else 'Show'
        _set_android_flag_secure(self.privacy_mode)

    def _reset_reveal_state(self):
        self.input_revealed = False
        self.output_revealed = False
        self._apply_privacy_state()

    def toggle_privacy_mode(self, instance):
        self.privacy_mode = not self.privacy_mode
        save_privacy_mode(self._settings_path(), self.privacy_mode)
        self._reset_reveal_state()

    def toggle_input_reveal(self, instance):
        if not self.privacy_mode:
            return
        self.input_revealed = not self.input_revealed
        self._apply_privacy_state()

    def toggle_output_reveal(self, instance):
        if not self.privacy_mode:
            return
        self.output_revealed = not self.output_revealed
        self._apply_privacy_state()

    def on_pause(self):
        self._reset_reveal_state()
        return True

    def on_stop(self):
        self._reset_reveal_state()

    def _apply_system_insets(self, top_px, bottom_px):
        left, _old_top, right, _old_bottom = self.base_padding
        self.root_layout.padding = [
            left,
            max(left, top_px),
            right,
            max(right, bottom_px),
        ]

    def _on_text_changed(self, instance, value):
        try:
            self.output_field.text = self.converter.convert(
                value, mode=self.layout_mode
            )
        except Exception:
            self.output_field.text = value

    def copy_to_clipboard(self, instance):
        text = self.output_field.text or ''
        if not text:
            return
        self._copy_text(text)
        self.copy_btn.text = 'Copied!'
        if self._reset_event is not None:
            self._reset_event.cancel()
        self._reset_event = Clock.schedule_once(self._reset_copy_label, 1.5)
        if self._clear_event is not None:
            self._clear_event.cancel()
        self._clear_event = Clock.schedule_once(
            lambda dt: self._clear_clipboard(text), CLIPBOARD_CLEAR_SECONDS
        )

    def _reset_copy_label(self, dt):
        self._reset_event = None
        self.copy_btn.text = COPY_LABEL

    def _copy_text(self, text):
        if platform == 'android':
            try:
                from jnius import autoclass
                PythonActivity = autoclass('org.kivy.android.PythonActivity')
                ClipData = autoclass('android.content.ClipData')
                Context = autoclass('android.content.Context')
                Version = autoclass('android.os.Build$VERSION')
                PersistableBundle = autoclass('android.os.PersistableBundle')
                cm = PythonActivity.mActivity.getSystemService(Context.CLIPBOARD_SERVICE)
                clip = ClipData.newPlainText('TypoFlip', text)
                if Version.SDK_INT >= 33:
                    extras = PersistableBundle()
                    extras.putBoolean('android.content.extra.IS_SENSITIVE', True)
                    clip.getDescription().setExtras(extras)
                cm.setPrimaryClip(clip)
                return
            except Exception:
                Logger.exception('TypoFlip: sensitive clipboard failed, using fallback')
        Clipboard.copy(text)

    def _clear_clipboard(self, text):
        self._clear_event = None
        try:
            if platform == 'android':
                from jnius import autoclass
                PythonActivity = autoclass('org.kivy.android.PythonActivity')
                ClipData = autoclass('android.content.ClipData')
                Context = autoclass('android.content.Context')
                Version = autoclass('android.os.Build$VERSION')
                activity = PythonActivity.mActivity
                cm = activity.getSystemService(Context.CLIPBOARD_SERVICE)
                clip = cm.getPrimaryClip()
                if clip is not None and clip.getItemCount() > 0:
                    current = clip.getItemAt(0).coerceToText(activity)
                    if current is not None and current.toString() != text:
                        return  # user copied something else; leave it
                if Version.SDK_INT >= 28:
                    cm.clearPrimaryClip()
                else:
                    cm.setPrimaryClip(ClipData.newPlainText('', ''))
            elif Clipboard.paste() == text:
                Clipboard.copy('')
        except Exception:
            Logger.exception('TypoFlip: clipboard auto-clear failed')

    def clear_input(self, instance):
        self.input_field.text = ''
        self.output_field.text = ''
        if self._reset_event is not None:
            self._reset_event.cancel()
            self._reset_event = None
        self.copy_btn.text = COPY_LABEL


if __name__ == '__main__':
    TypoFlipApp().run()
