package motadata

import "fmt"

// MotaDataError is the base error type for all MotaData API errors
type MotaDataError struct {
	Message    string
	StatusCode int
	Response   interface{}
}

func (e *MotaDataError) Error() string {
	if e.StatusCode > 0 {
		return fmt.Sprintf("MotaData API error (status %d): %s", e.StatusCode, e.Message)
	}
	return fmt.Sprintf("MotaData API error: %s", e.Message)
}

// AuthenticationError represents authentication failures
type AuthenticationError struct {
	MotaDataError
}

// APIError represents general API errors
type APIError struct {
	MotaDataError
}

// ValidationError represents validation failures
type ValidationError struct {
	MotaDataError
}

// NotFoundError represents resource not found errors
type NotFoundError struct {
	MotaDataError
}

// RateLimitError represents rate limit exceeded errors
type RateLimitError struct {
	MotaDataError
}

// ServerError represents server-side errors (5xx)
type ServerError struct {
	MotaDataError
}

// NewAuthenticationError creates a new authentication error
func NewAuthenticationError(message string, statusCode int) *AuthenticationError {
	return &AuthenticationError{
		MotaDataError: MotaDataError{
			Message:    message,
			StatusCode: statusCode,
		},
	}
}

// NewAPIError creates a new API error
func NewAPIError(message string, statusCode int) *APIError {
	return &APIError{
		MotaDataError: MotaDataError{
			Message:    message,
			StatusCode: statusCode,
		},
	}
}

// NewValidationError creates a new validation error
func NewValidationError(message string) *ValidationError {
	return &ValidationError{
		MotaDataError: MotaDataError{
			Message:    message,
			StatusCode: 400,
		},
	}
}

// NewNotFoundError creates a new not found error
func NewNotFoundError(message string) *NotFoundError {
	return &NotFoundError{
		MotaDataError: MotaDataError{
			Message:    message,
			StatusCode: 404,
		},
	}
}

// NewRateLimitError creates a new rate limit error
func NewRateLimitError(message string) *RateLimitError {
	return &RateLimitError{
		MotaDataError: MotaDataError{
			Message:    message,
			StatusCode: 429,
		},
	}
}

// NewServerError creates a new server error
func NewServerError(message string, statusCode int) *ServerError {
	return &ServerError{
		MotaDataError: MotaDataError{
			Message:    message,
			StatusCode: statusCode,
		},
	}
}
