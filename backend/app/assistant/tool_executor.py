from fastapi import HTTPException
from app.assistant.tool_registry import TOOL_EXECUTORS

def execute_tool(tool_name: str, arguments: dict) -> dict:
    if tool_name not in TOOL_EXECUTORS:
        return {
            "status": "error",
            "message": f"unknown tool: '{tool_name}'"
        }

    if not isinstance(arguments, dict):
        return {
            "status": "error",
            "message": "tool arguments must be a dictionary"
        }

    if tool_name == "launch_application":
        name = arguments.get("name")

        if not isinstance(name, str) or not name.strip():
            return {
                "status": "error",
                "message": "a valid application name is required"
            }

        if set(arguments.keys()) != {"name"}:
            return {
                "status": "error",
                "message": "invalid arguments for launch application"
            }

    elif tool_name in {
        "get_cpu_info",
        "get_memory_info",
        "get_disk_info",
        "get_battery_info",
        "get_system_overview"
    }:
        if arguments:
            return {
                "status": "error",
                "message": f"'{tool_name}' does not accept arguments"
            }

    try:
        executor = TOOL_EXECUTORS[tool_name]
        result = executor(**arguments)

        return {
            "status": "success",
            "message": result
        }

    except HTTPException as error:
        return {
            "status": "error",
            "message": error.detail
        }

    except Exception as error:
        return {
            "status": "error",
            "message": str(error)
        }