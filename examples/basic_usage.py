"""
Example usage of MotaData API client.
"""

from motadata import MotaDataClient

# Example 1: Using OAuth Authentication
def example_oauth():
    """Example using OAuth authentication."""
    client = MotaDataClient(
        base_url="https://your-server.motadata.com",
        client_id="your-client-id",
        client_secret="your-client-secret",
        username="user@example.com",
        password="your-password"
    )
    
    # Create a request
    request = client.create_request(
        subject="Server Down - Production",
        requester_email="user@example.com",
        description="Production server is not responding",
        priority_name="Urgent",
        urgency_name="High",
        impact_name="On Business",
        category_name="Infrastructure",
        department_name="IT",
        tags=["production", "server", "critical"]
    )
    
    print(f"Created request: {request['name']} - {request['subject']}")
    return request


# Example 2: Using API Key
def example_api_key():
    """Example using API key authentication."""
    client = MotaDataClient(
        base_url="https://your-server.motadata.com",
        api_key="your-api-key"
    )
    
    # Get a request
    request = client.get_request(request_id=123)
    print(f"Request: {request['name']} - Status: {request['statusName']}")


# Example 3: Update a Request
def example_update():
    """Example updating a request."""
    client = MotaDataClient(
        base_url="https://your-server.motadata.com",
        api_key="your-api-key"
    )
    
    # Update request status and assign to technician
    updated = client.update_request(
        request_id=123,
        status_name="In Progress",
        assignee_email="technician@example.com",
        technician_group_name="Level 2 Support"
    )
    
    print(f"Updated request: {updated['name']} - New status: {updated['statusName']}")


# Example 4: Upload and Attach File
def example_upload_file():
    """Example uploading and attaching a file."""
    client = MotaDataClient(
        base_url="https://your-server.motadata.com",
        api_key="your-api-key"
    )
    
    # Upload a file
    attachment = client.upload_file("/path/to/screenshot.png")
    print(f"Uploaded file: {attachment['realName']}")
    
    # Create request with attachment
    request = client.create_request(
        subject="Bug Report with Screenshot",
        requester_email="user@example.com",
        description="Application crashes on login",
        priority_name="High",
        file_attachments=[{
            "refFileName": attachment["refFileName"],
            "realName": attachment["realName"]
        }]
    )
    
    print(f"Created request with attachment: {request['name']}")


# Example 5: Search Requests
def example_search():
    """Example searching for requests."""
    client = MotaDataClient(
        base_url="https://your-server.motadata.com",
        api_key="your-api-key"
    )
    
    # Search for high priority open requests
    results = client.search_requests(
        status_name="Open",
        priority_name="High"
    )
    
    print(f"Found {len(results)} high priority open requests:")
    for req in results:
        print(f"  - {req['name']}: {req['subject']}")


# Example 6: Using Environment Variables
def example_from_env():
    """Example using environment variables."""
    # Set environment variables first:
    # export MOTADATA_BASE_URL="https://your-server.motadata.com"
    # export MOTADATA_API_KEY="your-api-key"
    
    client = MotaDataClient.from_env()
    
    request = client.create_request(
        subject="Test Request",
        requester_email="user@example.com",
        priority_name="Low"
    )
    
    print(f"Created request: {request['name']}")


# Example 7: Full Workflow
def example_full_workflow():
    """Example of a complete workflow."""
    client = MotaDataClient(
        base_url="https://your-server.motadata.com",
        api_key="your-api-key"
    )
    
    # Step 1: Create request
    print("Step 1: Creating request...")
    request = client.create_request(
        subject="Network Connectivity Issue",
        requester_email="john@example.com",
        description="Cannot access shared network drives",
        priority_name="Medium",
        urgency_name="Medium",
        impact_name="On User",
        category_name="Network",
        department_name="Sales",
        location_name="Building A - Floor 3",
        tags=["network", "connectivity"],
        cc_email_set=["manager@example.com"]
    )
    request_id = request["id"]
    print(f"Created: {request['name']}")
    
    # Step 2: Upload diagnostic file
    print("\nStep 2: Uploading diagnostic file...")
    try:
        updated = client.attach_file_to_request(
            request_id=request_id,
            file_path="/path/to/network-diagnostics.txt"
        )
        print("File attached successfully")
    except FileNotFoundError:
        print("Diagnostic file not found, skipping...")
    
    # Step 3: Update request with initial findings
    print("\nStep 3: Updating request...")
    updated = client.update_request(
        request_id=request_id,
        status_name="In Progress",
        assignee_email="network-admin@example.com",
        technician_group_name="Network Team"
    )
    print(f"Status updated to: {updated['statusName']}")
    
    # Step 4: Check request details
    print("\nStep 4: Retrieving request details...")
    current = client.get_request(request_id)
    print(f"Request {current['name']}:")
    print(f"  Status: {current['statusName']}")
    print(f"  Priority: {current['priorityName']}")
    print(f"  Assignee: {current.get('assigneeEmail', 'Unassigned')}")
    
    return current


# Example 8: Error Handling
def example_error_handling():
    """Example with error handling."""
    from motadata import AuthenticationError, NotFoundError, APIError
    
    try:
        client = MotaDataClient(
            base_url="https://your-server.motadata.com",
            api_key="invalid-key"
        )
        
        request = client.get_request(999999)
        
    except AuthenticationError as e:
        print(f"Authentication failed: {e.message}")
        print(f"Status code: {e.status_code}")
        
    except NotFoundError as e:
        print(f"Request not found: {e.message}")
        
    except APIError as e:
        print(f"API error: {e.message}")
        if e.status_code:
            print(f"Status code: {e.status_code}")


# Example 9: Bulk Operations
def example_bulk_operations():
    """Example of bulk operations."""
    client = MotaDataClient(
        base_url="https://your-server.motadata.com",
        api_key="your-api-key"
    )
    
    # Create multiple requests
    requests_data = [
        {
            "subject": "Printer Not Working",
            "requester_email": "user1@example.com",
            "category_name": "Hardware",
            "priority_name": "Low"
        },
        {
            "subject": "Software Installation Request",
            "requester_email": "user2@example.com",
            "category_name": "Software",
            "priority_name": "Medium"
        },
        {
            "subject": "Password Reset",
            "requester_email": "user3@example.com",
            "category_name": "Access",
            "priority_name": "High"
        }
    ]
    
    created_requests = []
    for req_data in requests_data:
        request = client.create_request(**req_data)
        created_requests.append(request)
        print(f"Created: {request['name']} - {request['subject']}")
    
    return created_requests


# Example 10: Custom Fields
def example_custom_fields():
    """Example using custom fields."""
    client = MotaDataClient(
        base_url="https://your-server.motadata.com",
        api_key="your-api-key"
    )
    
    request = client.create_request(
        subject="Custom Field Example",
        requester_email="user@example.com",
        priority_name="Medium",
        custom_field={
            "Project Code": "PROJ-2024-001",
            "Cost Center": "IT-1000",
            "Approval Status": "Pending",
            "Expected Resolution Date": "2024-03-01"
        }
    )
    
    print(f"Created request with custom fields: {request['name']}")
    print(f"Custom fields: {request.get('customField', {})}")


if __name__ == "__main__":
    print("MotaData API Client Examples")
    print("=" * 50)
    
    # Uncomment the example you want to run:
    # example_oauth()
    # example_api_key()
    # example_update()
    # example_upload_file()
    # example_search()
    # example_from_env()
    # example_full_workflow()
    # example_error_handling()
    # example_bulk_operations()
    # example_custom_fields()
    
    print("\nPlease uncomment an example to run it.")
