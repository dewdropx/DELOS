import sys
sys.path.insert(0, "backend")

from app.assistant.tool_executor import execute_tool

def test_unknown_tool():
    result = execute_tool(
        "delete_everything",
        {}
    )

    print(result)

def test_invalid_arguments():
    result = execute_tool(
        "launch_application",
        {"name": ""}
    )

    print(result)

if __name__ == "__main__":
    test_unknown_tool()
    test_invalid_arguments()