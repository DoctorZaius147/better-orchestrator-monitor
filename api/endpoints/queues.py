"""
Queue Items (Transactions) Endpoints
Wrapper for UiPath Orchestrator Queue Items API
"""
from typing import List, Dict, Optional
from api.client import OrchestratorClient


class QueuesAPI:
    """API wrapper for Queue Items (Transactions) operations"""
    
    def __init__(self, client: OrchestratorClient):
        self.client = client
    
    def get_queue_items(
        self,
        status: Optional[str] = None,
        top: int = 1000,
        orderby: str = "CreationTime desc"
    ) -> List[Dict]:
        """
        Get queue items (transactions)
        
        Args:
            status: Filter by status ('Successful', 'Failed', 'New', 'InProgress', etc.)
            top: Maximum number of results
            orderby: Sort order
        
        Returns:
            List of queue item dictionaries
        """
        filter_expr = None
        if status:
            filter_expr = f"Status eq '{status}'"
        
        response = self.client.get_odata(
            endpoint="/odata/QueueItems",
            filter=filter_expr,
            expand="QueueDefinition,Robot",
            orderby=orderby,
            top=top
        )
        
        return response.get('value', [])
    
    def get_successful_transactions(self, top: int = 1000) -> List[Dict]:
        """Get successful queue items"""
        return self.get_queue_items(status="Successful", top=top)
    
    def get_failed_transactions(self, top: int = 1000) -> List[Dict]:
        """Get failed queue items"""
        return self.get_queue_items(status="Failed", top=top)
    
    def get_failed_system_exception_transactions(self, top: int = 1000) -> List[Dict]:
        """Get failed queue items"""
        items = self.get_queue_items(status="Failed", top=top)
        system_exc_items = []
        for item in items:
        # Check top-level field, if available
            if item.get("ProcessingExceptionType") == "ApplicationException":
                system_exc_items.append(item)
        # Or check nested field, if available
            elif item.get("ProcessingException") and item["ProcessingException"].get("Type") == "ApplicationException":
                system_exc_items.append(item)        
        return system_exc_items    
    
    def get_transactions_by_date_range(
        self,
        start_date: str,
        end_date: str,
        status: Optional[str] = None,
        top: int = 1000
    ) -> List[Dict]:
        """
        Get transactions within a date range
        
        Args:
            start_date: Start date in ISO format
            end_date: End date in ISO format
            status: Optional status filter
            top: Maximum results
        
        Returns:
            List of queue items
        """
        filter_parts = [
            f"CreationTime ge {start_date}",
            f"CreationTime le {end_date}"
        ]
        
        if status:
            filter_parts.append(f"Status eq '{status}'")
        
        filter_expr = " and ".join(filter_parts)
        
        response = self.client.get_odata(
            endpoint="/odata/QueueItems",
            filter=filter_expr,
            expand="QueueDefinition,Robot",
            orderby="CreationTime desc",
            top=top
        )
        
        return response.get('value', [])
    
    def get_queue_definitions(self) -> List[Dict]:
        """
        Get all queue definitions
        
        Returns:
            List of queue definition dictionaries
        """
        response = self.client.get_odata(
            endpoint="/odata/QueueDefinitions",
            orderby="Name",
            top=100
        )
        
        return response.get('value', [])
    
    def get_transaction_statistics(self) -> Dict[str, int]:
        """
        Get summary statistics of transactions
        
        Returns:
            Dictionary with counts by status
        """
        # Get counts for different statuses
        statuses = ['Successful', 'Failed', 'InProgress', 'New']
        stats = {}
        
        for status in statuses:
            response = self.client.get_odata(
                endpoint="/odata/QueueItems",
                filter=f"Status eq '{status}'",
                top=0,
                count=True
            )
            # OData count is in @odata.count
            stats[status] = response.get('@odata.count', 0)
        
        return stats
    
    def get_failed_transactions_with_details(self, days: int = 7) -> List[Dict]:
        """
        Get failed transactions from last N days with full details
        
        Args:
            days: Number of days to look back
        
        Returns:
            List of failed transactions with exception details
        """
        from datetime import datetime, timedelta
        
        # Calculate date range
        end_date = datetime.utcnow()
        start_date = end_date - timedelta(days=days)
        
        # Format as ISO 8601
        start_str = start_date.strftime('%Y-%m-%dT%H:%M:%SZ')
        end_str = end_date.strftime('%Y-%m-%dT%H:%M:%SZ')
        
        return self.get_transactions_by_date_range(
            start_date=start_str,
            end_date=end_str,
            status="Failed"
        )

    def get_failed_system_transactions_with_details(self, days: int = 7) -> List[Dict]:
        """
        Get failed transactions from last N days with full details
        
        Args:
            days: Number of days to look back
        
        Returns:
            List of failed transactions with exception details
        """
        from datetime import datetime, timedelta
        
        # Calculate date range
        end_date = datetime.utcnow()
        start_date = end_date - timedelta(days=days)
        
        # Format as ISO 8601
        start_str = start_date.strftime('%Y-%m-%dT%H:%M:%SZ')
        end_str = end_date.strftime('%Y-%m-%dT%H:%M:%SZ')

        items = self.get_transactions_by_date_range(start_date=start_str,end_date=end_str,status="Failed")
        system_exc_items = []

        for item in items:
        # Check top-level field, if available
            if item.get("ProcessingExceptionType") == "ApplicationException":
                system_exc_items.append(item)
        # Or check nested field, if available
            elif item.get("ProcessingException") and item["ProcessingException"].get("Type") == "ApplicationException":
                system_exc_items.append(item)        
        return system_exc_items