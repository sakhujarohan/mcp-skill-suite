# Tutorial: Using Templates

This tutorial shows you how to browse, customize, and generate diagrams from the template library.

## What You Will Learn

- How to list and browse templates
- How to inspect template variables
- How to customize and render templates
- How to save generated diagrams

## Prerequisites

- Completed [Tutorial 1](01-first-diagram.md) or have the kroki-mcp package installed
- Python 3.10+

## Step 1: List Available Templates

The template library comes with 15 pre-built templates across 5 categories:

```python
from kroki_mcp.templates import TemplateLibrary

lib = TemplateLibrary()

# List all templates
for t in lib.list_templates():
    print(f"  {t.name:30s} [{t.category:12s}] {t.description}")
```

Expected output:

```
  blog-database                  [databases   ] Blog platform database with users, posts, comments, and tags
  ecommerce-database             [databases   ] E-commerce database schema with products, orders, customers, and payments
  saas-database                  [databases   ] Multi-tenant SaaS database with organizations, users, and subscriptions
  microservices-basic            [architecture] Basic microservices architecture with API gateway and services
  ...
```

## Step 2: Filter by Category

Focus on a specific category:

```python
# Only database templates
for t in lib.list_templates(category="databases"):
    print(f"  {t.name}: {t.description}")
```

Available categories: `databases`, `architecture`, `workflows`, `patterns`, `cloud`.

## Step 3: Inspect a Template

Before generating, inspect a template to see its variables:

```python
template = lib.get_template("ecommerce-database")

print(f"Name: {template.name}")
print(f"Type: {template.diagram_type}")
print(f"Category: {template.category}")
print(f"Description: {template.description}")
print(f"\nVariables:")
for var_name, var_config in template.variables.items():
    print(f"  {var_name}:")
    print(f"    Type: {var_config.get('type')}")
    print(f"    Default: {var_config.get('default')}")
    print(f"    Description: {var_config.get('description')}")
```

Output:

```
Name: ecommerce-database
Type: erd
Category: databases
Description: E-commerce database schema with products, orders, customers, and payments

Variables:
  include_reviews:
    Type: boolean
    Default: True
    Description: Include product reviews table
  include_wishlists:
    Type: boolean
    Default: False
    Description: Include wishlist functionality
  payment_methods:
    Type: array
    Default: ['credit_card', 'paypal', 'stripe']
    Description: Supported payment methods
```

## Step 4: Render with Defaults

Generate the template using default variable values:

```python
from kroki_mcp.kroki_client import KrokiClient

client = KrokiClient()

# Render the template
source, diagram_type = lib.render_template("ecommerce-database")

print(f"Diagram type: {diagram_type}")
print(f"Source preview:\n{source[:200]}...")

# Generate the diagram
svg = client.generate(diagram_type, source, "svg")
with open("/tmp/ecommerce-erd-defaults.svg", "wb") as f:
    f.write(svg)

print(f"\nSaved to /tmp/ecommerce-erd-defaults.svg")
```

## Step 5: Customize Variables

Override default values to customize the output:

```python
# Enable wishlists and reviews
source, diagram_type = lib.render_template(
    "ecommerce-database",
    include_reviews=True,
    include_wishlists=True,
)

svg = client.generate(diagram_type, source, "svg")
with open("/tmp/ecommerce-erd-full.svg", "wb") as f:
    f.write(svg)

print("Full schema saved to /tmp/ecommerce-erd-full.svg")
```

## Step 6: Architecture Template with Arrays

Templates with array variables let you configure lists of components:

```python
# Customize the microservices template
source, diagram_type = lib.render_template(
    "microservices-basic",
    services=["auth", "billing", "inventory", "shipping", "notifications"],
    database="MongoDB",
    message_queue="Kafka",
)

svg = client.generate(diagram_type, source, "svg")
with open("/tmp/microservices-custom.svg", "wb") as f:
    f.write(svg)

print("Custom microservices diagram saved")
```

## Step 7: Workflow Templates

Generate a sequence diagram from a template:

```python
source, diagram_type = lib.render_template(
    "user-authentication",
    auth_type="OAuth2",
)

# Validate first
from kroki_mcp.validator import DiagramValidator

validator = DiagramValidator()
result = validator.validate(diagram_type, source)

if result.valid:
    svg = client.generate(diagram_type, source, "svg")
    with open("/tmp/auth-flow-oauth.svg", "wb") as f:
        f.write(svg)
    print("Auth flow diagram saved")
else:
    for error in result.errors:
        print(f"Error: {error.message}")
```

## Complete Script

```python
#!/usr/bin/env python3
"""Explore and generate diagrams from the template library."""

from kroki_mcp.kroki_client import KrokiClient
from kroki_mcp.templates import TemplateLibrary
from kroki_mcp.validator import DiagramValidator

lib = TemplateLibrary()
client = KrokiClient()
validator = DiagramValidator()

# List categories
categories = lib.get_categories()
print("Template categories:")
for cat in categories:
    print(f"  {cat['name']}: {cat['template_count']} templates")

# Generate an e-commerce ERD
source, diagram_type = lib.render_template(
    "ecommerce-database",
    include_reviews=True,
    include_wishlists=True,
)

result = validator.validate(diagram_type, source)
if result.valid:
    path = client.save_diagram(diagram_type, source, "/tmp/ecommerce-erd.svg", "svg")
    print(f"\nE-commerce ERD saved to {path}")
else:
    print("Validation failed:")
    for e in result.errors:
        print(f"  Line {e.line}: {e.message}")

# Generate a microservices architecture
source, diagram_type = lib.render_template(
    "microservices-basic",
    services=["users", "orders", "payments"],
    database="PostgreSQL",
    message_queue="RabbitMQ",
)

result = validator.validate(diagram_type, source)
if result.valid:
    path = client.save_diagram(diagram_type, source, "/tmp/microservices.svg", "svg")
    print(f"Microservices diagram saved to {path}")
```

## Next Steps

- [Template Creation Guide](../guides/template-creation.md) -- build your own templates
- [Architecture Examples](../../packages/skills/diagram-generation/examples/architecture-examples.md) -- more architecture patterns
- [Database Examples](../../packages/skills/diagram-generation/examples/database-examples.md) -- more ERD patterns
