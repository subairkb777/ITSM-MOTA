"""
Example Flask application with webhook support.
"""

from flask import Flask, request, jsonify
from motadata import MotaDataClient
from motadata.webhook import WebhookHandler, WebhookEvent
import os

app = Flask(__name__)

# Initialize MotaData client
client = MotaDataClient(
    base_url=os.getenv("MOTADATA_BASE_URL", "https://your-server.motadata.com"),
    api_key=os.getenv("MOTADATA_API_KEY")
)

# Initialize webhook handler
webhook_handler = WebhookHandler(secret=os.getenv("WEBHOOK_SECRET"))


# Register webhook event handlers
@webhook_handler.on("request.created")
def handle_request_created(event: WebhookEvent):
    """Handle new request creation."""
    print(f"📝 New request created: {event.request_name}")
    
    # Example: Auto-assign based on category
    request_data = event.data
    category = request_data.get("category", "")
    
    if category == "Network":
        client.update_request(
            request_id=event.request_id,
            technician_group_name="Network Team"
        )
        print(f"✅ Auto-assigned to Network Team")


@webhook_handler.on("request.updated")
def handle_request_updated(event: WebhookEvent):
    """Handle request updates."""
    print(f"🔄 Request updated: {event.request_name}")
    
    # Example: Send notification when priority changes to Urgent
    request_data = event.data
    if request_data.get("priority") == "Urgent":
        print(f"🚨 URGENT: Request {event.request_name} needs immediate attention!")


@webhook_handler.on("request.closed")
def handle_request_closed(event: WebhookEvent):
    """Handle request closure."""
    print(f"✅ Request closed: {event.request_name}")


# Flask routes
@app.route("/webhook", methods=["POST"])
def webhook():
    """Webhook endpoint for MotaData events."""
    try:
        payload = request.get_json()
        signature = request.headers.get("X-Webhook-Signature")
        
        webhook_handler.handle_webhook(payload, signature)
        
        return jsonify({"status": "success"}), 200
        
    except ValueError as e:
        return jsonify({"status": "error", "message": str(e)}), 400
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500


@app.route("/api/requests", methods=["POST"])
def create_request():
    """Create a new request via API."""
    try:
        data = request.get_json()
        
        result = client.create_request(
            subject=data.get("subject"),
            requester_email=data.get("requester_email"),
            description=data.get("description"),
            priority_name=data.get("priority_name", "Medium"),
            category_name=data.get("category_name")
        )
        
        return jsonify(result), 201
        
    except Exception as e:
        return jsonify({"error": str(e)}), 400


@app.route("/api/requests/<int:request_id>", methods=["GET"])
def get_request(request_id):
    """Get request details."""
    try:
        result = client.get_request(request_id)
        return jsonify(result), 200
        
    except Exception as e:
        return jsonify({"error": str(e)}), 404


@app.route("/api/requests/<int:request_id>", methods=["PATCH"])
def update_request(request_id):
    """Update a request."""
    try:
        data = request.get_json()
        result = client.update_request(request_id, **data)
        return jsonify(result), 200
        
    except Exception as e:
        return jsonify({"error": str(e)}), 400


@app.route("/api/requests/search", methods=["POST"])
def search_requests():
    """Search for requests."""
    try:
        filters = request.get_json()
        results = client.search_requests(filters)
        return jsonify({"results": results, "count": len(results)}), 200
        
    except Exception as e:
        return jsonify({"error": str(e)}), 400


@app.route("/health", methods=["GET"])
def health_check():
    """Health check endpoint."""
    try:
        # Test authentication
        is_authenticated = client.authenticate()
        return jsonify({
            "status": "healthy",
            "authenticated": is_authenticated
        }), 200
    except Exception as e:
        return jsonify({
            "status": "unhealthy",
            "error": str(e)
        }), 500


if __name__ == "__main__":
    print("🚀 Starting MotaData Integration Server")
    print(f"📍 Base URL: {os.getenv('MOTADATA_BASE_URL', 'Not configured')}")
    print(f"🔗 Webhook endpoint: http://localhost:5000/webhook")
    print(f"🔗 API endpoint: http://localhost:5000/api/requests")
    
    app.run(host="0.0.0.0", port=5000, debug=True)
