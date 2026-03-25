"""
Jobs Endpoints
Wrapper for UiPath Orchestrator Jobs API
"""
from typing import Optional, List, Dict
from api.client import OrchestratorClient


class JobsAPI:
    """API wrapper for Jobs operations"""
    
    def __init__(self, client: OrchestratorClient):
        self.client = client
    
    def get_jobs(
        self,
        state: Optional[str] = None,
        top: int = 100,
        orderby: str = "CreationTime desc"
    ) -> List[Dict]:
        """
        Get jobs with optional filtering
        
        Args:
            state: Filter by state (e.g., 'Running', 'Pending', 'Successful', 'Faulted')
            top: Maximum number of results
            orderby: Sort order
        
        Returns:
            List of job dictionaries
        """
        filter_expr = None
        if state:
            filter_expr = f"State eq '{state}'"
        
        response = self.client.get_odata(
            endpoint="/odata/Jobs",
            filter=filter_expr,
            expand="Robot,Release,Machine",
            orderby=orderby,
            top=top
        )
        
        return response.get('value', [])
    
    def get_running_jobs(self, top: int = 100) -> List[Dict]:
        """Get currently running jobs"""
        return self.get_jobs(state="Running", top=top)
    
    def get_pending_jobs(self, top: int = 100) -> List[Dict]:
        """Get pending jobs"""
        return self.get_jobs(state="Pending", top=top)

    def get_faulted_jobs(self, top: int = 100) -> List[Dict]:
        """Get faulted jobs"""
        from datetime import datetime, timedelta, timezone

        days_to_susbtract = 7
        local_now = datetime.now().astimezone()  

         # Convert to UTC + produce Z suffix

        iso_end_datetime = local_now.astimezone(timezone.utc).isoformat(timespec="microseconds").replace("+00:00","Z")
        iso_start_datetime = (local_now - timedelta(days=days_to_susbtract)).astimezone(timezone.utc).isoformat(timespec="microseconds").replace("+00:00","Z")

        return self.get_jobs_by_date_range(state="Faulted", top=top,start_date=iso_start_datetime,end_date=iso_end_datetime)
    
    def get_job_by_id(self, job_id: int) -> Dict:
        """
        Get a specific job by ID
        
        Args:
            job_id: Job ID
        
        Returns:
            Job dictionary
        """
        response = self.client.get(
            endpoint=f"/odata/Jobs({job_id})",
            params={
                "$expand": "Robot,Release,Machine"
            }
        )
        return response
    
    def stop_job(self, job_id: int, strategy: str = "SoftStop") -> bool:
        """
        Stop a running job
        
        Args:
            job_id: Job ID to stop
            strategy: 'SoftStop' or 'Kill'
        
        Returns:
            True if successful
        """
        try:
            self.client.post(
                endpoint=f"/odata/Jobs({job_id})/UiPath.Server.Configuration.OData.StopJob",
                data={"strategy": strategy}
            )
            return True
        except Exception:
            return False
    
    def get_jobs_by_date_range(
        self,
        start_date: str,
        end_date: str,
        top: int = 1000,
        state: Optional[str] = None
    ) -> List[Dict]:
        """
        Get jobs within a date range
        
        Args:
            start_date: Start date in ISO format (e.g., '2024-01-01T00:00:00Z')
            end_date: End date in ISO format
            top: Maximum results
        
        Returns:
            List of jobs
        """
        filter_expr = f"CreationTime ge {start_date} and CreationTime le {end_date} and State eq '{state}'"
        
        response = self.client.get_odata(
            endpoint="/odata/Jobs",
            filter=filter_expr,
            expand="Robot,Release,Machine",
            orderby="CreationTime desc",
            top=top
        )
        
        return response.get('value', [])
