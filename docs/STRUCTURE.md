# Project Structure

```
MoTa/
├── README.md                      # Main project documentation
├── LICENSE                        # MIT License
├── pyproject.toml                 # Project configuration
├── requirements.txt               # Python dependencies
├── setup_dev.py                   # Development setup script
├── .env.example                   # Environment variables template
├── .gitignore                     # Git ignore rules
│
├── motadata/                      # Main package
│   ├── __init__.py               # Package initialization
│   ├── client.py                 # Main API client
│   ├── auth.py                   # Authentication manager
│   ├── models.py                 # Data models
│   ├── exceptions.py             # Custom exceptions
│   └── webhook.py                # Webhook handler utilities
│
├── examples/                      # Usage examples
│   ├── basic_usage.py            # Basic examples
│   └── flask_app.py              # Flask integration example
│
├── tests/                         # Unit tests
│   ├── __init__.py
│   └── test_client.py            # Client tests
│
└── docs/                          # Documentation
    └── API.md                     # API documentation

```

## Package Structure

### Core Package (`motadata/`)

#### `__init__.py`
- Package initialization
- Exports main classes and exceptions
- Version information

#### `client.py`
- **MotaDataClient**: Main client class
  - Request operations (create, get, update, delete, search)
  - File operations (upload, attach)
  - Authentication handling
  - Error handling

#### `auth.py`
- **AuthManager**: Authentication management
  - OAuth 2.0 authentication
  - API key authentication
  - Token management and refresh

#### `models.py`
- **Request**: Service request model
- **Attachment**: File attachment model
- **SearchFilter**: Search filter model
- **AssetLink**: Asset link model
- **CILink**: CI link model

#### `exceptions.py`
- **MotaDataError**: Base exception
- **AuthenticationError**: Authentication failures
- **APIError**: General API errors
- **ValidationError**: Validation failures
- **NotFoundError**: Resource not found
- **RateLimitError**: Rate limit exceeded
- **ServerError**: Server errors

#### `webhook.py`
- **WebhookHandler**: Webhook event handler
- **WebhookEvent**: Webhook event model
- Flask integration utilities
- FastAPI integration utilities

### Examples (`examples/`)

#### `basic_usage.py`
- OAuth authentication example
- API key authentication example
- Create request example
- Update request example
- Upload file example
- Search requests example
- Full workflow example
- Error handling example
- Bulk operations example
- Custom fields example

#### `flask_app.py`
- Complete Flask application
- Webhook endpoint
- REST API endpoints
- Request CRUD operations
- Health check endpoint

### Tests (`tests/`)

#### `test_client.py`
- Client initialization tests
- Request operation tests
- Authentication tests
- Error handling tests
- Model tests
- File upload tests

### Documentation (`docs/`)

#### `API.md`
- Complete API reference
- Authentication guide
- Usage examples
- Error handling
- Data models
- Configuration options
- Endpoint reference

## Key Features

### Authentication
- ✅ OAuth 2.0 with client credentials
- ✅ API key authentication
- ✅ Automatic token management
- ✅ Token refresh support

### Request Management
- ✅ Create requests
- ✅ Get request details
- ✅ Update requests
- ✅ Delete requests
- ✅ Search with filters
- ✅ Custom fields support
- ✅ Asset/CI linking

### File Operations
- ✅ Upload files
- ✅ Attach to requests
- ✅ Multiple file support

### Webhooks
- ✅ Event handler registration
- ✅ Signature verification
- ✅ Flask integration
- ✅ FastAPI integration

### Error Handling
- ✅ Typed exceptions
- ✅ Status code handling
- ✅ Response parsing
- ✅ Retry logic support

### Developer Experience
- ✅ Type hints throughout
- ✅ Comprehensive documentation
- ✅ Usage examples
- ✅ Unit tests
- ✅ Environment variable support
- ✅ IDE-friendly

## Design Patterns

### Separation of Concerns
- Authentication logic in `auth.py`
- API operations in `client.py`
- Data models in `models.py`
- Error handling in `exceptions.py`

### Factory Pattern
- `MotaDataClient.from_env()` for environment-based initialization

### Decorator Pattern
- `@webhook_handler.on(event_type)` for webhook event handlers

### Builder Pattern
- Model classes with `to_dict()` and `from_dict()` methods

## Dependencies

### Core Dependencies
- `requests`: HTTP client
- `python-dotenv`: Environment variable management
- `typing-extensions`: Type hints support

### Development Dependencies
- `pytest`: Testing framework
- `pytest-cov`: Coverage reporting
- `black`: Code formatting
- `mypy`: Type checking
- `flake8`: Linting

### Optional Dependencies
- `flask`: For webhook/API integration
- `fastapi`: For async webhook integration

## Configuration

### Environment Variables
```bash
MOTADATA_BASE_URL          # Server URL
MOTADATA_CLIENT_ID         # OAuth client ID
MOTADATA_CLIENT_SECRET     # OAuth client secret
MOTADATA_USERNAME          # Username
MOTADATA_PASSWORD          # Password
MOTADATA_API_KEY           # API key (alternative)
MOTADATA_TIMEOUT           # Request timeout
WEBHOOK_SECRET             # Webhook signature secret
```

## Usage Patterns

### Quick Start
```python
from motadata import MotaDataClient

client = MotaDataClient(
    base_url="https://server.motadata.com",
    api_key="your-key"
)

request = client.create_request(
    subject="Issue",
    requester_email="user@example.com"
)
```

### Environment-based
```python
client = MotaDataClient.from_env()
```

### With Error Handling
```python
from motadata import MotaDataClient, AuthenticationError

try:
    client = MotaDataClient.from_env()
    request = client.get_request(123)
except AuthenticationError:
    print("Authentication failed")
```

### With Webhooks
```python
from motadata.webhook import WebhookHandler

webhook_handler = WebhookHandler()

@webhook_handler.on("request.created")
def handle_created(event):
    print(f"New request: {event.request_name}")
```

## Testing

### Run Tests
```bash
pytest tests/
```

### With Coverage
```bash
pytest tests/ --cov=motadata --cov-report=html
```

### Specific Test
```bash
pytest tests/test_client.py::TestMotaDataClient::test_create_request
```

## Development

### Setup Development Environment
```bash
python setup_dev.py
```

### Code Formatting
```bash
black motadata/ examples/ tests/
```

### Linting
```bash
flake8 motadata/ --max-line-length=100
```

### Type Checking
```bash
mypy motadata/ --ignore-missing-imports
```

## Building and Distribution

### Build Package
```bash
python -m build
```

### Install Locally
```bash
pip install -e .
```

### Upload to PyPI
```bash
python -m twine upload dist/*
```
