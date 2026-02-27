package motadata

import (
	"net/http"
	"net/http/httptest"
	"testing"
)

func TestNewClient(t *testing.T) {
	tests := []struct {
		name    string
		baseURL string
		wantErr bool
	}{
		{
			name:    "Valid base URL",
			baseURL: "https://test.motadata.com",
			wantErr: false,
		},
		{
			name:    "Base URL with trailing slash",
			baseURL: "https://test.motadata.com/",
			wantErr: false,
		},
	}

	for _, tt := range tests {
		t.Run(tt.name, func(t *testing.T) {
			client, err := NewClient(tt.baseURL, WithAPIKey("test-key"))
			if (err != nil) != tt.wantErr {
				t.Errorf("NewClient() error = %v, wantErr %v", err, tt.wantErr)
				return
			}
			if !tt.wantErr && client == nil {
				t.Error("NewClient() returned nil client")
			}
		})
	}
}

func TestWithAPIKey(t *testing.T) {
	client, err := NewClient("https://test.motadata.com", WithAPIKey("test-api-key"))
	if err != nil {
		t.Fatalf("NewClient() error = %v", err)
	}

	if client.auth.apiKey != "test-api-key" {
		t.Errorf("API key not set correctly, got %s", client.auth.apiKey)
	}
}

func TestWithOAuth(t *testing.T) {
	client, err := NewClient(
		"https://test.motadata.com",
		WithOAuth("client-id", "client-secret", "user@example.com", "password"),
	)
	if err != nil {
		t.Fatalf("NewClient() error = %v", err)
	}

	if client.auth.clientID != "client-id" {
		t.Errorf("Client ID not set correctly")
	}
	if client.auth.clientSecret != "client-secret" {
		t.Errorf("Client secret not set correctly")
	}
}

func TestCreateRequest(t *testing.T) {
	// Create test server
	server := httptest.NewServer(http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
		if r.URL.Path != "/api/v1/request" {
			t.Errorf("Expected path /api/v1/request, got %s", r.URL.Path)
		}
		if r.Method != "POST" {
			t.Errorf("Expected POST method, got %s", r.Method)
		}

		w.Header().Set("Content-Type", "application/json")
		w.WriteHeader(http.StatusOK)
		w.Write([]byte(`{
			"id": 123,
			"name": "INC-123",
			"subject": "Test Request",
			"requesterEmail": "test@example.com",
			"statusName": "Open"
		}`))
	}))
	defer server.Close()

	client, err := NewClient(server.URL, WithAPIKey("test-key"))
	if err != nil {
		t.Fatalf("NewClient() error = %v", err)
	}

	input := &CreateRequestInput{
		Subject:        "Test Request",
		RequesterEmail: "test@example.com",
	}

	request, err := client.CreateRequest(input)
	if err != nil {
		t.Fatalf("CreateRequest() error = %v", err)
	}

	if request.ID != 123 {
		t.Errorf("Expected ID 123, got %d", request.ID)
	}
	if request.Name != "INC-123" {
		t.Errorf("Expected name INC-123, got %s", request.Name)
	}
}

func TestGetRequest(t *testing.T) {
	server := httptest.NewServer(http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
		if r.URL.Path != "/api/v1/request/123" {
			t.Errorf("Expected path /api/v1/request/123, got %s", r.URL.Path)
		}
		if r.Method != "GET" {
			t.Errorf("Expected GET method, got %s", r.Method)
		}

		w.Header().Set("Content-Type", "application/json")
		w.WriteHeader(http.StatusOK)
		w.Write([]byte(`{
			"id": 123,
			"name": "INC-123",
			"subject": "Test Request",
			"statusName": "Open"
		}`))
	}))
	defer server.Close()

	client, err := NewClient(server.URL, WithAPIKey("test-key"))
	if err != nil {
		t.Fatalf("NewClient() error = %v", err)
	}

	request, err := client.GetRequest(123)
	if err != nil {
		t.Fatalf("GetRequest() error = %v", err)
	}

	if request.ID != 123 {
		t.Errorf("Expected ID 123, got %d", request.ID)
	}
}

func TestUpdateRequest(t *testing.T) {
	server := httptest.NewServer(http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
		if r.URL.Path != "/api/v1/request/123" {
			t.Errorf("Expected path /api/v1/request/123, got %s", r.URL.Path)
		}
		if r.Method != "PATCH" {
			t.Errorf("Expected PATCH method, got %s", r.Method)
		}

		w.Header().Set("Content-Type", "application/json")
		w.WriteHeader(http.StatusOK)
		w.Write([]byte(`{
			"id": 123,
			"name": "INC-123",
			"statusName": "In Progress"
		}`))
	}))
	defer server.Close()

	client, err := NewClient(server.URL, WithAPIKey("test-key"))
	if err != nil {
		t.Fatalf("NewClient() error = %v", err)
	}

	input := &UpdateRequestInput{
		StatusName: "In Progress",
	}

	request, err := client.UpdateRequest(123, input)
	if err != nil {
		t.Fatalf("UpdateRequest() error = %v", err)
	}

	if request.StatusName != "In Progress" {
		t.Errorf("Expected status 'In Progress', got %s", request.StatusName)
	}
}

func TestAuthenticationError(t *testing.T) {
	server := httptest.NewServer(http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
		w.WriteHeader(http.StatusUnauthorized)
		w.Write([]byte(`{"error": "Unauthorized"}`))
	}))
	defer server.Close()

	client, err := NewClient(server.URL, WithAPIKey("invalid-key"))
	if err != nil {
		t.Fatalf("NewClient() error = %v", err)
	}

	_, err = client.GetRequest(123)
	if err == nil {
		t.Error("Expected authentication error, got nil")
	}

	if _, ok := err.(*AuthenticationError); !ok {
		t.Errorf("Expected AuthenticationError, got %T", err)
	}
}

func TestNotFoundError(t *testing.T) {
	server := httptest.NewServer(http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
		w.WriteHeader(http.StatusNotFound)
		w.Write([]byte(`{"error": "Not found"}`))
	}))
	defer server.Close()

	client, err := NewClient(server.URL, WithAPIKey("test-key"))
	if err != nil {
		t.Fatalf("NewClient() error = %v", err)
	}

	_, err = client.GetRequest(999)
	if err == nil {
		t.Error("Expected not found error, got nil")
	}

	if _, ok := err.(*NotFoundError); !ok {
		t.Errorf("Expected NotFoundError, got %T", err)
	}
}
