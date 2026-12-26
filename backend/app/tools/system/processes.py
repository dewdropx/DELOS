import psutil

def get_processes(limit: int | None = 50):
    if limit is not None and limit < 1:
        raise ValueError("limit must be greater than zero")

    processes = []
    total_memory = psutil.virtual_memory().total

    for proc in psutil.process_iter(
        attrs = ["pid", "name", "status", "username", "memory_info"]
    ):
        try:
            info = proc.info
            memory_info = info["memory_info"]

            if memory_info is None:
                continue

            memory_mb = round(memory_info.rss / (1024 ** 2), 2)
            memory_percent = round(
                (memory_info.rss / total_memory) * 100, 2
            )

            processes.append({
                "pid": info["pid"],
                "name": info["name"],
                "status": info["status"],
                "username": info["username"],
                "memory_mb": memory_mb,
                "memory_percent": memory_percent
            })

        except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess):
            continue

    processes.sort(
        key = lambda process: process["memory_mb"],
        reverse = True
    )

    return processes[:limit] if limit is not None else processes

def search_processes(name: str, limit: int = 50):
    if not name or not name.strip():
        raise ValueError("process name cannot be empty")

    if limit < 1:
        raise ValueError("limit must be greater than zero")

    name = name.casefold()
    processes = get_processes(limit = None)

    return [
        process for process in processes
        if process["name"] and name in process["name"].casefold()
    ][:limit]

def get_process_details(pid: int):
    if pid <= 0:
        raise ValueError("PID must be a positive integer")

    process = psutil.Process(pid)

    with process.oneshot():
        memory = process.memory_info()

        return {
            "pid": process.pid,
            "name": process.name(),
            "status": process.status(),
            "username": process.username(),
            "memory_mb": round(memory.rss / (1024 ** 2), 2),
            "memory_percent": round(process.memory_percent(), 2),
            "cpu_percent": process.cpu_percent(interval = 0.1),
            "created_at": process.create_time()
        }

PROTECTED_PROCESS_NAMES = {
    "system",
    "registry",
    "smss.exe",
    "csrss.exe",
    "wininit.exe",
    "services.exe",
    "lsass.exe",
    "winlogon.exe",
    "svchost.exe",
    "fontdrvhost.exe",
    "dwm.exe"
}

def _validate_process_target(pid: int, expected_create_time: float):
    if type(pid) is not int or pid <= 0:
        raise ValueError("PID must be a positive integer")

    if not isinstance(expected_create_time, (int, float)):
        raise ValueError("a valid process creation timestamp is required")

    process = psutil.Process(pid)
    actual_create_time = process.create_time()

    if abs(actual_create_time - expected_create_time) > 0.01:
        raise ValueError("process identity has changed, inspect the process again")

    process_name = process.name().casefold()

    if pid <= 4 or process_name in PROTECTED_PROCESS_NAMES:
        raise PermissionError(f"modification of protected process '{process_name}' is blocked")

    protected_pids = {psutil.Process().pid}
    current_process = psutil.Process()

    while current_process.ppid() > 0:
        parent_pid = current_process.ppid()
        protected_pids.add(parent_pid)

        try:
            current_process = psutil.Process(parent_pid)

        except psutil.NoSuchProcess:
            break

    if pid in protected_pids:
        raise PermissionError("modification of DELOS or one of its parent processes is blocked")

    return process

def terminate_process(pid: int, expected_create_time: float):
    process = _validate_process_target(pid, expected_create_time)
    process_name = process.name()

    if not process.is_running():
        raise psutil.NoSuchProcess(pid)

    process.terminate()

    try:
        process.wait(timeout = 3)

    except psutil.TimeoutExpired:
        return {
            "pid": pid,
            "name": process_name,
            "status": "termination_timeout",
            "message": "the process didn't exit within 3 seconds"
        }

    return {
        "pid": pid,
        "name": process_name,
        "status": "terminated",
        "message": "process terminated successfully"
    }

def suspend_process(pid: int, expected_create_time: float):
    process = _validate_process_target(pid, expected_create_time)
    process_name = process.name()

    if not process.is_running():
        raise psutil.NoSuchProcess(pid)

    if process.status() == psutil.STATUS_STOPPED:
        raise ValueError(f"process '{process_name}' is already suspended")

    process.suspend()

    return {
        "pid": pid,
        "name": process_name,
        "status": "suspended",
        "message": "process suspended successfully"
    }

def resume_process(pid: int, expected_create_time: float):
    process = _validate_process_target(pid, expected_create_time)
    process_name = process.name()

    if not process.is_running():
        raise psutil.NoSuchProcess(pid)

    if process.status() != psutil.STATUS_STOPPED:
        raise ValueError(f"process '{process_name}' is not suspended")

    process.resume()

    return {
        "pid": pid,
        "name": process_name,
        "status": "resumed",
        "message": "process resumeed successfully"
    }