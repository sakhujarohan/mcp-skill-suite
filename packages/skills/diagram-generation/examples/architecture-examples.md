# Architecture Diagram Examples

## C4 Container Diagram -- E-Commerce Platform

A C4 container-level diagram showing the major containers in an e-commerce system.

```plantuml
@startuml
!include https://raw.githubusercontent.com/plantuml-stdlib/C4-PlantUML/master/C4_Container.puml

Person(customer, "Customer", "Browses products and places orders")
Person(admin, "Admin", "Manages products and orders")

System_Boundary(ecommerce, "E-Commerce Platform") {
    Container(web, "Web Application", "React", "Product catalog and checkout UI")
    Container(admin_ui, "Admin Dashboard", "React", "Order and product management")
    Container(api, "API Gateway", "Node.js/Express", "Routes requests, handles auth")
    Container(products, "Product Service", "Python/FastAPI", "Product catalog and inventory")
    Container(orders, "Order Service", "Python/FastAPI", "Order processing and tracking")
    Container(payments, "Payment Service", "Python/FastAPI", "Payment processing")
    Container(notifications, "Notification Service", "Python/FastAPI", "Email and push notifications")
    ContainerDb(db, "Database", "PostgreSQL", "Products, orders, users")
    Container(cache, "Cache", "Redis", "Session and product cache")
    Container(queue, "Message Queue", "RabbitMQ", "Async event processing")
}

System_Ext(stripe, "Stripe", "Payment processing")
System_Ext(email, "SendGrid", "Email delivery")

Rel(customer, web, "Uses", "HTTPS")
Rel(admin, admin_ui, "Uses", "HTTPS")
Rel(web, api, "Calls", "REST/HTTPS")
Rel(admin_ui, api, "Calls", "REST/HTTPS")
Rel(api, products, "Routes to", "HTTP")
Rel(api, orders, "Routes to", "HTTP")
Rel(api, cache, "Reads", "Redis protocol")
Rel(products, db, "Reads/Writes", "SQL")
Rel(orders, db, "Reads/Writes", "SQL")
Rel(orders, payments, "Calls", "HTTP")
Rel(orders, queue, "Publishes events", "AMQP")
Rel(payments, stripe, "Processes payments", "HTTPS")
Rel(notifications, queue, "Consumes events", "AMQP")
Rel(notifications, email, "Sends emails", "HTTPS")

@enduml
```

**Usage with the MCP server:**

```json
{
  "tool": "generate_diagram",
  "arguments": {
    "diagram_type": "c4plantuml",
    "source": "<source above>",
    "output_format": "svg"
  }
}
```

## Microservices Architecture -- Using Template

Generate a microservices diagram using the built-in template:

```json
{
  "tool": "generate_from_template",
  "arguments": {
    "template_name": "microservices-basic",
    "variables": {
      "services": ["auth", "users", "products", "orders", "payments"],
      "database": "PostgreSQL",
      "message_queue": "Kafka"
    }
  }
}
```

## Three-Tier Web Application

A classic three-tier architecture using C4 PlantUML.

```plantuml
@startuml
!include https://raw.githubusercontent.com/plantuml-stdlib/C4-PlantUML/master/C4_Container.puml

Person(user, "User", "Application user")

System_Boundary(app, "Web Application") {
    Container(web, "Presentation Tier", "React/Next.js", "Server-side rendered UI")
    Container(api, "Application Tier", "Python/Django", "Business logic and REST API")
    ContainerDb(db, "Data Tier", "PostgreSQL", "Persistent data storage")
    ContainerDb(cache, "Cache", "Redis", "Session and query cache")
}

Rel(user, web, "Browses", "HTTPS")
Rel(web, api, "Calls", "REST/HTTPS")
Rel(api, db, "Queries", "SQL/TLS")
Rel(api, cache, "Caches", "Redis protocol")

@enduml
```

## Serverless Architecture -- AWS

An AWS serverless architecture using PlantUML.

```plantuml
@startuml
!include https://raw.githubusercontent.com/plantuml-stdlib/C4-PlantUML/master/C4_Container.puml

Person(user, "User", "Mobile or web user")

System_Boundary(aws, "AWS") {
    Container(cdn, "CloudFront", "CDN", "Static asset delivery")
    Container(apigw, "API Gateway", "AWS", "REST API entry point")
    Container(auth_fn, "Auth Lambda", "Python", "Authentication and authorization")
    Container(api_fn, "API Lambda", "Python", "Business logic")
    Container(worker_fn, "Worker Lambda", "Python", "Background processing")
    ContainerDb(dynamo, "DynamoDB", "NoSQL", "Application data")
    Container(s3, "S3", "Object Storage", "File uploads and static assets")
    Container(sqs, "SQS", "Queue", "Async task queue")
    Container(sns, "SNS", "Pub/Sub", "Event notifications")
}

Rel(user, cdn, "Loads UI", "HTTPS")
Rel(user, apigw, "API calls", "HTTPS")
Rel(apigw, auth_fn, "Authorizes", "Invoke")
Rel(apigw, api_fn, "Handles request", "Invoke")
Rel(api_fn, dynamo, "Reads/Writes", "AWS SDK")
Rel(api_fn, s3, "Stores files", "AWS SDK")
Rel(api_fn, sqs, "Enqueues work", "AWS SDK")
Rel(sqs, worker_fn, "Triggers", "Event")
Rel(worker_fn, dynamo, "Updates", "AWS SDK")
Rel(worker_fn, sns, "Publishes", "AWS SDK")

@enduml
```

## GraphViz -- Dependency Graph

A service dependency graph using GraphViz DOT language.

```dot
digraph ServiceDeps {
    rankdir=LR
    node [shape=box, style=filled, fillcolor="#E8F4FD", fontname="Helvetica"]

    api_gateway [label="API Gateway"]
    auth [label="Auth Service"]
    users [label="User Service"]
    products [label="Product Service"]
    orders [label="Order Service"]
    payments [label="Payment Service"]
    notifications [label="Notification Service"]

    node [shape=cylinder, fillcolor="#FFF3E0"]
    postgres [label="PostgreSQL"]
    redis [label="Redis"]

    node [shape=ellipse, fillcolor="#F3E5F5"]
    rabbitmq [label="RabbitMQ"]

    api_gateway -> auth
    api_gateway -> users
    api_gateway -> products
    api_gateway -> orders

    auth -> postgres
    auth -> redis
    users -> postgres
    products -> postgres
    products -> redis
    orders -> postgres
    orders -> payments
    orders -> rabbitmq

    payments -> postgres
    notifications -> rabbitmq
}
```

**Usage:**

```json
{
  "tool": "generate_diagram",
  "arguments": {
    "diagram_type": "graphviz",
    "source": "<source above>"
  }
}
```
