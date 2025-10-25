"""
GraphQL fragments and queries for Shopify API
Using named fragments to avoid duplication and ad-hoc string building
"""

# ============================================================
# FRAGMENTS
# ============================================================

MONEY_FRAGMENT = """
fragment MoneyFields on MoneyV2 {
    amount
    currencyCode
}
"""

IMAGE_FRAGMENT = """
fragment ImageFields on Image {
    id
    url
    altText
    width
    height
}
"""

PRODUCT_VARIANT_FRAGMENT = """
fragment ProductVariantFields on ProductVariant {
    id
    title
    price
    sku
    inventoryQuantity
    availableForSale
}
"""

PRODUCT_FRAGMENT = """
fragment ProductFields on Product {
    id
    title
    description
    handle
    vendor
    productType
    tags
    createdAt
    updatedAt
    images(first: 10) {
        edges {
            node {
                ...ImageFields
            }
        }
    }
    variants(first: 10) {
        edges {
            node {
                ...ProductVariantFields
            }
        }
    }
}
"""

CUSTOMER_FRAGMENT = """
fragment CustomerFields on Customer {
    id
    email
    firstName
    lastName
    phone
    acceptsMarketing
    createdAt
    updatedAt
}
"""

ADDRESS_FRAGMENT = """
fragment AddressFields on MailingAddress {
    id
    firstName
    lastName
    company
    address1
    address2
    city
    province
    country
    zip
    phone
}
"""

LINE_ITEM_FRAGMENT = """
fragment LineItemFields on LineItem {
    id
    title
    quantity
    originalUnitPriceSet {
        shopMoney {
            ...MoneyFields
        }
    }
    variant {
        id
    }
    product {
        id
    }
}
"""

ORDER_FRAGMENT = """
fragment OrderFields on Order {
    id
    orderNumber
    email
    phone
    totalPriceSet {
        shopMoney {
            ...MoneyFields
        }
    }
    subtotalPriceSet {
        shopMoney {
            ...MoneyFields
        }
    }
    totalTaxSet {
        shopMoney {
            ...MoneyFields
        }
    }
    currencyCode
    financialStatus
    fulfillmentStatus
    createdAt
    updatedAt
    lineItems(first: 10) {
        edges {
            node {
                ...LineItemFields
            }
        }
    }
    shippingAddress {
        ...AddressFields
    }
    billingAddress {
        ...AddressFields
    }
}
"""

PAGE_INFO_FRAGMENT = """
fragment PageInfoFields on PageInfo {
    hasNextPage
    hasPreviousPage
    startCursor
    endCursor
}
"""

# ============================================================
# QUERIES
# ============================================================

GET_PRODUCTS_QUERY = """
query getProducts($first: Int!, $after: String) {
    products(first: $first, after: $after) {
        edges {
            node {
                ...ProductFields
            }
        }
        pageInfo {
            ...PageInfoFields
        }
    }
}

""" + IMAGE_FRAGMENT + PRODUCT_VARIANT_FRAGMENT + PRODUCT_FRAGMENT + PAGE_INFO_FRAGMENT

GET_CUSTOMERS_QUERY = """
query getCustomers($first: Int!, $after: String) {
    customers(first: $first, after: $after) {
        edges {
            node {
                ...CustomerFields
            }
        }
        pageInfo {
            ...PageInfoFields
        }
    }
}

""" + CUSTOMER_FRAGMENT + PAGE_INFO_FRAGMENT

GET_ORDERS_QUERY = """
query getOrders($first: Int!, $after: String) {
    orders(first: $first, after: $after) {
        edges {
            node {
                ...OrderFields
            }
        }
        pageInfo {
            ...PageInfoFields
        }
    }
}

""" + MONEY_FRAGMENT + ADDRESS_FRAGMENT + LINE_ITEM_FRAGMENT + ORDER_FRAGMENT + PAGE_INFO_FRAGMENT

# ============================================================
# MUTATIONS
# ============================================================

CREATE_CUSTOMER_MUTATION = """
mutation customerCreate($input: CustomerInput!) {
    customerCreate(input: $input) {
        customer {
            ...CustomerFields
        }
        userErrors {
            field
            message
        }
    }
}

""" + CUSTOMER_FRAGMENT

