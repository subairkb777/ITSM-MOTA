"""
Unit tests for MotaData API client.
"""

import unittest
from unittest.mock import Mock, patch, MagicMock
import os
import sys

# Add parent directory to path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from motadata import MotaDataClient
from motadata.exceptions import (
    AuthenticationError,
    APIError,
    NotFoundError,
    ValidationError
)
from motadata.models import Request, Attachment, SearchFilter


class TestMotaDataClient(unittest.TestCase):
    """Test cases for MotaDataClient."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.base_url = "https://test.motadata.com"
        self.api_key = "test-api-key"
        self.client = MotaDataClient(
            base_url=self.base_url,
            api_key=self.api_key
        )
    
    @patch("motadata.client.requests.request")
    def test_create_request(self, mock_request):
        """Test creating a request."""
        # Mock response
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            "id": 123,
            "name": "INC-123",
            "subject": "Test Request",
            "requesterEmail": "test@example.com",
            "statusName": "Open"
        }
        mock_request.return_value = mock_response
        
        # Create request
        result = self.client.create_request(
            subject="Test Request",
            requester_email="test@example.com"
        )
        
        # Assertions
        self.assertEqual(result["id"], 123)
        self.assertEqual(result["name"], "INC-123")
        self.assertEqual(result["subject"], "Test Request")
        
        # Verify API call
        mock_request.assert_called_once()
        call_args = mock_request.call_args
        self.assertEqual(call_args[1]["method"], "POST")
        self.assertIn("/api/v1/request", call_args[1]["url"])
    
    @patch("motadata.client.requests.request")
    def test_get_request(self, mock_request):
        """Test getting a request."""
        # Mock response
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            "id": 123,
            "name": "INC-123",
            "subject": "Test Request",
            "statusName": "Open"
        }
        mock_request.return_value = mock_response
        
        # Get request
        result = self.client.get_request(123)
        
        # Assertions
        self.assertEqual(result["id"], 123)
        self.assertEqual(result["name"], "INC-123")
        
        # Verify API call
        call_args = mock_request.call_args
        self.assertEqual(call_args[1]["method"], "GET")
        self.assertIn("/api/v1/request/123", call_args[1]["url"])
    
    @patch("motadata.client.requests.request")
    def test_update_request(self, mock_request):
        """Test updating a request."""
        # Mock response
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            "id": 123,
            "name": "INC-123",
            "statusName": "In Progress"
        }
        mock_request.return_value = mock_response
        
        # Update request
        result = self.client.update_request(
            request_id=123,
            status_name="In Progress"
        )
        
        # Assertions
        self.assertEqual(result["statusName"], "In Progress")
        
        # Verify API call
        call_args = mock_request.call_args
        self.assertEqual(call_args[1]["method"], "PATCH")
        self.assertIn("/api/v1/request/123", call_args[1]["url"])
    
    @patch("motadata.client.requests.request")
    def test_authentication_error(self, mock_request):
        """Test authentication error handling."""
        # Mock 401 response
        mock_response = Mock()
        mock_response.status_code = 401
        mock_response.json.return_value = {"error": "Unauthorized"}
        mock_request.return_value = mock_response
        
        # Should raise AuthenticationError
        with self.assertRaises(AuthenticationError):
            self.client.get_request(123)
    
    @patch("motadata.client.requests.request")
    def test_not_found_error(self, mock_request):
        """Test not found error handling."""
        # Mock 404 response
        mock_response = Mock()
        mock_response.status_code = 404
        mock_response.json.return_value = {"error": "Not found"}
        mock_request.return_value = mock_response
        
        # Should raise NotFoundError
        with self.assertRaises(NotFoundError):
            self.client.get_request(999)
    
    @patch("motadata.client.requests.request")
    def test_validation_error(self, mock_request):
        """Test validation error handling."""
        # Mock 400 response
        mock_response = Mock()
        mock_response.status_code = 400
        mock_response.json.return_value = {"error": "Validation failed"}
        mock_request.return_value = mock_response
        
        # Should raise ValidationError
        with self.assertRaises(ValidationError):
            self.client.create_request(subject="", requester_email="")
    
    @patch("motadata.client.requests.request")
    def test_search_requests(self, mock_request):
        """Test searching requests."""
        # Mock response
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.json.return_value = [
            {"id": 1, "name": "INC-1", "statusName": "Open"},
            {"id": 2, "name": "INC-2", "statusName": "Open"}
        ]
        mock_request.return_value = mock_response
        
        # Search requests
        results = self.client.search_requests(status_name="Open")
        
        # Assertions
        self.assertEqual(len(results), 2)
        self.assertEqual(results[0]["name"], "INC-1")
    
    @patch("motadata.client.requests.request")
    @patch("builtins.open", create=True)
    @patch("os.path.exists")
    def test_upload_file(self, mock_exists, mock_open, mock_request):
        """Test file upload."""
        # Mock file exists
        mock_exists.return_value = True
        
        # Mock file open
        mock_file = MagicMock()
        mock_open.return_value.__enter__.return_value = mock_file
        
        # Mock response
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            "refFileName": "12345",
            "realName": "test.pdf"
        }
        mock_request.return_value = mock_response
        
        # Upload file
        result = self.client.upload_file("/path/to/test.pdf")
        
        # Assertions
        self.assertEqual(result["refFileName"], "12345")
        self.assertEqual(result["realName"], "test.pdf")
    
    def test_from_env(self):
        """Test creating client from environment variables."""
        with patch.dict(os.environ, {
            "MOTADATA_BASE_URL": "https://test.motadata.com",
            "MOTADATA_API_KEY": "test-key"
        }):
            client = MotaDataClient.from_env()
            self.assertEqual(client.base_url, "https://test.motadata.com")


class TestModels(unittest.TestCase):
    """Test cases for data models."""
    
    def test_request_model(self):
        """Test Request model."""
        request = Request(
            subject="Test",
            requester_email="test@example.com",
            priority_name="High"
        )
        
        data = request.to_dict()
        self.assertEqual(data["subject"], "Test")
        self.assertEqual(data["requesterEmail"], "test@example.com")
        self.assertEqual(data["priorityName"], "High")
    
    def test_request_from_dict(self):
        """Test creating Request from dictionary."""
        data = {
            "id": 123,
            "name": "INC-123",
            "subject": "Test",
            "requesterEmail": "test@example.com"
        }
        
        request = Request.from_dict(data)
        self.assertEqual(request.id, 123)
        self.assertEqual(request.name, "INC-123")
        self.assertEqual(request.subject, "Test")
    
    def test_attachment_model(self):
        """Test Attachment model."""
        attachment = Attachment(
            ref_file_name="12345",
            real_name="test.pdf"
        )
        
        data = attachment.to_dict()
        self.assertEqual(data["refFileName"], "12345")
        self.assertEqual(data["realName"], "test.pdf")
    
    def test_search_filter_model(self):
        """Test SearchFilter model."""
        filters = SearchFilter(
            status_name="Open",
            priority_name="High"
        )
        
        data = filters.to_dict()
        self.assertEqual(data["statusName"], "Open")
        self.assertEqual(data["priorityName"], "High")


class TestAuthentication(unittest.TestCase):
    """Test cases for authentication."""
    
    @patch("motadata.auth.requests.post")
    def test_oauth_authentication(self, mock_post):
        """Test OAuth authentication."""
        # Mock token response
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            "access_token": "test-token",
            "expires_in": 3600
        }
        mock_post.return_value = mock_response
        
        # Create client with OAuth credentials
        client = MotaDataClient(
            base_url="https://test.motadata.com",
            client_id="test-client",
            client_secret="test-secret",
            username="user@example.com",
            password="password"
        )
        
        # Get auth header (should trigger OAuth)
        header = client.auth.get_authorization_header()
        
        # Assertions
        self.assertIn("Authorization", header)
        self.assertIn("Bearer test-token", header["Authorization"])
    
    def test_api_key_authentication(self):
        """Test API key authentication."""
        client = MotaDataClient(
            base_url="https://test.motadata.com",
            api_key="test-api-key"
        )
        
        header = client.auth.get_authorization_header()
        
        self.assertIn("Authorization", header)
        self.assertIn("Bearer test-api-key", header["Authorization"])


if __name__ == "__main__":
    unittest.main()
