# MotaData API Client - Go

A Go client library for interacting with MotaData ServiceOps REST API.

## Features

- OAuth 2.0 authentication with automatic token management
- API Key authentication support
- Create, update, and retrieve service requests
- Upload attachments to requests
- Search requests with filters
- Type-safe request/response models
- Comprehensive error handling
- Concurrent operations support

## Installation

```bash
go get github.com/subairkb777/motadata-go
```

## Quick Start

### Using OAuth 2.0 Authentication

```go
package main

import (
    "fmt"
    "log"
    
    "github.com/subairkb777/motadata-go/pkg/motadata"
)

func main() {
    // Initialize client with OAuth credentials
    client, err := motadata.NewClient(
        "https://your-server.motadata.com",
        motadata.WithOAuth(
            "your-client-id",
            "your-client-secret",
            "user@example.com",
            "your-password",
        ),
    )
    if err != nil {
        log.Fatal(err)
    }

    // Create a request
    req := &motadata.CreateRequestInput{
        Subject:        "Test Request",
        RequesterEmail: "user@example.com",
        PriorityName:   "High",
        UrgencyName:    "High",
        Description:    "This is a test request",
    }

    result, err := client.CreateRequest(req)
    if err != nil {
        log.Fatal(err)
    }

    fmt.Printf("Created request: %s\n", result.Name)
}
```

### Using API Key Authentication

```go
client, err := motadata.NewClient(
    "https://your-server.motadata.com",
    motadata.WithAPIKey("your-api-key"),
)
```

## Usage Examples

### Create a Request

```python
request_data = client.create_request(
    subject="Network Issue",
    requester_email="john@example.com",
    description="Unable to connect to the network",
    category_name="Network",
    priority_name="High",
    urgency_name="High",
    impact_name="On Department",
    department_name="IT",
    location_name="Office Building A",
    tags=["network", "urgent"],
    cc_email_set=["manager@example.com"]
)
```

### Update a Request

```python
updated_request = client.update_request(
    request_id=123,
    status_name="In Progress",
    assignee_email="technician@example.com",
    technician_group_name="IT Support"
)
```

### Upload and Attach a File

```python
# Upload file
attachment = client.upload_file("/path/to/document.pdf")

# Create request with attachment
request = client.create_request(
    subject="Document Review",
    requester_email="user@example.com",
    file_attachments=[{
        "refFileName": attachment["refFileName"],
        "realName": attachment["realName"]
    }]
)
```

### Search Requests

```python
# Search for open requests
results = client.search_requests(
    status_name="Open",
    priority_name="High"
)

for request in results:
    print(f"{request['name']}: {request['subject']}")
```

## Configuration

You can also configure the client using environment variables:

```bash
export MOTADATA_BASE_URL="https://your-server.motadata.com"
export MOTADATA_CLIENT_ID="your-client-id"
export MOTADATA_CLIENT_SECRET="your-client-secret"
export MOTADATA_USERNAME="user@example.com"
export MOTADATA_PASSWORD="your-password"
```

Or use an API key:

```bash
export MOTADATA_BASE_URL="https://your-server.motadata.com"
export MOTADATA_API_KEY="your-api-key"
```

Then initialize without parameters:

```python
from motadata import MotaDataClient

client = MotaDataClient.from_env()
```

## API Reference

### MotaDataClient

#### Authentication Methods

- `authenticate()` - Obtain OAuth access token
- `from_env()` - Create client from environment variables

#### Request Operations

- `create_request(**kwargs)` - Create a new service request
- `get_request(request_id)` - Get request by ID
- `update_request(request_id, **kwargs)` - Update an existing request
- `search_requests(**filters)` - Search requests with filters
- `delete_request(request_id)` - Delete a request

#### File Operations

- `upload_file(file_path)` - Upload a file and get reference

## Error Handling

```python
from motadata import MotaDataClient, MotaDataError, AuthenticationError

try:
    client = MotaDataClient(
        base_url="https://your-server.motadata.com",
        api_key="invalid-key"
    )
    request = client.get_request(123)
except AuthenticationError as e:
    print(f"Authentication failed: {e}")
except MotaDataError as e:
    print(f"API error: {e}")
```

## License

MIT License

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.
