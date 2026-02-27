.PHONY: help build test clean install run-examples run-server lint fmt

# Variables
BINARY_NAME=motadata-cli
BUILD_DIR=bin
GO_FILES=$(shell find . -name '*.go' -type f)

# Default target
help:
	@echo "MotaData Go Client - Available Commands:"
	@echo "  make build          - Build the CLI tool"
	@echo "  make test           - Run tests"
	@echo "  make test-coverage  - Run tests with coverage"
	@echo "  make lint           - Run linter"
	@echo "  make fmt            - Format code"
	@echo "  make clean          - Clean build artifacts"
	@echo "  make install        - Install CLI tool"
	@echo "  make run-examples   - Run examples"
	@echo "  make run-server     - Run webhook server"
	@echo "  make deps           - Install dependencies"

# Build the CLI tool
build:
	@echo "Building $(BINARY_NAME)..."
	@mkdir -p $(BUILD_DIR)
	@go build -o $(BUILD_DIR)/$(BINARY_NAME) cmd/motadata-cli/main.go
	@echo "✓ Built: $(BUILD_DIR)/$(BINARY_NAME)"

# Run tests
test:
	@echo "Running tests..."
	@go test -v ./...

# Run tests with coverage
test-coverage:
	@echo "Running tests with coverage..."
	@go test -v -coverprofile=coverage.out ./...
	@go tool cover -html=coverage.out -o coverage.html
	@echo "✓ Coverage report: coverage.html"

# Lint code
lint:
	@echo "Running linter..."
	@golangci-lint run || true

# Format code
fmt:
	@echo "Formatting code..."
	@go fmt ./...
	@echo "✓ Code formatted"

# Clean build artifacts
clean:
	@echo "Cleaning..."
	@rm -rf $(BUILD_DIR)
	@rm -f coverage.out coverage.html
	@echo "✓ Cleaned"

# Install CLI tool
install: build
	@echo "Installing $(BINARY_NAME)..."
	@cp $(BUILD_DIR)/$(BINARY_NAME) $(GOPATH)/bin/
	@echo "✓ Installed to $(GOPATH)/bin/$(BINARY_NAME)"

# Install dependencies
deps:
	@echo "Installing dependencies..."
	@go mod download
	@go mod tidy
	@echo "✓ Dependencies installed"

# Run basic examples
run-examples:
	@echo "Running examples..."
	@go run examples/basic/main.go

# Run webhook server
run-server:
	@echo "Starting webhook server..."
	@go run examples/webhook-server/main.go

# Build for multiple platforms
build-all:
	@echo "Building for multiple platforms..."
	@mkdir -p $(BUILD_DIR)
	@GOOS=linux GOARCH=amd64 go build -o $(BUILD_DIR)/$(BINARY_NAME)-linux-amd64 cmd/motadata-cli/main.go
	@GOOS=darwin GOARCH=amd64 go build -o $(BUILD_DIR)/$(BINARY_NAME)-darwin-amd64 cmd/motadata-cli/main.go
	@GOOS=darwin GOARCH=arm64 go build -o $(BUILD_DIR)/$(BINARY_NAME)-darwin-arm64 cmd/motadata-cli/main.go
	@GOOS=windows GOARCH=amd64 go build -o $(BUILD_DIR)/$(BINARY_NAME)-windows-amd64.exe cmd/motadata-cli/main.go
	@echo "✓ Built for multiple platforms"

# Run CLI
cli: build
	@$(BUILD_DIR)/$(BINARY_NAME) $(ARGS)

# Development setup
setup: deps
	@echo "Setting up development environment..."
	@cp .env.example .env
	@echo "✓ Created .env file - please update with your credentials"
	@echo "✓ Setup complete!"
