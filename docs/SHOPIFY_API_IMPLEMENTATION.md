# ShopifyAPI Implementation Guide

## Summary of Changes

This document provides a detailed overview of the implementation of the official **shopify-api** Python client into the FastAPI + Strawberry GraphQL project.

## What Changed

### 1. Dependencies (`requirements.txt`)

**Added:**
- `shopify-api==13.1.0` - Official Shopify Python Admin API client
- `aiofiles==23.2.1` - Async file operations for session storage

### 2. Configuration (`core/config.py`)

**New Settings:**
| Variable | Type | Purpose |
|----------|------|---------|
| `SHOPIFY_AUTH_MODE` | str | "custom_app" or "private_app" |
| `SHOPIFY_ACCESS_TOKEN` | str | Token for custom app authentication |
| `SHOPIFY_API_KEY` | str | Key for private app authentication |
| `SHOPIFY_API_SECRET` | str | Secret for private app authentication |
| `SESSION_STORAGE_TYPE` | str | "memory" or "file" |
| `SESSION_STORAGE_PATH` | str | Path for file-based session storage |

**Removed:**
- `SHOPIFY_CLIENT_ID` (replaced by auth_mode-based params)
- `SHOPIFY_SECRET_KEY` (replaced by auth_mode-based params)

**Updated:**
- `SHOPIFY_API_VERSION` now defaults to "2024-01"
- `API_VERSION` bumped to 2.0.0

### 3. Exception Handling (`core/exceptions.py`)

**New Exception Types:**

```python
class ShopifySessionError(ShopifyError)
    # Session management, OAuth, session storage errors
    
class ShopifyPaginationError(ShopifyError)
    # Invalid cursors, limit exceeded, pagination issues
    
class ShopifyResourceError(ShopifyError)
    # Admin API resource errors (Product, Order, Customer, Collection)
```

### 4. Client Implementation (`shopify/shopify_client.py`)

Complete rewrite using the official ShopifyAPI package:

#### Session Management
```python
class SessionStorage:
    """Handles session persistence"""
    - store_session(session): Store session to memory or file
    - load_session(session_id): Retrieve stored session
    - delete_session(session_id): Remove session
```

#### ShopifyClient Class
```python
class ShopifyClient:
    """Wrapper around official ShopifyAPI client"""
    
    # Authentication Support
    - Supports both custom_app and private_app modes
    - Automatic session creation and storage
    
    # Admin API Methods (async)
    - get_products(first, after)
    - get_customers(first, after)
    - get_orders(first, after)
    - create_customer(customer_input)
    - get_collections(first, after)
    
    # GraphQL Support
    - execute_graphql_query(query, variables, operation_name)
```

#### Data Transformation Functions
```python
parse_money(data) -> Money
parse_image(data) -> Image
parse_variant(data) -> ProductVariant
parse_datetime(str) -> datetime
parse_address(data) -> Address
parse_line_item(data) -> LineItem
```

### 5. Service Layer (`shopify/shopify_service.py`)

**Updated to:**
- Accept new auth mode parameters
- Pass session storage configuration to client
- Maintain backward compatibility with GraphQL resolvers

## Architecture

### Request Flow

```
GraphQL Query/Mutation
    ↓
Strawberry Resolver (api/graphql_resolvers.py)
    ↓
ShopifyService (shopify/shopify_service.py)
    ↓
ShopifyClient (shopify/shopify_client.py)
    ├→ SessionStorage (session mgmt)
    ├→ shopify.Product/Customer/Order (Admin API)
    └→ shopify.GraphQL() (GraphQL client)
    ↓
Shopify Admin API
```

### Session Management Flow

```
ShopifyClient.__init__()
    ↓
Create Session object
    ↓
SessionStorage.store_session()
    ├→ [memory] Store in self.sessions dict
    └→ [file] Write to ./sessions/{id}.json
    
Later...
SessionStorage.load_session(id)
    ├→ [memory] Return from dict
    └→ [file] Read from JSON file
```

## Authentication Modes

### Custom App (Recommended)
```python
client = ShopifyClient(
    shop_domain="myshop.myshopify.com",
    auth_mode="custom_app",
    access_token="shpat_xxxxxxxxxxxxx"
)
```

**Advantages:**
- Simple token-based authentication
- No expiry (tokens persist until revoked)
- Perfect for app-to-shop integrations
- Supported by latest Shopify platforms

### Private App (Legacy)
```python
client = ShopifyClient(
    shop_domain="myshop.myshopify.com",
    auth_mode="private_app",
    api_key="key",
    api_secret="secret"
)
```

**Advantages:**
- Works with older Shopify setups
- HTTP Basic Auth (credentials in request)

## Admin API Resources

The client provides direct access to Shopify resource classes:

### Products
```python
# Using client wrapper
response = await client.get_products(first=10)
# Returns: ProductsResponse with Product objects

# Direct Admin API
import shopify
products = shopify.Product.find(limit=10)
for product in products:
    print(product.title, product.handle)
    for variant in product.variants:
        print(f"  - {variant.title}: ${variant.price}")
```

### Customers
```python
# Using client wrapper
response = await client.get_customers(first=10)
# Returns: CustomersResponse with Customer objects

# Direct Admin API
customers = shopify.Customer.find(limit=10)
customer = shopify.Customer()
customer.email = "new@example.com"
customer.first_name = "John"
if customer.save():
    print(f"Created customer {customer.id}")
else:
    print(f"Errors: {customer.errors}")
```

### Orders
```python
# Using client wrapper
response = await client.get_orders(first=10)
# Returns: OrdersResponse with Order objects

# Direct Admin API
orders = shopify.Order.find(limit=10, status="any")
for order in orders:
    print(f"Order #{order.order_number}")
    for item in order.line_items:
        print(f"  - {item.title} x{item.quantity}")
```

### Collections
```python
# Using client wrapper
response = await client.get_collections(first=10)
# Returns dict with collections list and page_info

# Direct Admin API
collections = shopify.Collection.find(limit=10)
for collection in collections:
    print(collection.title)
```

## GraphQL Operations

### Executing GraphQL Queries

```python
query = """
    query getProducts($first: Int!, $after: String) {
        products(first: $first, after: $after) {
            edges {
                node {
                    id
                    title
                    handle
                    vendor
                    images(first: 5) {
                        edges {
                            node {
                                url
                                altText
                            }
                        }
                    }
                }
            }
            pageInfo {
                hasNextPage
                endCursor
            }
        }
    }
"""

result = await client.execute_graphql_query(
    query=query,
    variables={"first": 10, "after": None},
    operation_name="getProducts"
)

products = result["products"]["edges"]
page_info = result["products"]["pageInfo"]
```

### GraphQL Response Handling

```python
def _handle_graphql_response(response, operation_name):
    # Checks for GraphQL errors
    if "errors" in response and response["errors"]:
        raise ShopifyGraphQLError(
            f"GraphQL error in {operation_name}",
            graphql_errors=response["errors"]
        )
    
    # Ensures data exists
    if "data" not in response or response["data"] is None:
        raise ShopifyAPIError(f"No data returned from {operation_name}")
    
    return response["data"]
```

## Pagination Implementation

### REST API Pagination (Admin API)

The `shopify-api` package uses offset-based pagination for REST endpoints:

```python
# Simple limit parameter
products = shopify.Product.find(limit=25)  # Default: 50, Max: 250

# To get more results, need to track and implement manual pagination
if len(products) >= 25:
    # More results available - need custom pagination logic
    pass
```

### GraphQL Pagination (Recommended)

GraphQL supports cursor-based pagination which is superior:

```python
query = """
    query listProducts($first: Int!, $after: String) {
        products(first: $first, after: $after) {
            edges {
                cursor
                node { id title }
            }
            pageInfo {
                hasNextPage
                endCursor
            }
        }
    }
"""

# First page
result = await client.execute_graphql_query(
    query, 
    {"first": 10}
)

# Check if more pages exist
if result["products"]["pageInfo"]["hasNextPage"]:
    # Fetch next page
    cursor = result["products"]["pageInfo"]["endCursor"]
    result = await client.execute_graphql_query(
        query,
        {"first": 10, "after": cursor}
    )
```

### Pagination in Resolvers

```python
@strawberry.field
async def products(
    self,
    first: int = 10,
    after: Optional[str] = None
) -> ProductsResponseType:
    # Validate page size
    if first > settings.MAX_PAGE_SIZE:
        first = settings.MAX_PAGE_SIZE
    
    response = await service.get_products(first=first, after=after)
    
    # Convert to GraphQL types
    products = [convert_product(p) for p in response.products]
    
    page_info = PageInfoType(
        has_next_page=response.page_info.get("hasNextPage", False),
        has_previous_page=response.page_info.get("hasPreviousPage", False),
        start_cursor=response.page_info.get("startCursor"),
        end_cursor=response.page_info.get("endCursor")
    )
    
    return ProductsResponseType(
        products=products,
        page_info=page_info
    )
```

## Error Handling Patterns

### Authentication Errors

```python
try:
    client = ShopifyClient(
        shop_domain=domain,
        auth_mode="custom_app",
        access_token=token
    )
except ShopifyAuthenticationError as e:
    logger.error(f"Auth failed: {e.message}")
    logger.debug(f"Details: {e.details}")
    # Handle: invalid credentials, expired token, etc.
```

### Resource Errors

```python
try:
    products = await client.get_products()
except ShopifyResourceError as e:
    logger.error(f"{e.resource_type} error: {e.message}")
    # Handle: connection issues, invalid resource, etc.
```

### GraphQL Errors

```python
try:
    result = await client.execute_graphql_query(query, variables)
except ShopifyGraphQLError as e:
    logger.error(f"GraphQL error: {e.message}")
    for error in e.graphql_errors:
        logger.error(f"  - {error.get('message')}")
```

### Session Errors

```python
try:
    storage.store_session(session)
except ShopifySessionError as e:
    logger.error(f"Session error: {e.message}")
    # Handle: storage failures, corrupted sessions, etc.
```

## Configuration Example

### For Development with Mock API

**.env**
```env
USE_MOCK_API=true
LOG_LEVEL=DEBUG
```

### For Development with Real Shopify

**.env**
```env
USE_MOCK_API=false
SHOPIFY_SHOP_DOMAIN=test-store.myshopify.com
SHOPIFY_AUTH_MODE=custom_app
SHOPIFY_ACCESS_TOKEN=shpat_xxxxx
SHOPIFY_API_VERSION=2024-01
LOG_LEVEL=DEBUG
SESSION_STORAGE_TYPE=memory
```

### For Production

**.env** (or use environment variables directly)
```env
USE_MOCK_API=false
SHOPIFY_SHOP_DOMAIN=actual-store.myshopify.com
SHOPIFY_AUTH_MODE=custom_app
SHOPIFY_ACCESS_TOKEN=${SHOPIFY_ACCESS_TOKEN}  # From secrets manager
SHOPIFY_API_VERSION=2024-01
LOG_LEVEL=INFO
SESSION_STORAGE_TYPE=file
SESSION_STORAGE_PATH=/var/sessions
```

## Key Improvements

### Over Previous Implementation

| Aspect | Before | After |
|--------|--------|-------|
| **Source** | Custom HTTP client | Official ShopifyAPI |
| **Auth** | Client ID/Secret (outdated) | Modern token-based auth |
| **Resources** | Manual GraphQL only | Admin API + GraphQL |
| **Maintenance** | Self-maintained | Shopify-maintained |
| **Session Mgmt** | Manual implementation | Built-in support |
| **Error Handling** | Custom error mapping | Official error types |
| **Pagination** | Manual cursor handling | Built-in support |
| **Rate Limiting** | Custom implementation | Built-in retries |

## Testing

### Unit Testing Services

```python
# tests/test_shopify_service.py
import pytest
from shopify.shopify_service import ShopifyService

@pytest.mark.asyncio
async def test_get_products_mock():
    service = ShopifyService()  # Uses mock by default
    response = await service.get_products(first=5)
    assert len(response.products) > 0
    assert all(isinstance(p.title, str) for p in response.products)

@pytest.mark.asyncio
async def test_create_customer_mock():
    service = ShopifyService()
    customer_input = CustomerInput(email="test@example.com")
    customer = await service.create_customer(customer_input)
    assert customer.email == "test@example.com"
```

### Integration Testing

```python
# Set USE_MOCK_API=false in test .env
# Requires real Shopify credentials

@pytest.mark.asyncio
async def test_get_products_real():
    service = ShopifyService()
    response = await service.get_products(first=5)
    # Validates real API response
```

## Migration Checklist

When migrating from the old implementation:

- [x] Added shopify-api to requirements
- [x] Updated configuration for new auth modes
- [x] Created SessionStorage for session management
- [x] Implemented ShopifyClient wrapper
- [x] Updated exception types
- [x] Modified service layer initialization
- [x] Tested Admin API endpoints
- [x] Tested GraphQL queries
- [x] Verified pagination works
- [x] Documentation created

## Troubleshooting

### "Import shopify failed"

```bash
pip install shopify-api==13.1.0
```

### "ShopifyAuthenticationError"

Check:
- Domain format: `shop.myshopify.com` (not `shop.myshopify.com/admin`)
- Token validity and scopes
- API version compatibility

### "No data returned"

Check:
- GraphQL query syntax
- Required fields specified
- Enough permissions for requested data

### Pagination "No next page found"

REST API pagination limitation. Use GraphQL for better cursor-based pagination.

### Session Storage Issues

For multi-process deployments:
```env
SESSION_STORAGE_TYPE=file
SESSION_STORAGE_PATH=/var/sessions
```

Or implement database-backed storage (database mode in SessionStorage)

## Next Steps

1. **Update environment variables** from `.env.example`
2. **Test with mock API** (`USE_MOCK_API=true`)
3. **Create Shopify app** and get access token
4. **Configure real credentials** in `.env`
5. **Test real API connection**
6. **Deploy to production**

## References

- [Shopify Python API Repo](https://github.com/Shopify/shopify_python_api)
- [Admin API Documentation](https://shopify.dev/api/admin-rest)
- [GraphQL API Reference](https://shopify.dev/api/admin-graphql)
- [Authentication Guide](https://shopify.dev/api/admin-rest/reference/general/apiapplication)
