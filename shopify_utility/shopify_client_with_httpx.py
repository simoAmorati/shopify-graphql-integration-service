"""
Shopify API client using GraphQL
"""
import httpx
import logging
from typing import Dict, Any, Optional
from datetime import datetime
import asyncio

from models.schema import (
    Product, Customer, Order, ProductsResponse, 
    CustomersResponse, OrdersResponse, ShopifyResponse, CustomerInput
)
from api.graphql_fragments import (
    GET_PRODUCTS_QUERY,
    GET_CUSTOMERS_QUERY,
    GET_ORDERS_QUERY,
    CREATE_CUSTOMER_MUTATION
)
from core.exceptions import (
    ShopifyAPIError,
    ShopifyAuthenticationError,
    ShopifyRateLimitError,
    ShopifyGraphQLError,
    ShopifyNetworkError,
    ShopifyTimeoutError,
    ShopifyValidationError
)
from core.config import settings

logger = logging.getLogger(__name__)

# ============================================================
# SHOPIFY CLIENT
# ============================================================

class ShopifyClient:
    """Shopify GraphQL API client with timeout policy"""
    
    def __init__(self, shop_domain: str, client_id: str, secret_key: str, api_version: str = "2023-10"):
        self.shop_domain = shop_domain
        self.client_id = client_id
        self.secret_key = secret_key
        self.api_version = api_version
        self.base_url = f"https://{shop_domain}/admin/api/{api_version}/graphql.json"
        
        self.headers = {
            "X-Shopify-Access-Token": secret_key,
            "Content-Type": "application/json",
        }
        
        # ============================================================
        # TIMEOUT POLICY CONFIGURATION
        # ============================================================
        
        # Create timeout object with granular control
        self.timeout = httpx.Timeout(
            timeout=settings.SHOPIFY_REQUEST_TIMEOUT,      # Default timeout for all operations
            connect=settings.SHOPIFY_CONNECT_TIMEOUT,      # Connection establishment timeout
            read=settings.SHOPIFY_READ_TIMEOUT,            # Reading response timeout
            write=settings.SHOPIFY_WRITE_TIMEOUT,          # Writing request timeout
            pool=settings.SHOPIFY_POOL_TIMEOUT             # Pool timeout
        )
        
        # Retry policy settings
        self.max_retries = settings.SHOPIFY_RETRY_ON_TIMEOUT
        self.retry_backoff = settings.SHOPIFY_RETRY_BACKOFF
        
        logger.info(
            f"ShopifyClient initialized with timeout policy: "
            f"request={settings.SHOPIFY_REQUEST_TIMEOUT}s, "
            f"connect={settings.SHOPIFY_CONNECT_TIMEOUT}s, "
            f"read={settings.SHOPIFY_READ_TIMEOUT}s, "
            f"max_retries={self.max_retries}"
        )
    
    async def _make_request(self, query: str, variables: Optional[Dict[str, Any]] = None, retry_count: int = 0) -> ShopifyResponse:
        """
        Make a GraphQL request to Shopify with retry logic on timeout
        
        Args:
            query: GraphQL query string
            variables: Query variables
            retry_count: Current retry attempt number
        
        Returns:
            ShopifyResponse: Response from Shopify
        """
        payload = {
            "query": query,
            "variables": variables or {}
        }
        
        try:
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                response = await client.post(
                    self.base_url,
                    headers=self.headers,
                    json=payload
                )
                
                # Handle specific HTTP error codes
                if response.status_code == 401 or response.status_code == 403:
                    logger.error(f"Authentication error: {response.status_code}")
                    raise ShopifyAuthenticationError(
                        f"Authentication failed with status {response.status_code}",
                        details={"status_code": response.status_code, "url": self.base_url}
                    )
                
                if response.status_code == 429:
                    retry_after = response.headers.get("Retry-After")
                    logger.warning(f"Rate limit exceeded. Retry after: {retry_after}")
                    raise ShopifyRateLimitError(
                        retry_after=int(retry_after) if retry_after else None,
                        details={"status_code": response.status_code}
                    )
                
                if response.status_code == 404:
                    logger.error("Resource not found")
                    raise ShopifyAPIError(
                        "Resource not found",
                        details={"status_code": 404, "url": self.base_url}
                    )
                
                # Raise for other HTTP errors (4xx, 5xx)
                response.raise_for_status()
                
                # Parse response
                data = response.json()
                logger.info(f"Shopify API request successful: {response.status_code}")
                
                # Check for GraphQL errors in the response
                graphql_errors = data.get("errors", [])
                if graphql_errors:
                    logger.warning(f"GraphQL errors in response: {graphql_errors}")
                
                return ShopifyResponse(
                    data=data.get("data"),
                    errors=graphql_errors,
                    extensions=data.get("extensions")
                )
                
        except ShopifyAuthenticationError:
            raise
        except ShopifyRateLimitError:
            raise
        except ShopifyAPIError:
            raise
        except httpx.TimeoutException as e:
            logger.warning(
                f"Request timeout (attempt {retry_count + 1}/{self.max_retries}): {e}"
            )
            
            # Implement exponential backoff retry logic
            if retry_count < self.max_retries - 1:
                backoff_seconds = self.retry_backoff * (2 ** retry_count)
                logger.info(f"Retrying after {backoff_seconds}s backoff...")
                await asyncio.sleep(backoff_seconds)
                return await self._make_request(query, variables, retry_count + 1)
            
            # Max retries exceeded
            logger.error(f"Request timeout after {self.max_retries} attempts")
            raise ShopifyTimeoutError(
                timeout_seconds=settings.SHOPIFY_REQUEST_TIMEOUT
            )
        except httpx.NetworkError as e:
            logger.error(f"Network error: {e}")
            raise ShopifyNetworkError(
                f"Network error: {str(e)}",
                details={"error_type": type(e).__name__}
            )
        except httpx.HTTPStatusError as e:
            logger.error(f"HTTP status error: {e}")
            raise ShopifyAPIError(
                f"HTTP error {e.response.status_code}: {str(e)}",
                details={"status_code": e.response.status_code}
            )
        except Exception as e:
            logger.error(f"Unexpected error in Shopify API request: {e}", exc_info=True)
            raise ShopifyAPIError(
                f"Unexpected error: {str(e)}",
                details={"error_type": type(e).__name__}
            )
    
    async def get_products(self, first: int = 10, after: Optional[str] = None) -> ProductsResponse:
        """Get products from Shopify"""
        variables = {"first": first}
        if after:
            variables["after"] = after
            
        response = await self._make_request(GET_PRODUCTS_QUERY, variables)
        
        if response.errors:
            logger.error(f"GraphQL errors in get_products: {response.errors}")
            raise ShopifyGraphQLError(
                "Failed to fetch products",
                graphql_errors=response.errors
            )
        
        if not response.data or "products" not in response.data:
            logger.error("No data returned from get_products")
            raise ShopifyAPIError("No data returned from products query")
        
        products_data = response.data.get("products", {}).get("edges", [])
        products = [
            Product(
                id=edge["node"]["id"],
                title=edge["node"]["title"],
                description=edge["node"].get("description"),
                handle=edge["node"]["handle"],
                vendor=edge["node"].get("vendor"),
                product_type=edge["node"].get("productType"),
                tags=edge["node"].get("tags", []),
                images=parse_images(edge["node"].get("images", {})),
                variants=parse_variants(edge["node"].get("variants", {})),
                created_at=parse_datetime(edge["node"]["createdAt"]),
                updated_at=parse_datetime(edge["node"]["updatedAt"])
            )
            for edge in products_data
        ]
        
        page_info = response.data.get("products", {}).get("pageInfo", {})
        
        return ProductsResponse(
            products=products,
            page_info=page_info
        )
    
    async def get_customers(self, first: int = 10, after: Optional[str] = None) -> CustomersResponse:
        """Get customers from Shopify"""
        variables = {"first": first}
        if after:
            variables["after"] = after
            
        response = await self._make_request(GET_CUSTOMERS_QUERY, variables)
        
        if response.errors:
            logger.error(f"GraphQL errors in get_customers: {response.errors}")
            raise ShopifyGraphQLError(
                "Failed to fetch customers",
                graphql_errors=response.errors
            )
        
        if not response.data or "customers" not in response.data:
            logger.error("No data returned from get_customers")
            raise ShopifyAPIError("No data returned from customers query")
        
        customers_data = response.data.get("customers", {}).get("edges", [])
        customers = [
            Customer(
                id=edge["node"]["id"],
                email=edge["node"]["email"],
                first_name=edge["node"].get("firstName"),
                last_name=edge["node"].get("lastName"),
                phone=edge["node"].get("phone"),
                accepts_marketing=edge["node"].get("acceptsMarketing", False),
                created_at=parse_datetime(edge["node"]["createdAt"]),
                updated_at=parse_datetime(edge["node"]["updatedAt"])
            )
            for edge in customers_data
        ]
        
        page_info = response.data.get("customers", {}).get("pageInfo", {})
        
        return CustomersResponse(
            customers=customers,
            page_info=page_info
        )
    
    async def get_orders(self, first: int = 10, after: Optional[str] = None) -> OrdersResponse:
        """Get orders from Shopify"""
        variables = {"first": first}
        if after:
            variables["after"] = after
            
        response = await self._make_request(GET_ORDERS_QUERY, variables)
        
        if response.errors:
            logger.error(f"GraphQL errors in get_orders: {response.errors}")
            raise ShopifyGraphQLError(
                "Failed to fetch orders",
                graphql_errors=response.errors
            )
        
        if not response.data or "orders" not in response.data:
            logger.error("No data returned from get_orders")
            raise ShopifyAPIError("No data returned from orders query")
        
        orders_data = response.data.get("orders", {}).get("edges", [])
        orders = [
            Order(
                id=edge["node"]["id"],
                order_number=edge["node"]["orderNumber"],
                email=edge["node"].get("email"),
                phone=edge["node"].get("phone"),
                total_price=parse_money(
                    edge["node"]["totalPriceSet"]["shopMoney"]
                ),
                subtotal_price=parse_money(
                    edge["node"]["subtotalPriceSet"]["shopMoney"]
                ),
                total_tax=parse_money(
                    edge["node"]["totalTaxSet"]["shopMoney"]
                ),
                currency=edge["node"]["currencyCode"],
                financial_status=edge["node"]["financialStatus"],
                fulfillment_status=edge["node"].get("fulfillmentStatus"),
                line_items=parse_line_items(edge["node"].get("lineItems", {})),
                shipping_address=parse_address(edge["node"].get("shippingAddress")),
                billing_address=parse_address(edge["node"].get("billingAddress")),
                created_at=parse_datetime(edge["node"]["createdAt"]),
                updated_at=parse_datetime(edge["node"]["updatedAt"])
            )
            for edge in orders_data
        ]
        
        page_info = response.data.get("orders", {}).get("pageInfo", {})
        
        return OrdersResponse(
            orders=orders,
            page_info=page_info
        )
    
    async def create_customer(self, customer_input: CustomerInput) -> Customer:
        """Create a new customer in Shopify"""
        # Convert CustomerInput to Shopify format
        input_data = {
            "email": customer_input.email,
            "acceptsMarketing": customer_input.accepts_marketing
        }
        
        if customer_input.first_name:
            input_data["firstName"] = customer_input.first_name
        if customer_input.last_name:
            input_data["lastName"] = customer_input.last_name
        if customer_input.phone:
            input_data["phone"] = customer_input.phone
        
        variables = {"input": input_data}
        response = await self._make_request(CREATE_CUSTOMER_MUTATION, variables)
        
        if response.errors:
            logger.error(f"GraphQL errors in create_customer: {response.errors}")
            raise ShopifyGraphQLError(
                "Failed to create customer",
                graphql_errors=response.errors
            )
        
        if not response.data or "customerCreate" not in response.data:
            logger.error("No data returned from create_customer")
            raise ShopifyAPIError("No data returned from customer creation")
        
        customer_data = response.data.get("customerCreate", {})
        user_errors = customer_data.get("userErrors", [])
        
        if user_errors:
            logger.error(f"Validation errors in create_customer: {user_errors}")
            raise ShopifyValidationError(
                "Customer validation failed",
                user_errors=user_errors
            )
        
        customer_node = customer_data.get("customer", {})
        if not customer_node:
            logger.error("No customer data in response")
            raise ShopifyAPIError("No customer data returned from Shopify")
        
        return Customer(
            id=customer_node["id"],
            email=customer_node["email"],
            first_name=customer_node.get("firstName"),
            last_name=customer_node.get("lastName"),
            phone=customer_node.get("phone"),
            accepts_marketing=customer_node.get("acceptsMarketing", False),
            created_at=parse_datetime(customer_node["createdAt"]),
            updated_at=parse_datetime(customer_node["updatedAt"])
        )

# ============================================================
# DATA TRANSFORMATION HELPERS
# ============================================================

def parse_money(money_data: Dict[str, Any]) -> Dict[str, str]:
    """Parse money data from GraphQL response"""
    return {
        "amount": money_data.get("amount", "0"),
        "currency_code": money_data.get("currencyCode", "USD")
    }


def parse_images(images_data: Dict[str, Any]) -> list:
    """Parse images from GraphQL edges structure"""
    edges = images_data.get("edges", [])
    return [
        {
            "id": edge["node"]["id"],
            "url": edge["node"]["url"],
            "alt_text": edge["node"].get("altText"),
            "width": edge["node"].get("width"),
            "height": edge["node"].get("height")
        }
        for edge in edges
    ]


def parse_variants(variants_data: Dict[str, Any]) -> list:
    """Parse product variants from GraphQL edges structure"""
    edges = variants_data.get("edges", [])
    return [
        {
            "id": edge["node"]["id"],
            "title": edge["node"]["title"],
            "price": {
                "amount": edge["node"]["price"],
                "currency_code": "USD"
            },
            "sku": edge["node"].get("sku"),
            "inventory_quantity": edge["node"].get("inventoryQuantity"),
            "available_for_sale": edge["node"].get("availableForSale", True)
        }
        for edge in edges
    ]


def parse_line_items(line_items_data: Dict[str, Any]) -> list:
    """Parse order line items from GraphQL edges structure"""
    edges = line_items_data.get("edges", [])
    return [
        {
            "id": edge["node"]["id"],
            "title": edge["node"]["title"],
            "quantity": edge["node"]["quantity"],
            "price": parse_money(
                edge["node"].get("originalUnitPriceSet", {}).get("shopMoney", {})
            ),
            "variant_id": edge["node"].get("variant", {}).get("id"),
            "product_id": edge["node"].get("product", {}).get("id")
        }
        for edge in edges
    ]


def parse_address(address_data: Optional[Dict[str, Any]]) -> Optional[Dict[str, Any]]:
    """Parse address from GraphQL response"""
    if not address_data:
        return None
    
    return {
        "id": address_data["id"],
        "first_name": address_data.get("firstName"),
        "last_name": address_data.get("lastName"),
        "company": address_data.get("company"),
        "address1": address_data.get("address1"),
        "address2": address_data.get("address2"),
        "city": address_data.get("city"),
        "province": address_data.get("province"),
        "country": address_data.get("country"),
        "zip": address_data.get("zip"),
        "phone": address_data.get("phone")
    }


def parse_datetime(datetime_str: str) -> datetime:
    """Parse ISO datetime string from GraphQL response"""
    return datetime.fromisoformat(datetime_str.replace("Z", "+00:00"))