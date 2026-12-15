import gi
import psutil
import subprocess
import re
import shutil

gi.require_version("Gtk", "4.0")
from gi.repository import Gtk, Gdk, GLib


CSS = """
window { background: #101010; color: #f4f4f4; }
.panel { background: #171717; }
.header-title { font-size: 22px; font-weight: 900; letter-spacing: 3px; }
.header-sub { color: #929292; font-size: 9px; letter-spacing: 1.2px; }
.section { color: #eeeeee; font-size: 10px; font-weight: 850; letter-spacing: 1.5px; }
.muted { color: #999999; font-size: 10px; }
.value { color: #f4f4f4; font-size: 11px; font-weight: 750; }
.module { background: #242424; border: 1px solid #383838; border-radius: 15px; padding: 11px; }
.module-strong { background: #292929; border: 1px solid #484848; border-radius: 15px; padding: 12px; }
.tile-button { background: #292929; color: #f4f4f4; border: 1px solid #414141; border-radius: 14px; padding: 10px; min-height: 55px; }
.tile-button:checked { background: #4a2525; border-color: #ed4545; }
.tile-icon { color: #ed5555; font-size: 17px; font-weight: 800; }
.tile-name { color: #f5f5f5; font-size: 11px; font-weight: 800; }
.tile-state { color: #aaaaaa; font-size: 9px; }
.accent { color: #ed5555; }
.small-button { background: #353535; color: #eeeeee; border-radius: 10px; padding: 6px 10px; font-size: 10px; }
.small-button:hover, .tile-button:hover { background: #414141; }
.mic-button { background: #3a2929; color: #ff8585; border-radius: 10px; padding: 8px; font-size: 10px; font-weight: 800; }
.mic-button.active-state { background: #263a2c; color: #9be0a8; }
.workspace { background: #353535; color: #eeeeee; border-radius: 50%; min-width: 27px; min-height: 27px; padding: 0; font-size: 10px; font-weight: 800; }
.workspace.active { background: #ed4545; color: white; }
scale trough { background: #454545; min-height: 6px; border-radius: 10px; }
scale highlight { background: #ed5555; border-radius: 10px; }
scale slider { background: #f5f5f5; border: 2px solid #ed4545; min-width: 12px; min-height: 12px; }
progressbar trough { background: #454545; min-height: 5px; border-radius: 10px; }
progressbar progress { background: #ed5555; border-radius: 10px; }
separator { background: #373737; }
"""


def run_cmd(args):
    return subprocess.run(args, capture_output=True, text=True, check=True)


def label(text, css=None, xalign=0):
    w = Gtk.Label(label=text)
    w.set_xalign(xalign)
    if css:
        w.add_css_class(css)
    return w


def vbox(spacing=5, css=None):
    w = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=spacing)
    if css:
        w.add_css_class(css)
    return w


def hbox(spacing=7):
    return Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=spacing)


def make_card(css="module"):
    return vbox(8, css)


def slider_row(title, scale, value_label=None):
    box = vbox(4)
    row = hbox()
    row.append(label(title, "muted"))
    spacer = Gtk.Box()
    spacer.set_hexpand(True)
    row.append(spacer)
    if value_label:
        row.append(value_label)
    box.append(row)
    box.append(scale)
    return box


class ControlCenter(Gtk.Application):
    def __init__(self):
        super().__init__(application_id="com.nothing.ControlCenter")
        self._loading = False
        self._last_sink = "@DEFAULT_SINK@"
        self._last_source = "@DEFAULT_SOURCE@"

    def do_activate(self):
        provider = Gtk.CssProvider()
        provider.load_from_data(CSS.encode())
        Gtk.StyleContext.add_provider_for_display(
            Gdk.Display.get_default(), provider,
            Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION
        )

        self.window = Gtk.ApplicationWindow(application=self)
        self.window.set_title("Nothing Control Center")
        self.window.set_default_size(470, 760)
        self.window.set_resizable(True)

        scroller = Gtk.ScrolledWindow()
        scroller.set_policy(Gtk.PolicyType.NEVER, Gtk.PolicyType.AUTOMATIC)
        scroller.set_min_content_height(500)

        root = vbox(12, "panel")
        root.set_margin_top(17)
        root.set_margin_bottom(17)
        root.set_margin_start(17)
        root.set_margin_end(17)

        # Compact Nothing header
        header = hbox(8)
        title_box = vbox(2)
        title_box.append(label("NOTHING", "header-title"))
        title_box.append(label("CONTROL CENTER  /  FEDORA", "header-sub"))
        header.append(title_box)
        spacer = Gtk.Box()
        spacer.set_hexpand(True)
        header.append(spacer)
        self.clock_label = label("--:--", "value")
        header.append(self.clock_label)
        header.append(label("●", "accent"))
        root.append(header)
        root.append(Gtk.Separator())

        # Compact 2x2 connectivity / media tiles
        root.append(label("QUICK CONTROLS", "section"))
        quick = Gtk.Grid()
        quick.set_column_spacing(8)
        quick.set_row_spacing(8)
        quick.set_column_homogeneous(True)

        self.wifi_button, self.wifi_state = self.make_toggle_tile(
            "◉", "WI-FI", "Checking…", self.toggle_wifi
        )
        self.bt_button, self.bt_state = self.make_toggle_tile(
            "ᛒ", "BLUETOOTH", "Checking…", self.toggle_bluetooth
        )
        self.media_button, self.media_state = self.make_action_tile(
            "♫", "NOW PLAYING", "No active player", self.media_play_pause
        )
        self.focus_button, self.focus_state = self.make_action_tile(
            "↻", "REFRESH", "Refresh device status", self.refresh_status
        )

        quick.attach(self.wifi_button, 0, 0, 1, 1)
        quick.attach(self.bt_button, 1, 0, 1, 1)
        quick.attach(self.media_button, 0, 1, 1, 1)
        quick.attach(self.focus_button, 1, 1, 1, 1)
        root.append(quick)

        # Display brightness
        root.append(label("DISPLAY", "section"))
        display = make_card("module-strong")
        self.brightness_value = label("—", "value")
        self.brightness_scale = Gtk.Scale.new_with_range(
            Gtk.Orientation.HORIZONTAL, 0, 100, 1
        )
        self.brightness_scale.set_draw_value(False)
        self.brightness_scale.connect("value-changed", self.on_brightness_changed)
        display.append(slider_row("BRIGHTNESS", self.brightness_scale, self.brightness_value))
        root.append(display)

        # Audio compact: stereo L/R and master-independent channel control
        root.append(label("SOUND", "section"))
        sound = make_card("module-strong")
        self.left_value = label("—", "value")
        self.left_scale = Gtk.Scale.new_with_range(Gtk.Orientation.HORIZONTAL, 0, 100, 1)
        self.left_scale.set_draw_value(False)
        sound.append(slider_row("LEFT CHANNEL", self.left_scale, self.left_value))

        self.right_value = label("—", "value")
        self.right_scale = Gtk.Scale.new_with_range(Gtk.Orientation.HORIZONTAL, 0, 100, 1)
        self.right_scale.set_draw_value(False)
        sound.append(slider_row("RIGHT CHANNEL", self.right_scale, self.right_value))

        self.left_scale.connect("value-changed", self.on_stereo_changed)
        self.right_scale.connect("value-changed", self.on_stereo_changed)
        root.append(sound)

        # Microphone compact module
        root.append(label("MICROPHONE", "section"))
        mic = make_card("module")
        mic_head = hbox()
        self.mic_device = label("Default input device", "muted")
        self.mic_device.set_ellipsize(3)
        self.mic_device.set_max_width_chars(30)
        mic_head.append(self.mic_device)
        spacer = Gtk.Box()
        spacer.set_hexpand(True)
        mic_head.append(spacer)
        self.mic_mute = Gtk.Button(label="MUTED")
        self.mic_mute.add_css_class("mic-button")
        self.mic_mute.connect("clicked", self.toggle_mic_mute)
        mic_head.append(self.mic_mute)
        mic.append(mic_head)

        self.mic_value = label("—", "value")
        self.mic_scale = Gtk.Scale.new_with_range(Gtk.Orientation.HORIZONTAL, 0, 100, 1)
        self.mic_scale.set_draw_value(False)
        self.mic_scale.connect("value-changed", self.on_mic_changed)
        mic.append(slider_row("INPUT LEVEL", self.mic_scale, self.mic_value))
        root.append(mic)

        # System monitor: compact horizontal metrics
        root.append(label("SYSTEM", "section"))
        system = make_card("module")
        metrics = Gtk.Grid()
        metrics.set_column_spacing(14)
        metrics.set_column_homogeneous(True)

        cpu_box = vbox(4)
        cpu_head = hbox()
        cpu_head.append(label("CPU", "muted"))
        cpu_head_spacer = Gtk.Box()
        cpu_head_spacer.set_hexpand(True)
        cpu_head.append(cpu_head_spacer)
        self.cpu_value = label("—", "value")
        cpu_head.append(self.cpu_value)
        cpu_box.append(cpu_head)
        self.cpu_bar = Gtk.ProgressBar()
        cpu_box.append(self.cpu_bar)
        metrics.attach(cpu_box, 0, 0, 1, 1)

        ram_box = vbox(4)
        ram_head = hbox()
        ram_head.append(label("RAM", "muted"))
        ram_head_spacer = Gtk.Box()
        ram_head_spacer.set_hexpand(True)
        ram_head.append(ram_head_spacer)
        self.ram_value = label("—", "value")
        ram_head.append(self.ram_value)
        ram_box.append(ram_head)
        self.ram_bar = Gtk.ProgressBar()
        ram_box.append(self.ram_bar)
        metrics.attach(ram_box, 1, 0, 1, 1)
        system.append(metrics)
        self.ram_detail = label("Memory details loading…", "muted")
        system.append(self.ram_detail)
        root.append(system)

        # Workspace row
        root.append(label("WORKSPACES", "section"))
        workspace = make_card("module")
        workspace_row = hbox(5)
        workspace_row.set_homogeneous(True)
        for n in range(1, 10):
            btn = Gtk.Button(label=str(n))
            btn.add_css_class("workspace")
            if n == 1:
                btn.add_css_class("active")
            btn.set_tooltip_text(f"Workspace {n} (switch action to be connected)")
            workspace_row.append(btn)
        workspace.append(workspace_row)
        root.append(workspace)

        footer = hbox()
        footer.append(label("NOTHING × MANGOWC", "header-sub"))
        foot_spacer = Gtk.Box()
        foot_spacer.set_hexpand(True)
        footer.append(foot_spacer)
        footer.append(label("SYSTEM PANEL", "header-sub"))
        root.append(footer)

        scroller.set_child(root)
        self.window.set_child(scroller)
        self.window.present()

        self._loading = True
        self.refresh_status()
        self.load_audio()
        self.load_microphone()
        self.load_brightness()
        self._loading = False

        psutil.cpu_percent(interval=None)
        self.update_system()
        GLib.timeout_add_seconds(1, self.update_system)
        GLib.timeout_add_seconds(3, self.refresh_status)
        GLib.timeout_add_seconds(30, self.refresh_audio_and_brightness)
        GLib.timeout_add_seconds(1, self.update_clock)

    def make_toggle_tile(self, icon, title, state, callback):
        button = Gtk.ToggleButton()
        button.add_css_class("tile-button")
        content = vbox(3)
        row = hbox(7)
        row.append(label(icon, "tile-icon"))
        row.append(label(title, "tile-name"))
        content.append(row)
        state_label = label(state, "tile-state")
        content.append(state_label)
        button.set_child(content)
        button.connect("toggled", callback)
        return button, state_label

    def make_action_tile(self, icon, title, state, callback):
        button = Gtk.Button()
        button.add_css_class("tile-button")
        content = vbox(3)
        row = hbox(7)
        row.append(label(icon, "tile-icon"))
        row.append(label(title, "tile-name"))
        content.append(row)
        state_label = label(state, "tile-state")
        content.append(state_label)
        button.set_child(content)
        button.connect("clicked", lambda *_: callback())
        return button, state_label

    def refresh_status(self, *_):
        # Wi-Fi status
        try:
            wifi = run_cmd(["nmcli", "-t", "-f", "WIFI", "radio"]).stdout.strip().lower()
            self.wifi_button.set_active(wifi == "enabled")
            self.wifi_state.set_text("On" if wifi == "enabled" else "Off")
        except Exception:
            self.wifi_state.set_text("NetworkManager unavailable")

        # Bluetooth status
        try:
            bt = run_cmd(["bluetoothctl", "show"]).stdout
            powered = bool(re.search(r"Powered:\s*yes", bt, re.I))
            self.bt_button.set_active(powered)
            self.bt_state.set_text("On" if powered else "Off")
        except Exception:
            self.bt_state.set_text("Bluetooth unavailable")

        # Player state
        if shutil.which("playerctl"):
            try:
                status = run_cmd(["playerctl", "status"]).stdout.strip()
                title = run_cmd(["playerctl", "metadata", "--format", "{{artist}} — {{title}}"]).stdout.strip()
                self.media_state.set_text((title or status)[:32])
            except Exception:
                self.media_state.set_text("No active player")
        else:
            self.media_state.set_text("playerctl not installed")

        return GLib.SOURCE_CONTINUE

    def toggle_wifi(self, button):
        if self._loading:
            return
        try:
            run_cmd(["nmcli", "radio", "wifi", "on" if button.get_active() else "off"])
        except Exception as e:
            print(f"Wi-Fi toggle failed: {e}")
        self.refresh_status()

    def toggle_bluetooth(self, button):
        if self._loading:
            return
        try:
            run_cmd(["bluetoothctl", "power", "on" if button.get_active() else "off"])
        except Exception as e:
            print(f"Bluetooth toggle failed: {e}")
        self.refresh_status()

    def media_play_pause(self):
        try:
            run_cmd(["playerctl", "play-pause"])
        except Exception as e:
            print(f"Media control unavailable: {e}")
        self.refresh_status()

    def load_brightness(self):
        if not shutil.which("brightnessctl"):
            self.brightness_value.set_text("Unavailable")
            self.brightness_scale.set_sensitive(False)
            return
        try:
            current = int(run_cmd(["brightnessctl", "get"]).stdout.strip())
            maximum = int(run_cmd(["brightnessctl", "max"]).stdout.strip())
            percent = round(current * 100 / maximum) if maximum else 0
            self._loading = True
            self.brightness_scale.set_value(percent)
            self.brightness_value.set_text(f"{percent}%")
            self._loading = False
        except Exception:
            self.brightness_value.set_text("Unavailable")

    def on_brightness_changed(self, scale):
        value = int(scale.get_value())
        self.brightness_value.set_text(f"{value}%")
        if self._loading:
            return
        try:
            subprocess.run(
                ["brightnessctl", "set", f"{value}%"],
                capture_output=True, text=True, check=True
            )
        except Exception as e:
            print(f"Brightness change failed: {e}")

    def load_audio(self):
        try:
            result = run_cmd(["pactl", "get-sink-volume", "@DEFAULT_SINK@"]).stdout
            left = re.search(r"front-left:.*?(\d+)%", result)
            right = re.search(r"front-right:.*?(\d+)%", result)
            self._loading = True
            if left:
                self.left_scale.set_value(int(left.group(1)))
                self.left_value.set_text(f"{left.group(1)}%")
            if right:
                self.right_scale.set_value(int(right.group(1)))
                self.right_value.set_text(f"{right.group(1)}%")
            self._loading = False
        except Exception as e:
            self._loading = False
            print(f"Could not read output volume: {e}")

    def on_stereo_changed(self, *_):
        left = int(self.left_scale.get_value())
        right = int(self.right_scale.get_value())
        self.left_value.set_text(f"{left}%")
        self.right_value.set_text(f"{right}%")
        if self._loading:
            return
        try:
            run_cmd([
                "pactl", "set-sink-volume", "@DEFAULT_SINK@",
                f"{left}%", f"{right}%"
            ])
        except Exception as e:
            print(f"Could not set stereo volume: {e}")

    def load_microphone(self):
        try:
            device = run_cmd(["pactl", "get-default-source"]).stdout.strip()
            self.mic_device.set_text(device)
            result = run_cmd(["pactl", "get-source-volume", "@DEFAULT_SOURCE@"]).stdout
            match = re.search(r"front-left:.*?(\d+)%", result)
            self._loading = True
            if match:
                value = int(match.group(1))
                self.mic_scale.set_value(value)
                self.mic_value.set_text(f"{value}%")
            self._loading = False
            self.refresh_mic_mute()
        except Exception as e:
            self._loading = False
            print(f"Could not load microphone: {e}")

    def refresh_mic_mute(self):
        try:
            muted = "yes" in run_cmd(
                ["pactl", "get-source-mute", "@DEFAULT_SOURCE@"]
            ).stdout.lower()
            self.mic_mute.set_label("MUTED" if muted else "LIVE")
            self.mic_mute.set_tooltip_text(
                "Click to unmute microphone" if muted else "Click to mute microphone"
            )
            if muted:
                self.mic_mute.add_css_class("mic-button")
                self.mic_mute.remove_css_class("active-state")
            else:
                self.mic_mute.add_css_class("active-state")
        except Exception as e:
            print(f"Could not read microphone mute: {e}")

    def toggle_mic_mute(self, *_):
        try:
            run_cmd(["pactl", "set-source-mute", "@DEFAULT_SOURCE@", "toggle"])
            self.refresh_mic_mute()
        except Exception as e:
            print(f"Could not toggle microphone: {e}")

    def on_mic_changed(self, scale):
        value = int(scale.get_value())
        self.mic_value.set_text(f"{value}%")
        if self._loading:
            return
        try:
            run_cmd(["pactl", "set-source-volume", "@DEFAULT_SOURCE@", f"{value}%"])
        except Exception as e:
            print(f"Could not set microphone volume: {e}")

    def refresh_audio_and_brightness(self):
        self.load_audio()
        self.load_microphone()
        self.load_brightness()
        return GLib.SOURCE_CONTINUE

    def update_system(self):
        try:
            cpu = psutil.cpu_percent(interval=None)
            mem = psutil.virtual_memory()
            self.cpu_value.set_text(f"{cpu:.0f}%")
            self.cpu_bar.set_fraction(max(0, min(1, cpu / 100)))
            self.ram_value.set_text(f"{mem.percent:.0f}%")
            self.ram_bar.set_fraction(max(0, min(1, mem.percent / 100)))
            self.ram_detail.set_text(
                f"{mem.used / (1024**3):.1f} / {mem.total / (1024**3):.1f} GB RAM"
            )
        except Exception as e:
            print(f"System monitor error: {e}")
        return GLib.SOURCE_CONTINUE

    def update_clock(self):
        from datetime import datetime
        self.clock_label.set_text(datetime.now().strftime("%a  %H:%M"))
        return GLib.SOURCE_CONTINUE


app = ControlCenter()
app.run()
