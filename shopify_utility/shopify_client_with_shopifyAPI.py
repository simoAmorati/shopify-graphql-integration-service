"""
Shopify API client wrapper using the official shopify-api package
Supports session management, GraphQL queries, and Admin API resources
"""
import logging
import os
from typing import Dict, Any, Optional, List
from datetime import datetime
from pathlib import Path

import shopify
from shopify import Session

from models.schema import (
    Product, Customer, Order, ProductsResponse,
    CustomersResponse, OrdersResponse, CustomerInput, Image, ProductVariant, Address, LineItem, Money
)
from core.exceptions import (
    ShopifyAPIError,
    ShopifyAuthenticationError,
    ShopifyRateLimitError,
    ShopifyGraphQLError,
    ShopifyNetworkError,
    ShopifyTimeoutError,
    ShopifyValidationError,
    ShopifySessionError,
    ShopifyPaginationError,
    ShopifyResourceError,
    ShopifyConfigurationError
)
from core.config import settings

logger = logging.getLogger(__name__)


# ============================================================
# SESSION MANAGEMENT
# ============================================================

class SessionStorage:
    """Manages ShopifyAPI session storage"""

    def __init__(self, storage_type: str = "memory", storage_path: str = "./sessions"):
        self.storage_type = storage_type
        self.storage_path = storage_path
        self.sessions: Dict[str, Session] = {}  # In-memory storage fallback

        if storage_type == "file":
            Path(storage_path).mkdir(parents=True, exist_ok=True)

    def store_session(self, session: Session) -> None:
        """Store a session"""
        try:
            if self.storage_type == "memory":
                self.sessions[session.id] = session
                logger.debug(f"Session {session.id} stored in memory")
            elif self.storage_type == "file":
                session_path = Path(self.storage_path) / f"{session.id}.json"
                with open(session_path, "w") as f:
                    import json
                    json.dump({
                        "id": session.id,
                        "shop": session.shop,
                        "state": session.state,
                        "is_online": session.is_online,
                        "access_token": session.access_token
                    }, f)
                logger.debug(f"Session {session.id} stored to file")
        except Exception as e:
            logger.error(f"Failed to store session: {e}")
            raise ShopifySessionError(f"Failed to store session: {str(e)}", details={"error": str(e)})

    def load_session(self, session_id: str) -> Optional[Session]:
        """Load a session"""
        try:
            if self.storage_type == "memory":
                return self.sessions.get(session_id)
            elif self.storage_type == "file":
                session_path = Path(self.storage_path) / f"{session_id}.json"
                if session_path.exists():
                    import json
                    with open(session_path, "r") as f:
                        data = json.load(f)
                    return Session(
                        shop=data["shop"],
                        access_token=data["access_token"],
                        is_online=data.get("is_online", True),
                        state=data.get("state")
                    )
                return None
        except Exception as e:
            logger.error(f"Failed to load session: {e}")
            raise ShopifySessionError(f"Failed to load session: {str(e)}", details={"error": str(e)})

    def delete_session(self, session_id: str) -> None:
        """Delete a session"""
        try:
            if self.storage_type == "memory":
                self.sessions.pop(session_id, None)
            elif self.storage_type == "file":
                session_path = Path(self.storage_path) / f"{session_id}.json"
                if session_path.exists():
                    session_path.unlink()
        except Exception as e:
            logger.error(f"Failed to delete session: {e}")


# ============================================================
# DATA TRANSFORMATION HELPERS
# ============================================================

def parse_money(money_data: Dict[str, Any]) -> Money:
    """Parse money data from Admin API response"""
    return Money(
        amount=str(money_data.get("amount", "0")),
        currency_code=money_data.get("currency_code", "USD")
    )


def parse_image(image_data: Dict[str, Any]) -> Image:
    """Parse image from Admin API response"""
    return Image(
        id=image_data.get("id", ""),
        url=image_data.get("src", ""),
        alt_text=image_data.get("alt_text"),
        width=image_data.get("width"),
        height=image_data.get("height")
    )


def parse_variant(variant_data: Dict[str, Any]) -> ProductVariant:
    """Parse product variant from Admin API response"""
    return ProductVariant(
        id=str(variant_data.get("id", "")),
        title=variant_data.get("title", ""),
        price=Money(
            amount=variant_data.get("price", "0"),
            currency_code="USD"
        ),
        sku=variant_data.get("sku"),
        inventory_quantity=variant_data.get("inventory_quantity"),
        available_for_sale=variant_data.get("available_for_sale", True)
    )


def parse_datetime(datetime_str: Optional[str]) -> Optional[datetime]:
    """Parse ISO datetime string from Admin API response"""
    if not datetime_str:
        return None
    try:
        return datetime.fromisoformat(datetime_str.replace("Z", "+00:00"))
    except (ValueError, AttributeError):
        return None


def parse_address(address_data: Optional[Dict[str, Any]]) -> Optional[Address]:
    """Parse address from Admin API response"""
    if not address_data:
        return None

    return Address(
        id=address_data.get("id", ""),
        first_name=address_data.get("first_name"),
        last_name=address_data.get("last_name"),
        company=address_data.get("company"),
        address1=address_data.get("address1"),
        address2=address_data.get("address2"),
        city=address_data.get("city"),
        province=address_data.get("province"),
        country=address_data.get("country"),
        zip=address_data.get("zip"),
        phone=address_data.get("phone")
    )


def parse_line_item(line_item_data: Dict[str, Any]) -> LineItem:
    """Parse order line item from Admin API response"""
    return LineItem(
        id=str(line_item_data.get("id", "")),
        title=line_item_data.get("title", ""),
        quantity=line_item_data.get("quantity", 1),
        price=Money(
            amount=line_item_data.get("price", "0"),
            currency_code=line_item_data.get("currency", "USD")
        ),
        variant_id=str(line_item_data.get("variant_id", "")) if line_item_data.get("variant_id") else None,
        product_id=str(line_item_data.get("product_id", "")) if line_item_data.get("product_id") else None
    )


# ============================================================
# SHOPIFY CLIENT
# ============================================================

class ShopifyClient:
    """Shopify API client using official shopify-api package"""

    def __init__(
        self,
        shop_domain: str,
        api_version: str = "2024-01",
        auth_mode: str = "custom_app",
        access_token: Optional[str] = None,
        api_key: Optional[str] = None,
        api_secret: Optional[str] = None,
        session_storage_type: str = "memory",
        session_storage_path: str = "./sessions"
    ):
        self.shop_domain = shop_domain
        self.api_version = api_version
        self.auth_mode = auth_mode
        self.session_storage = SessionStorage(session_storage_type, session_storage_path)

        try:
            # Initialize Shopify API
            shopify.ShopifyResource.set_site(f"https://{shop_domain}/admin/api/{api_version}")

            if auth_mode == "custom_app":
                if not access_token:
                    raise ShopifyConfigurationError(
                        "access_token is required for custom_app authentication",
                        details={"auth_mode": auth_mode}
                    )
                # Set access token for custom app
                shopify.ShopifyResource.headers["X-Shopify-Access-Token"] = access_token
                logger.info(f"Initialized Shopify client with custom app authentication for {shop_domain}")

            elif auth_mode == "private_app":
                if not api_key or not api_secret:
                    raise ShopifyConfigurationError(
                        "api_key and api_secret are required for private_app authentication",
                        details={"auth_mode": auth_mode}
                    )
                # Set basic auth for private app
                shopify.ShopifyResource.set_user(api_key)
                shopify.ShopifyResource.set_password(api_secret)
                logger.info(f"Initialized Shopify client with private app authentication for {shop_domain}")

            # Create and store session for later use
            #self.session = Session(
            #    shop_url=shop_domain
            #)
            #self.session_storage.store_session(self.session)

        except Exception as e:
            logger.error(f"Failed to initialize Shopify client: {e}")
            raise ShopifyAuthenticationError(
                f"Failed to initialize Shopify client: {str(e)}",
                details={"shop_domain": shop_domain, "auth_mode": auth_mode}
            )

    def _handle_graphql_response(self, response: Dict[str, Any], operation_name: str) -> Dict[str, Any]:
        """Handle GraphQL response and check for errors"""
        if "errors" in response and response["errors"]:
            errors = response["errors"]
            logger.error(f"GraphQL error in {operation_name}: {errors}")
            raise ShopifyGraphQLError(
                f"GraphQL error in {operation_name}",
                graphql_errors=errors
            )

        if "data" not in response or response["data"] is None:
            logger.error(f"No data returned from {operation_name}")
            raise ShopifyAPIError(f"No data returned from {operation_name}")

        return response["data"]

    async def execute_graphql_query(
        self,
        query: str,
        variables: Optional[Dict[str, Any]] = None,
        operation_name: Optional[str] = None
    ) -> Dict[str, Any]:
        """Execute a GraphQL query using ShopifyAPI's built-in client"""
        try:
            client = shopify.GraphQL()
            response = client.execute(
                query=query,
                variables=variables or {},
                operation_name=operation_name
            )
            
            logger.debug(f"GraphQL query executed: {operation_name or 'unnamed'}")
            return self._handle_graphql_response(response, operation_name or "query")

        except ShopifyGraphQLError:
            raise
        except ShopifyAPIError:
            raise
        except Exception as e:
            logger.error(f"Failed to execute GraphQL query: {e}", exc_info=True)
            raise ShopifyAPIError(
                f"Failed to execute GraphQL query: {str(e)}",
                details={"operation": operation_name, "error_type": type(e).__name__}
            )

    # ============================================================
    # PRODUCT OPERATIONS
    # ============================================================

    async def get_products(self, first: int = 10, after: Optional[str] = None) -> ProductsResponse:
        """Get products from Shopify using Admin API"""
        try:
            logger.info(f"Fetching {first} products (after: {after})")

            # Use Admin API directly through shopify-api package
            products_list = shopify.Product.find(limit=first)

            if not products_list:
                products_list = []

            products = [
                Product(
                    id=str(product.id),
                    title=product.title or "",
                    description=product.body_html,
                    handle=product.handle or "",
                    vendor=product.vendor,
                    product_type=product.product_type,
                    tags=product.tags.split(",") if product.tags else [],
                    variants=[
                        parse_variant(var.to_dict())
                        for var in getattr(product, "variants", [])
                    ],
                    created_at=parse_datetime(product.created_at),
                    updated_at=parse_datetime(product.updated_at)
                )
                for product in products_list
            ]

            # Pagination info (shopify-api doesn't provide cursors in rest by default)
            page_info = {
                "hasNextPage": len(products_list) >= first,
                "hasPreviousPage": False,
                "startCursor": None,
                "endCursor": None
            }

            return ProductsResponse(products=products, page_info=page_info)

        except ShopifyGraphQLError:
            raise
        except Exception as e:
            logger.error(f"Failed to fetch products: {e}", exc_info=True)
            raise ShopifyResourceError(
                resource_type="Product",
                message=f"Failed to fetch products: {str(e)}",
                details={"error_type": type(e).__name__}
            )

    # ============================================================
    # CUSTOMER OPERATIONS
    # ============================================================

    async def get_customers(self, first: int = 10, after: Optional[str] = None) -> CustomersResponse:
        """Get customers from Shopify using Admin API"""
        try:
            logger.info(f"Fetching {first} customers (after: {after})")

            customers_list = shopify.Customer.find(limit=first)

            if not customers_list:
                customers_list = []

            customers = [
                Customer(
                    id=str(customer.id),
                    email=customer.email or "",
                    first_name=customer.first_name,
                    last_name=customer.last_name,
                    phone=customer.phone,
                    accepts_marketing=customer.accepts_marketing or False,
                    created_at=parse_datetime(customer.created_at),
                    updated_at=parse_datetime(customer.updated_at)
                )
                for customer in customers_list
            ]

            page_info = {
                "hasNextPage": len(customers_list) >= first,
                "hasPreviousPage": False,
                "startCursor": None,
                "endCursor": None
            }

            return CustomersResponse(customers=customers, page_info=page_info)

        except Exception as e:
            logger.error(f"Failed to fetch customers: {e}", exc_info=True)
            raise ShopifyResourceError(
                resource_type="Customer",
                message=f"Failed to fetch customers: {str(e)}",
                details={"error_type": type(e).__name__}
            )

    async def create_customer(self, customer_input: CustomerInput) -> Customer:
        """Create a new customer in Shopify"""
        try:
            logger.info(f"Creating customer with email: {customer_input.email}")

            new_customer = shopify.Customer()
            new_customer.email = customer_input.email
            new_customer.first_name = customer_input.first_name
            new_customer.last_name = customer_input.last_name
            new_customer.phone = customer_input.phone
            new_customer.accepts_marketing = customer_input.accepts_marketing

            if not new_customer.save():
                errors = new_customer.errors
                logger.error(f"Failed to create customer: {errors}")
                raise ShopifyValidationError(
                    "Customer creation failed",
                    user_errors=errors
                )

            return Customer(
                id=str(new_customer.id),
                email=new_customer.email or "",
                first_name=new_customer.first_name,
                last_name=new_customer.last_name,
                phone=new_customer.phone,
                accepts_marketing=new_customer.accepts_marketing or False,
                created_at=parse_datetime(new_customer.created_at),
                updated_at=parse_datetime(new_customer.updated_at)
            )

        except ShopifyValidationError:
            raise
        except Exception as e:
            logger.error(f"Failed to create customer: {e}", exc_info=True)
            raise ShopifyResourceError(
                resource_type="Customer",
                message=f"Failed to create customer: {str(e)}",
                details={"email": customer_input.email, "error_type": type(e).__name__}
            )

    # ============================================================
    # ORDER OPERATIONS
    # ============================================================

    async def get_orders(self, first: int = 10, after: Optional[str] = None) -> OrdersResponse:
        """Get orders from Shopify using Admin API"""
        try:
            logger.info(f"Fetching {first} orders (after: {after})")

            orders_list = shopify.Order.find(limit=first, status="any")

            if not orders_list:
                orders_list = []

            orders = [
                Order(
                    id=str(order.id),
                    order_number=int(order.order_number or 0),
                    email=order.email,
                    phone=order.phone,
                    total_price=Money(
                        amount=str(order.total_price or "0"),
                        currency_code=order.currency or "USD"
                    ),
                    subtotal_price=Money(
                        amount=str(order.subtotal_price or "0"),
                        currency_code=order.currency or "USD"
                    ),
                    total_tax=Money(
                        amount=str(order.total_tax or "0"),
                        currency_code=order.currency or "USD"
                    ),
                    currency=order.currency or "USD",
                    financial_status=order.financial_status or "pending",
                    fulfillment_status=order.fulfillment_status,
                    line_items=[
                        parse_line_item(item.to_dict())
                        for item in getattr(order, "line_items", [])
                    ],
                    shipping_address=parse_address(
                        order.shipping_address.to_dict() if hasattr(order, "shipping_address") and order.shipping_address else None
                    ),
                    billing_address=parse_address(
                        order.billing_address.to_dict() if hasattr(order, "billing_address") and order.billing_address else None
                    ),
                    created_at=parse_datetime(order.created_at),
                    updated_at=parse_datetime(order.updated_at)
                )
                for order in orders_list
            ]

            page_info = {
                "hasNextPage": len(orders_list) >= first,
                "hasPreviousPage": False,
                "startCursor": None,
                "endCursor": None
            }

            return OrdersResponse(orders=orders, page_info=page_info)

        except Exception as e:
            logger.error(f"Failed to fetch orders: {e}", exc_info=True)
            raise ShopifyResourceError(
                resource_type="Order",
                message=f"Failed to fetch orders: {str(e)}",
                details={"error_type": type(e).__name__}
            )

    # ============================================================
    # COLLECTION OPERATIONS
    # ============================================================

    async def get_collections(self, first: int = 10, after: Optional[str] = None) -> Dict[str, Any]:
        """Get collections from Shopify using Admin API"""
        try:
            logger.info(f"Fetching {first} collections (after: {after})")

            collections_list = shopify.Collection.find(limit=first)

            if not collections_list:
                collections_list = []

            collections = [
                {
                    "id": str(col.id),
                    "title": col.title or "",
                    "description": col.body_html,
                    "handle": col.handle or "",
                    "published_at": col.published_at,
                    "updated_at": col.updated_at
                }
                for col in collections_list
            ]

            page_info = {
                "hasNextPage": len(collections_list) >= first,
                "hasPreviousPage": False,
                "startCursor": None,
                "endCursor": None
            }

            return {"collections": collections, "page_info": page_info}

        except Exception as e:
            logger.error(f"Failed to fetch collections: {e}", exc_info=True)
            raise ShopifyResourceError(
                resource_type="Collection",
                message=f"Failed to fetch collections: {str(e)}",
                details={"error_type": type(e).__name__}
            )