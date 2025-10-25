"""
Strawberry GraphQL schema definitions
"""
import strawberry
from typing import List, Optional
from datetime import datetime

from models.schema import Product, Customer, Order, Money, Image, ProductVariant, Address, LineItem


@strawberry.type
class MoneyType:
    amount: str
    currency_code: str


@strawberry.type
class ImageType:
    id: str
    url: str
    alt_text: Optional[str] = None
    width: Optional[int] = None
    height: Optional[int] = None


@strawberry.type
class ProductVariantType:
    id: str
    title: str
    price: MoneyType
    sku: Optional[str] = None
    inventory_quantity: Optional[int] = None
    available_for_sale: bool = True


@strawberry.type
class ProductType:
    id: str
    title: str
    description: Optional[str] = None
    handle: str
    vendor: Optional[str] = None
    product_type: Optional[str] = None
    tags: List[str]
    images: List[ImageType]
    variants: List[ProductVariantType]
    created_at: datetime
    updated_at: datetime


@strawberry.type
class CustomerType:
    id: str
    email: str
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    phone: Optional[str] = None
    accepts_marketing: bool = False
    created_at: datetime
    updated_at: datetime


@strawberry.type
class AddressType:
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


@strawberry.type
class LineItemType:
    id: str
    title: str
    quantity: int
    price: MoneyType
    variant_id: Optional[str] = None
    product_id: Optional[str] = None


@strawberry.type
class OrderType:
    id: str
    order_number: int
    email: Optional[str] = None
    phone: Optional[str] = None
    total_price: MoneyType
    subtotal_price: MoneyType
    total_tax: MoneyType
    currency: str
    financial_status: str
    fulfillment_status: Optional[str] = None
    line_items: List[LineItemType]
    shipping_address: Optional[AddressType] = None
    billing_address: Optional[AddressType] = None
    created_at: datetime
    updated_at: datetime


@strawberry.type
class PageInfoType:
    has_next_page: bool
    has_previous_page: bool
    start_cursor: Optional[str] = None
    end_cursor: Optional[str] = None


@strawberry.type
class ProductsResponseType:
    products: List[ProductType]
    page_info: Optional[PageInfoType] = None


@strawberry.type
class CustomersResponseType:
    customers: List[CustomerType]
    page_info: Optional[PageInfoType] = None


@strawberry.type
class OrdersResponseType:
    orders: List[OrderType]
    page_info: Optional[PageInfoType] = None


@strawberry.input
class CustomerInputType:
    email: str
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    phone: Optional[str] = None
    accepts_marketing: bool = False


def convert_money(money: Money) -> MoneyType:
    """Convert Pydantic Money to Strawberry MoneyType"""
    return MoneyType(
        amount=money.amount,
        currency_code=money.currency_code
    )


def convert_image(image: Image) -> ImageType:
    """Convert Pydantic Image to Strawberry ImageType"""
    return ImageType(
        id=image.id,
        url=image.url,
        alt_text=image.alt_text,
        width=image.width,
        height=image.height
    )


def convert_product_variant(variant: ProductVariant) -> ProductVariantType:
    """Convert Pydantic ProductVariant to Strawberry ProductVariantType"""
    return ProductVariantType(
        id=variant.id,
        title=variant.title,
        price=convert_money(variant.price),
        sku=variant.sku,
        inventory_quantity=variant.inventory_quantity,
        available_for_sale=variant.available_for_sale
    )


def convert_product(product: Product) -> ProductType:
    """Convert Pydantic Product to Strawberry ProductType"""
    return ProductType(
        id=product.id,
        title=product.title,
        description=product.description,
        handle=product.handle,
        vendor=product.vendor,
        product_type=product.product_type,
        tags=product.tags,
        images=[convert_image(img) for img in product.images],
        variants=[convert_product_variant(var) for var in product.variants],
        created_at=product.created_at,
        updated_at=product.updated_at
    )


def convert_customer(customer: Customer) -> CustomerType:
    """Convert Pydantic Customer to Strawberry CustomerType"""
    return CustomerType(
        id=customer.id,
        email=customer.email,
        first_name=customer.first_name,
        last_name=customer.last_name,
        phone=customer.phone,
        accepts_marketing=customer.accepts_marketing,
        created_at=customer.created_at,
        updated_at=customer.updated_at
    )


def convert_address(address: Address) -> AddressType:
    """Convert Pydantic Address to Strawberry AddressType"""
    return AddressType(
        id=address.id,
        first_name=address.first_name,
        last_name=address.last_name,
        company=address.company,
        address1=address.address1,
        address2=address.address2,
        city=address.city,
        province=address.province,
        country=address.country,
        zip=address.zip,
        phone=address.phone
    )


def convert_line_item(line_item: LineItem) -> LineItemType:
    """Convert Pydantic LineItem to Strawberry LineItemType"""
    return LineItemType(
        id=line_item.id,
        title=line_item.title,
        quantity=line_item.quantity,
        price=convert_money(line_item.price),
        variant_id=line_item.variant_id,
        product_id=line_item.product_id
    )


def convert_order(order: Order) -> OrderType:
    """Convert Pydantic Order to Strawberry OrderType"""
    return OrderType(
        id=order.id,
        order_number=order.order_number,
        email=order.email,
        phone=order.phone,
        total_price=convert_money(order.total_price),
        subtotal_price=convert_money(order.subtotal_price),
        total_tax=convert_money(order.total_tax),
        currency=order.currency,
        financial_status=order.financial_status,
        fulfillment_status=order.fulfillment_status,
        line_items=[convert_line_item(item) for item in order.line_items],
        shipping_address=convert_address(order.shipping_address) if order.shipping_address else None,
        billing_address=convert_address(order.billing_address) if order.billing_address else None,
        created_at=order.created_at,
        updated_at=order.updated_at
    )
