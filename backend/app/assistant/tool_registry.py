from app.tools.applications.controller import launch_discovered_application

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
    }
]

TOOL_EXECUTORS = {
    "launch_application": launch_discovered_application
}