from typing import Optional
from concurrent.futures import ThreadPoolExecutor

from fastapi import APIRouter, Query

from server.dependencies import get_client
from api.endpoints.queues import QueuesAPI

router = APIRouter()

_VALID_STATUSES = {"Successful", "Failed", "InProgress", "New"}


def _map_item(item: dict) -> dict:
    queue_def = item.get("QueueDefinition") or {}
    return {
        "id": item.get("Id"),
        "queue": queue_def.get("Name", "N/A"),
        "reference": item.get("Reference", ""),
        "status": item.get("Status", "Unknown"),
        "priority": item.get("Priority", "Normal"),
        "creation_time": item.get("CreationTime"),
        "start_time": item.get("StartProcessing"),
        "end_time": item.get("EndProcessing"),
        "folder": item.get("OrganizationUnitFullyQualifiedName", ""),
    }


@router.get("/transactions")
def get_transactions(
    status: Optional[str] = Query(None),
    folder_id: Optional[int] = Query(None),
):
    filter_status = status if status in _VALID_STATUSES else None
    client = get_client(folder_id)
    api = QueuesAPI(client)

    with ThreadPoolExecutor(max_workers=2) as pool:
        f_items = pool.submit(api.get_queue_items, filter_status, 500)
        f_stats = pool.submit(api.get_transaction_statistics)
        items = f_items.result()
        stats = f_stats.result()

    return {
        "items": [_map_item(i) for i in items],
        "stats": stats,
    }
