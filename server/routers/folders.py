from fastapi import APIRouter
from server.dependencies import get_client
from api.endpoints.folders import FoldersAPI

router = APIRouter()


@router.get("/folders")
def list_folders():
    client = get_client()
    api = FoldersAPI(client)
    folders = api.get_all_folders_for_current_user()
    return [
        {
            "id": f.get("Id"),
            "display_name": f.get("DisplayName"),
            "fully_qualified_name": f.get("FullyQualifiedName"),
        }
        for f in folders
    ]
