from pydantic import BaseModel
from typing import Optional

class CPUInfo(BaseModel):
    usage_percent: float
    logical_cores: int
    physical_cores: Optional[int]
    frequency_mhz: Optional[float]


class MemoryInfo(BaseModel):
    total_gb: float
    available_gb: float
    used_gb: float
    usage_percent: float
    swap_total_gb: float
    swap_used_gb: float


class DiskInfo(BaseModel):
    device: str
    mountpoint: str
    filesystem: str
    total_gb: float
    used_gb: float
    free_gb: float
    usage_percent: float


class BatteryInfo(BaseModel):
    percentage: float
    status: str
    plugged_in: bool
    seconds_left: Optional[int] = None


class SystemOverview(BaseModel):
    cpu: CPUInfo
    memory: MemoryInfo
    disks: list[DiskInfo]
    battery: Optional[BatteryInfo]

class ProcessInfo(BaseModel):
    pid: int
    name: Optional[str]
    status: Optional[str]
    username: Optional[str]
    memory_mb: float
    memory_percent: float


class ProcessDetails(ProcessInfo):
    cpu_percent: float
    created_at: float

class ProcessActionResponse(BaseModel):
    pid: int
    name: str
    status: str
    message: str

class ProcessActionConfirmation(BaseModel):
    token: str