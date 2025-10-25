"""
Pydantic models for Shopify API interactions
"""
from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field
from datetime import datetime


class Money(BaseModel):
    """Money amount with currency"""
    amount: str
    currency_code: str


class Image(BaseModel):
    """Product image"""
    id: str
    url: str
    alt_text: Optional[str] = None
    width: Optional[int] = None
    height: Optional[int] = None


class ProductVariant(BaseModel):
    """Product variant"""
    id: str
    title: str
    price: Money
    sku: Optional[str] = None
    inventory_quantity: Optional[int] = None
    available_for_sale: bool = True


class Product(BaseModel):
    """Product model"""
    id: str
    title: str
    description: Optional[str] = None
    handle: str
    vendor: Optional[str] = None
    product_type: Optional[str] = None
    tags: List[str] = []
    images: List[Image] = []
    variants: List[ProductVariant] = []
    created_at: datetime
    updated_at: datetime


class Customer(BaseModel):
    """Customer model"""
    id: str
    email: str
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    phone: Optional[str] = None
    accepts_marketing: bool = False
    created_at: datetime
    updated_at: datetime


class Address(BaseModel):
    """Address model"""
    id: str
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    company: Optional[str] = None
    address1: Optional[str] = None
    address2: Optional[str] = None
    city: Optional[str] = None
    province: Optional[str] = None
    country: Optional[str] = None
    zip: Optional[str] = None
    phone: Optional[str] = None


class LineItem(BaseModel):
    """Order line item"""
    id: str
    title: str
    quantity: int
    price: Money
    variant_id: Optional[str] = None
    product_id: Optional[str] = None


class Order(BaseModel):
    """Order model"""
    id: str
    order_number: int
    email: Optional[str] = None
    phone: Optional[str] = None
    total_price: Money
    subtotal_price: Money
    total_tax: Money
    currency: str
    financial_status: str
    fulfillment_status: Optional[str] = None
    line_items: List[LineItem] = []
    shipping_address: Optional[Address] = None
    billing_address: Optional[Address] = None
    created_at: datetime
    updated_at: datetime


class ShopifyResponse(BaseModel):
    """Generic Shopify API response"""
    data: Optional[Dict[str, Any]] = None
    errors: List[Dict[str, Any]] = []
    extensions: Optional[Dict[str, Any]] = None


class ProductsResponse(BaseModel):
    """Products query response"""
    products: List[Product]
    page_info: Optional[Dict[str, Any]] = None


class CustomersResponse(BaseModel):
    """Customers query response"""
    customers: List[Customer]
    page_info: Optional[Dict[str, Any]] = None


class OrdersResponse(BaseModel):
    """Orders query response"""
    orders: List[Order]
    page_info: Optional[Dict[str, Any]] = None


class ProductInput(BaseModel):
    """Input for creating/updating products"""
    title: str
    description: Optional[str] = None
    vendor: Optional[str] = None
    product_type: Optional[str] = None
    tags: List[str] = []


class CustomerInput(BaseModel):
    """Input for creating/updating customers"""
    email: str
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    phone: Optional[str] = None
    accepts_marketing: bool = False


class OrderInput(BaseModel):
    """Input for creating orders"""
    email: Optional[str] = None
    phone: Optional[str] = None
    line_items: List[Dict[str, Any]]
    shipping_address: Optional[Dict[str, Any]] = None
    billing_address: Optional[Dict[str, Any]] = None
