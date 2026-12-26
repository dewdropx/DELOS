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

    elif tool_name == "get_processes":
        if set(arguments.keys()) - {"limit"}:
            return {
                "status": "error",
                "message": "invalid arguments for get_processes"
            }

        limit = arguments.get("limit", 50)

        if type(limit) is not int or not 1 <= limit <= 200:
            return {
                "status": "error",
                "message": "limit must be an integer between 1 and 200"
            }

    elif tool_name == "search_processes":
        if set(arguments.keys()) - {"name", "limit"}:
            return {
                "status": "error",
                "message": "invalid arguments for search_processes"
            }

        name = arguments.get("name")
        limit = arguments.get("limit", 50)

        if not isinstance(name, str) or not name.strip():
            return {
                "status": "error",
                "message": "a valid process name is required"
            }

        if type(limit) is not int or not 1 <= limit <= 200:
            return {
                "status": "error",
                "message": "limit must be an integer between 1 and 200"
            }

    elif tool_name == "get_process_details":
        if set(arguments.keys()) != {"pid"}:
            return {
                "status": "error",
                "message": "a valid PID is required"
            }

        pid = arguments.get("pid")

        if type(pid) is not int or pid <= 0:
            return {
                "status": "error",
                "message": "PID must be a positive integer"
            }

    elif tool_name == "prepare_process_action":
        if set(arguments.keys()) != {"action_name", "pid", "expected_create_time"}:
            return {
                "status": "error",
                "message": "action name, PID and creation timestamp are required"
            }

        action_name = arguments.get("action_name")
        pid = arguments.get("pid")
        expected_create_time = arguments.get("expected_create_time")

        allowed_actions = {
            "terminate_process",
            "suspend_process",
            "resume_process"
        }

        if action_name not in allowed_actions:
            return {
                "status": "error",
                "message": "unsupported process action"
            }

        if type(pid) is not int or pid <= 0:
            return {
                "status": "error",
                "message": "PID must be a positive integer"
            }

        if type(expected_create_time) not in {int, float} or expected_create_time <= 0:
            return {
                "status": "error",
                "message": "a valid process creation timestamp is required"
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