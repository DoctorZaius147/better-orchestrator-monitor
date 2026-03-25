"""
Authentication Handler
Manages authentication with UiPath Orchestrator API
"""
import requests
from datetime import datetime, timedelta
# Disable InsecureRequest Warning
requests.packages.urllib3.disable_warnings(
    requests.packages.urllib3.exceptions.InsecureRequestWarning
)




class AuthHandler:
    """Handles authentication and token management for UiPath Orchestrator"""
    
    def __init__(self, base_url, tenancy_name=None):
        """
        Initialize authentication handler
        
        Args:
            base_url: Base URL of Orchestrator (e.g., https://your-orchestrator-url.com)
            tenancy_name: Tenant name (optional, use None for default tenant)
        """
        self.base_url = base_url.rstrip('/')
        self.tenancy_name = tenancy_name
        self.token = None
        self.token_expiry = None
    
    def authenticate(self, username, password):
        """
        Authenticate with Orchestrator and get access token
        
        Args:
            username: Username or email
            password: Password
        
        Returns:
            str: Access token
        
        Raises:
            Exception: If authentication fails
        """
        auth_url = f"{self.base_url}/api/Account/Authenticate"
        
        # Prepare payload according to swagger LoginModel
        payload = {
            "usernameOrEmailAddress": username,
            "password": password
        }
        
        # Add tenancy name if provided
        if self.tenancy_name:
            payload["tenancyName"] = self.tenancy_name
        
        headers = {
            "Content-Type": "application/json",
            "Accept": "application/json"
        }
        
        try:
            response = requests.post(
                auth_url,
                json=payload,
                headers=headers,
                timeout=10,
                verify=False
            )
            
            # Check if request was successful
            if response.status_code == 200:
                data = response.json()
                
                # Check if authentication was successful
                if data.get('success', False):
                    self.token = data.get('result')
                    # Set token expiry (typically 24 hours, but we'll use 1 hour to be safe)
                    self.token_expiry = datetime.now() + timedelta(hours=1)
                    return self.token
                else:
                    error = data.get('error', {})
                    error_msg = error.get('message', 'Authentication failed')
                    raise Exception(f"Authentication failed: {error_msg}")
            else:
                raise Exception(
                    f"Authentication failed with status {response.status_code}: "
                    f"{response.text}"
                )
        
        except requests.exceptions.RequestException as e:
            raise Exception(f"Network error during authentication: {e}")
    
    def get_token(self):
        """Get current access token"""
        return self.token
    
    def is_token_valid(self):
        """Check if current token is still valid"""
        if not self.token:
            return False
        
        if not self.token_expiry:
            return False
        
        # Check if token is still valid (with 5-minute buffer)
        return datetime.now() < (self.token_expiry - timedelta(minutes=5))
    
    def get_auth_headers(self):
        """
        Get headers with authorization token
        
        Returns:
            dict: Headers with Bearer token
        """
        if not self.is_token_valid():
            raise Exception("Token expired or not available. Please authenticate first.")
        
        return {
            "Authorization": f"Bearer {self.token}",
            "Content-Type": "application/json",
            "Accept": "application/json"
        }
    
    def logout(self):
        """Clear authentication token"""
        self.token = None
        self.token_expiry = None
