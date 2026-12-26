from app.tools.applications.controller import launch_discovered_application
from app.assistant.action_manager import prepare_process_action
from app.tools.system.monitor import(
    get_cpu_info,
    get_memory_info,
    get_disk_info,
    get_battery_info,
    get_system_overview
)
from app.tools.system.processes import(
    get_processes,
    search_processes,
    get_process_details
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
    },
    {
        "type": "function",
        "function": {
            "name": "get_processes",
            "description": "list currently running processes, sorted by memory consumption. Can optionally limit the number of results",
            "parameters": {
                "type": "object",
                "properties": {
                    "limit": {
                        "type": "integer",
                        "description": "maximum number of processes to return, between 1 and 200"
                    }
                },
                "required": [],
                "additionalProperties": False
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "search_processes",
            "description": "search currently running processes by application or process name. Returns matching processes with their PID and memory usage",
            "parameters": {
                "type": "object",
                "properties": {
                    "name": {
                        "type": "string",
                        "description": "process name or part of a process name to search for"
                    },
                    "limit": {
                        "type": "integer",
                        "description": "maximum number of matching processes to return, between 1 and 200"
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
            "name": "get_process_details",
            "description": "retrieve detailed information about a running process using its PID, including CPU usage, memory usage, username, status, and creation time",
            "parameters": {
                "type": "object",
                "properties": {
                    "pid": {
                        "type": "integer",
                        "description": "positive process ID of the process to inspect"
                    }
                },
                "required": ["pid"],
                "additionalProperties": False
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "prepare_process_action",
            "description": "prepare a process operation for explicit user confirmation. supported actions are terminate_process, suspend_process, and resume_process. this function DOES NOT execute the action. first inspect the process using get_process_details, then provide its exact PID and created_at timestamp. the user must separately confirm the operation.",
            "parameters": {
                "type": "object",
                "properties": {
                    "action_name": {
                        "type": "string",
                        "enum": [
                            "terminate_process",
                            "suspend_process",
                            "resume_process"
                        ],
                        "description": "the process operation to prepare"
                    },
                    "pid": {
                        "type": "integer",
                        "description": "PID of the target process"
                    },
                    "expected_create_time": {
                        "type": "number",
                        "description": "exact created_at timestamp from get_process_details"
                    }
                },
                "required": [
                    "action_name",
                    "pid",
                    "expected_create_time"
                ],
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
    "get_system_overview": get_system_overview,
    "get_processes": get_processes,
    "search_processes": search_processes,
    "get_process_details": get_process_details,
    "prepare_process_action": prepare_process_action
}