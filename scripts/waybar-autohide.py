#!/usr/bin/env python3

import json
import os
import re
import signal
import subprocess
import time

visible = True

SHOW_AT = 10
HIDE_AFTER = 90
POLL_INTERVAL = 0.08
STABLE_TIME = 0.15

candidate = None
candidate_since = time.monotonic()

def get_cursor_y():
    try:
        result = subprocess.run(
            ["mmsg", "get", "cursorpos"],
            capture_output=True,
            text=True,
            timeout=1
        )
        match = re.search(r'\{.*\}', result.stdout, re.S)
        if not match:
            return None
        return float(json.loads(match.group())["y"])
    except Exception:
        return None

def set_waybar_visibility(show):
    try:
        result = subprocess.run(
            ["pgrep", "-xo", "waybar"],
            capture_output=True,
            text=True
        )
        if result.returncode != 0:
            return False

        sig = signal.SIGUSR2 if show else signal.SIGUSR1
        os.kill(int(result.stdout.strip()), sig)
        return True
    except Exception:
        return False

print("Waybar auto-hide optimized watcher started.")

try:
    while True:
        now = time.monotonic()
        y = get_cursor_y()

        if y is not None:
            desired = None

            if not visible and y <= SHOW_AT:
                desired = True
            elif visible and y >= HIDE_AFTER:
                desired = False

            if desired is None:
                candidate = None
            elif candidate != desired:
                candidate = desired
                candidate_since = now
            elif now - candidate_since >= STABLE_TIME:
                if set_waybar_visibility(desired):
                    visible = desired
                    candidate = None
                    print("Waybar:", "SHOW" if visible else "HIDE")

        time.sleep(POLL_INTERVAL)

except KeyboardInterrupt:
    print("\nWatcher stopped.")
