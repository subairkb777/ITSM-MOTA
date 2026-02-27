# Getting Started with MotaData API Client

## Installation

### 1. Clone or Download the Project

```bash
cd /path/to/your/workspace
```

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

Or run the setup script:

```bash
python setup_dev.py
```

## Quick Configuration

### Method 1: Using Environment Variables (Recommended)

1. Copy the example environment file:
```bash
cp .env.example .env
```

2. Edit `.env` with your credentials:
```bash
# For API Key authentication
MOTADATA_BASE_URL=https://your-server.motadata.com
MOTADATA_API_KEY=your-api-key

# OR for OAuth authentication
MOTADATA_BASE_URL=https://your-server.motadata.com
MOTADATA_CLIENT_ID=your-client-id
MOTADATA_CLIENT_SECRET=your-client-secret
MOTADATA_USERNAME=user@example.com
MOTADATA_PASSWORD=your-password
```

### Method 2: Using Quick Start Script

Run the interactive setup:
```bash
python quickstart.py
```

This will guide you through:
- Configuring credentials
- Testing connection
- Creating your first request
- Saving configuration

## Usage Examples

### Python Library

#### Basic Example

```python
from motadata import MotaDataClient

# Initialize client from environment
client = MotaDataClient.from_env()

# Create a request
request = client.create_request(
    subject="Network Issue",
    requester_email="user@example.com",
    priority_name="High"
)

print(f"Created: {request['name']}")
```

#### More Examples

Check the `examples/` folder:
- `examples/basic_usage.py` - Comprehensive usage examples
- `examples/flask_app.py` - Flask web application with webhooks

### Command-Line Interface

The package includes a CLI tool for quick operations:

#### Create a Request
```bash
python cli.py create "Server Down" user@example.com \
  --priority High \
  --description "Production server is not responding"
```

#### Get Request Details
```bash
python cli.py get 123
```

#### Update a Request
```bash
python cli.py update 123 \
  --status "In Progress" \
  --assignee tech@example.com
```

#### Search Requests
```bash
python cli.py search --status Open --priority High
```

#### Upload a File
```bash
python cli.py upload /path/to/file.pdf --attach-to 123
```

### Flask Web Application

Run the example Flask app:

```bash
python examples/flask_app.py
```

This starts a web server with:
- Webhook endpoint: `http://localhost:5000/webhook`
- REST API: `http://localhost:5000/api/requests`
- Health check: `http://localhost:5000/health`

## Testing Your Setup

### 1. Test Authentication

```python
from motadata import MotaDataClient

client = MotaDataClient.from_env()

if client.authenticate():
    print("✅ Authentication successful!")
else:
    print("❌ Authentication failed!")
```

### 2. Run Unit Tests

```bash
pytest tests/
```

### 3. Test with CLI

```bash
python cli.py search --status Open
```

## Common Operations

### Creating Requests

```python
request = client.create_request(
    subject="Issue Title",
    requester_email="user@example.com",
    description="Detailed description",
    priority_name="High",              # Low, Medium, High, Urgent
    urgency_name="High",               # Low, Medium, High, Urgent
    impact_name="On Department",       # Low, On User, On Department, On Business
    category_name="Network",
    department_name="IT",
    location_name="Building A",
    tags=["urgent", "network"],
    cc_email_set=["manager@example.com"]
)
```

### Updating Requests

```python
updated = client.update_request(
    request_id=123,
    status_name="In Progress",
    assignee_email="tech@example.com",
    priority_name="Urgent"
)
```

### Uploading Files

```python
# Upload and get reference
attachment = client.upload_file("/path/to/file.pdf")

# Attach to request
client.attach_file_to_request(
    request_id=123,
    file_path="/path/to/file.pdf"
)
```

### Searching Requests

```python
# Simple search
results = client.search_requests(
    status_name="Open",
    priority_name="High"
)

# Using SearchFilter model
from motadata.models import SearchFilter

filters = SearchFilter(
    status_name="Open",
    priority_name="High",
    department_name="IT"
)
results = client.search_requests(filters=filters)
```

## Setting Up Webhooks

### 1. In MotaData Admin Panel

1. Go to **Admin → Automation → Integrations**
2. Configure webhook URL: `https://your-server.com/webhook`
3. Set webhook secret for security
4. Select events to subscribe to

### 2. In Your Application

```python
from motadata.webhook import WebhookHandler

webhook_handler = WebhookHandler(secret="your-webhook-secret")

@webhook_handler.on("request.created")
def handle_created(event):
    print(f"New request: {event.request_name}")

@webhook_handler.on("request.updated")
def handle_updated(event):
    print(f"Updated: {event.request_name}")
```

## Troubleshooting

### Authentication Errors

```python
from motadata import MotaDataClient, AuthenticationError

try:
    client = MotaDataClient.from_env()
    client.authenticate()
except AuthenticationError as e:
    print(f"Auth failed: {e.message}")
    print(f"Status code: {e.status_code}")
```

**Common Issues:**
- Check `.env` file exists and has correct values
- Verify API key or OAuth credentials
- Ensure base URL is correct (include https://)

### Connection Errors

```python
try:
    request = client.get_request(123)
except Exception as e:
    print(f"Error: {e}")
```

**Common Issues:**
- Check network connectivity
- Verify firewall settings
- Check server URL is accessible

### Import Errors

If you get import errors:
```bash
# Make sure you're in the project directory
pip install -e .

# Or add to PYTHONPATH
export PYTHONPATH="${PYTHONPATH}:/path/to/MoTa"
```

## Next Steps

### Explore Documentation
- `docs/API.md` - Complete API reference
- `docs/STRUCTURE.md` - Project structure guide
- `examples/` - Usage examples

### Development
- Add more examples in `examples/`
- Extend functionality in `motadata/`
- Add tests in `tests/`

### Deployment
- Configure webhooks in production
- Set up monitoring and logging
- Deploy Flask app with WSGI server (gunicorn, uWSGI)

## Getting Help

### Documentation
- [MotaData Official Docs](https://docs.motadata.com/serviceops-docs/)
- Project `README.md`
- API Reference: `docs/API.md`

### Examples
- Check `examples/basic_usage.py` for common patterns
- Review `tests/test_client.py` for usage examples

### Support
- Check error messages and status codes
- Enable debug logging
- Review MotaData server logs

## Tips and Best Practices

### 1. Use Environment Variables
Store credentials in `.env` file, never commit to version control.

### 2. Handle Errors Gracefully
```python
from motadata.exceptions import MotaDataError

try:
    request = client.get_request(123)
except MotaDataError as e:
    # Handle error appropriately
    log_error(e)
```

### 3. Validate Input
Validate email addresses, required fields, etc. before API calls.

### 4. Use Batch Operations Carefully
When creating multiple requests, consider rate limits.

### 5. Keep Credentials Secure
- Use environment variables
- Rotate API keys regularly
- Use HTTPS for all connections
- Don't log sensitive data

## Example Workflow

Here's a complete workflow example:

```python
from motadata import MotaDataClient

# 1. Initialize client
client = MotaDataClient.from_env()

# 2. Create a request
request = client.create_request(
    subject="Laptop Not Working",
    requester_email="employee@company.com",
    description="Cannot boot up laptop",
    priority_name="High",
    category_name="Hardware"
)
request_id = request['id']

# 3. Upload diagnostic file
client.attach_file_to_request(
    request_id=request_id,
    file_path="/path/to/diagnostic.log"
)

# 4. Update with findings
client.update_request(
    request_id=request_id,
    status_name="In Progress",
    assignee_email="it-support@company.com"
)

# 5. Later, resolve the request
client.update_request(
    request_id=request_id,
    status_name="Resolved"
)

print(f"Workflow complete for request {request['name']}")
```

## Additional Resources

### Required Reading
1. `README.md` - Project overview
2. `docs/API.md` - Complete API reference
3. `examples/basic_usage.py` - Code examples

### Optional Reading
- `docs/STRUCTURE.md` - Project architecture
- `LICENSE` - License information
- MotaData official documentation

## Ready to Go!

You're all set! Start with:
1. Run `python quickstart.py` for interactive setup
2. Try `python cli.py search --status Open`
3. Check `examples/basic_usage.py` for code examples
4. Build your integration!

Happy coding! 🚀
