# Shopify Custom Exceptions Guide

This document explains the custom exception hierarchy and how to handle errors in the Shopify GraphQL service.

## Exception Hierarchy

```
ShopifyError (base exception)
├── ShopifyAPIError (generic API error)
├── ShopifyAuthenticationError (401/403 errors)
├── ShopifyRateLimitError (429 errors)
├── ShopifyValidationError (validation/user errors)
├── ShopifyNotFoundError (404 errors)
├── ShopifyNetworkError (network issues)
│   └── ShopifyTimeoutError (timeout errors)
├── ShopifyGraphQLError (GraphQL-specific errors)
├── ShopifyConfigurationError (missing/invalid config)
└── ShopifyPermissionError (insufficient permissions)
```

## Exception Details

### ShopifyError (Base)
Base exception for all Shopify-related errors.

**Attributes:**
- `message`: Error message
- `details`: Optional dictionary with additional error details

**Example:**
```python
try:
    # Some operation
    pass
except ShopifyError as e:
    print(f"Error: {e.message}")
    print(f"Details: {e.details}")
```

### ShopifyAuthenticationError
Raised when authentication fails (401/403 HTTP status codes).

**When it's raised:**
- Invalid access token
- Expired credentials
- Insufficient permissions for authentication

**Example:**
```python
try:
    response = await client.get_products()
except ShopifyAuthenticationError as e:
    logger.error(f"Authentication failed: {e.message}")
    # Refresh credentials or notify admin
```

### ShopifyRateLimitError
Raised when the Shopify API rate limit is exceeded (429 HTTP status code).

**Attributes:**
- `retry_after`: Number of seconds to wait before retrying (if provided by Shopify)

**Example:**
```python
import asyncio

try:
    response = await client.get_products()
except ShopifyRateLimitError as e:
    if e.retry_after:
        logger.warning(f"Rate limited. Retrying after {e.retry_after} seconds")
        await asyncio.sleep(e.retry_after)
        # Retry the request
    else:
        logger.warning("Rate limited. Please try again later")
```

### ShopifyValidationError
Raised when Shopify returns validation errors (userErrors in GraphQL mutations).

**Attributes:**
- `user_errors`: List of validation errors from Shopify

**Example:**
```python
try:
    customer = await client.create_customer(customer_input)
except ShopifyValidationError as e:
    logger.error(f"Validation failed: {e}")
    for error in e.user_errors:
        print(f"Field: {error.get('field')}")
        print(f"Message: {error.get('message')}")
```

### ShopifyGraphQLError
Raised when Shopify returns GraphQL errors in the response.

**Attributes:**
- `graphql_errors`: List of GraphQL error objects

**Example:**
```python
try:
    products = await client.get_products()
except ShopifyGraphQLError as e:
    logger.error(f"GraphQL error: {e}")
    for error in e.graphql_errors:
        print(f"GraphQL Error: {error.get('message')}")
```

### ShopifyNetworkError
Raised for network-related issues (connection errors, DNS failures, etc.).

**Example:**
```python
try:
    response = await client.get_products()
except ShopifyNetworkError as e:
    logger.error(f"Network error: {e.message}")
    # Retry with exponential backoff
```

### ShopifyTimeoutError
Raised when a request times out.

**Attributes:**
- `timeout_seconds`: The timeout value that was exceeded

**Example:**
```python
try:
    response = await client.get_products()
except ShopifyTimeoutError as e:
    logger.error(f"Request timed out after {e.timeout_seconds} seconds")
    # Increase timeout or optimize query
```

### ShopifyConfigurationError
Raised when the application configuration is invalid or incomplete.

**Example:**
```python
try:
    settings.validate()
except ShopifyConfigurationError as e:
    logger.error(f"Configuration error: {e.message}")
    print(f"Missing: {e.details.get('missing_field')}")
```

### ShopifyNotFoundError
Raised when a requested resource is not found (404).

**Attributes:**
- `resource_type`: Type of resource (e.g., "Product", "Customer")
- `resource_id`: ID of the resource (if applicable)

**Example:**
```python
try:
    product = await client.get_product_by_id("12345")
except ShopifyNotFoundError as e:
    logger.warning(f"Resource not found: {e.message}")
```

### ShopifyPermissionError
Raised when the API credentials lack necessary permissions.

**Attributes:**
- `required_scopes`: List of required OAuth scopes

**Example:**
```python
try:
    order = await client.create_order(order_data)
except ShopifyPermissionError as e:
    logger.error(f"Permission denied: {e.message}")
    print(f"Required scopes: {e.required_scopes}")
```

## Error Handling Best Practices

### 1. Specific Exception First
Always catch specific exceptions before generic ones:

```python
try:
    products = await client.get_products()
except ShopifyAuthenticationError as e:
    # Handle authentication issues
    logger.error(f"Auth error: {e}")
except ShopifyRateLimitError as e:
    # Handle rate limiting
    await asyncio.sleep(e.retry_after or 60)
except ShopifyGraphQLError as e:
    # Handle GraphQL errors
    logger.error(f"GraphQL error: {e}")
except ShopifyError as e:
    # Handle any other Shopify error
    logger.error(f"Shopify error: {e}")
except Exception as e:
    # Handle unexpected errors
    logger.error(f"Unexpected error: {e}", exc_info=True)
```

### 2. Logging with Context
Include error details in logs:

```python
try:
    customer = await client.create_customer(data)
except ShopifyValidationError as e:
    logger.error(
        f"Validation failed for customer",
        extra={
            "errors": e.user_errors,
            "input_data": data
        }
    )
```

### 3. User-Friendly Messages
Convert technical errors to user-friendly messages in GraphQL resolvers:

```python
@strawberry.field
async def products(self) -> ProductsResponseType:
    try:
        return await service.get_products()
    except ShopifyAuthenticationError:
        raise Exception("Authentication failed. Please check your credentials.")
    except ShopifyRateLimitError:
        raise Exception("Too many requests. Please try again later.")
    except ShopifyError as e:
        raise Exception(f"An error occurred: {e.message}")
```

### 4. Retry Logic
Implement retry logic for transient errors:

```python
import asyncio
from tenacity import retry, stop_after_attempt, wait_exponential

@retry(
    stop=stop_after_attempt(3),
    wait=wait_exponential(multiplier=1, min=4, max=10)
)
async def fetch_products_with_retry():
    try:
        return await client.get_products()
    except ShopifyRateLimitError as e:
        if e.retry_after:
            await asyncio.sleep(e.retry_after)
        raise
    except ShopifyTimeoutError:
        # Retry on timeout
        raise
    except ShopifyNetworkError:
        # Retry on network error
        raise
```

## HTTP Status Code Mapping

| HTTP Status | Exception |
|-------------|-----------|
| 401 | `ShopifyAuthenticationError` |
| 403 | `ShopifyAuthenticationError` |
| 404 | `ShopifyNotFoundError` or `ShopifyAPIError` |
| 429 | `ShopifyRateLimitError` |
| 5xx | `ShopifyAPIError` |
| Timeout | `ShopifyTimeoutError` |
| Network | `ShopifyNetworkError` |

## Testing with Exceptions

```python
import pytest
from exceptions import ShopifyValidationError

@pytest.mark.asyncio
async def test_create_customer_validation_error():
    service = ShopifyService()
    invalid_input = CustomerInput(email="invalid-email")
    
    with pytest.raises(ShopifyValidationError) as exc_info:
        await service.create_customer(invalid_input)
    
    assert "validation" in str(exc_info.value).lower()
    assert len(exc_info.value.user_errors) > 0
```

## Monitoring and Alerts

Set up monitoring for specific exception types:

```python
from prometheus_client import Counter

shopify_errors = Counter(
    'shopify_errors_total',
    'Total Shopify errors',
    ['error_type']
)

try:
    await client.get_products()
except ShopifyAuthenticationError as e:
    shopify_errors.labels(error_type='authentication').inc()
    # Alert admin
except ShopifyRateLimitError as e:
    shopify_errors.labels(error_type='rate_limit').inc()
    # Log for analysis
```

