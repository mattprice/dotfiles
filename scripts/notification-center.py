#!/usr/bin/env python3
import argparse
import os
import plistlib
import shutil
import subprocess
import sys
from pathlib import Path

GROUP_CONTAINER = Path.home() / "Library/Group Containers/group.com.apple.usernoted"
PLIST = GROUP_CONTAINER / "Library/Preferences/group.com.apple.usernoted.plist"

# https://github.com/jacobsalmela/NCutil/blob/master/NCutil.py#L225
DONT_SHOW_IN_CENTER = 1 << 0
BADGE_ICONS = 1 << 1
SOUNDS = 1 << 2
BANNER_STYLE = 1 << 3
ALERT_STYLE = 1 << 4
UNKNOWN_5 = 1 << 5
UNKNOWN_6 = 1 << 6
UNKNOWN_7 = 1 << 7
UNKNOWN_8 = 1 << 8
UNKNOWN_9 = 1 << 9
UNKNOWN_10 = 1 << 10
UNKNOWN_11 = 1 << 11
SUPPRESS_ON_LOCKSCREEN = 1 << 12
SHOW_PREVIEWS_ALWAYS = 1 << 13
SUPPRESS_MESSAGE_PREVIEWS = 1 << 14
UNKNOWN_15 = 1 << 15
ALLOW_NOTIFICATIONS = 1 << 25

BITS_TO_SET = DONT_SHOW_IN_CENTER | SUPPRESS_ON_LOCKSCREEN  # 0x1001


def bundle_path(app):
    path = app.get("path")
    if path:
        return path

    sources = app.get("src")
    if sources:
        return sources[0].get("path") or ""

    return ""


def exit_on_permission_error(operation):
    print(
        f"error: permission denied {operation} {PLIST}\n\n"
        "Grant Full Disk Access to your terminal app:\n"
        "  System Settings → Privacy & Security → Full Disk Access",
        file=sys.stderr,
    )
    sys.exit(1)


def update_app_flags(apps, dry_run):
    changed_count = 0
    verb = "would update" if dry_run else "✓ updated"

    for app in apps:
        # Pathless "_SYSTEM_CENTER_:" entries represent system services such as
        # Software Update, Battery, and Time Machine.
        path = bundle_path(app)
        if not path or not Path(path).exists():
            continue

        old_flags = app["flags"]
        new_flags = old_flags | BITS_TO_SET
        if new_flags == old_flags:
            continue

        if not dry_run:
            app["flags"] = new_flags

        print(f"{path}  [flags: {old_flags} → {new_flags}]  {verb}")
        changed_count += 1

    return changed_count


def main():
    parser = argparse.ArgumentParser(
        description="Suppress lock screen and notification center entries "
        "for all installed apps."
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Preview changes without writing or restarting the daemon.",
    )
    args = parser.parse_args()

    if sys.platform != "darwin":
        print("^ Skipped because platform is not macOS.")
        return

    try:
        with open(PLIST, "rb") as f:
            data = plistlib.load(f)
    except FileNotFoundError:
        print("Notification Center has not created its preferences yet; nothing to do.")
        return
    except PermissionError:
        exit_on_permission_error("reading")

    changed_count = update_app_flags(data["apps"], args.dry_run)
    if changed_count == 0:
        print("All apps already have the required flags set.")
        return

    if args.dry_run:
        print(f"\n{changed_count} app(s) would be updated.")
        return

    # Same directory as the target, which is what makes the replace atomic.
    tmp_path = PLIST.with_name(PLIST.name + ".tmp")
    try:
        with open(tmp_path, "wb") as f:
            plistlib.dump(data, f, fmt=plistlib.FMT_BINARY)
        # The temp file is created at the current umask, which would widen this
        # normally-private (0600) plist. Extended attributes are still lost, but
        # macOS regenerates them.
        shutil.copymode(PLIST, tmp_path)
        os.replace(tmp_path, PLIST)
    except PermissionError:
        exit_on_permission_error("writing")

    print(f"\n{changed_count} app(s) updated. Restarting usernoted...")
    # usernoted owns this plist and caches it, so it has to be restarted for the
    # write to take effect. check=False because it may not be running.
    subprocess.run(["killall", "usernoted"], check=False)


if __name__ == "__main__":
    main()
