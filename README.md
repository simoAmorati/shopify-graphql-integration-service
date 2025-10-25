# Shopify GraphQL Service (v2.0)

A FastAPI service with Strawberry GraphQL that integrates with Shopify's official Python Admin API client (`shopify-api`).

## ✨ Features

- **Official ShopifyAPI Integration**: Uses the maintained Shopify Python Admin API package
- **FastAPI** with **Strawberry GraphQL** integration
- **Pydantic** models for data validation
- **Environment variable** configuration with `.env` support
- **Comprehensive logging** setup
- **Mock API** for development and testing (no credentials needed)
- **Real Shopify API** integration with both Custom App and Private App authentication
- **Type-safe** Python code with proper typing
- **Session Management** with memory and file-based persistence
- **Admin API Resources**: Products, Customers, Orders, Collections
- **GraphQL Client**: Built-in support via `shopify.GraphQL().execute()`
- **Pagination**: Both REST and GraphQL cursor-based pagination support

## 📦 What's New in v2.0

✅ **Official ShopifyAPI Package** - Replaced custom HTTP client
✅ **Modern Authentication** - Custom App tokens (recommended) and Private App credentials (legacy)
✅ **Session Management** - Automatic session persistence
✅ **Admin API Resources** - Direct access to Shopify Admin resources
✅ **Built-in GraphQL Client** - Use official ShopifyAPI GraphQL client
✅ **Enhanced Error Handling** - ShopifyAPI-specific exception types
✅ **Updated API Version** - Now using 2024-01 (latest stable)

## 🚀 Quick Start

### Option 1: Development with Mock Data (No Credentials)

```bash
pip install -r requirements.txt
echo "USE_MOCK_API=true" > .env
python main.py
```

Visit `http://localhost:8000/graphql` to test!

### Option 2: Real Shopify API

1. **Create a Custom App** in your Shopify admin:
   - Settings → Apps and integrations → Develop apps
   - Create app, select scopes, get access token

2. **Configure .env**:
   ```env
   USE_MOCK_API=false
   SHOPIFY_SHOP_DOMAIN=your-store.myshopify.com
   SHOPIFY_AUTH_MODE=custom_app
   SHOPIFY_ACCESS_TOKEN=shpat_xxxxxxxxxxxxx
   SHOPIFY_API_VERSION=2024-01
   ```

3. **Run**:
   ```bash
   pip install -r requirements.txt
   python main.py
   ```

## 📚 Documentation

- **[Quick Start Guide](docs/QUICK_START.md)** - Setup and configuration instructions
- **[ShopifyAPI Migration Guide](docs/SHOPIFY_API_MIGRATION.md)** - Detailed migration from custom client
- **[Implementation Details](docs/SHOPIFY_API_IMPLEMENTATION.md)** - Architecture and code patterns
- **[Exceptions Guide](docs/EXCEPTIONS_GUIDE.md)** - Error handling and best practices
- **[Implementation Summary](docs/IMPLEMENTATION_SUMMARY.md)** - Complete overview of changes

## 🏗️ Project Structure

```
fastApi-strawberry/
├── api/                              # GraphQL layer
│   ├── graphql_schema.py            # Strawberry type definitions
│   ├── graphql_resolvers.py         # Query/mutation resolvers
│   └── graphql_fragments.py         # GraphQL fragments
│
├── core/                            # Core functionality
│   ├── config.py                    # Configuration management
│   ├── exceptions.py                # Custom exceptions (10+ types)
│   └── logging_config.py            # Logging setup
│
├── models/                          # Data models
│   └── schema.py                    # Pydantic schemas
│
├── shopify/                         # Shopify integration
│   ├── shopify_client.py           # ShopifyAPI wrapper with session management
│   ├── shopify_service.py          # Service abstraction layer
│   └── shopify_mock.py             # Mock data for development
│
├── docs/                            # Comprehensive documentation
│   ├── QUICK_START.md
│   ├── SHOPIFY_API_MIGRATION.md
│   ├── SHOPIFY_API_IMPLEMENTATION.md
│   ├── IMPLEMENTATION_SUMMARY.md
│   └── EXCEPTIONS_GUIDE.md
│
├── main.py                          # FastAPI entry point
├── requirements.txt                 # Dependencies
└── README.md                        # This file
```

## 🔐 Authentication

### Custom App (Recommended)
```env
SHOPIFY_AUTH_MODE=custom_app
SHOPIFY_ACCESS_TOKEN=shpat_xxxxxxxxxxxxx
```

### Private App (Legacy)
```env
SHOPIFY_AUTH_MODE=private_app
SHOPIFY_API_KEY=your-key
SHOPIFY_API_SECRET=your-secret
```

## 💾 Session Management

### Memory Storage (Development)
```env
SESSION_STORAGE_TYPE=memory
```

### File Storage (Production)
```env
SESSION_STORAGE_TYPE=file
SESSION_STORAGE_PATH=/var/sessions
```

## 📊 Admin API Resources

The client supports all major Shopify resources:

```python
# Products
response = await client.get_products(first=10)

# Customers
response = await client.get_customers(first=10)
customer = await client.create_customer(CustomerInput(...))

# Orders
response = await client.get_orders(first=10)

# Collections
response = await client.get_collections(first=10)
```

## 🔄 GraphQL Queries

### Query Products
```graphql
query {
  products(first: 5) {
    products {
      id
      title
      handle
      description
      vendor
      images {
        url
        altText
      }
      variants {
        title
        price { amount currencyCode }
        sku
      }
    }
    pageInfo {
      hasNextPage
      endCursor
    }
  }
}
```

### Create Customer
```graphql
mutation {
  addCustomer(newCustomer: {
    email: "customer@example.com"
    firstName: "John"
    lastName: "Doe"
  }) {
    id
    email
    createdAt
  }
}
```

## 📋 Configuration

### Environment Variables

| Variable | Required | Default | Description |
|----------|----------|---------|-------------|
| `USE_MOCK_API` | No | true | Use mock data or real API |
| `SHOPIFY_SHOP_DOMAIN` | Yes* | - | Your Shopify store domain |
| `SHOPIFY_AUTH_MODE` | No | custom_app | Authentication mode |
| `SHOPIFY_ACCESS_TOKEN` | Yes* | - | Custom app access token |
| `SHOPIFY_API_KEY` | Yes* | - | Private app API key |
| `SHOPIFY_API_SECRET` | Yes* | - | Private app secret |
| `SHOPIFY_API_VERSION` | No | 2024-01 | Shopify API version |
| `SESSION_STORAGE_TYPE` | No | memory | Session storage type |
| `SESSION_STORAGE_PATH` | No | ./sessions | File storage path |
| `LOG_LEVEL` | No | INFO | Logging level |
| `HOST` | No | 0.0.0.0 | Server host |
| `PORT` | No | 8000 | Server port |

*Required only when `USE_MOCK_API=false`

## 🧪 Testing

### GraphQL Playground
Open `http://localhost:8000/graphql` in your browser

### REST Endpoints
- `GET /` - Service information
- `GET /health` - Health check
- `GET /config` - Current configuration (without sensitive data)

## 🚀 Deployment

### Development
```bash
USE_MOCK_API=true python main.py
```

### Production
```bash
USE_MOCK_API=false
SESSION_STORAGE_TYPE=file
SESSION_STORAGE_PATH=/var/sessions
python main.py
```

Or with uvicorn:
```bash
uvicorn main:app --host 0.0.0.0 --port 8000
```

## ⚙️ Key Components

### ShopifyClient
Wrapper around the official ShopifyAPI package with:
- Automatic authentication (custom or private app)
- Session management
- GraphQL query execution
- Admin API resource access
- Error handling and logging

### SessionStorage
Handles session persistence:
- In-memory storage (development)
- File-based storage (production)
- Automatic session retrieval

### Custom Exceptions
Specific exception types for better error handling:
- `ShopifyAuthenticationError`
- `ShopifyResourceError`
- `ShopifyGraphQLError`
- `ShopifySessionError`
- `ShopifyPaginationError`
- And 5+ more

## 📊 Pagination

### GraphQL (Cursor-based - Recommended)
```graphql
query {
  products(first: 10, after: "cursor") {
    products { id title }
    pageInfo {
      hasNextPage
      endCursor
    }
  }
}
```

### REST API (Limit-based)
```python
products = shopify.Product.find(limit=25)  # Max 250
```

## 🔄 Migration from v1.0

**Old (v1.0):**
```python
client = ShopifyClient(
    shop_domain="store.myshopify.com",
    client_id="id",
    secret_key="secret"
)
```

**New (v2.0):**
```python
client = ShopifyClient(
    shop_domain="store.myshopify.com",
    auth_mode="custom_app",
    access_token="token"
)
```

## 📦 Dependencies

- `fastapi` - Web framework
- `strawberry-graphql` - GraphQL schema definition
- `pydantic` - Data validation
- `uvicorn` - ASGI server
- `shopify-api` - Official Shopify Admin API client
- `python-dotenv` - Environment variable management

## 🐛 Troubleshooting

**"Connection refused"**
- Ensure server is running: `python main.py`

**"Authentication failed"**
- Check token is valid and not expired
- Verify shop domain format (no https://)
- Ensure app has required scopes

**"No data returned"**
- Try with mock API first: `USE_MOCK_API=true`
- Check your store has data
- Verify query syntax

See [docs/QUICK_START.md](docs/QUICK_START.md) for more troubleshooting

## 📚 Resources

- [Shopify Python API](https://github.com/Shopify/shopify_python_api)
- [Admin REST API](https://shopify.dev/api/admin-rest)
- [Admin GraphQL API](https://shopify.dev/api/admin-graphql)
- [FastAPI Docs](https://fastapi.tiangolo.com/)
- [Strawberry GraphQL](https://strawberry.rocks/)

## 📝 Version

**v2.0.0** - Official ShopifyAPI Integration
- Migrated to official Shopify Python Admin API package
- Added session management
- Enhanced authentication support
- Updated to API version 2024-01

## 📄 License

See LICENSE file

## 🤝 Contributing

Contributions welcome! Please follow the project structure and add tests for new features.

## 📞 Support

For issues, questions, or feedback:
1. Check the [documentation](docs/)
2. Review [GraphQL API Playground](http://localhost:8000/graphql) while running
3. Consult [Shopify API Docs](https://shopify.dev/api)
