"""
MotaData API Client
A Python client library for interacting with MotaData ServiceOps REST API.
"""

from .client import MotaDataClient
from .exceptions import (
    MotaDataError,
    AuthenticationError,
    APIError,
    ValidationError,
    NotFoundError,
)
from .models import Request, Attachment, SearchFilter

__version__ = "1.0.0"
__all__ = [
    "MotaDataClient",
    "MotaDataError",
    "AuthenticationError",
    "APIError",
    "ValidationError",
    "NotFoundError",
    "Request",
    "Attachment",
    "SearchFilter",
]
