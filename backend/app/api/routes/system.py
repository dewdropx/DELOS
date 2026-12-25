import psutil
from typing import Optional
from fastapi import APIRouter, HTTPException, Query
from app.schemas.system import ProcessActionConfirmation, ProcessActionResponse
from app.assistant.action_manager import confirm_process_termination, cancel_pending_action
from app.tools.system.monitor import(
    get_cpu_info,
    get_memory_info,
    get_disk_info,
    get_battery_info
)
from app.schemas.system import(
    CPUInfo,
    MemoryInfo,
    DiskInfo,
    BatteryInfo,
    SystemOverview,
    ProcessInfo,
    ProcessDetails
)
from app.tools.system.processes import(
    get_processes,
    search_processes,
    get_process_details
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

@router.get("/processes", response_model = list[ProcessInfo])
def process_list(limit: int = Query(default = 50, ge = 1, le = 200)):
    return get_processes(limit)


@router.get("/processes/search", response_model = list[ProcessInfo])
def process_search(
    name: str = Query(min_length = 1),
    limit: int = Query(default = 50, ge = 1, le = 200)
):
    return search_processes(name, limit)


@router.get("/processes/{pid}", response_model = ProcessDetails)
def process_details(pid: int):
    try:
        return get_process_details(pid)

    except psutil.NoSuchProcess:
        raise HTTPException(
            status_code = 404,
            detail = "Process not found"
        )

    except psutil.AccessDenied:
        raise HTTPException(
            status_code = 403,
            detail = "Access denied to process"
        )

@router.post("/processes/confirm", response_model = ProcessActionResponse)
def confirm_process_action(request: ProcessActionConfirmation):
    try:
        return confirm_process_termination(request.token)

    except ValueError as error:
        raise HTTPException(
            status_code = 400,
            detail = str(error)
        )

    except psutil.NoSuchProcess:
        raise HTTPException(
            status_code = 404,
            detail = "the target process no longer exists"
        )

    except psutil.AccessDenied:
        raise HTTPException(
            status_code = 403,
            detail = "access denied. the process could not be terminated"
        )

    except PermissionError as error:
        raise HTTPException(
            status_code = 403,
            detail = str(error)
        )

    except psutil.TimeoutExpired:
        raise HTTPException(
            status_code = 408,
            detail = "the process did not terminate within the allowed time"
        )

@router.post("/processes/cancel")
def cancel_process_action(request: ProcessActionConfirmation):
    cancelled = cancel_pending_action(request.token)

    if not cancelled:
        raise HTTPException(
            status_code = 404,
            detail = "confirmation request not found or already expired"
        )

    return {
        "status": "cancelled",
        "message": "process termination request cancelled"
    }