"""
Folders Endpoints
Wrapper for UiPath Orchestrator Folders API
"""
from typing import List, Dict
from api.client import OrchestratorClient


class FoldersAPI:
    """API wrapper for Folders operations"""
    
    def __init__(self, client: OrchestratorClient):
        self.client = client
    
    def get_all_folders_for_current_user(self) -> List[Dict]:
        """
        Get all folders accessible to current user
        
        Returns:
            List of folder dictionaries with hierarchy info
        """
        response = self.client.get(
            endpoint="/api/FoldersNavigation/GetAllFoldersForCurrentUser"
        )
        
        # This endpoint returns a list directly, not wrapped in 'value'
        return response if isinstance(response, list) else []
    
    def get_folders(self, top: int = 100) -> List[Dict]:
        """
        Get folders using OData endpoint
        
        Args:
            top: Maximum number of results
        
        Returns:
            List of folder dictionaries
        """
        response = self.client.get_odata(
            endpoint="/odata/Folders",
            orderby="DisplayName",
            top=top
        )
        
        return response.get('value', [])
    
    def get_folder_by_id(self, folder_id: int) -> Dict:
        """
        Get a specific folder by ID
        
        Args:
            folder_id: Folder ID
        
        Returns:
            Folder dictionary
        """
        response = self.client.get(
            endpoint=f"/odata/Folders({folder_id})"
        )
        return response
