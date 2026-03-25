from typing import Optional

from fastapi import APIRouter, Query

from server.dependencies import get_client
from api.endpoints.queues import QueuesAPI

router = APIRouter()


def _map_item(item: dict) -> dict:
    queue_def = item.get("QueueDefinition") or {}
    exc = item.get("ProcessingException") or {}

    exc_type = (
        item.get("ProcessingExceptionType")
        or exc.get("Type")
        or "Unknown"
    )
    error_msg = exc.get("Reason", "")

    specific_content = item.get("SpecificContent")
    output = item.get("Output")

    return {
        "id": item.get("Id"),
        "queue": queue_def.get("Name", "N/A"),
        "reference": item.get("Reference", ""),
        "exception_type": exc_type,
        "error_message": error_msg,
        "retry_count": item.get("RetryNumber", 0),
        "creation_time": item.get("CreationTime"),
        "folder": item.get("OrganizationUnitFullyQualifiedName", ""),
        "details": {
            "status": item.get("Status"),
            "priority": item.get("Priority"),
            "start_processing": item.get("StartProcessing"),
            "end_processing": item.get("EndProcessing"),
            "exception": {
                "type": exc_type,
                "reason": error_msg,
                "details": exc.get("Details", ""),
            },
            "specific_content": specific_content,
            "output": output,
        },
    }


@router.get("/failed-transactions")
def get_failed_transactions(
    days: int = Query(7, ge=1, le=90),
    folder_id: Optional[int] = Query(None),
):
    client = get_client(folder_id)
    api = QueuesAPI(client)
    items = api.get_failed_system_transactions_with_details(days=days)
    return [_map_item(i) for i in items]
