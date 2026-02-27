"""
Webhook handler utility for MotaData API.
Note: MotaData webhooks are typically configured in the admin panel.
This module provides utilities for creating webhook endpoints.
"""

from typing import Callable, Dict, Any, Optional
from dataclasses import dataclass
import json
import hmac
import hashlib


@dataclass
class WebhookEvent:
    """Represents a webhook event from MotaData."""
    
    event_type: str
    request_id: int
    request_name: str
    data: Dict[str, Any]
    timestamp: Optional[int] = None
    
    @classmethod
    def from_payload(cls, payload: Dict[str, Any]) -> "WebhookEvent":
        """Create WebhookEvent from webhook payload."""
        return cls(
            event_type=payload.get("eventType", ""),
            request_id=payload.get("requestId", 0),
            request_name=payload.get("requestName", ""),
            data=payload.get("data", {}),
            timestamp=payload.get("timestamp")
        )


class WebhookHandler:
    """Handler for MotaData webhooks."""
    
    def __init__(self, secret: Optional[str] = None):
        """
        Initialize webhook handler.
        
        Args:
            secret: Secret key for validating webhook signatures
        """
        self.secret = secret
        self._handlers: Dict[str, Callable] = {}
    
    def register_handler(self, event_type: str, handler: Callable[[WebhookEvent], None]):
        """
        Register a handler for a specific event type.
        
        Args:
            event_type: Type of event (e.g., "request.created", "request.updated")
            handler: Function to handle the event
        """
        self._handlers[event_type] = handler
    
    def on(self, event_type: str):
        """
        Decorator for registering event handlers.
        
        Args:
            event_type: Type of event to handle
        
        Example:
            @webhook_handler.on("request.created")
            def handle_created(event):
                print(f"Request created: {event.request_name}")
        """
        def decorator(func: Callable[[WebhookEvent], None]):
            self.register_handler(event_type, func)
            return func
        return decorator
    
    def verify_signature(self, payload: str, signature: str) -> bool:
        """
        Verify webhook signature.
        
        Args:
            payload: Raw webhook payload as string
            signature: Signature from webhook header
        
        Returns:
            True if signature is valid
        """
        if not self.secret:
            return True  # Skip verification if no secret configured
        
        expected_signature = hmac.new(
            self.secret.encode(),
            payload.encode(),
            hashlib.sha256
        ).hexdigest()
        
        return hmac.compare_digest(signature, expected_signature)
    
    def handle_webhook(
        self,
        payload: Dict[str, Any],
        signature: Optional[str] = None
    ) -> bool:
        """
        Handle incoming webhook.
        
        Args:
            payload: Webhook payload
            signature: Optional signature for verification
        
        Returns:
            True if handled successfully
        """
        # Verify signature if provided
        if signature and self.secret:
            payload_str = json.dumps(payload, sort_keys=True)
            if not self.verify_signature(payload_str, signature):
                raise ValueError("Invalid webhook signature")
        
        # Parse event
        event = WebhookEvent.from_payload(payload)
        
        # Find and execute handler
        handler = self._handlers.get(event.event_type)
        if handler:
            handler(event)
            return True
        
        return False


# Flask example
def create_flask_webhook_endpoint(webhook_handler: WebhookHandler):
    """
    Create a Flask endpoint for webhooks.
    
    Args:
        webhook_handler: Configured WebhookHandler instance
    
    Returns:
        Flask route function
    
    Example:
        from flask import Flask, request, jsonify
        
        app = Flask(__name__)
        webhook_handler = WebhookHandler(secret="your-webhook-secret")
        
        @app.route("/webhook", methods=["POST"])
        def webhook():
            return create_flask_webhook_endpoint(webhook_handler)()
    """
    def webhook_endpoint():
        from flask import request, jsonify
        
        try:
            payload = request.get_json()
            signature = request.headers.get("X-Webhook-Signature")
            
            webhook_handler.handle_webhook(payload, signature)
            
            return jsonify({"status": "success"}), 200
            
        except ValueError as e:
            return jsonify({"status": "error", "message": str(e)}), 400
        except Exception as e:
            return jsonify({"status": "error", "message": str(e)}), 500
    
    return webhook_endpoint


# FastAPI example
def create_fastapi_webhook_endpoint(webhook_handler: WebhookHandler):
    """
    Create a FastAPI endpoint for webhooks.
    
    Args:
        webhook_handler: Configured WebhookHandler instance
    
    Returns:
        FastAPI route function
    
    Example:
        from fastapi import FastAPI, Request, Header
        
        app = FastAPI()
        webhook_handler = WebhookHandler(secret="your-webhook-secret")
        
        @app.post("/webhook")
        async def webhook(request: Request, x_webhook_signature: str = Header(None)):
            return await create_fastapi_webhook_endpoint(webhook_handler)(
                request, x_webhook_signature
            )
    """
    async def webhook_endpoint(request, signature: Optional[str] = None):
        try:
            payload = await request.json()
            webhook_handler.handle_webhook(payload, signature)
            
            return {"status": "success"}
            
        except ValueError as e:
            return {"status": "error", "message": str(e)}, 400
        except Exception as e:
            return {"status": "error", "message": str(e)}, 500
    
    return webhook_endpoint


# Example usage
if __name__ == "__main__":
    # Create webhook handler
    webhook_handler = WebhookHandler(secret="your-webhook-secret")
    
    # Register event handlers
    @webhook_handler.on("request.created")
    def handle_request_created(event: WebhookEvent):
        print(f"New request created: {event.request_name} (ID: {event.request_id})")
        print(f"Data: {event.data}")
    
    @webhook_handler.on("request.updated")
    def handle_request_updated(event: WebhookEvent):
        print(f"Request updated: {event.request_name} (ID: {event.request_id})")
        print(f"Data: {event.data}")
    
    @webhook_handler.on("request.closed")
    def handle_request_closed(event: WebhookEvent):
        print(f"Request closed: {event.request_name} (ID: {event.request_id})")
    
    # Simulate webhook payload
    test_payload = {
        "eventType": "request.created",
        "requestId": 123,
        "requestName": "INC-123",
        "data": {
            "subject": "Test Request",
            "priority": "High",
            "status": "Open"
        },
        "timestamp": 1234567890
    }
    
    # Handle webhook
    webhook_handler.handle_webhook(test_payload)
