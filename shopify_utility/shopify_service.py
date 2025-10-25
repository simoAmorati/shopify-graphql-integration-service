"""
Shopify service that can use either real API or mock
"""
import logging
from re import S
from typing import Optional

from core.config import settings
from .shopify_client_with_httpx import ShopifyClient
from .shopify_mock import ShopifyMock
from models.schema import ProductsResponse, CustomersResponse, OrdersResponse, Customer, CustomerInput

logger = logging.getLogger(__name__)


class ShopifyService:
    """Service that abstracts Shopify API calls"""
    
    def __init__(self):
        self.use_mock = settings.USE_MOCK_API
        
        if self.use_mock:
            self.client = ShopifyMock()
            logger.info("Using Shopify Mock API")
        else:
            #ShopifyClient with shopify-api package
            """self.client = ShopifyClient(
                shop_domain=settings.SHOPIFY_SHOP_DOMAIN,
                api_version=settings.SHOPIFY_API_VERSION,
                auth_mode=settings.SHOPIFY_AUTH_MODE,
                access_token=settings.SHOPIFY_ACCESS_TOKEN if settings.SHOPIFY_AUTH_MODE == "custom_app" else None,
                api_key=settings.SHOPIFY_API_KEY if settings.SHOPIFY_AUTH_MODE == "private_app" else None,
                api_secret=settings.SHOPIFY_API_SECRET if settings.SHOPIFY_AUTH_MODE == "private_app" else None,
                session_storage_type=settings.SESSION_STORAGE_TYPE,
                session_storage_path=settings.SESSION_STORAGE_PATH
            )"""

            self.client = ShopifyClient(
                shop_domain=settings.SHOPIFY_SHOP_DOMAIN,
                client_id=settings.SHOPIFY_API_KEY,
                secret_key=settings.SHOPIFY_ACCESS_TOKEN,
                api_version=settings.SHOPIFY_API_VERSION
            )
            logger.info(f"Using real Shopify API with {settings.SHOPIFY_AUTH_MODE} authentication")
    
    async def get_products(self, id: int = None, first: int = 10, after: Optional[str] = None) -> ProductsResponse:
        """Get products from Shopify"""
        logger.info(f"Getting {first} products (mock: {self.use_mock})")
        return await self.client.get_products(first=first, after=after)
    
    async def get_customers(self, first: int = 10, after: Optional[str] = None) -> CustomersResponse:
        """Get customers from Shopify"""
        logger.info(f"Getting {first} customers (mock: {self.use_mock})")
        return await self.client.get_customers(first=first, after=after)
    
    async def get_orders(self, first: int = 10, after: Optional[str] = None) -> OrdersResponse:
        """Get orders from Shopify"""
        logger.info(f"Getting {first} orders (mock: {self.use_mock})")
        return await self.client.get_orders(first=first, after=after)
    
    async def create_customer(self, customer_input: CustomerInput) -> Customer:
        """Create a new customer in Shopify"""
        logger.info(f"Creating customer with email {customer_input.email} (mock: {self.use_mock})")
        return await self.client.create_customer(customer_input)

    
