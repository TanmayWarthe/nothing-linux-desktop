#!/usr/bin/env bash
set -Eeuo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
BACKUP="$HOME/.local/backups/nothing-linux-$(date +%Y%m%d-%H%M%S)"

echo "Nothing Linux Desktop installer"
echo "Creating backup..."

mkdir -p "$BACKUP"

backup_path() {
    local path="$1"
    if [[ -e "$HOME/$path" ]]; then
        mkdir -p "$BACKUP/$(dirname "$path")"
        cp -a "$HOME/$path" "$BACKUP/$path"
    fi
}

backup_path ".config/mango/config.conf"
backup_path ".config/waybar/nothing"
backup_path ".config/rofi/themes/nothing.rasi"
backup_path ".config/rofi/nothing"
backup_path ".local/bin/nothing-controls"
backup_path ".local/bin/nothing-active-app"
backup_path ".local/bin/nothing-control-center"
backup_path ".local/bin/power-menu"
backup_path ".local/bin/wallpaper-picker"
backup_path ".local/bin/wallpaper-set"
backup_path ".local/bin/wallpaper-random"
backup_path ".local/bin/wallpaper-auto-daemon"
backup_path ".local/bin/wallpaper-auto-start"
backup_path ".local/bin/wallpaper-auto-stop"
backup_path ".local/bin/waybar-autohide.py"
backup_path ".local/share/nothing-control-center"

echo "Backup saved at: $BACKUP"
echo "Installing project files..."

mkdir -p "$HOME/.config/mango"
mkdir -p "$HOME/.config/waybar/nothing"
mkdir -p "$HOME/.config/rofi/themes"
mkdir -p "$HOME/.config/rofi/nothing"
mkdir -p "$HOME/.local/bin/nothing-controls"
mkdir -p "$HOME/.local/share/nothing-control-center/app"

install -m 644 "$ROOT/waybar/nothing/config.jsonc" "$HOME/.config/waybar/nothing/"
install -m 644 "$ROOT/waybar/nothing/style.css" "$HOME/.config/waybar/nothing/"
install -m 644 "$ROOT/rofi/themes/nothing.rasi" "$HOME/.config/rofi/themes/"
install -m 644 "$ROOT/rofi/nothing/calendar.rasi" "$HOME/.config/rofi/nothing/"
install -m 644 "$ROOT/control-center/app/main.py" "$HOME/.local/share/nothing-control-center/app/"

find "$ROOT/scripts" -maxdepth 1 -type f -exec install -m 755 {} "$HOME/.local/bin/" \;
find "$ROOT/scripts/nothing-controls" -maxdepth 1 -type f -exec install -m 755 {} "$HOME/.local/bin/nothing-controls/" \;

echo
echo "Files installed."
echo "MangoWC config was NOT overwritten."
echo "Review and merge mango/config.conf manually."
echo "Backup: $BACKUP"
