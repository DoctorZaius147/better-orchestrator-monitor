"""
Shared FastAPI dependencies: auth handler, config, per-request client factory.
"""
import threading
from typing import Optional

from api.auth import AuthHandler
from api.client import OrchestratorClient
from utils.config_manager import ConfigManager

_lock = threading.Lock()
_config: Optional[ConfigManager] = None
_auth_handler: Optional[AuthHandler] = None


def init_dependencies() -> None:
    """Called once at server startup to authenticate and cache shared state."""
    global _config, _auth_handler
    _config = ConfigManager()
    _auth_handler = AuthHandler(
        base_url=_config.orchestrator_url,
        tenancy_name=_config.tenancy_name or None,
    )
    _auth_handler.authenticate(_config.username, _config.password)


def get_config() -> ConfigManager:
    return _config


def get_client(folder_id: Optional[int] = None) -> OrchestratorClient:
    """
    Return a new OrchestratorClient for this request.
    Re-authenticates if the shared token has expired (double-checked locking).
    Creating a fresh OrchestratorClient is cheap — no network call.
    """
    if not _auth_handler.is_token_valid():
        with _lock:
            if not _auth_handler.is_token_valid():
                _auth_handler.authenticate(_config.username, _config.password)
    return OrchestratorClient(_auth_handler, folder_id=folder_id)
