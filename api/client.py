"""
API Client
Base client for making requests to UiPath Orchestrator API
"""
import requests
from typing import Optional, Dict, Any
from api.auth import AuthHandler
# Disable InsecureRequest Warning
requests.packages.urllib3.disable_warnings(
    requests.packages.urllib3.exceptions.InsecureRequestWarning
)



class OrchestratorClient:
    """Base client for UiPath Orchestrator API with OData support"""
    
    def __init__(self, auth_handler: AuthHandler, folder_id: Optional[int] = None):
        """
        Initialize API client
        
        Args:
            auth_handler: AuthHandler instance with valid token
            folder_id: Optional folder/organization unit ID for context
        """
        self.auth = auth_handler
        self.base_url = auth_handler.base_url
        self.folder_id = folder_id
    
    def set_folder_context(self, folder_id: Optional[int]):
        """Set the current folder context for API calls"""
        self.folder_id = folder_id
    
    def _build_headers(self, additional_headers: Optional[Dict] = None) -> Dict:
        """
        Build headers for API request
        
        Args:
            additional_headers: Additional headers to include
        
        Returns:
            Complete headers dictionary
        """
        headers = self.auth.get_auth_headers()
        
        # Add folder context if set
        if self.folder_id is not None:
            headers["X-UIPATH-OrganizationUnitId"] = str(self.folder_id)
        
        # Add any additional headers
        if additional_headers:
            headers.update(additional_headers)
        
        return headers
    
    def _build_odata_params(
        self,
        filter: Optional[str] = None,
        expand: Optional[str] = None,
        select: Optional[str] = None,
        orderby: Optional[str] = None,
        top: Optional[int] = None,
        skip: Optional[int] = None,
        count: Optional[bool] = None
    ) -> Dict[str, Any]:
        """
        Build OData query parameters
        
        Args:
            filter: $filter expression
            expand: $expand expression
            select: $select fields
            orderby: $orderby expression
            top: $top limit
            skip: $skip offset
            count: $count include count
        
        Returns:
            Dictionary of query parameters
        """
        params = {}
        
        if filter:
            params['$filter'] = filter
        if expand:
            params['$expand'] = expand
        if select:
            params['$select'] = select
        if orderby:
            params['$orderby'] = orderby
        if top is not None:
            params['$top'] = top
        if skip is not None:
            params['$skip'] = skip
        if count is not None:
            params['$count'] = 'true' if count else 'false'
        
        return params
    
    def get(
        self,
        endpoint: str,
        params: Optional[Dict] = None,
        additional_headers: Optional[Dict] = None
    ) -> Dict:
        """
        Make GET request to API
        
        Args:
            endpoint: API endpoint (e.g., '/odata/Jobs')
            params: Query parameters
            additional_headers: Additional headers
        
        Returns:
            Response JSON
        
        Raises:
            Exception: If request fails
        """
        url = f"{self.base_url}{endpoint}"
        headers = self._build_headers(additional_headers)
        
        try:
            response = requests.get(
                url,
                params=params,
                headers=headers,
                timeout=30,
                verify=False
            )
            
            # Handle different status codes
            if response.status_code == 200:
                return response.json()
            elif response.status_code == 401:
                raise Exception("Unauthorized: Token may have expired. Please re-authenticate.")
            elif response.status_code == 403:
                raise Exception("Forbidden: Insufficient permissions for this resource.")
            elif response.status_code == 404:
                raise Exception("Not Found: Resource does not exist.")
            else:
                raise Exception(
                    f"Request failed with status {response.status_code}: {response.text}"
                )
        
        except requests.exceptions.Timeout:
            raise Exception("Request timed out. Please check your connection.")
        except requests.exceptions.ConnectionError:
            raise Exception("Connection failed. Please check Orchestrator URL and network.")
        except requests.exceptions.RequestException as e:
            raise Exception(f"Request error: {e}")
    
    def post(
        self,
        endpoint: str,
        data: Optional[Dict] = None,
        params: Optional[Dict] = None,
        additional_headers: Optional[Dict] = None
    ) -> Dict:
        """
        Make POST request to API
        
        Args:
            endpoint: API endpoint
            data: JSON data to send
            params: Query parameters
            additional_headers: Additional headers
        
        Returns:
            Response JSON
        """
        url = f"{self.base_url}{endpoint}"
        headers = self._build_headers(additional_headers)
        
        try:
            response = requests.post(
                url,
                json=data,
                params=params,
                headers=headers,
                timeout=30,
                verify=False
            )
            
            if response.status_code in [200, 201, 202, 204]:
                # Some endpoints return 204 No Content
                if response.status_code == 204:
                    return {}
                return response.json()
            elif response.status_code == 401:
                raise Exception("Unauthorized: Token may have expired.")
            else:
                raise Exception(
                    f"Request failed with status {response.status_code}: {response.text}"
                )
        
        except requests.exceptions.RequestException as e:
            raise Exception(f"Request error: {e}")
    
    def get_odata(
        self,
        endpoint: str,
        filter: Optional[str] = None,
        expand: Optional[str] = None,
        select: Optional[str] = None,
        orderby: Optional[str] = None,
        top: Optional[int] = None,
        skip: Optional[int] = None,
        count: bool = False,
        additional_params: Optional[Dict] = None
    ) -> Dict:
        """
        Make GET request with OData query parameters
        
        Args:
            endpoint: OData endpoint (e.g., '/odata/Jobs')
            filter: OData filter expression
            expand: OData expand expression
            select: OData select fields
            orderby: OData orderby expression
            top: Limit results
            skip: Skip results
            count: Include total count
            additional_params: Any additional query parameters
        
        Returns:
            Response JSON with 'value' key containing results
        """
        params = self._build_odata_params(
            filter=filter,
            expand=expand,
            select=select,
            orderby=orderby,
            top=top,
            skip=skip,
            count=count
        )
        
        # Add any additional parameters
        if additional_params:
            params.update(additional_params)
        
        return self.get(endpoint, params=params)
