import subprocess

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