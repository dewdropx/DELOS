import os
import json
import subprocess
from pathlib import Path

def get_start_menu_paths():
    """return windows start menu application directories"""

    paths = []

    user_start_menu = os.environ.get("APPDATA")
    common_start_menu = os.environ.get("PROGRAMDATA")

    if user_start_menu:
        paths.append(
            Path(common_start_menu) /
            "Microsoft/Windows/Start Menu/Programs"
        )

    if common_start_menu:
        paths.append(
            Path(common_start_menu) /
            "Microsoft/Windows/Start Menu/Programs"
        )

    return paths

def discover_shortcuts(applications):
    """discover applications through start menu shortcuts"""

    for directory in get_start_menu_paths():
        if not directory.exists():
            continue

        for shortcut in directory.rglob("*.lnk"):
            name = shortcut.stem
            key = name.casefold()

            if key not in applications:
                applications[key] = {
                    "name": name,
                    "sources": [],
                    "app_id": None,
                    "shortcut": None
                }

            app = applications[key]

            if "shortcut" not in app["sources"]:
                app["sources"].append("shortcut")

            app["shortcut"] = str(shortcut)

def discover_registered_apps(applications):
    """discover applications registered with the windows start menu"""

    command = (
        "Get-StartApps | "
        "Select-Object Name, AppID | "
        "ConvertTo-Json -Compress"
    )

    result = subprocess.run(
        [
            "powershell.exe",
            "-NoProfile",
            "-NonInteractive",
            "-Command",
            command
        ],
        capture_output = True,
        text = True,
        timeout = 15,
        check = True
    )

    if not result.stdout.strip():
        return

    registered_apps = json.loads(result.stdout)

    if isinstance(registered_apps, dict):
        registered_apps = [registered_apps]

    for item in registered_apps:
        name = item.get("Name")
        app_id = item.get("AppID")

        if not name:
            continue

        key = name.casefold()

        if key not in applications:
            applications[key] = {
                "name": name,
                "sources": [],
                "app_id": None,
                "shortcut": None
            }

        app = applications[key]

        if "start_menu_registry" not in app["sources"]:
            app["sources"].append("start_menu_registry")

        app["app_id"] = app_id

def discover_applications():
    """discover applications from multiple windows sources"""

    applications = {}

    discover_shortcuts(applications)
    discover_registered_apps(applications)

    result = list(applications.values())

    result.sort(
        key = lambda app: app["name"].casefold()
    )

    return result