from app.tools.applications.controller import launch_discovered_application
from app.tools.system.monitor import(
    get_cpu_info,
    get_memory_info,
    get_disk_info,
    get_battery_info,
    get_system_overview
)

TOOL_DEFINITIONS = [
    {
        "type": "function",
        "function": {
            "name": "launch_application",
            "description": "launch an installed application on the user's computer by its application name",
            "parameters": {
                "type": "object",
                "properties": {
                    "name": {
                        "type": "string",
                        "description": "the exact or commonly used name of the application to launch"
                    }
                },
                "required": ["name"],
                "additionalProperties": False
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "get_cpu_info",
            "description": "retrieve live CPU information, including usage percentage, logical cores, physical cores, and current frequency",
            "parameters": {
                "type": "object",
                "properties": {},
                "required": [],
                "additionalProperties": False
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "get_memory_info",
            "description": "retrieve live RAM and swap memory information, including total, used, available memory, and usage percentage",
            "parameters": {
                "type": "object",
                "properties": {},
                "required": [],
                "additionalProperties": False
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "get_disk_info",
            "description": "retrieve storage information for available disk partitions, including total, used, free space, and usage percentage",
            "parameters": {
                "type": "object",
                "properties": {},
                "required": [],
                "additionalProperties": False
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "get_battery_info",
            "description": "retrieve battery information, including charge percentage, charging status, plugged-in status, and estimated remaining time",
            "parameters": {
                "type": "object",
                "properties": {},
                "required": [],
                "additionalProperties": False
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "get_system_overview",
            "description": "retrieve a complete system resource overview, including CPU, memory, swap, disk storage, and battery information",
            "parameters": {
                "type": "object",
                "properties": {},
                "required": [],
                "additionalProperties": False
            }
        }
    }
]

TOOL_EXECUTORS = {
    "launch_application": launch_discovered_application,
    "get_cpu_info": get_cpu_info,
    "get_memory_info": get_memory_info,
    "get_disk_info": get_disk_info,
    "get_battery_info": get_battery_info,
    "get_system_overview": get_system_overview
}