from fastapi import APIRouter
from server.dependencies import get_config

router = APIRouter()


@router.get("/config")
def read_config():
    cfg = get_config()
    return {
        "timezone": cfg.timezone,
        "refresh_interval_seconds": cfg.refresh_interval,
        "default_folder_id": cfg.default_folder_id,
    }
