package motadata

import (
	"encoding/json"
	"fmt"
	"io"
	"net/http"
	"os"
	"time"
)

// Client is the main MotaData API client
type Client struct {
	baseURL    string
	auth       *AuthManager
	httpClient *http.Client
}

// ClientOption is a functional option for configuring the client
type ClientOption func(*Client) error

// NewClient creates a new MotaData client
func NewClient(baseURL string, opts ...ClientOption) (*Client, error) {
	httpClient := &http.Client{
		Timeout: 30 * time.Second,
	}

	client := &Client{
		baseURL:    baseURL,
		auth:       NewAuthManager(baseURL, httpClient),
		httpClient: httpClient,
	}

	// Apply options
	for _, opt := range opts {
		if err := opt(client); err != nil {
			return nil, err
		}
	}

	return client, nil
}

// WithOAuth sets OAuth credentials
func WithOAuth(clientID, clientSecret, username, password string) ClientOption {
	return func(c *Client) error {
		c.auth.SetOAuthCredentials(clientID, clientSecret, username, password)
		return nil
	}
}

// WithAPIKey sets the API key
func WithAPIKey(apiKey string) ClientOption {
	return func(c *Client) error {
		c.auth.SetAPIKey(apiKey)
		return nil
	}
}

// WithTimeout sets the HTTP client timeout
func WithTimeout(timeout time.Duration) ClientOption {
	return func(c *Client) error {
		c.httpClient.Timeout = timeout
		return nil
	}
}

// NewClientFromEnv creates a client from environment variables
func NewClientFromEnv() (*Client, error) {
	baseURL := os.Getenv("MOTADATA_BASE_URL")
	if baseURL == "" {
		return nil, fmt.Errorf("MOTADATA_BASE_URL environment variable is required")
	}

	apiKey := os.Getenv("MOTADATA_API_KEY")
	if apiKey != "" {
		return NewClient(baseURL, WithAPIKey(apiKey))
	}

	clientID := os.Getenv("MOTADATA_CLIENT_ID")
	clientSecret := os.Getenv("MOTADATA_CLIENT_SECRET")
	username := os.Getenv("MOTADATA_USERNAME")
	password := os.Getenv("MOTADATA_PASSWORD")

	if clientID != "" && clientSecret != "" && username != "" && password != "" {
		return NewClient(baseURL, WithOAuth(clientID, clientSecret, username, password))
	}

	return nil, fmt.Errorf("either MOTADATA_API_KEY or OAuth credentials must be set")
}

// makeRequest handles HTTP requests and error handling
func (c *Client) makeRequest(method, endpoint string, body interface{}) (*http.Response, error) {
	resp, err := c.auth.makeJSONRequest(method, endpoint, body)
	if err != nil {
		return nil, err
	}

	// Handle HTTP errors
	if resp.StatusCode >= 400 {
		bodyBytes, _ := io.ReadAll(resp.Body)
		resp.Body.Close()

		switch resp.StatusCode {
		case http.StatusUnauthorized:
			return nil, NewAuthenticationError("Authentication failed", resp.StatusCode)
		case http.StatusNotFound:
			return nil, NewNotFoundError("Resource not found")
		case http.StatusBadRequest:
			return nil, NewValidationError(string(bodyBytes))
		case http.StatusTooManyRequests:
			return nil, NewRateLimitError("Rate limit exceeded")
		default:
			if resp.StatusCode >= 500 {
				return nil, NewServerError(string(bodyBytes), resp.StatusCode)
			}
			return nil, NewAPIError(string(bodyBytes), resp.StatusCode)
		}
	}

	return resp, nil
}

// CreateRequest creates a new service request
func (c *Client) CreateRequest(input *CreateRequestInput) (*Request, error) {
	resp, err := c.makeRequest("POST", "/api/v1/request", input)
	if err != nil {
		return nil, err
	}
	defer resp.Body.Close()

	var request Request
	if err := json.NewDecoder(resp.Body).Decode(&request); err != nil {
		return nil, fmt.Errorf("failed to decode response: %w", err)
	}

	return &request, nil
}

// GetRequest retrieves a request by ID
func (c *Client) GetRequest(requestID int) (*Request, error) {
	endpoint := fmt.Sprintf("/api/v1/request/%d", requestID)

	resp, err := c.makeRequest("GET", endpoint, nil)
	if err != nil {
		return nil, err
	}
	defer resp.Body.Close()

	var request Request
	if err := json.NewDecoder(resp.Body).Decode(&request); err != nil {
		return nil, fmt.Errorf("failed to decode response: %w", err)
	}

	return &request, nil
}

// UpdateRequest updates an existing request
func (c *Client) UpdateRequest(requestID int, input *UpdateRequestInput) (*Request, error) {
	endpoint := fmt.Sprintf("/api/v1/request/%d", requestID)

	resp, err := c.makeRequest("PATCH", endpoint, input)
	if err != nil {
		return nil, err
	}
	defer resp.Body.Close()

	var request Request
	if err := json.NewDecoder(resp.Body).Decode(&request); err != nil {
		return nil, fmt.Errorf("failed to decode response: %w", err)
	}

	return &request, nil
}

// DeleteRequest deletes a request
func (c *Client) DeleteRequest(requestID int) error {
	endpoint := fmt.Sprintf("/api/v1/request/%d", requestID)

	resp, err := c.makeRequest("DELETE", endpoint, nil)
	if err != nil {
		return err
	}
	defer resp.Body.Close()

	return nil
}

// SearchRequests searches for requests with filters
func (c *Client) SearchRequests(filters *SearchFilter) ([]*Request, error) {
	resp, err := c.makeRequest("POST", "/api/v1/request/search", filters)
	if err != nil {
		return nil, err
	}
	defer resp.Body.Close()

	var requests []*Request
	if err := json.NewDecoder(resp.Body).Decode(&requests); err != nil {
		// Try alternative response format
		var response map[string]interface{}
		resp.Body.Close()

		resp2, err := c.makeRequest("POST", "/api/v1/request/search", filters)
		if err != nil {
			return nil, err
		}
		defer resp2.Body.Close()

		if err := json.NewDecoder(resp2.Body).Decode(&response); err != nil {
			return nil, fmt.Errorf("failed to decode response: %w", err)
		}

		// Try to extract from different possible keys
		if data, ok := response["data"].([]interface{}); ok {
			jsonData, _ := json.Marshal(data)
			json.Unmarshal(jsonData, &requests)
		} else if reqs, ok := response["requests"].([]interface{}); ok {
			jsonData, _ := json.Marshal(reqs)
			json.Unmarshal(jsonData, &requests)
		}
	}

	return requests, nil
}

// UploadFile uploads a file to MotaData
func (c *Client) UploadFile(filePath string) (*UploadFileResponse, error) {
	file, err := os.Open(filePath)
	if err != nil {
		return nil, fmt.Errorf("failed to open file: %w", err)
	}
	defer file.Close()

	files := map[string]io.Reader{
		"file": file,
	}

	resp, err := c.auth.makeMultipartRequest("/api/upload/file", nil, files)
	if err != nil {
		return nil, err
	}
	defer resp.Body.Close()

	if resp.StatusCode >= 400 {
		bodyBytes, _ := io.ReadAll(resp.Body)
		return nil, NewAPIError(string(bodyBytes), resp.StatusCode)
	}

	var uploadResp UploadFileResponse
	if err := json.NewDecoder(resp.Body).Decode(&uploadResp); err != nil {
		return nil, fmt.Errorf("failed to decode response: %w", err)
	}

	return &uploadResp, nil
}

// AttachFileToRequest uploads and attaches a file to a request
func (c *Client) AttachFileToRequest(requestID int, filePath string) (*Request, error) {
	// Upload the file
	attachment, err := c.UploadFile(filePath)
	if err != nil {
		return nil, err
	}

	// Get current request
	currentRequest, err := c.GetRequest(requestID)
	if err != nil {
		return nil, err
	}

	// Add new attachment
	attachments := currentRequest.FileAttachments
	attachments = append(attachments, Attachment{
		RefFileName: attachment.RefFileName,
		RealName:    attachment.RealName,
	})

	// Update request
	updateInput := &UpdateRequestInput{
		FileAttachments: attachments,
	}

	return c.UpdateRequest(requestID, updateInput)
}

// Authenticate manually triggers authentication
func (c *Client) Authenticate() error {
	_, err := c.auth.GetAuthorizationHeader()
	return err
}

// RefreshToken refreshes the OAuth access token
func (c *Client) RefreshToken() error {
	return c.auth.RefreshToken()
}
