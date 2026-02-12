#!/usr/bin/env python3
"""Generate an ERD diagram using KrokiClient directly.

This example creates a simple e-commerce ERD and saves it as SVG.

Usage:
    python examples/basic/generate-erd.py
"""

import sys
from pathlib import Path

# Add the package source to the path for running without installation
sys.path.insert(0, str(Path(__file__).parent.parent.parent / "packages" / "mcp-servers" / "kroki" / "src"))

from kroki_mcp.kroki_client import KrokiClient, KrokiAPIError


def main() -> None:
    # Define an ERD for a simple e-commerce database
    erd_source = """[Customer]
*id
username
email
password_hash
created_at

[Product]
*id
name
description
price
stock_quantity

[Order]
*id
+customer_id
total_amount
status
created_at

[OrderItem]
*id
+order_id
+product_id
quantity
unit_price

Customer 1--* Order
Order 1--* OrderItem
Product 1--* OrderItem"""

    # Create the client (uses KROKI_ENDPOINT env var or defaults to kroki.io)
    client = KrokiClient()
    print(f"Using Kroki endpoint: {client.endpoint}")

    # Check server health
    if not client.health_check():
        print("Warning: Kroki server is not reachable. Attempting generation anyway.")

    # Generate and save the diagram
    output_path = "/tmp/kroki-diagrams/ecommerce-erd.svg"

    try:
        path = client.save_diagram(
            diagram_type="erd",
            source=erd_source,
            output_path=output_path,
            output_format="svg",
        )
        print(f"ERD diagram saved to: {path}")
    except KrokiAPIError as e:
        print(f"Failed to generate diagram: {e}")
        sys.exit(1)
    except ValueError as e:
        print(f"Invalid input: {e}")
        sys.exit(1)

    # Also generate as PNG
    png_path = "/tmp/kroki-diagrams/ecommerce-erd.png"
    try:
        path = client.save_diagram(
            diagram_type="erd",
            source=erd_source,
            output_path=png_path,
            output_format="png",
        )
        print(f"PNG version saved to: {path}")
    except KrokiAPIError as e:
        print(f"PNG generation failed: {e}")


if __name__ == "__main__":
    main()
