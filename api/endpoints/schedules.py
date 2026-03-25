"""
Process Schedules (Triggers) Endpoints
Wrapper for UiPath Orchestrator Process Schedules API
"""
from typing import List, Dict, Optional
from api.client import OrchestratorClient


class SchedulesAPI:
    """API wrapper for Process Schedules (Triggers) operations"""
    
    def __init__(self, client: OrchestratorClient):
        self.client = client
    
    def get_process_schedules(
        self,
        enabled: Optional[bool] = None,
        type: Optional[str] = None,
        top: int = 100
    ) -> List[Dict]:
        """
        Get process schedules (triggers)
        
        Args:
            enabled: Filter by enabled status (True/False/None for all)
            top: Maximum number of results
        
        Returns:
            List of process schedule dictionaries
        """
        filter_expr = None
        if enabled is not None:
            filter_expr = f"Enabled eq {str(enabled).lower()}"

        if type == "Time":
            filter_expr = "QueueDefinitionId eq null"
        
        response = self.client.get_odata(
            endpoint="/odata/ProcessSchedules",
            filter=filter_expr,
            orderby="Name",
            top=top
        )
        
        return response.get('value', [])
    
    def get_all_schedules(self) -> List[Dict]:
        """Get all schedules (both enabled and disabled)"""
        return self.get_process_schedules(enabled=None)
    
    def get_enabled_schedules(self) -> List[Dict]:
        """Get only enabled schedules"""
        return self.get_process_schedules(enabled=True)

    def get_time_schedules(self) -> List[Dict]:
        """Get only Time based schedules"""
        return self.get_process_schedules(type="Time")
    
    def get_disabled_schedules(self) -> List[Dict]:
        """Get only disabled schedules"""
        return self.get_process_schedules(enabled=False)
    
    def get_schedule_by_id(self, schedule_id: int) -> Dict:
        """
        Get a specific schedule by ID
        
        Args:
            schedule_id: Schedule ID
        
        Returns:
            Schedule dictionary
        """
        response = self.client.get(
            endpoint=f"/odata/ProcessSchedules({schedule_id})",
            params={
                "$expand": "Release"
            }
        )
        return response
    
    def get_schedules_with_next_occurrence(self) -> List[Dict]:
        """
        Get schedules with calculated next occurrence times
        
        Returns:
            List of schedules with NextOccurrence field
        """
        schedules = self.get_all_schedules()
        
        # The API already includes StartProcessNextOccurrence field
        # We just return the schedules as-is
        return schedules
