package motadata

import (
	"bytes"
	"encoding/base64"
	"encoding/json"
	"fmt"
	"io"
	"mime/multipart"
	"net/http"
	"net/url"
	"strings"
	"sync"
	"time"
)

// AuthManager handles authentication for MotaData API
type AuthManager struct {
	baseURL      string
	clientID     string
	clientSecret string
	username     string
	password     string
	apiKey       string
	accessToken  string
	expiresIn    int
	tokenTime    time.Time
	mu           sync.RWMutex
	httpClient   *http.Client
}

// NewAuthManager creates a new authentication manager
func NewAuthManager(baseURL string, httpClient *http.Client) *AuthManager {
	if httpClient == nil {
		httpClient = &http.Client{Timeout: 30 * time.Second}
	}

	return &AuthManager{
		baseURL:    strings.TrimRight(baseURL, "/"),
		httpClient: httpClient,
	}
}

// SetOAuthCredentials sets OAuth credentials
func (a *AuthManager) SetOAuthCredentials(clientID, clientSecret, username, password string) {
	a.mu.Lock()
	defer a.mu.Unlock()

	a.clientID = clientID
	a.clientSecret = clientSecret
	a.username = username
	a.password = password
}

// SetAPIKey sets the API key for authentication
func (a *AuthManager) SetAPIKey(apiKey string) {
	a.mu.Lock()
	defer a.mu.Unlock()

	a.apiKey = apiKey
}

// GetAuthorizationHeader returns the authorization header for API requests
func (a *AuthManager) GetAuthorizationHeader() (string, error) {
	a.mu.RLock()

	// Use API key if available
	if a.apiKey != "" {
		defer a.mu.RUnlock()
		return fmt.Sprintf("Bearer %s", a.apiKey), nil
	}

	// Check if we have a valid access token
	if a.accessToken != "" && time.Since(a.tokenTime) < time.Duration(a.expiresIn)*time.Second {
		token := a.accessToken
		a.mu.RUnlock()
		return fmt.Sprintf("Bearer %s", token), nil
	}

	a.mu.RUnlock()

	// Need to obtain new access token
	if err := a.obtainAccessToken(); err != nil {
		return "", err
	}

	a.mu.RLock()
	defer a.mu.RUnlock()
	return fmt.Sprintf("Bearer %s", a.accessToken), nil
}

// obtainAccessToken obtains a new OAuth access token
func (a *AuthManager) obtainAccessToken() error {
	a.mu.Lock()
	defer a.mu.Unlock()

	if a.clientID == "" || a.clientSecret == "" || a.username == "" || a.password == "" {
		return NewAuthenticationError(
			"OAuth credentials not provided. Please provide clientID, clientSecret, username, and password, or use apiKey instead.",
			0,
		)
	}

	// Create Basic Auth header
	credentials := fmt.Sprintf("%s:%s", a.clientID, a.clientSecret)
	encodedCredentials := base64.StdEncoding.EncodeToString([]byte(credentials))

	// Prepare request
	tokenURL := fmt.Sprintf("%s/api/oauth/token", a.baseURL)

	data := url.Values{}
	data.Set("username", a.username)
	data.Set("password", a.password)
	data.Set("grant_type", "password")

	req, err := http.NewRequest("POST", tokenURL, strings.NewReader(data.Encode()))
	if err != nil {
		return NewAuthenticationError(fmt.Sprintf("Failed to create request: %v", err), 0)
	}

	req.Header.Set("Authorization", fmt.Sprintf("Basic %s", encodedCredentials))
	req.Header.Set("Content-Type", "application/x-www-form-urlencoded")

	// Make request
	resp, err := a.httpClient.Do(req)
	if err != nil {
		return NewAuthenticationError(fmt.Sprintf("Network error during authentication: %v", err), 0)
	}
	defer resp.Body.Close()

	// Handle response
	if resp.StatusCode == http.StatusUnauthorized {
		return NewAuthenticationError("Authentication failed. Please check your credentials.", resp.StatusCode)
	}

	if resp.StatusCode != http.StatusOK {
		body, _ := io.ReadAll(resp.Body)
		return NewAuthenticationError(
			fmt.Sprintf("Failed to obtain access token: %s", string(body)),
			resp.StatusCode,
		)
	}

	// Parse token response
	var tokenResp TokenResponse
	if err := json.NewDecoder(resp.Body).Decode(&tokenResp); err != nil {
		return NewAuthenticationError(fmt.Sprintf("Failed to parse token response: %v", err), 0)
	}

	if tokenResp.AccessToken == "" {
		return NewAuthenticationError("No access token received from server", 0)
	}

	// Store token
	a.accessToken = tokenResp.AccessToken
	a.expiresIn = tokenResp.ExpiresIn
	a.tokenTime = time.Now()

	return nil
}

// RefreshToken forces a token refresh
func (a *AuthManager) RefreshToken() error {
	a.mu.Lock()
	a.accessToken = ""
	a.mu.Unlock()

	return a.obtainAccessToken()
}

// makeRequest is a helper to make HTTP requests with authentication
func (a *AuthManager) makeRequest(method, endpoint string, body io.Reader, headers map[string]string) (*http.Response, error) {
	fullURL := fmt.Sprintf("%s%s", a.baseURL, endpoint)

	req, err := http.NewRequest(method, fullURL, body)
	if err != nil {
		return nil, fmt.Errorf("failed to create request: %w", err)
	}

	// Get authorization header
	authHeader, err := a.GetAuthorizationHeader()
	if err != nil {
		return nil, err
	}
	req.Header.Set("Authorization", authHeader)

	// Add additional headers
	for key, value := range headers {
		req.Header.Set(key, value)
	}

	// Make request
	resp, err := a.httpClient.Do(req)
	if err != nil {
		return nil, fmt.Errorf("request failed: %w", err)
	}

	return resp, nil
}

// makeJSONRequest is a helper for JSON requests
func (a *AuthManager) makeJSONRequest(method, endpoint string, data interface{}) (*http.Response, error) {
	var body io.Reader
	headers := make(map[string]string)

	if data != nil {
		jsonData, err := json.Marshal(data)
		if err != nil {
			return nil, fmt.Errorf("failed to marshal JSON: %w", err)
		}
		body = bytes.NewReader(jsonData)
		headers["Content-Type"] = "application/json"
	}

	return a.makeRequest(method, endpoint, body, headers)
}

// makeMultipartRequest is a helper for multipart form data requests
func (a *AuthManager) makeMultipartRequest(endpoint string, fields map[string]string, files map[string]io.Reader) (*http.Response, error) {
	body := &bytes.Buffer{}
	writer := multipart.NewWriter(body)

	// Add fields
	for key, value := range fields {
		if err := writer.WriteField(key, value); err != nil {
			return nil, fmt.Errorf("failed to write field: %w", err)
		}
	}

	// Add files
	for fieldName, file := range files {
		part, err := writer.CreateFormFile(fieldName, "file")
		if err != nil {
			return nil, fmt.Errorf("failed to create form file: %w", err)
		}

		if _, err := io.Copy(part, file); err != nil {
			return nil, fmt.Errorf("failed to copy file: %w", err)
		}
	}

	if err := writer.Close(); err != nil {
		return nil, fmt.Errorf("failed to close writer: %w", err)
	}

	headers := map[string]string{
		"Content-Type": writer.FormDataContentType(),
	}

	return a.makeRequest("POST", endpoint, body, headers)
}
