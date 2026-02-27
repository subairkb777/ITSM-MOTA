# Project Structure

## Complete File Tree

```
MoTa/
├── README.md                      # Main project documentation
├── LICENSE                        # MIT License
├── PROJECT_SUMMARY.md            # Complete project overview
├── go.mod                        # Go module definition
├── Makefile                      # Build and development tasks
├── .env.example                  # Environment variables template
├── .gitignore                    # Git ignore rules
│
├── cmd/                          # Command-line applications
│   └── motadata-cli/
│       └── main.go              # CLI tool implementation
│
├── pkg/                          # Main package
│   └── motadata/
│       ├── client.go            # Main client implementation
│       ├── auth.go              # Authentication (OAuth & API Key)
│       ├── models.go            # Data models and types
│       ├── errors.go            # Custom error types
│       ├── webhook.go           # Webhook handling
│       └── client_test.go       # Unit tests
│
├── examples/                     # Usage examples
│   ├── basic/
│   │   └── main.go              # Basic CRUD operations
│   └── webhook-server/
│       └── main.go              # HTTP server with webhooks
│
├── docs/                         # Documentation
│   ├── API.md                   # Complete API reference
│   └── QUICKSTART.md            # Quick start guide
│
└── bin/                          # Build output (generated)
    └── motadata-cli             # Compiled CLI tool
```

## File Descriptions

### Root Files
- **README.md**: Main documentation with installation and usage
- **LICENSE**: MIT License
- **PROJECT_SUMMARY.md**: Comprehensive project overview
- **go.mod**: Go module dependencies
- **Makefile**: Build automation and common tasks
- **.env.example**: Template for environment variables
- **.gitignore**: Files to ignore in git

### pkg/motadata/
Core package containing all API functionality:
- **client.go**: Main client with CRUD operations
- **auth.go**: OAuth and API Key authentication
- **models.go**: Data structures for requests, attachments, etc.
- **errors.go**: Custom error types
- **webhook.go**: Webhook event handling
- **client_test.go**: Unit tests

### cmd/motadata-cli/
Command-line interface tool for managing requests from terminal.

### examples/
Working examples showing how to use the package:
- **basic/**: Simple CRUD operations
- **webhook-server/**: Complete HTTP server with webhook support

### docs/
Comprehensive documentation:
- **API.md**: Full API reference
- **QUICKSTART.md**: Getting started guide

## Lines of Code

| Directory | Files | Lines |
|-----------|-------|-------|
| pkg/motadata/ | 6 | ~1,500 |
| cmd/motadata-cli/ | 1 | ~350 |
| examples/ | 2 | ~450 |
| docs/ | 2 | ~800 |
| **Total** | **11** | **~3,100** |
