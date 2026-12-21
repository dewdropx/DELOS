from typing import Optional
from fastapi import APIRouter
from app.tools.system.monitor import (
    get_cpu_info,
    get_memory_info,
    get_disk_info,
    get_battery_info
)
from app.schemas.system import (
    CPUInfo,
    MemoryInfo,
    DiskInfo,
    BatteryInfo,
    SystemOverview
)

router = APIRouter(prefix = "/system", tags = ["System"])

@router.get("/cpu", response_model = CPUInfo)
def cpu_info():
    return get_cpu_info()


@router.get("/memory", response_model = MemoryInfo)
def memory_info():
    return get_memory_info()


@router.get("/disks", response_model = list[DiskInfo])
def disk_info():
    return get_disk_info()


@router.get("/battery", response_model = Optional[BatteryInfo])
def battery_info():
    return get_battery_info()


@router.get("/overview", response_model = SystemOverview)
def system_overview():
    return {
        "cpu": get_cpu_info(),
        "memory": get_memory_info(),
        "disks": get_disk_info(),
        "battery": get_battery_info()
    }