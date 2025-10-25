"""
Configuration management using environment variables
"""
import os
from dotenv import load_dotenv
from typing import Optional

# Load environment variables from .env file
load_dotenv()


class Settings:
    """Application settings from environment variables"""
    
    # Shopify API Configuration
    SHOPIFY_SHOP_DOMAIN: str = os.getenv("SHOPIFY_SHOP_DOMAIN", "")

    SHOPIFY_API_KEY: str = os.getenv("SHOPIFY_API_KEY", "")
    SHOPIFY_API_SECRET: str = os.getenv("SHOPIFY_API_SECRET", "")
    SHOPIFY_ACCESS_TOKEN: str = os.getenv("SHOPIFY_ACCESS_TOKEN", "")
    
    SHOPIFY_API_VERSION: str = os.getenv("SHOPIFY_API_VERSION", "2024-01")
    
    # Authentication Mode: "private_app" or "custom_app"
    SHOPIFY_AUTH_MODE: str = os.getenv("SHOPIFY_AUTH_MODE", "custom_app")
    
    # Session Configuration for OAuth
    SHOPIFY_API_SCOPES: str = os.getenv(
        "SHOPIFY_API_SCOPES", 
        "write_products,read_products,write_customers,read_customers,write_orders,read_orders,write_collections,read_collections"
    )
    SESSION_STORAGE_TYPE: str = os.getenv("SESSION_STORAGE_TYPE", "memory")  # "memory", "file", or "database"
    SESSION_STORAGE_PATH: str = os.getenv("SESSION_STORAGE_PATH", "./sessions")
    
    # Application Configuration
    USE_MOCK_API: bool = os.getenv("USE_MOCK_API", "true").lower() == "true"
    LOG_LEVEL: str = os.getenv("LOG_LEVEL", "INFO")
    HOST: str = os.getenv("HOST", "0.0.0.0")
    PORT: int = int(os.getenv("PORT", "8000"))
    
    # API Configuration
    API_TITLE: str = "Shopify GraphQL Service"
    API_DESCRIPTION: str = "A FastAPI service for interacting with Shopify API via GraphQL"
    API_VERSION: str = "1.0.0"
    
    # Pagination defaults
    DEFAULT_PAGE_SIZE: int = 10
    MAX_PAGE_SIZE: int = 250
    
    # Timeout Policy Configuration
    SHOPIFY_REQUEST_TIMEOUT: float = float(os.getenv("SHOPIFY_REQUEST_TIMEOUT", "30.0"))
    SHOPIFY_CONNECT_TIMEOUT: float = float(os.getenv("SHOPIFY_CONNECT_TIMEOUT", "10.0"))
    SHOPIFY_READ_TIMEOUT: float = float(os.getenv("SHOPIFY_READ_TIMEOUT", "30.0"))
    SHOPIFY_WRITE_TIMEOUT: float = float(os.getenv("SHOPIFY_WRITE_TIMEOUT", "30.0"))
    SHOPIFY_POOL_TIMEOUT: float = float(os.getenv("SHOPIFY_POOL_TIMEOUT", "10.0"))
    SHOPIFY_RETRY_ON_TIMEOUT: int = int(os.getenv("SHOPIFY_RETRY_ON_TIMEOUT", "3"))
    SHOPIFY_RETRY_BACKOFF: float = float(os.getenv("SHOPIFY_RETRY_BACKOFF", "1.0"))
    
    def validate(self) -> bool:
        """Validate required configuration"""
        from core.exceptions import ShopifyConfigurationError
        
        if not self.USE_MOCK_API:
            if not self.SHOPIFY_SHOP_DOMAIN:
                raise ShopifyConfigurationError(
                    "SHOPIFY_SHOP_DOMAIN is required when not using mock API",
                    details={"missing_field": "SHOPIFY_SHOP_DOMAIN"}
                )
            
            if self.SHOPIFY_AUTH_MODE == "private_app":
                if not self.SHOPIFY_API_KEY:
                    raise ShopifyConfigurationError(
                        "SHOPIFY_API_KEY is required for private app authentication",
                        details={"missing_field": "SHOPIFY_API_KEY"}
                    )
                if not self.SHOPIFY_API_SECRET:
                    raise ShopifyConfigurationError(
                        "SHOPIFY_API_SECRET is required for private app authentication",
                        details={"missing_field": "SHOPIFY_API_SECRET"}
                    )
            elif self.SHOPIFY_AUTH_MODE == "custom_app":
                if not self.SHOPIFY_ACCESS_TOKEN:
                    raise ShopifyConfigurationError(
                        "SHOPIFY_ACCESS_TOKEN is required for custom app authentication",
                        details={"missing_field": "SHOPIFY_ACCESS_TOKEN"}
                    )
            else:
                raise ShopifyConfigurationError(
                    f"Invalid SHOPIFY_AUTH_MODE: {self.SHOPIFY_AUTH_MODE}. Must be 'private_app' or 'custom_app'",
                    details={"invalid_mode": self.SHOPIFY_AUTH_MODE}
                )
        
        return True


# Global settings instance
settings = Settings()

