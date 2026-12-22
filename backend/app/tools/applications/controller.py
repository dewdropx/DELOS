import os
import subprocess
from app.tools.applications.discovery import(
    discover_applications
)

APPLICATION_REGISTRY = {
    "notepad": ["notepad.exe"],
    "calculator": ["calc.exe"],
    "paint": ["mspaint.exe"],
    "explorer": ["explorer.exe"],
}

def get_registered_applications():
    return list(APPLICATION_REGISTRY.keys())

def launch_application(name: str):
    app_name = name.strip().casefold()

    if app_name not in APPLICATION_REGISTRY:
        raise ValueError(f"Application '{name}' is not registered")

    command = APPLICATION_REGISTRY[app_name]

    try:
        process = subprocess.Popen(
            command,
            shell = False
        )

        return {
            "application": app_name,
            "pid": process.pid,
            "status": "launched"
        }

    except FileNotFoundError:
        raise RuntimeError(
            f"Executable for '{app_name}' was not found"
        )

def launch_discovered_application(name: str):
    requested_name = name.strip().casefold()
    applications = discover_applications()

    matched_application = next(
        (
            application
            for application in applications
            if application["name"].casefold() == requested_name
        ),
        None
    )

    if matched_application is None:
        raise ValueError(
            f"application '{name}' was not found"
        )

    shortcut = matched_application["shortcut"]
    app_id = matched_application["app_id"]

    try:
        if shortcut:
            os.startfile(shortcut)
            method = "shortcut"
        elif app_id:
            subprocess.Popen(
                [
                    "explorer.exe",
                    f"shell:AppsFolder\\{app_id}"
                ],
                shell = False
            )
            method = "app_id"
        else:
            raise RuntimeError(
                f"no launch method available for '{name}'"
            )

        return {
            "application": matched_application["name"],
            "status": "launched",
            "method": method
        }

    except OSError as error:
        raise RuntimeError(
            f"could not launch '{name}': {error}"
        )