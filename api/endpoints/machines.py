"""
Machines & Sessions Endpoints
Wrapper for UiPath Orchestrator Machines and Sessions API
"""
from typing import List, Dict, Optional
from api.client import OrchestratorClient


class MachinesAPI:
    """API wrapper for Machines and Sessions operations"""
    
    def __init__(self, client: OrchestratorClient):
        self.client = client
    
    def get_machines(self, top: int = 100) -> List[Dict]:
        """
        Get all machines
        
        Args:
            top: Maximum number of results
        
        Returns:
            List of machine dictionaries
        """
        response = self.client.get_odata(
            endpoint="/odata/Machines",
            expand="RobotVersions",
            orderby="Name",
            top=top
        )
        
        return response.get('value', [])
    
    def get_sessions(self, top: int = 100) -> List[Dict]:
        """
        Get all robot sessions
        
        Args:
            top: Maximum number of results
        
        Returns:
            List of session dictionaries
        """
        response = self.client.get_odata(
            endpoint="/odata/Sessions",
            expand="Robot,Job",
            orderby="ReportingTime desc",
            top=top
        )
        
        return response.get('value', [])
    
    def get_machine_session_runtimes(
        self,
        folder_id: Optional[int] = None,
        runtime_type: Optional[str] = None
    ) -> List[Dict]:
        """
        Get machine runtime sessions
        
        Args:
            folder_id: Optional folder ID to filter
            runtime_type: Optional runtime type (e.g., 'Unattended', 'Attended')
        
        Returns:
            List of machine session runtime dictionaries
        """
        params = {}
        if runtime_type:
            params['runtimeType'] = runtime_type
        
        endpoint = "/odata/Sessions/UiPath.Server.Configuration.OData.GetMachineSessionRuntimes"
        
        if folder_id:
            endpoint = f"/odata/Sessions/UiPath.Server.Configuration.OData.GetMachineSessionRuntimesByFolderId(folderId={folder_id})"
        
        response = self.client.get_odata(
            endpoint=endpoint,
            additional_params=params,
            top=100
        )
        
        return response.get('value', [])
    
    def get_available_machines_summary(self) -> Dict[str, int]:
        """
        Get summary of machine statuses
        
        Returns:
            Dictionary with counts by status
        """
        sessions = self.get_sessions()
        
        summary = {
            'Available': 0,
            'Busy': 0,
            'Disconnected': 0,
            'Unresponsive': 0
        }
        
        for session in sessions:
            state = session.get('State', 'Unknown')
            is_unresponsive = session.get('IsUnresponsive', False)
            
            if is_unresponsive:
                summary['Unresponsive'] += 1
            elif state in summary:
                summary[state] += 1
        
        return summary
