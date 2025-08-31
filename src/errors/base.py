"""
Base exception classes for Bookly.
Each custom exception inherits from Exception and can be extended
to include extra attributes if needed (e.g., error_code, details).
"""

class ResourceNotFound(Exception):
    """Raised when a requested resource (e.g., user, post, item) is not found."""
    pass

class BadRequest(Exception):
    """Raised when a datais not valid."""
    pass



class InvalidCredentials(Exception):
    """Raised when authentication fails due to wrong credentials."""
    pass


class InsufficientPermission(Exception):
    """Raised when a user does not have permission to access a resource."""
    pass


class ExpiredToken(Exception):
    """Raised when an authentication token is expired or invalid."""
    pass

class DatabaseError(Exception):
    """Raised when a database operation fails (e.g., connection, query)."""
    pass

class DuplicateResource(Exception):
    """Raised when attempting to create a resource that already exists."""
    pass

class UserNotExists(Exception):
    """Raised when user does not exists"""
    pass

class ServerError(Exception):
    """Generic server-side error for unexpected conditions."""
    pass


class RequestTimeout(Exception):
    """Raised when a request takes too long to process."""
    pass


class UnauthorizedAccess(Exception):
    """Raised when user is not authorized to perform the action."""
    pass


class ServiceUnavailable(Exception):
    """Raised when a required external service is unavailable."""
    pass


class InvalidInput(Exception):
    """Raised when the provided input data is invalid or malformed."""
    pass
