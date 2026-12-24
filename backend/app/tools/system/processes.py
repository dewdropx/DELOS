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