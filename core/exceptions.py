"""
Custom exceptions for Shopify API interactions
"""
from typing import Optional, Dict, Any, List


class ShopifyError(Exception):
    """Base exception for all Shopify-related errors"""
    
    def __init__(self, message: str, details: Optional[Dict[str, Any]] = None):
        self.message = message
        self.details = details or {}
        super().__init__(self.message)
    
    def __str__(self):
        if self.details:
            return f"{self.message} - Details: {self.details}"
        return self.message


class ShopifyAPIError(ShopifyError):
    """Generic Shopify API error"""
    pass


class ShopifyAuthenticationError(ShopifyError):
    """Authentication or authorization failed"""
    
    def __init__(self, message: str = "Authentication failed", details: Optional[Dict[str, Any]] = None):
        super().__init__(message, details)


class ShopifyRateLimitError(ShopifyError):
    """Rate limit exceeded"""
    
    def __init__(
        self, 
        message: str = "Rate limit exceeded",
        retry_after: Optional[int] = None,
        details: Optional[Dict[str, Any]] = None
    ):
        self.retry_after = retry_after
        super().__init__(message, details)


class ShopifyValidationError(ShopifyError):
    """Validation error from Shopify API"""
    
    def __init__(
        self,
        message: str = "Validation error",
        user_errors: Optional[List[Dict[str, Any]]] = None,
        details: Optional[Dict[str, Any]] = None
    ):
        self.user_errors = user_errors or []
        super().__init__(message, details)
    
    def __str__(self):
        if self.user_errors:
            errors_str = ", ".join([
                f"{err.get('field', 'unknown')}: {err.get('message', 'unknown error')}"
                for err in self.user_errors
            ])
            return f"{self.message} - Errors: {errors_str}"
        return super().__str__()


class ShopifyNotFoundError(ShopifyError):
    """Resource not found"""
    
    def __init__(
        self,
        resource_type: str = "Resource",
        resource_id: Optional[str] = None,
        details: Optional[Dict[str, Any]] = None
    ):
        message = f"{resource_type} not found"
        if resource_id:
            message += f" (ID: {resource_id})"
        super().__init__(message, details)


class ShopifyNetworkError(ShopifyError):
    """Network-related error (timeout, connection error, etc.)"""
    
    def __init__(self, message: str = "Network error occurred", details: Optional[Dict[str, Any]] = None):
        super().__init__(message, details)


class ShopifyTimeoutError(ShopifyNetworkError):
    """Request timeout"""
    
    def __init__(self, message: str = "Request timeout", timeout_seconds: Optional[float] = None):
        details = {"timeout_seconds": timeout_seconds} if timeout_seconds else None
        super().__init__(message, details)


class ShopifyGraphQLError(ShopifyError):
    """GraphQL-specific error from Shopify"""
    
    def __init__(
        self,
        message: str = "GraphQL error",
        graphql_errors: Optional[List[Dict[str, Any]]] = None,
        details: Optional[Dict[str, Any]] = None
    ):
        self.graphql_errors = graphql_errors or []
        super().__init__(message, details)
    
    def __str__(self):
        if self.graphql_errors:
            errors_str = ", ".join([
                err.get('message', 'unknown error') for err in self.graphql_errors
            ])
            return f"{self.message} - GraphQL Errors: {errors_str}"
        return super().__str__()


class ShopifyConfigurationError(ShopifyError):
    """Configuration error (missing credentials, invalid settings, etc.)"""
    
    def __init__(self, message: str = "Configuration error", details: Optional[Dict[str, Any]] = None):
        super().__init__(message, details)


class ShopifyPermissionError(ShopifyError):
    """Insufficient permissions for the requested operation"""
    
    def __init__(
        self,
        message: str = "Insufficient permissions",
        required_scopes: Optional[List[str]] = None,
        details: Optional[Dict[str, Any]] = None
    ):
        self.required_scopes = required_scopes or []
        if required_scopes:
            details = details or {}
            details["required_scopes"] = required_scopes
        super().__init__(message, details)


class ShopifySessionError(ShopifyError):
    """Session management error (OAuth, session storage, etc.)"""
    
    def __init__(self, message: str = "Session error", details: Optional[Dict[str, Any]] = None):
        super().__init__(message, details)


class ShopifyPaginationError(ShopifyError):
    """Pagination-related error (invalid cursor, limit exceeded, etc.)"""
    
    def __init__(self, message: str = "Pagination error", details: Optional[Dict[str, Any]] = None):
        super().__init__(message, details)


class ShopifyResourceError(ShopifyError):
    """Error related to Admin API resources (Product, Order, Customer, Collection)"""
    
    def __init__(
        self,
        resource_type: str = "Resource",
        message: str = "Resource error",
        details: Optional[Dict[str, Any]] = None
    ):
        self.resource_type = resource_type
        if not message.startswith(resource_type):
            message = f"{resource_type}: {message}"
        super().__init__(message, details)
