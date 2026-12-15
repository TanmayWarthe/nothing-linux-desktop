# Nothing Linux Desktop

A custom Nothing OS-inspired Linux desktop experience built on **Fedora Linux, MangoWC, Waybar, Rofi and GTK4**.

This project brings the minimal Nothing aesthetic to Linux with a dark interface, red accents, custom workspace indicators, a GTK4 Control Center, wallpaper management and custom desktop utilities.

> **Status:** Work in Progress  
> **Primary platform:** Fedora Linux  
> **Compositor:** MangoWC  
> **Theme:** Nothing-inspired dark UI with red accents

---

## Table of Contents

1. Features
2. Screenshots
3. Requirements
4. Installation
5. Dependency Installation
6. Install Nothing Desktop Files
7. Configure MangoWC
8. Configure Waybar
9. Configure Rofi
10. Control Center
11. Wallpapers
12. Dock Installation
13. Noctalia Compatibility
14. Keyboard Shortcuts
15. Troubleshooting
16. Uninstallation
17. Project Structure
18. Important Notes

---

## 1. Features

- Custom Nothing-inspired Waybar.
- Custom Rofi application launcher and theme.
- GTK4-based Nothing Control Center.
- Wi-Fi and Bluetooth controls.
- Volume and microphone controls.
- Brightness control.
- Media playback controls.
- CPU and RAM monitoring.
- Custom wallpaper picker.
- Random wallpaper selection.
- Automatic wallpaper rotation.
- Custom power menu.
- Waybar auto-hide functionality.
- Custom calendar interface.
- External Quickshell-based Dock support.

---

## 2. Requirements

Before installation, make sure your system has:

| Component | Requirement |
|---|---|
| Operating System | Fedora Linux |
| Display Server | Wayland |
| Compositor | MangoWC |
| Shell | Bash |
| Python | Python 3 |
| Bar | Waybar |
| Launcher | Rofi |
| Control Center | GTK4 + PyGObject |
| Notifications | Mako |
| Dock | Quickshell (external) |

### Important

This project is designed around MangoWC. If you are using another compositor, some scripts and integrations may not work without modifications.

---

## 3. Clone the Repository

Open your terminal.

### Option A: SSH

Use this if your SSH key is already connected to GitHub.

```bash
git clone git@github.com:TanmayWarthe/nothing-linux-desktop.git
```

### Option B: HTTPS

Use this if you do not have SSH configured.

```bash
git clone https://github.com/TanmayWarthe/nothing-linux-desktop.git
```

Enter the project directory:

```bash
cd nothing-linux-desktop
```

Check the project files:

```bash
ls -la
```

---

## 4. Install Dependencies

Update your Fedora system:

```bash
sudo dnf upgrade --refresh
```

Install the main desktop components and utilities:

```bash
sudo dnf install -y \
waybar \
rofi \
mako \
gtk4 \
python3 \
python3-gobject \
python3-psutil \
brightnessctl \
playerctl \
swaybg \
grim \
slurp \
wl-clipboard \
jq \
libnotify \
wlr-randr \
gtklock \
NetworkManager \
bluez \
blueman \
nm-connection-editor \
quickshell
```

Install additional audio utilities if they are missing:

```bash
sudo dnf install -y pulseaudio-utils wireplumber
```

Check whether the required commands are available:

```bash
command -v waybar
command -v rofi
command -v python3
command -v nmcli
command -v bluetoothctl
command -v brightnessctl
command -v playerctl
command -v pactl
command -v wpctl
command -v jq
```

### Fonts

The interface uses:

- Doto
- JetBrainsMono Nerd Font

Install these fonts before launching the desktop theme. Make sure the font family names are available to your system.

Refresh the font cache:

```bash
fc-cache -fv
```

Check installed fonts:

```bash
fc-list | grep -Ei 'Doto|JetBrainsMono'
```

### MangoWC and mmsg

MangoWC and its IPC utility `mmsg` must be installed separately.

The `mmsg` utility must be compatible with your installed MangoWC version. It is used by certain workspace and Waybar integration scripts.

Check:

```bash
mango --version
mmsg get version
```

Do not copy an arbitrary `mmsg` binary from another computer.

---

## 5. Install Nothing Desktop Files

From inside the cloned project directory, execute:

```bash
bash install/install.sh
```

The installer performs the following operations:

1. Creates a backup of existing project-related configuration files.
2. Installs the custom Waybar configuration.
3. Installs the Nothing Rofi theme.
4. Installs the GTK4 Control Center application.
5. Installs the project's scripts.
6. Preserves the existing MangoWC configuration.

### Backup Location

Backups are stored in:

```text
~/.local/backups/
```

**Important:** The installer does not automatically install system dependencies, replace MangoWC configuration or configure desktop startup.

---

## 6. Configure MangoWC

The repository contains a reference configuration:

```text
mango/config.conf
```

Do not blindly replace your existing configuration.

Open the reference file:

```bash
nano mango/config.conf
```

Compare it with your current configuration:

```bash
nano ~/.config/mango/config.conf
```

Manually merge the required keybindings and startup commands.

Back up your current MangoWC configuration before making changes:

```bash
cp -a ~/.config/mango/config.conf \
~/.config/mango/config.conf.backup
```

Review every startup command before adding it.

In particular, enable the Waybar startup command only if you want to use this project's Waybar instead of another desktop bar.

---

## 7. Configure Waybar

The installer places the configuration here:

```text
~/.config/waybar/nothing/
```

Files:

```text
config.jsonc
style.css
```

To test Waybar manually:

```bash
waybar \
-c ~/.config/waybar/nothing/config.jsonc \
-s ~/.config/waybar/nothing/style.css
```

If everything works, configure MangoWC to start it automatically.

Do not start multiple desktop bars simultaneously unless you intentionally want them.

### Hardware Configuration

Some Waybar modules use hardware-specific names.

Check your battery:

```bash
ls /sys/class/power_supply/
```

Check your backlight:

```bash
ls /sys/class/backlight/
```

If your device uses different names, update the relevant Waybar modules in:

```text
~/.config/waybar/nothing/config.jsonc
```

---

## 8. Configure Rofi

The installer places the theme at:

```text
~/.config/rofi/themes/nothing.rasi
```

Test the application launcher:

```bash
rofi -show drun \
-theme ~/.config/rofi/themes/nothing.rasi
```

The custom calendar configuration is stored at:

```text
~/.config/rofi/nothing/calendar.rasi
```

The project's Wi-Fi, Bluetooth and calendar scripts use the custom Rofi theme.

---

## 9. Nothing Control Center

The Control Center is a GTK4 application.

Its installed location is:

```text
~/.local/share/nothing-control-center/app/main.py
```

Launch it using:

```bash
nothing-control-center
```

Alternatively:

```bash
python3 ~/.local/share/nothing-control-center/app/main.py
```

It provides:

- Wi-Fi controls.
- Bluetooth controls.
- Brightness adjustment.
- Volume adjustment.
- Microphone controls.
- Media playback controls.
- CPU and RAM monitoring.
- Clock and system information.

Some features require their corresponding system utilities and services to be installed and running.

---

## 10. Wallpaper Management

Create the wallpaper directory:

```bash
mkdir -p ~/Pictures/WALLPAPERS
```

Place your wallpapers inside:

```text
~/Pictures/WALLPAPERS/
```

### Available Commands

Open the wallpaper picker:

```bash
wallpaper-picker
```

Set a random wallpaper:

```bash
wallpaper-random
```

Start automatic wallpaper rotation:

```bash
wallpaper-auto-start
```

Stop automatic wallpaper rotation:

```bash
wallpaper-auto-stop
```

Set a specific wallpaper:

```bash
wallpaper-set /path/to/your/wallpaper.jpg
```

The automatic wallpaper daemon uses a 15-minute interval by default.

---

## 11. Dock Installation

The Dock is an external component and is not bundled in this repository.

It uses Quickshell and its own QML assets and supporting utilities.

Installing the `quickshell` package alone does not install the project's Dock implementation.

You must separately obtain and configure the compatible Dock package and its assets.

Do not enable the Dock startup command until the external Dock installation is complete.

---

## 12. Noctalia Compatibility

If you already use Noctalia, you do not need to remove it.

However, avoid running overlapping desktop components.

For example:

- Use either Noctalia's bar or this project's Waybar.
- Avoid enabling two application launchers on the same keyboard shortcut.
- Do not enable another Dock without checking for conflicts.
- Keep your existing Noctalia configuration backed up.

The installer does not overwrite your MangoWC configuration or remove Noctalia.

You can install the Nothing theme files first and enable individual components manually.

---

## 13. Keyboard Shortcuts

The reference MangoWC configuration contains custom keybindings for:

- Wallpaper picker.
- Wallpaper automation.
- Power menu.
- Nothing Control Center.

Review `mango/config.conf` to see the exact bindings and merge them into your existing configuration.

Do not assume these shortcuts are active until you merge the corresponding configuration.

---

## 14. Troubleshooting

### Waybar does not start

Run:

```bash
waybar -c ~/.config/waybar/nothing/config.jsonc \
-s ~/.config/waybar/nothing/style.css
```

Read the terminal output for missing modules, scripts or configuration errors.

### Control Center does not launch

Run:

```bash
python3 ~/.local/share/nothing-control-center/app/main.py
```

Check whether GTK4 and PyGObject are installed.

### Wi-Fi controls do not work

Check:

```bash
nmcli device status
```

Make sure NetworkManager is running.

### Bluetooth controls do not work

Check:

```bash
bluetoothctl show
```

Make sure Bluetooth is enabled and the Bluetooth service is available.

### Wallpaper does not change

Check:

```bash
ls -la ~/Pictures/WALLPAPERS/
```

Make sure the wallpaper directory contains supported image files.

### mmsg does not work

Check:

```bash
mmsg get version
```

Run it inside a MangoWC session and verify compatibility with your compositor version.

---

## 15. Uninstallation

The installer creates backups, but it does not currently provide an automatic uninstall command.

To remove the installed Nothing theme files, first stop the project's running scripts and Waybar instance.

Then review and remove only the project-specific paths:

```bash
rm -rf ~/.config/waybar/nothing
rm -f ~/.config/rofi/themes/nothing.rasi
rm -rf ~/.config/rofi/nothing
rm -rf ~/.local/share/nothing-control-center
```

Review the scripts installed by this project before removing them from `~/.local/bin/`.

Restore your original configuration from the backup if required.

Do not delete your entire `~/.config` directory or your Noctalia configuration.

---

## 16. Project Structure

```text
nothing-linux-desktop/
│
├── README.md
├── .gitignore
│
├── mango/
│   └── config.conf
│
├── waybar/
│   └── nothing/
│       ├── config.jsonc
│       └── style.css
│
├── rofi/
│   ├── nothing/
│   │   └── calendar.rasi
│   └── themes/
│       └── nothing.rasi
│
├── control-center/
│   └── app/
│       └── main.py
│
├── scripts/
│   ├── nothing-active-app
│   ├── nothing-control-center
│   ├── power-menu
│   ├── wallpaper-picker
│   ├── wallpaper-random
│   ├── wallpaper-set
│   ├── wallpaper-auto-start
│   ├── wallpaper-auto-stop
│   ├── wallpaper-auto-daemon
│   ├── waybar-autohide.py
│   └── nothing-controls/
│       ├── bluetooth
│       ├── bluetooth-status
│       ├── calendar
│       └── wifi
│
├── docs/
│   └── dependencies.md
│
└── install/
    └── install.sh
```

---

## 17. Important Notes

- This project is primarily developed for Fedora Linux.
- MangoWC is required for compositor-specific integrations.
- The `mmsg` binary must be compatible with your MangoWC build.
- Hardware-specific Waybar modules may require changes.
- The Dock is an external component.
- The installer backs up existing project-specific configuration files.
- MangoWC configuration must be manually reviewed and merged.
- Noctalia is not removed or automatically modified.
- Review scripts before executing them on your system.

---

## 18. Contributing

Contributions, suggestions and improvements are welcome.

If you find a bug or have an idea for improvement, open an issue or submit a pull request.

**Repository:** https://github.com/TanmayWarthe/nothing-linux-desktop

---

## Author

**Tanmay Warthe**

Built with Linux, customization and a love for the Nothing design language.

⭐ If you like this project, consider giving the repository a star!
