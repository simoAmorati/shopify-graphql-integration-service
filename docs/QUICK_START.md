# Quick Start Guide - ShopifyAPI Integration

This guide will help you get the project running with the official Shopify Python Admin API client.

## Prerequisites

- Python 3.8+
- pip or poetry
- A Shopify store (for real API testing)

## 1. Installation

### Clone and Setup
```bash
# Navigate to project directory
cd fastApi-strawberry

# Create virtual environment (optional but recommended)
python -m venv venv

# Activate virtual environment
# On Windows:
venv\Scripts\activate
# On macOS/Linux:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

## 2. Configuration

### Option A: Development with Mock Data (No Real Credentials Needed)

Create `.env` file:
```env
USE_MOCK_API=true
LOG_LEVEL=DEBUG
HOST=0.0.0.0
PORT=8000
```

Then run:
```bash
python main.py
```

Visit `http://localhost:8000/graphql` to test!

### Option B: Real Shopify API (Requires Credentials)

#### Step 1: Create a Custom App in Shopify

1. Go to your Shopify admin panel
2. Navigate to **Settings → Apps and integrations → Develop apps**
3. Click **Create an app**
4. Name it (e.g., "My API Client")
5. In **Admin API access scopes**, select:
   - `write_products`, `read_products`
   - `write_customers`, `read_customers`
   - `write_orders`, `read_orders`
   - `write_collections`, `read_collections`
6. Click **Save and continue**
7. In the **API credentials** tab, reveal and copy the **Access token**

#### Step 2: Update .env File

```env
USE_MOCK_API=false
SHOPIFY_SHOP_DOMAIN=your-store.myshopify.com
SHOPIFY_AUTH_MODE=custom_app
SHOPIFY_ACCESS_TOKEN=shpat_xxxxxxxxxxxxx
SHOPIFY_API_VERSION=2024-01
LOG_LEVEL=INFO
SESSION_STORAGE_TYPE=memory
```

Replace:
- `your-store.myshopify.com` with your actual shop domain
- `shpat_xxxxxxxxxxxxx` with your access token

#### Step 3: Run the Application

```bash
python main.py
```

## 3. Testing the API

### GraphQL Playground

Once running, open in your browser:
```
http://localhost:8000/graphql
```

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
        id
        url
        altText
      }
      variants {
        id
        title
        price {
          amount
          currencyCode
        }
        sku
      }
    }
    pageInfo {
      hasNextPage
      hasPreviousPage
    }
  }
}
```

### Query Customers

```graphql
query {
  customers(first: 5) {
    customers {
      id
      email
      firstName
      lastName
      phone
      acceptsMarketing
      createdAt
      updatedAt
    }
    pageInfo {
      hasNextPage
    }
  }
}
```

### Query Orders

```graphql
query {
  orders(first: 5) {
    orders {
      id
      orderNumber
      email
      totalPrice {
        amount
        currencyCode
      }
      lineItems {
        id
        title
        quantity
        price {
          amount
          currencyCode
        }
      }
    }
  }
}
```

### Create a Customer (Mutation)

```graphql
mutation {
  addCustomer(newCustomer: {
    email: "newcustomer@example.com"
    firstName: "John"
    lastName: "Doe"
    phone: "+1234567890"
    acceptsMarketing: true
  }) {
    id
    email
    firstName
    lastName
    createdAt
  }
}
```

### REST Endpoints

- `GET /` - Service info
- `GET /health` - Health check
- `GET /config` - Current configuration (without sensitive data)

## 4. Project Structure

```
fastApi-strawberry/
├── core/
│   ├── config.py              # Configuration management
│   ├── exceptions.py          # Custom exceptions
│   └── logging_config.py      # Logging setup
│
├── shopify/
│   ├── shopify_client.py      # ShopifyAPI wrapper
│   ├── shopify_service.py     # Service layer
│   └── shopify_mock.py        # Mock data provider
│
├── api/
│   ├── graphql_schema.py      # GraphQL types
│   ├── graphql_resolvers.py   # Query/mutation resolvers
│   └── graphql_fragments.py   # GraphQL fragments
│
├── models/
│   └── schema.py              # Pydantic models
│
├── docs/
│   ├── SHOPIFY_API_MIGRATION.md  # Detailed migration guide
│   ├── SHOPIFY_API_IMPLEMENTATION.md # Implementation details
│   └── EXCEPTIONS_GUIDE.md      # Exception handling
│
├── main.py                    # FastAPI application
├── requirements.txt           # Dependencies
└── README.md                  # Project readme
```

## 5. Key Features

### ✅ Admin API Resources
- **Products**: List and fetch product details
- **Customers**: List customers and create new ones
- **Orders**: List and fetch order details
- **Collections**: List and fetch collections

### ✅ GraphQL Support
- Full GraphQL query and mutation support
- Built-in pagination with cursors
- Automatic error handling

### ✅ Session Management
- In-memory session storage (development)
- File-based session storage (production)
- Automatic session persistence

### ✅ Authentication
- **Custom App** (recommended): Token-based authentication
- **Private App** (legacy): Basic HTTP authentication

### ✅ Error Handling
Comprehensive exception types:
- `ShopifyAuthenticationError`
- `ShopifyResourceError`
- `ShopifyGraphQLError`
- `ShopifySessionError`
- `ShopifyPaginationError`
- And more...

## 6. Common Tasks

### Get All Products

```python
from shopify.shopify_service import ShopifyService

service = ShopifyService()
response = await service.get_products(first=50)

for product in response.products:
    print(f"{product.title} - {product.handle}")
    for variant in product.variants:
        print(f"  ${variant.price.amount}")
```

### Create a New Customer

```python
from models.schema import CustomerInput

customer_input = CustomerInput(
    email="new@example.com",
    first_name="Jane",
    last_name="Smith",
    accepts_marketing=True
)

customer = await service.create_customer(customer_input)
print(f"Created customer: {customer.id}")
```

### Handle Pagination

```graphql
query {
  products(first: 10, after: null) {
    products {
      id
      title
    }
    pageInfo {
      hasNextPage
      endCursor
    }
  }
}
```

Then use `endCursor` for next page:
```graphql
query {
  products(first: 10, after: "eyJkaXJlY3Rpb24iOiJuZXh0IiwibGFzdF9pZCI6...") {
    products {
      id
      title
    }
    pageInfo {
      hasNextPage
      endCursor
    }
  }
}
```

## 7. Environment Variables

| Variable | Required | Default | Description |
|----------|----------|---------|-------------|
| `USE_MOCK_API` | No | true | Use mock data or real API |
| `SHOPIFY_SHOP_DOMAIN` | Yes* | - | Your Shopify shop domain |
| `SHOPIFY_AUTH_MODE` | No | custom_app | Authentication mode |
| `SHOPIFY_ACCESS_TOKEN` | Yes* | - | Access token for custom app |
| `SHOPIFY_API_KEY` | Yes* | - | API key for private app |
| `SHOPIFY_API_SECRET` | Yes* | - | Secret for private app |
| `SHOPIFY_API_VERSION` | No | 2024-01 | Shopify API version |
| `LOG_LEVEL` | No | INFO | Logging level |
| `HOST` | No | 0.0.0.0 | Server host |
| `PORT` | No | 8000 | Server port |
| `SESSION_STORAGE_TYPE` | No | memory | Session storage type |
| `SESSION_STORAGE_PATH` | No | ./sessions | Path for file storage |

*Required only if `USE_MOCK_API=false`

## 8. Troubleshooting

### "Connection refused"
- Ensure the server is running: `python main.py`
- Check if port 8000 is available

### "Authentication failed"
- Verify `SHOPIFY_ACCESS_TOKEN` is correct
- Check `SHOPIFY_SHOP_DOMAIN` format (without https://)
- Ensure token hasn't expired

### "No products returned"
- Try with mock API first: `USE_MOCK_API=true`
- Check if your store has products

### "Session error"
- For multi-process deployments, use `SESSION_STORAGE_TYPE=file`
- Ensure session storage path is writable

## 9. Production Deployment

### Checklist
- [ ] Use environment variables for secrets (never hardcode)
- [ ] Set `LOG_LEVEL=INFO` or `WARNING`
- [ ] Use `SESSION_STORAGE_TYPE=file` with a persistent directory
- [ ] Configure CORS properly
- [ ] Set up error monitoring (Sentry, etc.)
- [ ] Use latest stable `SHOPIFY_API_VERSION`
- [ ] Implement rate limit handling
- [ ] Test all GraphQL queries against production schema

### Example Production .env
```env
USE_MOCK_API=false
SHOPIFY_SHOP_DOMAIN=production-store.myshopify.com
SHOPIFY_AUTH_MODE=custom_app
SHOPIFY_ACCESS_TOKEN=${SHOPIFY_ACCESS_TOKEN}
SHOPIFY_API_VERSION=2024-01
LOG_LEVEL=INFO
HOST=0.0.0.0
PORT=8000
SESSION_STORAGE_TYPE=file
SESSION_STORAGE_PATH=/var/sessions
```

## 10. Next Steps

1. **Explore the GraphQL API**: Try different queries in the playground
2. **Add custom resolvers**: Extend `api/graphql_resolvers.py`
3. **Implement webhooks**: Listen to Shopify events
4. **Add database**: Persist data locally
5. **Deploy**: Use Docker, AWS, Heroku, etc.

## 11. Resources

- [Shopify Python API Docs](https://github.com/Shopify/shopify_python_api)
- [Admin REST API Reference](https://shopify.dev/api/admin-rest)
- [Admin GraphQL API Reference](https://shopify.dev/api/admin-graphql)
- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [Strawberry GraphQL Documentation](https://strawberry.rocks/)

## Getting Help

Check these files for more information:
- `docs/SHOPIFY_API_MIGRATION.md` - Detailed migration guide
- `docs/SHOPIFY_API_IMPLEMENTATION.md` - Implementation details
- `docs/EXCEPTIONS_GUIDE.md` - Exception handling
- `README.md` - General project info
