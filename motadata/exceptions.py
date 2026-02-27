"""
Custom exceptions for MotaData API client.
"""


class MotaDataError(Exception):
    """Base exception for all MotaData API errors."""
    
    def __init__(self, message: str, status_code: int = None, response: dict = None):
        self.message = message
        self.status_code = status_code
        self.response = response
        super().__init__(self.message)


class AuthenticationError(MotaDataError):
    """Raised when authentication fails."""
    pass


class APIError(MotaDataError):
    """Raised when the API returns an error response."""
    pass


class ValidationError(MotaDataError):
    """Raised when request validation fails."""
    pass


class NotFoundError(MotaDataError):
    """Raised when a requested resource is not found."""
    pass


class RateLimitError(MotaDataError):
    """Raised when API rate limit is exceeded."""
    pass


class ServerError(MotaDataError):
    """Raised when the server returns a 5xx error."""
    pass
