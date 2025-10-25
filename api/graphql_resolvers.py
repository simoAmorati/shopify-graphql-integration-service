"""
Strawberry GraphQL resolvers
"""
from pydantic_core.core_schema import nullable_schema
import strawberry
from typing import Optional
import logging

from .graphql_schema import (
    ProductType, CustomerType, OrderType, ProductsResponseType, 
    CustomersResponseType, OrdersResponseType, PageInfoType, CustomerInputType,
    convert_product, convert_customer, convert_order
)
from models.schema import CustomerInput
from shopify_utility.shopify_service import ShopifyService
from core.exceptions import (
    ShopifyError,
    ShopifyAPIError,
    ShopifyGraphQLError,
    ShopifyValidationError,
    ShopifyAuthenticationError,
    ShopifyRateLimitError
)

logger = logging.getLogger(__name__)

#create ShopifyService
service = ShopifyService()

@strawberry.type
class Query:
    """GraphQL Query resolvers"""
    
    @strawberry.field
    async def products(
        self,
        id: int = None,
        first: int = 10, 
        after: Optional[str] = None
    ) -> ProductsResponseType:
        """Get products from Shopify"""
        try:
            logger.info(f"GraphQL: Getting {first} products")
            response = await service.get_products(id=id, first=first, after=after)
            
            products = [convert_product(product) for product in response.products]
            
            page_info = None
            if response.page_info:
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
        except ShopifyAuthenticationError as e:
            logger.error(f"Authentication error in products query: {e}")
            raise Exception(f"Authentication failed: {e.message}")
        except ShopifyRateLimitError as e:
            logger.warning(f"Rate limit error in products query: {e}")
            raise Exception(f"Rate limit exceeded. Please try again later.")
        except ShopifyGraphQLError as e:
            logger.error(f"GraphQL error in products query: {e}")
            raise Exception(f"GraphQL error: {e.message}")
        except ShopifyError as e:
            logger.error(f"Shopify error in products query: {e}")
            raise Exception(f"Shopify API error: {e.message}")
        except Exception as e:
            logger.error(f"Unexpected error in products query: {e}", exc_info=True)
            raise Exception(f"An unexpected error occurred: {str(e)}")
    
    @strawberry.field
    async def customers(
        self, 
        first: int = 10, 
        after: Optional[str] = None
    ) -> CustomersResponseType:
        """Get customers from Shopify"""
        try:
            logger.info(f"GraphQL: Getting {first} customers")
            response = await service.get_customers(first=first, after=after)
            
            customers = [convert_customer(customer) for customer in response.customers]
            
            page_info = None
            if response.page_info:
                page_info = PageInfoType(
                    has_next_page=response.page_info.get("hasNextPage", False),
                    has_previous_page=response.page_info.get("hasPreviousPage", False),
                    start_cursor=response.page_info.get("startCursor"),
                    end_cursor=response.page_info.get("endCursor")
                )
            
            return CustomersResponseType(
                customers=customers,
                page_info=page_info
            )
        except ShopifyAuthenticationError as e:
            logger.error(f"Authentication error in customers query: {e}")
            raise Exception(f"Authentication failed: {e.message}")
        except ShopifyRateLimitError as e:
            logger.warning(f"Rate limit error in customers query: {e}")
            raise Exception(f"Rate limit exceeded. Please try again later.")
        except ShopifyGraphQLError as e:
            logger.error(f"GraphQL error in customers query: {e}")
            raise Exception(f"GraphQL error: {e.message}")
        except ShopifyError as e:
            logger.error(f"Shopify error in customers query: {e}")
            raise Exception(f"Shopify API error: {e.message}")
        except Exception as e:
            logger.error(f"Unexpected error in customers query: {e}", exc_info=True)
            raise Exception(f"An unexpected error occurred: {str(e)}")
    
    @strawberry.field
    async def orders(
        self, 
        first: int = 10, 
        after: Optional[str] = None
    ) -> OrdersResponseType:
        """Get orders from Shopify"""
        try:
            logger.info(f"GraphQL: Getting {first} orders")
            response = await service.get_orders(first=first, after=after)
            
            orders = [convert_order(order) for order in response.orders]
            
            page_info = None
            if response.page_info:
                page_info = PageInfoType(
                    has_next_page=response.page_info.get("hasNextPage", False),
                    has_previous_page=response.page_info.get("hasPreviousPage", False),
                    start_cursor=response.page_info.get("startCursor"),
                    end_cursor=response.page_info.get("endCursor")
                )
            
            return OrdersResponseType(
                orders=orders,
                page_info=page_info
            )
        except ShopifyAuthenticationError as e:
            logger.error(f"Authentication error in orders query: {e}")
            raise Exception(f"Authentication failed: {e.message}")
        except ShopifyRateLimitError as e:
            logger.warning(f"Rate limit error in orders query: {e}")
            raise Exception(f"Rate limit exceeded. Please try again later.")
        except ShopifyGraphQLError as e:
            logger.error(f"GraphQL error in orders query: {e}")
            raise Exception(f"GraphQL error: {e.message}")
        except ShopifyError as e:
            logger.error(f"Shopify error in orders query: {e}")
            raise Exception(f"Shopify API error: {e.message}")
        except Exception as e:
            logger.error(f"Unexpected error in orders query: {e}", exc_info=True)
            raise Exception(f"An unexpected error occurred: {str(e)}")
    
    @strawberry.field
    async def health(self) -> str:
        """Health check endpoint"""
        return "OK"

@strawberry.type
class Mutation:
    @strawberry.mutation
    async def add_customer(
        self, 
        new_customer: CustomerInputType
    ) -> CustomerType:
        """Create a new customer in Shopify"""
        try:
            logger.info(f"GraphQL: creating customer with email {new_customer.email}")
            
            # Convert Strawberry input to Pydantic input
            customer_input = CustomerInput(
                email=new_customer.email,
                first_name=new_customer.first_name,
                last_name=new_customer.last_name,
                phone=new_customer.phone,
                accepts_marketing=new_customer.accepts_marketing
            )
            
            customer = await service.create_customer(customer_input)
            return convert_customer(customer)

        except ShopifyValidationError as e:
            logger.error(f"Validation error in customer mutation: {e}")
            raise Exception(f"Validation error: {str(e)}")
        except ShopifyAuthenticationError as e:
            logger.error(f"Authentication error in customer mutation: {e}")
            raise Exception(f"Authentication failed: {e.message}")
        except ShopifyRateLimitError as e:
            logger.warning(f"Rate limit error in customer mutation: {e}")
            raise Exception(f"Rate limit exceeded. Please try again later.")
        except ShopifyGraphQLError as e:
            logger.error(f"GraphQL error in customer mutation: {e}")
            raise Exception(f"GraphQL error: {e.message}")
        except ShopifyError as e:
            logger.error(f"Shopify error in customer mutation: {e}")
            raise Exception(f"Shopify API error: {e.message}")
        except Exception as e:
            logger.error(f"Unexpected error in customer mutation: {e}", exc_info=True)
            raise Exception(f"An unexpected error occurred: {str(e)}")

# Create the schema
schema = strawberry.Schema(query=Query, mutation=Mutation)
