"""
Main client for MotaData API.
"""

import os
from typing import Any, Dict, List, Optional, Union
import requests
from .auth import AuthManager
from .exceptions import (
    APIError,
    AuthenticationError,
    NotFoundError,
    RateLimitError,
    ServerError,
    ValidationError,
)
from .models import Request, Attachment, SearchFilter


class MotaDataClient:
    """Client for interacting with MotaData ServiceOps API."""
    
    def __init__(
        self,
        base_url: str,
        client_id: Optional[str] = None,
        client_secret: Optional[str] = None,
        username: Optional[str] = None,
        password: Optional[str] = None,
        api_key: Optional[str] = None,
        timeout: int = 30
    ):
        """
        Initialize MotaData client.
        
        Args:
            base_url: Base URL of MotaData server (e.g., https://your-server.motadata.com)
            client_id: OAuth client ID
            client_secret: OAuth client secret
            username: User username
            password: User password
            api_key: API key (alternative to OAuth)
            timeout: Request timeout in seconds
        """
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout
        
        # Initialize authentication manager
        self.auth = AuthManager(
            base_url=base_url,
            client_id=client_id,
            client_secret=client_secret,
            username=username,
            password=password,
            api_key=api_key
        )
    
    @classmethod
    def from_env(cls) -> "MotaDataClient":
        """
        Create client from environment variables.
        
        Environment variables:
            MOTADATA_BASE_URL: Base URL
            MOTADATA_CLIENT_ID: OAuth client ID
            MOTADATA_CLIENT_SECRET: OAuth client secret
            MOTADATA_USERNAME: Username
            MOTADATA_PASSWORD: Password
            MOTADATA_API_KEY: API key
            MOTADATA_TIMEOUT: Request timeout (optional)
        
        Returns:
            Configured MotaDataClient instance
        """
        base_url = os.getenv("MOTADATA_BASE_URL")
        if not base_url:
            raise ValueError("MOTADATA_BASE_URL environment variable is required")
        
        return cls(
            base_url=base_url,
            client_id=os.getenv("MOTADATA_CLIENT_ID"),
            client_secret=os.getenv("MOTADATA_CLIENT_SECRET"),
            username=os.getenv("MOTADATA_USERNAME"),
            password=os.getenv("MOTADATA_PASSWORD"),
            api_key=os.getenv("MOTADATA_API_KEY"),
            timeout=int(os.getenv("MOTADATA_TIMEOUT", "30"))
        )
    
    def _make_request(
        self,
        method: str,
        endpoint: str,
        data: Optional[Dict[str, Any]] = None,
        json_data: Optional[Dict[str, Any]] = None,
        files: Optional[Dict[str, Any]] = None,
        params: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Make HTTP request to MotaData API.
        
        Args:
            method: HTTP method (GET, POST, PATCH, DELETE)
            endpoint: API endpoint
            data: Form data
            json_data: JSON data
            files: Files to upload
            params: Query parameters
        
        Returns:
            Response data as dictionary
        
        Raises:
            AuthenticationError: If authentication fails
            NotFoundError: If resource not found
            ValidationError: If validation fails
            RateLimitError: If rate limit exceeded
            ServerError: If server error occurs
            APIError: For other API errors
        """
        url = f"{self.base_url}{endpoint}"
        headers = self.auth.get_authorization_header()
        
        # Add content type for JSON requests
        if json_data is not None and not files:
            headers["Content-Type"] = "application/json"
        
        try:
            response = requests.request(
                method=method,
                url=url,
                headers=headers,
                json=json_data,
                data=data,
                files=files,
                params=params,
                timeout=self.timeout
            )
            
            # Handle different status codes
            if response.status_code == 401:
                raise AuthenticationError(
                    "Authentication failed",
                    status_code=401,
                    response=response.json() if response.content else None
                )
            elif response.status_code == 404:
                raise NotFoundError(
                    "Resource not found",
                    status_code=404,
                    response=response.json() if response.content else None
                )
            elif response.status_code == 400:
                raise ValidationError(
                    "Validation error",
                    status_code=400,
                    response=response.json() if response.content else None
                )
            elif response.status_code == 429:
                raise RateLimitError(
                    "Rate limit exceeded",
                    status_code=429,
                    response=response.json() if response.content else None
                )
            elif 500 <= response.status_code < 600:
                raise ServerError(
                    "Server error",
                    status_code=response.status_code,
                    response=response.json() if response.content else None
                )
            
            response.raise_for_status()
            
            # Return JSON response if available
            if response.content:
                return response.json()
            return {}
            
        except requests.exceptions.Timeout:
            raise APIError("Request timeout")
        except requests.exceptions.RequestException as e:
            if not isinstance(e, requests.exceptions.HTTPError):
                raise APIError(f"Request failed: {str(e)}")
            raise
    
    # Request Operations
    
    def create_request(
        self,
        subject: str,
        requester_email: str,
        description: Optional[str] = None,
        category_name: Optional[str] = None,
        priority_name: Optional[str] = None,
        urgency_name: Optional[str] = None,
        impact_name: Optional[str] = None,
        status_name: Optional[str] = None,
        department_name: Optional[str] = None,
        location_name: Optional[str] = None,
        support_level: Optional[str] = None,
        tags: Optional[List[str]] = None,
        cc_email_set: Optional[List[str]] = None,
        file_attachments: Optional[List[Dict[str, str]]] = None,
        link_asset_ids: Optional[List[Dict[str, Any]]] = None,
        link_ci_ids: Optional[List[Dict[str, Any]]] = None,
        custom_field: Optional[Dict[str, Any]] = None,
        spam: bool = False,
        **kwargs
    ) -> Dict[str, Any]:
        """
        Create a new service request.
        
        Args:
            subject: Subject of the request (required)
            requester_email: Email of the requester (required)
            description: Detailed description
            category_name: Category name
            priority_name: Priority (Low, Medium, High, Urgent)
            urgency_name: Urgency (Low, Medium, High, Urgent)
            impact_name: Impact (Low, On User, On Department, On Business)
            status_name: Status (Open, In Progress, Pending, Resolved, Closed)
            department_name: Department name
            location_name: Location name
            support_level: Support level (Tier1, Tier2, Tier3, Tier4)
            tags: List of tags
            cc_email_set: List of CC email addresses
            file_attachments: List of file attachments
            link_asset_ids: List of linked assets
            link_ci_ids: List of linked CIs
            custom_field: Custom fields dictionary
            spam: Mark as spam
            **kwargs: Additional fields
        
        Returns:
            Created request data
        """
        request = Request(
            subject=subject,
            requester_email=requester_email,
            description=description,
            category_name=category_name,
            priority_name=priority_name,
            urgency_name=urgency_name,
            impact_name=impact_name,
            status_name=status_name,
            department_name=department_name,
            location_name=location_name,
            support_level=support_level,
            tags=tags,
            cc_email_set=cc_email_set,
            file_attachments=file_attachments,
            link_asset_ids=link_asset_ids,
            link_ci_ids=link_ci_ids,
            custom_field=custom_field,
            spam=spam
        )
        
        request_data = request.to_dict()
        request_data.update(kwargs)
        
        return self._make_request("POST", "/api/v1/request", json_data=request_data)
    
    def get_request(self, request_id: int) -> Dict[str, Any]:
        """
        Get a request by ID.
        
        Args:
            request_id: Request ID
        
        Returns:
            Request data
        """
        return self._make_request("GET", f"/api/v1/request/{request_id}")
    
    def update_request(
        self,
        request_id: int,
        subject: Optional[str] = None,
        category_name: Optional[str] = None,
        priority_name: Optional[str] = None,
        urgency_name: Optional[str] = None,
        impact_name: Optional[str] = None,
        status_name: Optional[str] = None,
        department_name: Optional[str] = None,
        location_name: Optional[str] = None,
        support_level: Optional[str] = None,
        assignee_email: Optional[str] = None,
        technician_group_name: Optional[str] = None,
        tags: Optional[List[str]] = None,
        cc_email_set: Optional[List[str]] = None,
        file_attachments: Optional[List[Dict[str, str]]] = None,
        custom_field: Optional[Dict[str, Any]] = None,
        spam: Optional[bool] = None,
        **kwargs
    ) -> Dict[str, Any]:
        """
        Update an existing request.
        
        Args:
            request_id: Request ID to update
            subject: Updated subject
            category_name: Updated category
            priority_name: Updated priority
            urgency_name: Updated urgency
            impact_name: Updated impact
            status_name: Updated status
            department_name: Updated department
            location_name: Updated location
            support_level: Updated support level
            assignee_email: Assignee email
            technician_group_name: Technician group name
            tags: Updated tags
            cc_email_set: Updated CC emails
            file_attachments: Updated attachments
            custom_field: Updated custom fields
            spam: Updated spam status
            **kwargs: Additional fields to update
        
        Returns:
            Updated request data
        """
        update_data = {}
        
        if subject is not None:
            update_data["subject"] = subject
        if category_name is not None:
            update_data["categoryName"] = category_name
        if priority_name is not None:
            update_data["priorityName"] = priority_name
        if urgency_name is not None:
            update_data["urgencyName"] = urgency_name
        if impact_name is not None:
            update_data["impactName"] = impact_name
        if status_name is not None:
            update_data["statusName"] = status_name
        if department_name is not None:
            update_data["departmentName"] = department_name
        if location_name is not None:
            update_data["locationName"] = location_name
        if support_level is not None:
            update_data["supportLevel"] = support_level
        if assignee_email is not None:
            update_data["assigneeEmail"] = assignee_email
        if technician_group_name is not None:
            update_data["technicianGroupName"] = technician_group_name
        if tags is not None:
            update_data["tags"] = tags
        if cc_email_set is not None:
            update_data["ccEmailSet"] = cc_email_set
        if file_attachments is not None:
            update_data["fileAttachments"] = file_attachments
        if custom_field is not None:
            update_data["customField"] = custom_field
        if spam is not None:
            update_data["spam"] = spam
        
        update_data.update(kwargs)
        
        return self._make_request(
            "PATCH",
            f"/api/v1/request/{request_id}",
            json_data=update_data
        )
    
    def delete_request(self, request_id: int) -> Dict[str, Any]:
        """
        Delete a request.
        
        Args:
            request_id: Request ID to delete
        
        Returns:
            Response data
        """
        return self._make_request("DELETE", f"/api/v1/request/{request_id}")
    
    def search_requests(
        self,
        filters: Optional[Union[SearchFilter, Dict[str, Any]]] = None,
        **kwargs
    ) -> List[Dict[str, Any]]:
        """
        Search for requests with filters.
        
        Args:
            filters: SearchFilter object or dictionary of filters
            **kwargs: Additional filter parameters
        
        Returns:
            List of matching requests
        """
        if filters is None:
            filters = {}
        elif isinstance(filters, SearchFilter):
            filters = filters.to_dict()
        
        filters.update(kwargs)
        
        response = self._make_request("POST", "/api/v1/request/search", json_data=filters)
        
        # Handle different response formats
        if isinstance(response, list):
            return response
        elif isinstance(response, dict) and "data" in response:
            return response["data"]
        elif isinstance(response, dict) and "requests" in response:
            return response["requests"]
        
        return [response] if response else []
    
    # File Operations
    
    def upload_file(self, file_path: str) -> Dict[str, str]:
        """
        Upload a file to MotaData.
        
        Args:
            file_path: Path to the file to upload
        
        Returns:
            Dictionary with refFileName and realName
        """
        import os
        
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"File not found: {file_path}")
        
        file_name = os.path.basename(file_path)
        
        with open(file_path, "rb") as f:
            files = {"file": (file_name, f)}
            response = self._make_request("POST", "/api/upload/file", files=files)
        
        return response
    
    def attach_file_to_request(
        self,
        request_id: int,
        file_path: str
    ) -> Dict[str, Any]:
        """
        Upload and attach a file to a request.
        
        Args:
            request_id: Request ID
            file_path: Path to file to attach
        
        Returns:
            Updated request data
        """
        # Upload the file first
        attachment = self.upload_file(file_path)
        
        # Get current request to preserve other fields
        current_request = self.get_request(request_id)
        
        # Add the new attachment
        file_attachments = current_request.get("fileAttachments", [])
        file_attachments.append({
            "refFileName": attachment["refFileName"],
            "realName": attachment["realName"]
        })
        
        # Update the request with new attachments
        return self.update_request(
            request_id=request_id,
            file_attachments=file_attachments
        )
    
    # Utility Methods
    
    def authenticate(self) -> bool:
        """
        Manually trigger authentication.
        
        Returns:
            True if authentication successful
        """
        try:
            self.auth.get_authorization_header()
            return True
        except AuthenticationError:
            return False
    
    def refresh_token(self) -> None:
        """Refresh the OAuth access token."""
        self.auth.refresh_token()
