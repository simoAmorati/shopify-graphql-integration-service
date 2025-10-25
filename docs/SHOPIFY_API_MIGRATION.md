# ShopifyAPI Migration Guide

This document explains the migration to use the official **shopify-api** Python package (maintained by Shopify).

## Overview

The project has been updated to use the official Shopify Python Admin API client instead of custom HTTP requests. This provides:

- ✅ Official, maintained SDK from Shopify
- ✅ Built-in session management
- ✅ Support for both Custom App and Private App authentication
- ✅ GraphQL client support via `shopify.GraphQL()`
- ✅ Admin REST API resource classes (Product, Order, Customer, Collection)
- ✅ Automatic pagination handling
- ✅ Better error handling and retry logic

## Installation

Add to `requirements.txt`:
```
shopify-api==13.1.0
aiofiles==23.2.1
```

Install with:
```bash
pip install -r requirements.txt
```

## Configuration

### Environment Variables

Create a `.env` file with the following:

#### For Custom App Authentication (Recommended)
```env
SHOPIFY_SHOP_DOMAIN=your-shop.myshopify.com
SHOPIFY_AUTH_MODE=custom_app
SHOPIFY_ACCESS_TOKEN=your-custom-app-access-token
SHOPIFY_API_VERSION=2024-01
USE_MOCK_API=false
LOG_LEVEL=INFO
SESSION_STORAGE_TYPE=memory
```

#### For Private App Authentication (Legacy)
```env
SHOPIFY_SHOP_DOMAIN=your-shop.myshopify.com
SHOPIFY_AUTH_MODE=private_app
SHOPIFY_API_KEY=your-private-app-api-key
SHOPIFY_API_SECRET=your-private-app-secret
SHOPIFY_API_VERSION=2024-01
USE_MOCK_API=false
LOG_LEVEL=INFO
SESSION_STORAGE_TYPE=memory
```

### Configuration in `core/config.py`

The configuration now supports:

| Setting | Type | Default | Description |
|---------|------|---------|-------------|
| `SHOPIFY_SHOP_DOMAIN` | str | "" | Your Shopify shop domain |
| `SHOPIFY_AUTH_MODE` | str | "custom_app" | Authentication mode: "custom_app" or "private_app" |
| `SHOPIFY_ACCESS_TOKEN` | str | "" | Access token for custom app |
| `SHOPIFY_API_KEY` | str | "" | API key for private app |
| `SHOPIFY_API_SECRET` | str | "" | API secret for private app |
| `SHOPIFY_API_VERSION` | str | "2024-01" | Shopify Admin API version |
| `SESSION_STORAGE_TYPE` | str | "memory" | Session storage: "memory" or "file" |
| `SESSION_STORAGE_PATH` | str | "./sessions" | Path for file-based session storage |

## Architecture

### Session Management (`SessionStorage`)

The `SessionStorage` class in `shopify/shopify_client.py` handles session persistence:

```python
from shopify.shopify_client import SessionStorage
from shopify import Session

storage = SessionStorage(storage_type="file", storage_path="./sessions")
session = Session(shop="myshop.myshopify.com", access_token="token123")
storage.store_session(session)
loaded_session = storage.load_session(session.id)
```

**Storage Types:**
- **memory**: Sessions stored in-memory (default, suitable for single-process)
- **file**: Sessions persisted to JSON files (suitable for multi-process)

### Client Initialization

The `ShopifyClient` class automatically handles authentication and session management:

```python
from shopify.shopify_client import ShopifyClient

# Custom App Authentication
client = ShopifyClient(
    shop_domain="myshop.myshopify.com",
    api_version="2024-01",
    auth_mode="custom_app",
    access_token="your-token"
)

# Private App Authentication
client = ShopifyClient(
    shop_domain="myshop.myshopify.com",
    api_version="2024-01",
    auth_mode="private_app",
    api_key="key",
    api_secret="secret"
)
```

## Using the ShopifyAPI Client

### Admin API Resources

The client uses official Shopify resource classes for Admin API operations:

#### Products
```python
import shopify

# List products
products = await client.get_products(first=10)

# Direct Admin API access
shopify.Product.find(limit=10)
```

#### Customers
```python
# List customers
customers = await client.get_customers(first=10)

# Create customer
customer = shopify.Customer()
customer.email = "test@example.com"
customer.first_name = "John"
customer.save()
```

#### Orders
```python
# List orders
orders = await client.get_orders(first=10, status="any")

# Direct Admin API access
shopify.Order.find(limit=10, status="any")
```

#### Collections
```python
# List collections
collections = await client.get_collections(first=10)

# Direct Admin API access
shopify.Collection.find(limit=10)
```

### GraphQL Queries

Execute GraphQL queries using the built-in GraphQL client:

```python
# Using the client
query = """
    query getProducts($first: Int!) {
        products(first: $first) {
            edges {
                node {
                    id
                    title
                    handle
                }
            }
        }
    }
"""

result = await client.execute_graphql_query(
    query=query,
    variables={"first": 10},
    operation_name="getProducts"
)
```

Or directly:
```python
import shopify

client = shopify.GraphQL()
result = client.execute(query=query, variables=variables)
```

## Pagination

### REST API Pagination

The `shopify-api` package handles REST API pagination automatically:

```python
# Limit parameter controls page size
products = shopify.Product.find(limit=25)  # Max 250

# Pagination info is calculated based on returned results
if len(products) >= 25:
    # There are more results available
    pass
```

### GraphQL Pagination

GraphQL endpoints support cursor-based pagination:

```python
query = """
    query getProducts($first: Int!, $after: String) {
        products(first: $first, after: $after) {
            edges {
                cursor
                node {
                    id
                    title
                }
            }
            pageInfo {
                hasNextPage
                hasPreviousPage
                startCursor
                endCursor
            }
        }
    }
"""

# First page
result = client.execute(query=query, variables={"first": 10})

# Next page using cursor
next_cursor = result["data"]["products"]["pageInfo"]["endCursor"]
result = client.execute(query=query, variables={"first": 10, "after": next_cursor})
```

## Error Handling

New exception types have been added for ShopifyAPI-specific errors:

- `ShopifySessionError`: Session management errors (OAuth, storage, etc.)
- `ShopifyPaginationError`: Pagination-related errors
- `ShopifyResourceError`: Admin API resource errors (Product, Order, Customer, Collection)

Example:
```python
from core.exceptions import ShopifySessionError, ShopifyResourceError

try:
    products = await client.get_products()
except ShopifyResourceError as e:
    logger.error(f"Failed to fetch products: {e.message}")
    print(f"Resource type: {e.resource_type}")
except ShopifySessionError as e:
    logger.error(f"Session error: {e.message}")
```

## API Versions

The ShopifyAPI client supports all Shopify Admin API versions. Update `SHOPIFY_API_VERSION` to use a specific version:

- `2024-01` (latest stable)
- `2023-10`
- `2023-07`
- etc.

**Note:** Some query/mutation features may vary by API version. Check [Shopify API documentation](https://shopify.dev/api/admin-rest) for details.

## Migration from Custom HTTP Client

### Before (Custom HTTP)
```python
from shopify_client import ShopifyClient

client = ShopifyClient(
    shop_domain="myshop.myshopify.com",
    client_id="id",
    secret_key="secret",
    api_version="2023-10"
)

# Manual GraphQL request
response = await client._make_request(GET_PRODUCTS_QUERY, variables)
```

### After (ShopifyAPI)
```python
from shopify_client import ShopifyClient

client = ShopifyClient(
    shop_domain="myshop.myshopify.com",
    auth_mode="custom_app",
    access_token="token",
    api_version="2024-01"
)

# Direct Admin API
products = await client.get_products(first=10)

# Or GraphQL
result = await client.execute_graphql_query(query, variables)
```

## Testing with Mock API

Keep `USE_MOCK_API=true` in `.env` for development and testing without needing real Shopify credentials:

```env
USE_MOCK_API=true
LOG_LEVEL=DEBUG
```

The mock service will automatically be used instead of the real ShopifyAPI client.

## Production Checklist

- [ ] Use a proper Secret Manager (AWS Secrets Manager, HashiCorp Vault, etc.) for credentials
- [ ] Use `SESSION_STORAGE_TYPE=file` or implement database-backed storage for multi-process deployments
- [ ] Set appropriate API rate limits
- [ ] Enable comprehensive logging
- [ ] Test error handling for rate limit (429) responses
- [ ] Implement retry logic for transient failures
- [ ] Monitor API quota usage
- [ ] Use the latest stable `SHOPIFY_API_VERSION`
- [ ] Set up proper CORS headers for production
- [ ] Validate all GraphQL queries against the API version being used

## Resources

- [Shopify Python API Documentation](https://github.com/Shopify/shopify_python_api)
- [Shopify Admin API Reference](https://shopify.dev/api/admin-rest)
- [Shopify GraphQL API Reference](https://shopify.dev/api/admin-graphql)
- [OAuth and Access Scopes](https://shopify.dev/api/admin-rest/2024-01#resources)

## Troubleshooting

### Authentication Errors

```
ShopifyAuthenticationError: Failed to initialize Shopify client
```

Check:
- `SHOPIFY_SHOP_DOMAIN` is correct (without https://)
- `SHOPIFY_ACCESS_TOKEN` is valid and has not expired
- For private apps: `SHOPIFY_API_KEY` and `SHOPIFY_API_SECRET` are correct
- API credentials have required scopes

### Rate Limit Errors

```
ShopifyRateLimitError: Rate limit exceeded
```

The API is rate-limited. Implement exponential backoff:
```python
import asyncio
from core.exceptions import ShopifyRateLimitError

async def fetch_with_retry(client, max_retries=3):
    for attempt in range(max_retries):
        try:
            return await client.get_products()
        except ShopifyRateLimitError as e:
            if e.retry_after:
                await asyncio.sleep(e.retry_after)
            else:
                await asyncio.sleep(2 ** attempt)
```

### Pagination Issues

```
ShopifyPaginationError: Invalid cursor
```

Ensure:
- Cursor values are not URL-encoded twice
- The cursor hasn't expired (cursors expire after 30 days)
- Using the correct GraphQL field names for your API version
