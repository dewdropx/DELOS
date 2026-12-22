from fastapi import APIRouter, HTTPException
from app.tools.applications.controller import(
    get_registered_applications,
    launch_application,
    launch_discovered_application
)
from app.schemas.apps import(
    LaunchApplicationRequest,
    LaunchApplicationResponse,
    LaunchDiscoveredApplicationResponse
)

router = APIRouter(prefix="/apps", tags=["Applications"])

@router.get("/")
def list_applications():
    return get_registered_applications()

@router.post(
    "/launch",
    response_model = LaunchApplicationResponse
)
def launch_app(request: LaunchApplicationRequest):
    try:
        return launch_application(request.application)

    except ValueError as error:
        raise HTTPException(
            status_code = 404,
            detail = str(error)
        )

    except RuntimeError as error:
        raise HTTPException(
            status_code = 500,
            detail = str(error)
        )

@router.post(
    "/launch-discovered",
    response_model = LaunchDiscoveredApplicationResponse
)
def launch_discovered_app(request: LaunchApplicationRequest):
    try:
        return launch_discovered_application(
            request.application
        )

    except ValueError as error:
        raise HTTPException(
            status_code = 404,
            detail = str(error)
        )

    except RuntimeError as error:
        raise HTTPException(
            status_code = 500,
            detail = str(error)
        )