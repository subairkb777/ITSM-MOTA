# MotaData Go API Client - Project Summary

## Overview

This is a complete, production-ready Go package for interacting with the MotaData ServiceOps REST API. The package provides a comprehensive, type-safe interface for managing service requests, attachments, and webhooks.

## Project Structure

```
motadata-go/
├── cmd/
│   └── motadata-cli/          # Command-line interface tool
│       └── main.go
├── pkg/
│   └── motadata/              # Main package
│       ├── client.go          # Client implementation
│       ├── auth.go            # Authentication (OAuth & API Key)
│       ├── models.go          # Data models and types
│       ├── errors.go          # Custom error types
│       ├── webhook.go         # Webhook handling
│       └── client_test.go     # Unit tests
├── examples/
│   ├── basic/                 # Basic usage examples
│   │   └── main.go
│   └── webhook-server/        # HTTP server with webhooks
│       └── main.go
├── docs/
│   ├── API.md                 # Complete API documentation
│   └── QUICKSTART.md          # Quick start guide
├── go.mod                     # Go module definition
├── Makefile                   # Build and development tasks
├── README.md                  # Project README
├── .env.example               # Environment variables template
└── .gitignore                 # Git ignore rules
```

## Features

### ✅ Core Features
- OAuth 2.0 authentication with automatic token management
- API Key authentication support
- Create, read, update, and delete service requests
- Upload and attach files to requests
- Search requests with flexible filters
- Comprehensive error handling with custom error types
- Thread-safe authentication
- Configurable HTTP client with timeout support

### ✅ Advanced Features
- Webhook event handling with signature verification
- Custom fields support
- Asset and CI linking
- Batch operations support
- Environment variable configuration
- Type-safe constants for priorities, statuses, impacts

### ✅ Developer Tools
- Command-line interface (CLI) tool
- HTTP webhook server example
- Comprehensive unit tests
- Makefile for common tasks
- Complete API documentation
- Quick start guide

## API Operations Supported

### Request Management
- ✅ Create Request - `POST /api/v1/request`
- ✅ Get Request - `GET /api/v1/request/{id}`
- ✅ Update Request - `PATCH /api/v1/request/{id}`
- ✅ Delete Request - `DELETE /api/v1/request/{id}`
- ✅ Search Requests - `POST /api/v1/request/search`

### File Management
- ✅ Upload File - `POST /api/upload/file`
- ✅ Attach File to Request

### Authentication
- ✅ OAuth Token - `POST /api/oauth/token`
- ✅ API Key authentication

### Webhooks
- ✅ Handle webhook events
- ✅ Verify webhook signatures
- ✅ Custom event handlers

## Quick Start

### Installation

```bash
go get github.com/subairkb777/motadata-go
```

### Basic Usage

```go
package main

import (
    "log"
    "github.com/subairkb777/motadata-go/pkg/motadata"
)

func main() {
    // Create client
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
    }

    request, err := client.CreateRequest(input)
    if err != nil {
        log.Fatal(err)
    }

    log.Printf("Created: %s", request.Name)
}
```

## CLI Tool Usage

```bash
# Build the CLI
make build

# Create a request
./bin/motadata-cli create -subject "Issue" -email user@example.com -priority High

# Get a request
./bin/motadata-cli get -id 123

# Search requests
./bin/motadata-cli search -status Open -priority High

# Upload a file
./bin/motadata-cli upload -file /path/to/file.pdf
```

## Development

### Setup

```bash
# Install dependencies
make deps

# Copy environment template
cp .env.example .env
# Edit .env with your credentials
```

### Build

```bash
make build          # Build CLI tool
make build-all      # Build for all platforms
```

### Test

```bash
make test           # Run tests
make test-coverage  # Run tests with coverage
```

### Code Quality

```bash
make fmt            # Format code
make lint           # Run linter
```

## Configuration

### Environment Variables

```bash
# Required
MOTADATA_BASE_URL=https://your-server.motadata.com

# Authentication (choose one)
MOTADATA_API_KEY=your-api-key

# OR OAuth
MOTADATA_CLIENT_ID=your-client-id
MOTADATA_CLIENT_SECRET=your-client-secret
MOTADATA_USERNAME=user@example.com
MOTADATA_PASSWORD=your-password

# Optional
MOTADATA_TIMEOUT=30s
WEBHOOK_SECRET=your-webhook-secret
```

## Testing

The package includes comprehensive unit tests:

```bash
# Run all tests
make test

# Run tests with coverage
make test-coverage

# View coverage report
open coverage.html
```

## Documentation

- **API Documentation**: `docs/API.md` - Complete API reference
- **Quick Start Guide**: `docs/QUICKSTART.md` - Getting started guide
- **Examples**: `examples/` - Working code examples
- **MotaData Docs**: [https://docs.motadata.com/serviceops-docs/](https://docs.motadata.com/serviceops-docs/)

## Examples

### Basic Operations
See `examples/basic/main.go` for:
- OAuth and API Key authentication
- Creating, reading, updating requests
- Uploading files
- Searching requests
- Custom fields

### Webhook Server
See `examples/webhook-server/main.go` for:
- HTTP server setup
- Webhook event handling
- Auto-assignment logic
- Alert on urgent requests

## Error Handling

The package provides specific error types:

```go
- AuthenticationError  // Authentication failures
- APIError            // General API errors
- ValidationError     // Validation failures
- NotFoundError       // Resource not found
- RateLimitError      // Rate limit exceeded
- ServerError         // Server errors (5xx)
```

## Type Safety

All constants are type-safe:

```go
// Priorities
motadata.PriorityLow, PriorityMedium, PriorityHigh, PriorityUrgent

// Statuses
motadata.StatusOpen, StatusInProgress, StatusPending, StatusResolved, StatusClosed

// Impacts
motadata.ImpactLow, ImpactOnUser, ImpactOnDepartment, ImpactOnBusiness

// Support Levels
motadata.SupportLevelTier1, Tier2, Tier3, Tier4

// Webhook Events
motadata.EventRequestCreated, EventRequestUpdated, EventRequestClosed
```

## Concurrency

The package is thread-safe:
- Authentication tokens are managed with mutex locks
- Multiple goroutines can use the same client safely

## Production Ready

✅ Comprehensive error handling
✅ Type-safe API
✅ Unit tested
✅ Documentation complete
✅ Examples provided
✅ CLI tool included
✅ Thread-safe
✅ Configurable timeouts
✅ Environment variable support
✅ Webhook support

## Next Steps

1. **Update module path**: Change `github.com/subairkb777/motadata-go` to your actual repository path in:
   - `go.mod`
   - All import statements

2. **Add your credentials**: Update `.env` file with your MotaData credentials

3. **Build and test**:
   ```bash
   make deps
   make build
   make test
   ```

4. **Try examples**:
   ```bash
   go run examples/basic/main.go
   go run examples/webhook-server/main.go
   ```

5. **Deploy**: Build for your target platform and deploy

## Support

- GitHub Issues
- Documentation: `docs/API.md`
- MotaData Docs: https://docs.motadata.com/serviceops-docs/

## License

MIT License

---

**Project Status**: ✅ Complete and Production Ready

This package provides everything needed to integrate with MotaData ServiceOps API in Go applications.
