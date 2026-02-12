# Database Diagram Examples

## E-Commerce Database -- ERD

A comprehensive e-commerce schema with customers, products, orders, and reviews.

```erd
[Customer]
*id
username
email
password_hash
first_name
last_name
created_at

[Product]
*id
name
description
price
stock_quantity
category
created_at

[Order]
*id
+customer_id
total_amount
status
shipping_address
created_at

[OrderItem]
*id
+order_id
+product_id
quantity
unit_price

[Payment]
*id
+order_id
amount
method
status
transaction_id
processed_at

[Review]
*id
+product_id
+customer_id
rating
comment
created_at

Customer 1--* Order
Order 1--* OrderItem
Product 1--* OrderItem
Order 1--1 Payment
Product 1--* Review
Customer 1--* Review
```

**Using the template:**

```json
{
  "tool": "generate_from_template",
  "arguments": {
    "template_name": "ecommerce-database",
    "variables": {
      "include_reviews": true,
      "include_wishlists": true
    }
  }
}
```

## Blog Platform -- ERD

A blog schema with users, posts, comments, tags, and media.

```erd
[User]
*id
username
email
password_hash
bio
avatar_url
created_at

[Post]
*id
+author_id
title
content
slug
status
published_at
created_at
updated_at

[Comment]
*id
+post_id
+author_id
content
created_at

[Tag]
*id
name
slug

[PostTag]
*id
+post_id
+tag_id

[Media]
*id
+post_id
filename
url
mime_type
size_bytes
created_at

User 1--* Post
Post 1--* Comment
User 1--* Comment
Post 1--* PostTag
Tag 1--* PostTag
Post 1--* Media
```

**Using the template:**

```json
{
  "tool": "generate_from_template",
  "arguments": {
    "template_name": "blog-database",
    "variables": {
      "include_comments": true,
      "include_tags": true,
      "include_media": true
    }
  }
}
```

## Multi-Tenant SaaS -- ERD

A SaaS schema with organizations, users, memberships, and billing.

```erd
[Organization]
*id
name
slug
plan
created_at

[User]
*id
username
email
password_hash
created_at

[Membership]
*id
+organization_id
+user_id
role
invited_at
accepted_at

[Subscription]
*id
+organization_id
plan
status
start_date
end_date

[Invoice]
*id
+subscription_id
amount
currency
status
issued_at
paid_at

[AuditLog]
*id
+organization_id
+user_id
action
resource_type
resource_id
timestamp

Organization 1--* Membership
User 1--* Membership
Organization 1--* Subscription
Subscription 1--* Invoice
Organization 1--* AuditLog
User 1--* AuditLog
```

## Social Network -- ERD

A social networking schema with profiles, posts, friendships, and messages.

```erd
[User]
*id
username
email
password_hash
created_at

[Profile]
*id
+user_id
display_name
bio
avatar_url
location

[Post]
*id
+author_id
content
media_url
created_at

[Like]
*id
+post_id
+user_id
created_at

[Friendship]
*id
+requester_id
+addressee_id
status
created_at

[Message]
*id
+sender_id
+receiver_id
content
read_at
created_at

User 1--1 Profile
User 1--* Post
Post 1--* Like
User 1--* Like
User 1--* Friendship
User 1--* Message
```

## Mermaid ERD Alternative

For users who prefer Mermaid syntax:

```mermaid
erDiagram
    CUSTOMER ||--o{ ORDER : places
    ORDER ||--|{ ORDER_ITEM : contains
    PRODUCT ||--o{ ORDER_ITEM : "ordered in"
    ORDER ||--|| PAYMENT : "paid by"

    CUSTOMER {
        int id PK
        string username
        string email
        datetime created_at
    }

    ORDER {
        int id PK
        int customer_id FK
        decimal total
        string status
        datetime created_at
    }

    PRODUCT {
        int id PK
        string name
        decimal price
        int stock
    }

    ORDER_ITEM {
        int id PK
        int order_id FK
        int product_id FK
        int quantity
        decimal price
    }

    PAYMENT {
        int id PK
        int order_id FK
        decimal amount
        string method
        string status
    }
```

**Usage:**

```json
{
  "tool": "generate_diagram",
  "arguments": {
    "diagram_type": "mermaid",
    "source": "<mermaid source above>"
  }
}
```
