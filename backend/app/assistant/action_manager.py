import secrets
import time
import threading
from app.tools.system.processes import(
    _validate_process_target,
    terminate_process
)

PENDING_ACTIONS = {}
ACTION_LOCK = threading.Lock()
ACTION_EXPIRY_SECONDS = 60

def prepare_process_termination(
    pid: int,
    expected_create_time: float
) -> dict:
    process = _validate_process_target(pid, expected_create_time)
    process_name = process.name()

    token = secrets.token_urlsafe(32)
    expires_at = time.time() + ACTION_EXPIRY_SECONDS

    action = {
        "token": token,
        "action": "terminate_process",
        "pid": pid,
        "name": process_name,
        "expected_create_time": expected_create_time,
        "expires_at": expires_at
    }

    with ACTION_LOCK:
        PENDING_ACTIONS[token] = action

    return {
        "status": "pending_confirmation",
        "pending_action": {
            "token": token,
            "action": "terminate_process",
            "pid": pid,
            "name": process_name,
            "expires_at": expires_at
        },
        "message": (
            f"termination of '{process_name}' (PID {pid}) "
            "requires your confirmation"
        )
    }

def confirm_process_termination(token: str) -> dict:
    if not isinstance(token, str) or not token.strip():
        raise ValueError("a valid confirmation token is required")

    with ACTION_LOCK:
        action = PENDING_ACTIONS.pop(token, None)

    if action is None:
        raise ValueError("this confirmation request is invalid or has already been used")

    if time.time() > action["expires_at"]:
        raise ValueError("this confirmation request has expired")

    return terminate_process(
        pid = action["pid"],
        expected_create_time = action["expected_create_time"]
    )

def cancel_pending_action(token: str) -> bool:
    with ACTION_LOCK:
        action = PENDING_ACTIONS.pop(token, None)

    return action is not None