"""
Authentication module for MotaData API.
"""

import base64
from typing import Optional, Dict
import requests
from .exceptions import AuthenticationError


class AuthManager:
    """Manages authentication for MotaData API."""
    
    def __init__(
        self,
        base_url: str,
        client_id: Optional[str] = None,
        client_secret: Optional[str] = None,
        username: Optional[str] = None,
        password: Optional[str] = None,
        api_key: Optional[str] = None
    ):
        """
        Initialize authentication manager.
        
        Args:
            base_url: Base URL of MotaData server
            client_id: OAuth client ID
            client_secret: OAuth client secret
            username: User username
            password: User password
            api_key: API key (alternative to OAuth)
        """
        self.base_url = base_url.rstrip("/")
        self.client_id = client_id
        self.client_secret = client_secret
        self.username = username
        self.password = password
        self.api_key = api_key
        self._access_token: Optional[str] = None
        self._token_expires_in: Optional[int] = None
    
    def get_authorization_header(self) -> Dict[str, str]:
        """
        Get authorization header for API requests.
        
        Returns:
            Dictionary with Authorization header
        
        Raises:
            AuthenticationError: If authentication fails
        """
        if self.api_key:
            return {"Authorization": f"Bearer {self.api_key}"}
        
        if not self._access_token:
            self._obtain_access_token()
        
        return {"Authorization": f"Bearer {self._access_token}"}
    
    def _obtain_access_token(self) -> None:
        """
        Obtain OAuth access token.
        
        Raises:
            AuthenticationError: If authentication fails
        """
        if not all([self.client_id, self.client_secret, self.username, self.password]):
            raise AuthenticationError(
                "OAuth credentials not provided. Please provide client_id, "
                "client_secret, username, and password, or use api_key instead."
            )
        
        # Create Basic Auth header
        credentials = f"{self.client_id}:{self.client_secret}"
        encoded_credentials = base64.b64encode(credentials.encode()).decode()
        
        url = f"{self.base_url}/api/oauth/token"
        headers = {
            "Authorization": f"Basic {encoded_credentials}",
            "Content-Type": "application/x-www-form-urlencoded"
        }
        
        data = {
            "username": self.username,
            "password": self.password,
            "grant_type": "password"
        }
        
        try:
            response = requests.post(url, headers=headers, data=data, timeout=30)
            response.raise_for_status()
            
            token_data = response.json()
            self._access_token = token_data.get("access_token")
            self._token_expires_in = token_data.get("expires_in")
            
            if not self._access_token:
                raise AuthenticationError("No access token received from server")
                
        except requests.exceptions.HTTPError as e:
            if e.response.status_code == 401:
                raise AuthenticationError(
                    "Authentication failed. Please check your credentials.",
                    status_code=401
                )
            raise AuthenticationError(
                f"Failed to obtain access token: {str(e)}",
                status_code=e.response.status_code if e.response else None
            )
        except requests.exceptions.RequestException as e:
            raise AuthenticationError(f"Network error during authentication: {str(e)}")
    
    def refresh_token(self) -> None:
        """Force refresh the access token."""
        self._access_token = None
        self._obtain_access_token()
