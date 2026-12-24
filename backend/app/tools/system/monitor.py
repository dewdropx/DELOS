import psutil

def get_cpu_info():
    return {
        "usage_percent": psutil.cpu_percent(interval=0.5),
        "logical_cores": psutil.cpu_count(logical=True),
        "physical_cores": psutil.cpu_count(logical=False),
        "frequency_mhz": psutil.cpu_freq().current

        if psutil.cpu_freq() else None
    }

def get_memory_info():
    memory = psutil.virtual_memory()
    swap = psutil.swap_memory()

    return {
        "total_gb": round(memory.total / (1024 ** 3), 2),
        "available_gb": round(memory.available / (1024 ** 3), 2),
        "used_gb": round(memory.used / (1024 ** 3), 2),
        "usage_percent": memory.percent,
        "swap_total_gb": round(swap.total / (1024 ** 3), 2),
        "swap_used_gb": round(swap.used / (1024 ** 3), 2)
    }

def get_disk_info():
    disks = []

    for partition in psutil.disk_partitions():
        try:
            usage = psutil.disk_usage(partition.mountpoint)

            disks.append({
                "device": partition.device,
                "mountpoint": partition.mountpoint,
                "filesystem": partition.fstype,
                "total_gb": round(usage.total / (1024 ** 3), 2),
                "used_gb": round(usage.used / (1024 ** 3), 2),
                "free_gb": round(usage.free / (1024 ** 3), 2),
                "usage_percent": usage.percent
            })

        except PermissionError:
            continue

    return disks

def get_battery_info():
    battery = psutil.sensors_battery()

    if battery is None:
        return None

    if battery.power_plugged:
        status = "charging"
    else:
        status = "discharging"

    secs_left = battery.secsleft

    if secs_left == psutil.POWER_TIME_UNLIMITED:
        time_remaining = None
    elif secs_left == psutil.POWER_TIME_UNKNOWN:
        time_remaining = None
    else:
        time_remaining = secs_left

    return {
        "percentage": battery.percent,
        "status": status,
        "plugged_in": battery.power_plugged,
        "seconds_left": time_remaining
    }

def get_system_overview():
    return {
        "cpu": get_cpu_info(),
        "memory": get_memory_info(),
        "disks": get_disk_info(),
        "battery": get_battery_info()
    }