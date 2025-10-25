"""
FastAPI application with Strawberry GraphQL
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import strawberry
from strawberry.fastapi import GraphQLRouter
import logging

from typing import Optional
from fastapi import Query

from core.config import settings
from core.logging_config import setup_logging
from api.graphql_resolvers import schema
from core.exceptions import ShopifyConfigurationError

from shopify_utility.shopify_service import ShopifyService

# Setup logging
logger = setup_logging()

# Validate configuration
try:
    settings.validate()
    logger.info("Configuration validated successfully")
except ShopifyConfigurationError as e:
    logger.error(f"Configuration error: {e}")
    raise
except Exception as e:
    logger.error(f"Unexpected error during configuration: {e}")
    raise



# Create FastAPI app
app = FastAPI(
    title=settings.API_TITLE,
    description=settings.API_DESCRIPTION,
    version=settings.API_VERSION
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure this properly for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Create GraphQL router
graphql_app = GraphQLRouter(schema)

# Add GraphQL endpoint
app.include_router(graphql_app, prefix="/graphql")

service = ShopifyService()


@app.get("/products")
async def get_products(
    first: int = Query(10, description="Number of products to fetch"),
    after: Optional[str] = Query(None, description="Cursor for pagination")
):
    """Get products with optional pagination parameters"""
    products = await service.get_products(first=first, after=after)
    return {"message": "products fetched successfully", "products": products}
    

@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "Shopify GraphQL Service",
        "version": settings.API_VERSION,
        "graphql_endpoint": "/graphql",
        "using_mock_api": settings.USE_MOCK_API
    }


@app.get("/health")
async def health():
    """Health check endpoint"""
    return {"status": "healthy"}


@app.get("/config")
async def get_config():
    """Get current configuration (without sensitive data)"""
    return {
        "use_mock_api": settings.USE_MOCK_API,
        "shopify_api_version": settings.SHOPIFY_API_VERSION,
        "log_level": settings.LOG_LEVEL,
        "host": settings.HOST,
        "port": settings.PORT
    }


if __name__ == "__main__":
    import uvicorn
    
    logger.info(f"Starting server on {settings.HOST}:{settings.PORT}")
    logger.info(f"GraphQL endpoint: http://{settings.HOST}:{settings.PORT}/graphql")
    logger.info(f"Using mock API: {settings.USE_MOCK_API}")
    
    uvicorn.run(
        "main:app",
        host=settings.HOST,
        port=settings.PORT,
        reload=True,
        log_level=settings.LOG_LEVEL.lower()
    )