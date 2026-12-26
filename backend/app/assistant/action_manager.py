import secrets
import psutil
import time
import threading
from app.tools.system.processes import(
    _validate_process_target,
    terminate_process,
    suspend_process,
    resume_process
)

PENDING_ACTIONS = {}
ACTION_LOCK = threading.Lock()
ACTION_EXPIRY_SECONDS = 60
PROCESS_ACTIONS = {
    "terminate_process": terminate_process,
    "suspend_process": suspend_process,
    "resume_process": resume_process
}

def cleanup_expired_actions():
    current_time = time.time()

    expired_tokens = [
        token
        for token, action in PENDING_ACTIONS.items()
        if current_time > action["expires_at"]
    ]

    for token in expired_tokens:
        PENDING_ACTIONS.pop(token, None)

def prepare_process_action(
    action_name: str,
    pid: int,
    expected_create_time: float
) -> dict:
    if action_name not in PROCESS_ACTIONS:
        raise ValueError("unsupported process action")

    process = _validate_process_target(pid, expected_create_time)
    process_name = process.name()
    current_status = process.status()

    if action_name == "suspend_process":
        if current_status == psutil.STATUS_STOPPED:
            raise ValueError(f"process '{process_name}' is already suspended")

    elif action_name == "resume_process":
        if current_status != psutil.STATUS_STOPPED:
            raise ValueError(f"process '{process_name}' is not suspended")

    token = secrets.token_urlsafe(32)
    expires_at = time.time() + ACTION_EXPIRY_SECONDS

    action = {
        "token": token,
        "action": action_name,
        "pid": pid,
        "name": process_name,
        "expected_create_time": expected_create_time,
        "expires_at": expires_at
    }

    with ACTION_LOCK:
        cleanup_expired_actions()
        PENDING_ACTIONS[token] = action

    action_labels = {
        "terminate_process": "terminate",
        "suspend_process": "suspend",
        "resume_process": "resume"
    }

    return {
        "status": "pending_confirmation",
        "pending_action": {
            "token": token,
            "action": action_name,
            "pid": pid,
            "name": process_name,
            "expires_at": expires_at
        },
        "message": (
            f"{action_labels[action_name]} operation on "
            f"'{process_name}' (PID: {pid}) requires your confirmation"
        )
    }


def confirm_process_action(token: str) -> dict:
    if not isinstance(token, str) or not token.strip():
        raise ValueError("a valid confirmation token is required")

    with ACTION_LOCK:
        action = PENDING_ACTIONS.pop(token, None)

    if action is None:
        raise ValueError("this confirmation request is invalid or has already been used")

    if time.time() > action["expires_at"]:
        raise ValueError("this confirmation request has expired")

    executor = PROCESS_ACTIONS.get(action["action"])

    if executor is None:
        raise ValueError("unsupported process action")

    return executor(
        pid = action["pid"],
        expected_create_time = action["expected_create_time"]
    )

def cancel_pending_action(token: str) -> bool:
    with ACTION_LOCK:
        action = PENDING_ACTIONS.pop(token, None)

    return action is not None