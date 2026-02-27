package main

import (
	"encoding/json"
	"fmt"
	"io"
	"log"
	"net/http"

	"github.com/subairkb777/motadata-go/pkg/motadata"
)

var (
	client         *motadata.Client
	webhookManager *motadata.WebhookManager
)

func init() {
	// Initialize MotaData client
	var err error
	client, err = motadata.NewClientFromEnv()
	if err != nil {
		log.Fatal("Failed to initialize client:", err)
	}

	// Initialize webhook manager
	webhookManager = motadata.NewWebhookManager("your-webhook-secret")

	// Register webhook event handlers
	registerWebhookHandlers()
}

func registerWebhookHandlers() {
	// Handle request created events
	webhookManager.On(motadata.EventRequestCreated, func(event *motadata.WebhookEvent) error {
		fmt.Printf("📝 New request created: %s (ID: %d)\n", event.RequestName, event.RequestID)

		// Example: Auto-assign based on category
		if category, ok := event.Data["category"].(string); ok && category == "Network" {
			update := &motadata.UpdateRequestInput{
				TechnicianGroupName: "Network Team",
			}
			_, err := client.UpdateRequest(event.RequestID, update)
			if err != nil {
				fmt.Printf("Error auto-assigning: %v\n", err)
				return err
			}
			fmt.Println("✅ Auto-assigned to Network Team")
		}

		return nil
	})

	// Handle request updated events
	webhookManager.On(motadata.EventRequestUpdated, func(event *motadata.WebhookEvent) error {
		fmt.Printf("🔄 Request updated: %s (ID: %d)\n", event.RequestName, event.RequestID)

		// Example: Alert on urgent priority
		if priority, ok := event.Data["priority"].(string); ok && priority == "Urgent" {
			fmt.Printf("🚨 URGENT: Request %s needs immediate attention!\n", event.RequestName)
		}

		return nil
	})

	// Handle request closed events
	webhookManager.On(motadata.EventRequestClosed, func(event *motadata.WebhookEvent) error {
		fmt.Printf("✅ Request closed: %s (ID: %d)\n", event.RequestName, event.RequestID)
		return nil
	})
}

// webhookHandler handles incoming webhook requests
func webhookHandler(w http.ResponseWriter, r *http.Request) {
	if r.Method != http.MethodPost {
		http.Error(w, "Method not allowed", http.StatusMethodNotAllowed)
		return
	}

	// Read body
	body, err := io.ReadAll(r.Body)
	if err != nil {
		http.Error(w, "Failed to read request body", http.StatusBadRequest)
		return
	}
	defer r.Body.Close()

	// Get signature from header
	signature := r.Header.Get("X-Webhook-Signature")

	// Handle webhook
	if err := webhookManager.HandleWebhook(body, signature); err != nil {
		log.Printf("Error handling webhook: %v\n", err)
		http.Error(w, "Failed to process webhook", http.StatusInternalServerError)
		return
	}

	// Send success response
	w.Header().Set("Content-Type", "application/json")
	w.WriteHeader(http.StatusOK)
	json.NewEncoder(w).Encode(map[string]string{"status": "success"})
}

// createRequestHandler handles creating requests via HTTP
func createRequestHandler(w http.ResponseWriter, r *http.Request) {
	if r.Method != http.MethodPost {
		http.Error(w, "Method not allowed", http.StatusMethodNotAllowed)
		return
	}

	var input motadata.CreateRequestInput
	if err := json.NewDecoder(r.Body).Decode(&input); err != nil {
		http.Error(w, "Invalid request body", http.StatusBadRequest)
		return
	}

	request, err := client.CreateRequest(&input)
	if err != nil {
		log.Printf("Error creating request: %v\n", err)
		http.Error(w, err.Error(), http.StatusInternalServerError)
		return
	}

	w.Header().Set("Content-Type", "application/json")
	w.WriteHeader(http.StatusCreated)
	json.NewEncoder(w).Encode(request)
}

// getRequestHandler handles getting a request
func getRequestHandler(w http.ResponseWriter, r *http.Request) {
	if r.Method != http.MethodGet {
		http.Error(w, "Method not allowed", http.StatusMethodNotAllowed)
		return
	}

	var requestID int
	fmt.Sscanf(r.URL.Path, "/api/requests/%d", &requestID)

	request, err := client.GetRequest(requestID)
	if err != nil {
		http.Error(w, err.Error(), http.StatusNotFound)
		return
	}

	w.Header().Set("Content-Type", "application/json")
	json.NewEncoder(w).Encode(request)
}

// searchRequestsHandler handles searching requests
func searchRequestsHandler(w http.ResponseWriter, r *http.Request) {
	if r.Method != http.MethodPost {
		http.Error(w, "Method not allowed", http.StatusMethodNotAllowed)
		return
	}

	var filters motadata.SearchFilter
	if err := json.NewDecoder(r.Body).Decode(&filters); err != nil {
		http.Error(w, "Invalid request body", http.StatusBadRequest)
		return
	}

	results, err := client.SearchRequests(&filters)
	if err != nil {
		http.Error(w, err.Error(), http.StatusInternalServerError)
		return
	}

	w.Header().Set("Content-Type", "application/json")
	json.NewEncoder(w).Encode(map[string]interface{}{
		"results": results,
		"count":   len(results),
	})
}

// healthHandler handles health check requests
func healthHandler(w http.ResponseWriter, r *http.Request) {
	err := client.Authenticate()
	status := "healthy"
	statusCode := http.StatusOK

	if err != nil {
		status = "unhealthy"
		statusCode = http.StatusServiceUnavailable
	}

	w.Header().Set("Content-Type", "application/json")
	w.WriteHeader(statusCode)
	json.NewEncoder(w).Encode(map[string]interface{}{
		"status":        status,
		"authenticated": err == nil,
	})
}

func main() {
	// Register routes
	http.HandleFunc("/webhook", webhookHandler)
	http.HandleFunc("/api/requests", createRequestHandler)
	http.HandleFunc("/api/requests/", getRequestHandler)
	http.HandleFunc("/api/requests/search", searchRequestsHandler)
	http.HandleFunc("/health", healthHandler)

	// Start server
	port := ":8080"
	fmt.Println("🚀 Starting MotaData Integration Server")
	fmt.Printf("🔗 Webhook endpoint: http://localhost%s/webhook\n", port)
	fmt.Printf("🔗 API endpoint: http://localhost%s/api/requests\n", port)
	fmt.Printf("🔗 Health check: http://localhost%s/health\n", port)
	fmt.Println("\n✨ Server is ready!")

	if err := http.ListenAndServe(port, nil); err != nil {
		log.Fatal(err)
	}
}
