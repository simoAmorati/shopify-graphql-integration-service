"""
Mock Shopify API service for testing and development
"""
import logging
from typing import List, Optional, Dict, Any
from datetime import datetime, timedelta
import random
import string

from models.schema import (
    Product, Customer, Order, ProductsResponse, 
    CustomersResponse, OrdersResponse, Money, Image, 
    ProductVariant, Address, LineItem, CustomerInput,
)

logger = logging.getLogger(__name__)


class ShopifyMock:
    """Mock Shopify API service"""
    
    def __init__(self):
        self.products = self._generate_mock_products()
        self.customers = self._generate_mock_customers()
        self.orders = self._generate_mock_orders()
        logger.info("ShopifyMock initialized with mock data")
    
    def _generate_id(self) -> str:
        """Generate a mock Shopify ID"""
        return f"gid://shopify/{random.choice(['Product', 'Customer', 'Order'])}/{random.randint(100000, 999999)}"
    
    def _generate_mock_products(self) -> List[Product]:
        """Generate mock products"""
        products = []
        product_names = [
            "Wireless Bluetooth Headphones",
            "Smart Fitness Watch",
            "Organic Cotton T-Shirt",
            "Stainless Steel Water Bottle",
            "LED Desk Lamp",
            "Wireless Phone Charger",
            "Canvas Backpack",
            "Ceramic Coffee Mug",
            "Yoga Mat",
            "Bluetooth Speaker"
        ]
        
        for i, name in enumerate(product_names):
            # Generate variants
            variants = []
            for j in range(random.randint(1, 3)):
                variant = ProductVariant(
                    id=self._generate_id(),
                    title=f"Variant {j+1}",
                    price=Money(
                        amount=str(random.randint(20, 200)),
                        currency_code="USD"
                    ),
                    sku=f"SKU-{i}-{j}",
                    inventory_quantity=random.randint(0, 100),
                    available_for_sale=random.choice([True, False])
                )
                variants.append(variant)
            
            # Generate images
            images = []
            for k in range(random.randint(1, 3)):
                image = Image(
                    id=self._generate_id(),
                    url=f"https://example.com/images/product-{i}-{k}.jpg",
                    alt_text=f"Image of {name}",
                    width=800,
                    height=600
                )
                images.append(image)
            
            product = Product(
                id=self._generate_id(),
                title=name,
                description=f"High-quality {name.lower()} with excellent features and durability.",
                handle=name.lower().replace(" ", "-"),
                vendor=random.choice(["TechCorp", "FashionBrand", "HomeGoods", "SportsCo"]),
                product_type=random.choice(["Electronics", "Clothing", "Accessories", "Home"]),
                tags=random.sample(["new", "popular", "sale", "featured", "limited"], random.randint(1, 3)),
                images=images,
                variants=variants,
                created_at=datetime.now() - timedelta(days=random.randint(1, 365)),
                updated_at=datetime.now() - timedelta(days=random.randint(1, 30))
            )
            products.append(product)
        
        return products
    
    def _generate_mock_customers(self) -> List[Customer]:
        """Generate mock customers"""
        customers = []
        first_names = ["John", "Jane", "Mike", "Sarah", "David", "Lisa", "Chris", "Emma"]
        last_names = ["Smith", "Johnson", "Williams", "Brown", "Jones", "Garcia", "Miller", "Davis"]
        
        for i in range(20):
            first_name = random.choice(first_names)
            last_name = random.choice(last_names)
            customer = Customer(
                id=self._generate_id(),
                email=f"{first_name.lower()}.{last_name.lower()}@example.com",
                first_name=first_name,
                last_name=last_name,
                phone=f"+1-{random.randint(200, 999)}-{random.randint(200, 999)}-{random.randint(1000, 9999)}",
                accepts_marketing=random.choice([True, False]),
                created_at=datetime.now() - timedelta(days=random.randint(1, 730)),
                updated_at=datetime.now() - timedelta(days=random.randint(1, 30))
            )
            customers.append(customer)
        
        return customers
    
    def _generate_mock_orders(self) -> List[Order]:
        """Generate mock orders"""
        orders = []
        
        for i in range(15):
            # Generate line items
            line_items = []
            num_items = random.randint(1, 5)
            for j in range(num_items):
                line_item = LineItem(
                    id=self._generate_id(),
                    title=f"Product {j+1}",
                    quantity=random.randint(1, 3),
                    price=Money(
                        amount=str(random.randint(10, 100)),
                        currency_code="USD"
                    ),
                    variant_id=self._generate_id(),
                    product_id=self._generate_id()
                )
                line_items.append(line_item)
            
            # Generate addresses
            shipping_address = Address(
                id=self._generate_id(),
                first_name=random.choice(["John", "Jane", "Mike", "Sarah"]),
                last_name=random.choice(["Smith", "Johnson", "Williams", "Brown"]),
                address1=f"{random.randint(100, 9999)} Main St",
                city=random.choice(["New York", "Los Angeles", "Chicago", "Houston", "Phoenix"]),
                province=random.choice(["NY", "CA", "IL", "TX", "AZ"]),
                country="United States",
                zip=f"{random.randint(10000, 99999)}",
                phone=f"+1-{random.randint(200, 999)}-{random.randint(200, 999)}-{random.randint(1000, 9999)}"
            )
            
            billing_address = Address(
                id=self._generate_id(),
                first_name=shipping_address.first_name,
                last_name=shipping_address.last_name,
                address1=shipping_address.address1,
                city=shipping_address.city,
                province=shipping_address.province,
                country=shipping_address.country,
                zip=shipping_address.zip,
                phone=shipping_address.phone
            )
            
            # Calculate totals
            subtotal = sum(int(item.price.amount) * item.quantity for item in line_items)
            tax = int(subtotal * 0.08)  # 8% tax
            total = subtotal + tax
            
            order = Order(
                id=self._generate_id(),
                order_number=random.randint(1000, 9999),
                email=f"customer{i}@example.com",
                phone=f"+1-{random.randint(200, 999)}-{random.randint(200, 999)}-{random.randint(1000, 9999)}",
                total_price=Money(amount=str(total), currency_code="USD"),
                subtotal_price=Money(amount=str(subtotal), currency_code="USD"),
                total_tax=Money(amount=str(tax), currency_code="USD"),
                currency="USD",
                financial_status=random.choice(["paid", "pending", "partially_paid", "refunded"]),
                fulfillment_status=random.choice(["fulfilled", "partial", "unfulfilled", None]),
                line_items=line_items,
                shipping_address=shipping_address,
                billing_address=billing_address,
                created_at=datetime.now() - timedelta(days=random.randint(1, 180)),
                updated_at=datetime.now() - timedelta(days=random.randint(1, 30))
            )
            orders.append(order)
        
        return orders
    
    async def get_products(self, id: int = None, first: int = 10, after: Optional[str] = None) -> ProductsResponse:
        """Get mock products"""
        logger.info(f"Mock: Getting {first} products for id {id}")
        if id:
            return ProductsResponse(
                products=[product for product in self.products if product.id == id],
                page_info=None
            )
        # Simple pagination simulation
        start_index = 0
        if after:
            try:
                start_index = int(after)
            except ValueError:
                start_index = 0
        
        end_index = min(start_index + first, len(self.products))
        products = self.products[start_index:end_index]
        
        has_next_page = end_index < len(self.products)
        has_previous_page = start_index > 0
        
        page_info = {
            "hasNextPage": has_next_page,
            "hasPreviousPage": has_previous_page,
            "startCursor": str(start_index),
            "endCursor": str(end_index - 1) if end_index > 0 else None
        }
        
        return ProductsResponse(
            products=products,
            page_info=page_info
        )
    
    async def get_customers(self, first: int = 10, after: Optional[str] = None) -> CustomersResponse:
        """Get mock customers"""
        logger.info(f"Mock: Getting {first} customers")
        
        # Simple pagination simulation
        start_index = 0
        if after:
            try:
                start_index = int(after)
            except ValueError:
                start_index = 0
        
        end_index = min(start_index + first, len(self.customers))
        customers = self.customers[start_index:end_index]
        
        has_next_page = end_index < len(self.customers)
        has_previous_page = start_index > 0
        
        page_info = {
            "hasNextPage": has_next_page,
            "hasPreviousPage": has_previous_page,
            "startCursor": str(start_index),
            "endCursor": str(end_index - 1) if end_index > 0 else None
        }
        
        return CustomersResponse(
            customers=customers,
            page_info=page_info
        )
    
    async def get_orders(self, first: int = 10, after: Optional[str] = None) -> OrdersResponse:
        """Get mock orders"""
        logger.info(f"Mock: Getting {first} orders")
        
        # Simple pagination simulation
        start_index = 0
        if after:
            try:
                start_index = int(after)
            except ValueError:
                start_index = 0
        
        end_index = min(start_index + first, len(self.orders))
        orders = self.orders[start_index:end_index]
        
        has_next_page = end_index < len(self.orders)
        has_previous_page = start_index > 0
        
        page_info = {
            "hasNextPage": has_next_page,
            "hasPreviousPage": has_previous_page,
            "startCursor": str(start_index),
            "endCursor": str(end_index - 1) if end_index > 0 else None
        }
        
        return OrdersResponse(
            orders=orders,
            page_info=page_info
        )
    
    async def create_customer(self, customer_input: CustomerInput) -> Customer:
        """Create a new mock customer"""
        
        logger.info(f"Mock: Creating customer with email {customer_input.email}")
        
        # Generate a new customer
        new_customer = Customer(
            id=self._generate_id(),
            email=customer_input.email,
            first_name=customer_input.first_name,
            last_name=customer_input.last_name,
            phone=customer_input.phone,
            accepts_marketing=customer_input.accepts_marketing,
            created_at=datetime.now(),
            updated_at=datetime.now()
        )
        
        # Add to mock customers list
        self.customers.append(new_customer)
        
        logger.info(f"Mock: Created customer with ID {new_customer.id}")
        return new_customer