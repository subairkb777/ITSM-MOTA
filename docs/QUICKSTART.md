# Quick Start Guide

This guide will help you get started with the MotaData Go API client.

## Installation

```bash
go get github.com/subairkb777/motadata-go
```

## Setup

1. **Clone or download the repository**

```bash
git clone https://github.com/subairkb777/motadata-go.git
cd motadata-go
```

2. **Install dependencies**

```bash
make deps
```

3. **Configure environment variables**

```bash
cp .env.example .env
# Edit .env with your credentials
```

## Basic Usage

### 1. Simple Request Creation

```go
package main

import (
    "fmt"
    "log"
    "github.com/subairkb777/motadata-go/pkg/motadata"
)

func main() {
    // Create client with API key
    client, err := motadata.NewClient(
        "https://your-server.motadata.com",
        motadata.WithAPIKey("your-api-key"),
    )
    if err != nil {
        log.Fatal(err)
    }

    // Create a request
    input := &motadata.CreateRequestInput{
        Subject:        "Test Request",
        RequesterEmail: "user@example.com",
        PriorityName:   motadata.PriorityHigh,
        Description:    "This is a test request",
    }

    request, err := client.CreateRequest(input)
    if err != nil {
        log.Fatal(err)
    }

    fmt.Printf("Created: %s\n", request.Name)
}
```

### 2. Using Environment Variables

```bash
# Set environment variables
export MOTADATA_BASE_URL="https://your-server.motadata.com"
export MOTADATA_API_KEY="your-api-key"
```

```go
package main

import (
    "log"
    "github.com/subairkb777/motadata-go/pkg/motadata"
)

func main() {
    client, err := motadata.NewClientFromEnv()
    if err != nil {
        log.Fatal(err)
    }

    // Use client...
}
```

## Command-Line Tool

Build and install the CLI tool:

```bash
make build
make install
```

Use the CLI:

```bash
# Create a request
motadata-cli create -subject "Server Issue" -email user@example.com -priority High

# Get a request
motadata-cli get -id 123

# Update a request
motadata-cli update -id 123 -status "In Progress"

# Search requests
motadata-cli search -status Open -priority High

# Upload a file
motadata-cli upload -file /path/to/file.pdf

# List open requests
motadata-cli list
```

## Running Examples

### Basic Examples

```bash
# Edit examples/basic/main.go with your credentials
go run examples/basic/main.go
```

### Webhook Server

```bash
# Set environment variables in .env
go run examples/webhook-server/main.go
```

The server will start on http://localhost:8080 with these endpoints:
- POST `/webhook` - Webhook endpoint
- POST `/api/requests` - Create request
- GET `/api/requests/{id}` - Get request
- POST `/api/requests/search` - Search requests
- GET `/health` - Health check

## Development

### Build

```bash
make build
```

### Run Tests

```bash
make test
```

### Run Tests with Coverage

```bash
make test-coverage
```

### Format Code

```bash
make fmt
```

### Lint Code

```bash
make lint
```

### Clean Build Artifacts

```bash
make clean
```

## Common Tasks

### Create a Request with Custom Fields

```go
input := &motadata.CreateRequestInput{
    Subject:        "Custom Request",
    RequesterEmail: "user@example.com",
    CustomField: map[string]interface{}{
        "ProjectCode":   "PROJ-123",
        "CostCenter":    "IT-1000",
        "ApprovalStatus": "Pending",
    },
}

request, err := client.CreateRequest(input)
```

### Upload and Attach File

```go
// Upload file
attachment, err := client.UploadFile("/path/to/file.pdf")
if err != nil {
    log.Fatal(err)
}

// Create request with attachment
input := &motadata.CreateRequestInput{
    Subject:        "Document Upload",
    RequesterEmail: "user@example.com",
    FileAttachments: []motadata.Attachment{
        {
            RefFileName: attachment.RefFileName,
            RealName:    attachment.RealName,
        },
    },
}

request, err := client.CreateRequest(input)
```

### Search with Multiple Filters

```go
filters := &motadata.SearchFilter{
    StatusName:   motadata.StatusOpen,
    PriorityName: motadata.PriorityHigh,
    CategoryName: "Network",
}

results, err := client.SearchRequests(filters)
if err != nil {
    log.Fatal(err)
}

for _, req := range results {
    fmt.Printf("%s: %s\n", req.Name, req.Subject)
}
```

### Handle Webhooks

```go
package main

import (
    "net/http"
    "io"
    "github.com/subairkb777/motadata-go/pkg/motadata"
)

func main() {
    webhookManager := motadata.NewWebhookManager("your-secret")

    webhookManager.On(motadata.EventRequestCreated, func(event *motadata.WebhookEvent) error {
        // Handle event
        return nil
    })

    http.HandleFunc("/webhook", func(w http.ResponseWriter, r *http.Request) {
        body, _ := io.ReadAll(r.Body)
        signature := r.Header.Get("X-Webhook-Signature")
        
        webhookManager.HandleWebhook(body, signature)
        w.WriteHeader(http.StatusOK)
    })

    http.ListenAndServe(":8080", nil)
}
```

## Troubleshooting

### Authentication Errors

If you're getting authentication errors:
1. Verify your credentials are correct
2. Check that your API key or OAuth credentials are valid
3. Ensure the base URL is correct
4. Try refreshing the token: `client.RefreshToken()`

### Connection Errors

If you're having connection issues:
1. Verify the MotaData server is accessible
2. Check network connectivity
3. Increase timeout: `motadata.WithTimeout(60 * time.Second)`

### Import Errors

If you get import errors:
1. Run `go mod tidy`
2. Ensure Go version is 1.21 or higher
3. Check that the module path is correct in `go.mod`

## Next Steps

- Read the [API Documentation](docs/API.md)
- Explore [examples](examples/)
- Check out the [Makefile](Makefile) for all available commands
- Review the [MotaData API docs](https://docs.motadata.com/serviceops-docs/)

## Getting Help

- Check existing issues on GitHub
- Read the API documentation
- Contact support

## License

MIT License - see LICENSE file for details
