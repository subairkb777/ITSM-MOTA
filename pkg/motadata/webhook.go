package motadata

import (
	"crypto/hmac"
	"crypto/sha256"
	"encoding/hex"
	"encoding/json"
	"fmt"
	"sync"
)

// WebhookManager manages webhook event handlers
type WebhookManager struct {
	secret   string
	handlers map[string][]WebhookHandler
	mu       sync.RWMutex
}

// NewWebhookManager creates a new webhook manager
func NewWebhookManager(secret string) *WebhookManager {
	return &WebhookManager{
		secret:   secret,
		handlers: make(map[string][]WebhookHandler),
	}
}

// RegisterHandler registers a handler for a specific event type
func (wm *WebhookManager) RegisterHandler(eventType string, handler WebhookHandler) {
	wm.mu.Lock()
	defer wm.mu.Unlock()

	wm.handlers[eventType] = append(wm.handlers[eventType], handler)
}

// HandleWebhook processes an incoming webhook
func (wm *WebhookManager) HandleWebhook(payload []byte, signature string) error {
	// Verify signature if secret is configured
	if wm.secret != "" && signature != "" {
		if !wm.VerifySignature(payload, signature) {
			return fmt.Errorf("invalid webhook signature")
		}
	}

	// Parse event
	var event WebhookEvent
	if err := json.Unmarshal(payload, &event); err != nil {
		return fmt.Errorf("failed to parse webhook payload: %w", err)
	}

	// Find and execute handlers
	wm.mu.RLock()
	handlers, ok := wm.handlers[event.EventType]
	wm.mu.RUnlock()

	if !ok || len(handlers) == 0 {
		return fmt.Errorf("no handler registered for event type: %s", event.EventType)
	}

	// Execute all handlers for this event type
	for _, handler := range handlers {
		if err := handler(&event); err != nil {
			return fmt.Errorf("handler error: %w", err)
		}
	}

	return nil
}

// VerifySignature verifies the webhook signature
func (wm *WebhookManager) VerifySignature(payload []byte, signature string) bool {
	if wm.secret == "" {
		return true // Skip verification if no secret
	}

	mac := hmac.New(sha256.New, []byte(wm.secret))
	mac.Write(payload)
	expectedMAC := hex.EncodeToString(mac.Sum(nil))

	return hmac.Equal([]byte(signature), []byte(expectedMAC))
}

// On is a convenience method for registering handlers
func (wm *WebhookManager) On(eventType string, handler WebhookHandler) {
	wm.RegisterHandler(eventType, handler)
}

// Common event types
const (
	EventRequestCreated = "request.created"
	EventRequestUpdated = "request.updated"
	EventRequestClosed  = "request.closed"
	EventRequestDeleted = "request.deleted"
)
