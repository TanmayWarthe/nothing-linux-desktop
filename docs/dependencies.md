# Dependencies

This project is developed on Fedora Linux with MangoWC.

## Desktop Components
- MangoWC
- Waybar
- Rofi
- Mako
- GTK4
- QuickShell (required only for the external Dock)

## System Utilities
- NetworkManager (nmcli)
- BlueZ (bluetoothctl)
- brightnessctl
- PipeWire / PulseAudio compatibility tools (pactl, wpctl)
- playerctl
- swaybg
- grim
- slurp
- wl-clipboard (wl-copy)
- jq
- libnotify (notify-send)
- wlr-randr
- gtklock
- mmsg (MangoWC IPC utility)
- systemd (systemctl, loginctl)
- nm-connection-editor
- blueman

## Python
- Python 3
- PyGObject (GTK4 bindings)
- psutil

## Fonts
- Doto
- JetBrainsMono Nerd Font

## Optional / External Components
- External Dock package and its Quickshell assets
- Kitty or Foot terminal
- Blueman GUI

## Notes
- The Dock is not bundled in this repository.
- MangoWC configuration must be reviewed and merged manually.
- Hardware-specific Waybar settings may need adjustment.
- Noctalia users should avoid enabling overlapping bars and desktop components simultaneously.
