# Workflow Diagram Examples

## User Authentication Flow -- Sequence Diagram

A JWT-based authentication sequence using PlantUML.

```plantuml
@startuml
actor User
participant "Web App" as Web
participant "API Gateway" as Gateway
participant "Auth Service" as Auth
database "User DB" as DB
participant "Token Store" as TokenStore

User -> Web: Enter credentials
Web -> Gateway: POST /auth/login\n(email, password)
Gateway -> Auth: Forward request
Auth -> DB: Query user by email
DB --> Auth: User record

alt Valid credentials
    Auth -> Auth: Verify password hash
    Auth -> Auth: Generate JWT access token
    Auth -> Auth: Generate refresh token
    Auth -> TokenStore: Store refresh token
    Auth --> Gateway: 200 OK\n{access_token, refresh_token}
    Gateway --> Web: Forward response
    Web -> Web: Store tokens
    Web --> User: Redirect to dashboard
else Invalid credentials
    Auth --> Gateway: 401 Unauthorized
    Gateway --> Web: Forward error
    Web --> User: Show error message
end

== Token Refresh ==

User -> Web: Action (token expired)
Web -> Gateway: POST /auth/refresh\n{refresh_token}
Gateway -> Auth: Forward request
Auth -> TokenStore: Validate refresh token
TokenStore --> Auth: Token valid
Auth -> Auth: Generate new access token
Auth --> Gateway: 200 OK\n{access_token}
Gateway --> Web: Forward response
Web --> User: Continue action

@enduml
```

**Using the template:**

```json
{
  "tool": "generate_from_template",
  "arguments": {
    "template_name": "user-authentication",
    "variables": {
      "auth_type": "JWT"
    }
  }
}
```

## Order Fulfillment -- Sequence Diagram

An e-commerce order processing flow.

```plantuml
@startuml
actor Customer
participant "Web Store" as Web
participant "Order Service" as Orders
participant "Inventory Service" as Inventory
participant "Payment Service" as Payment
database "Database" as DB
participant "Notification Service" as Notify
participant "Shipping Service" as Shipping

Customer -> Web: Place order
Web -> Orders: POST /orders\n{items, shipping_info}
Orders -> Inventory: Check stock
Inventory -> DB: Query inventory
DB --> Inventory: Stock levels

alt All items in stock
    Inventory --> Orders: Stock confirmed
    Orders -> Payment: Process payment
    Payment -> Payment: Charge card
    alt Payment successful
        Payment --> Orders: Payment confirmed
        Orders -> DB: Save order (status=confirmed)
        Orders -> Notify: Send confirmation
        Notify --> Customer: Order confirmation email
        Orders -> Shipping: Create shipment
        Shipping --> Orders: Tracking number
        Orders -> DB: Update order (tracking)
        Orders --> Web: 201 Created\n{order_id, tracking}
        Web --> Customer: Order confirmed
    else Payment failed
        Payment --> Orders: Payment declined
        Orders -> Inventory: Release reservation
        Orders --> Web: 402 Payment Required
        Web --> Customer: Payment failed
    end
else Items out of stock
    Inventory --> Orders: Insufficient stock
    Orders --> Web: 409 Conflict
    Web --> Customer: Items unavailable
end

@enduml
```

## CI/CD Pipeline -- Flowchart (Mermaid)

A typical CI/CD pipeline with build, test, and deploy stages.

```mermaid
graph TD
    A[Developer Push] --> B[GitHub Actions Trigger]
    B --> C[Install Dependencies]
    C --> D[Run Linting]
    C --> E[Run Type Checking]
    C --> F[Run Unit Tests]

    D --> G{All Checks Pass?}
    E --> G
    F --> G

    G -->|No| H[Report Failures]
    H --> I[Notify Developer]

    G -->|Yes| J{Branch?}

    J -->|Feature Branch| K[Build Preview]
    K --> L[Deploy to Staging]
    L --> M[Run Integration Tests]
    M --> N{Tests Pass?}
    N -->|No| H
    N -->|Yes| O[Ready for Review]

    J -->|Main Branch| P[Build Production]
    P --> Q[Run Integration Tests]
    Q --> R{Tests Pass?}
    R -->|No| H
    R -->|Yes| S[Deploy to Production]
    S --> T[Run Smoke Tests]
    T --> U{Healthy?}
    U -->|No| V[Rollback]
    V --> H
    U -->|Yes| W[Deployment Complete]
```

## API Request Lifecycle -- Flowchart (Mermaid)

How an API request flows through middleware.

```mermaid
graph TD
    A[Incoming Request] --> B[Rate Limiter]
    B -->|Exceeded| C[429 Too Many Requests]
    B -->|OK| D[Authentication]
    D -->|Invalid| E[401 Unauthorized]
    D -->|Valid| F[Authorization]
    F -->|Forbidden| G[403 Forbidden]
    F -->|Allowed| H[Input Validation]
    H -->|Invalid| I[400 Bad Request]
    H -->|Valid| J[Business Logic]
    J -->|Error| K[500 Internal Server Error]
    J -->|Success| L[Serialize Response]
    L --> M[200 OK]
```

## State Machine -- Mermaid

An order state machine showing valid state transitions.

```mermaid
stateDiagram-v2
    [*] --> Pending: Order created

    Pending --> Confirmed: Payment received
    Pending --> Cancelled: Customer cancels
    Pending --> Cancelled: Payment timeout

    Confirmed --> Processing: Start fulfillment
    Confirmed --> Cancelled: Admin cancels

    Processing --> Shipped: Package sent
    Processing --> Cancelled: Fulfillment failed

    Shipped --> Delivered: Delivery confirmed
    Shipped --> Returned: Customer refuses

    Delivered --> Returned: Return requested
    Delivered --> [*]: Complete

    Returned --> Refunded: Return processed
    Refunded --> [*]: Complete

    Cancelled --> [*]: Complete
```

## User Journey -- Mermaid

A user onboarding journey.

```mermaid
journey
    title User Onboarding Journey
    section Sign Up
        Visit landing page: 5: User
        Click sign up: 4: User
        Fill registration form: 3: User
        Verify email: 3: User
    section First Use
        Complete profile: 4: User
        Take product tour: 4: User, System
        Create first project: 3: User
        Invite team member: 2: User
    section Activation
        Use core feature: 5: User
        See first result: 5: User, System
        Share with team: 4: User
```

## GraphViz -- Decision Tree

A technical decision flowchart using GraphViz.

```dot
digraph DecisionTree {
    rankdir=TB
    node [shape=diamond, style=filled, fillcolor="#E3F2FD", fontname="Helvetica"]
    edge [fontname="Helvetica", fontsize=10]

    start [shape=box, label="Choose Database", fillcolor="#BBDEFB"]

    q1 [label="Need\nrelationships?"]
    q2 [label="High\nwrite volume?"]
    q3 [label="Structured\ndata?"]
    q4 [label="Need\ntransactions?"]
    q5 [label="Time\nseries?"]

    node [shape=box, fillcolor="#C8E6C9"]
    postgres [label="PostgreSQL"]
    mysql [label="MySQL"]
    mongo [label="MongoDB"]
    redis [label="Redis"]
    influx [label="InfluxDB"]
    dynamo [label="DynamoDB"]

    start -> q1
    q1 -> q4 [label="Yes"]
    q1 -> q3 [label="No"]

    q4 -> postgres [label="Yes"]
    q4 -> mysql [label="No"]

    q3 -> q2 [label="No"]
    q3 -> q5 [label="Yes"]

    q2 -> dynamo [label="Yes"]
    q2 -> redis [label="No"]

    q5 -> influx [label="Yes"]
    q5 -> mongo [label="No"]
}
```
