#!/usr/bin/env python3
"""Auto-generate project diagram documentation.

This script generates a complete set of documentation diagrams for a project,
including architecture, database schema, and key workflow diagrams.

Usage:
    python examples/workflows/documentation-pipeline/generate-docs.py [output_dir]
"""

import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent.parent.parent / "packages" / "mcp-servers" / "kroki" / "src"))

from kroki_mcp.kroki_client import KrokiClient, KrokiAPIError
from kroki_mcp.templates import TemplateLibrary
from kroki_mcp.validator import DiagramValidator


def generate_diagram(
    client: KrokiClient,
    validator: DiagramValidator,
    diagram_type: str,
    source: str,
    output_path: str,
    label: str,
) -> bool:
    """Validate and generate a single diagram. Returns True on success."""
    result = validator.validate(diagram_type, source)
    if not result.valid:
        print(f"  FAIL ({label}): Validation errors:")
        for e in result.errors:
            print(f"    Line {e.line}: {e.message}")
        return False

    try:
        path = client.save_diagram(diagram_type, source, output_path, "svg")
        size = os.path.getsize(path)
        print(f"  OK   {label}: {path} ({size:,} bytes)")
        return True
    except KrokiAPIError as e:
        print(f"  FAIL ({label}): {e}")
        return False


def main() -> None:
    output_dir = sys.argv[1] if len(sys.argv) > 1 else "/tmp/kroki-diagrams/project-docs"
    os.makedirs(output_dir, exist_ok=True)

    client = KrokiClient()
    validator = DiagramValidator()
    lib = TemplateLibrary()

    print(f"Generating project documentation diagrams to {output_dir}")
    print(f"Kroki endpoint: {client.endpoint}")
    print()

    results = []

    # 1. Architecture diagram from template
    print("1. Architecture Diagram")
    source, diagram_type = lib.render_template(
        "microservices-basic",
        services=["api", "auth", "users", "billing"],
        database="PostgreSQL",
        message_queue="Redis",
    )
    results.append(generate_diagram(
        client, validator, diagram_type, source,
        os.path.join(output_dir, "architecture.svg"),
        "architecture",
    ))

    # 2. Database schema from template
    print("2. Database Schema")
    source, diagram_type = lib.render_template(
        "saas-database",
        include_billing=True,
    )
    results.append(generate_diagram(
        client, validator, diagram_type, source,
        os.path.join(output_dir, "database-schema.svg"),
        "database-schema",
    ))

    # 3. Authentication flow from template
    print("3. Authentication Flow")
    source, diagram_type = lib.render_template(
        "user-authentication",
        auth_type="JWT",
    )
    results.append(generate_diagram(
        client, validator, diagram_type, source,
        os.path.join(output_dir, "auth-flow.svg"),
        "auth-flow",
    ))

    # 4. Custom deployment diagram
    print("4. Deployment Diagram")
    deployment_source = """@startuml
!include https://raw.githubusercontent.com/plantuml-stdlib/C4-PlantUML/master/C4_Deployment.puml

Deployment_Node(cloud, "AWS", "Cloud") {
    Deployment_Node(vpc, "VPC", "10.0.0.0/16") {
        Deployment_Node(public, "Public Subnet") {
            Container(lb, "Load Balancer", "ALB", "Routes traffic")
        }
        Deployment_Node(private, "Private Subnet") {
            Container(app1, "App Server 1", "EC2", "Application")
            Container(app2, "App Server 2", "EC2", "Application")
        }
        Deployment_Node(data, "Data Subnet") {
            ContainerDb(db, "Database", "RDS PostgreSQL", "Primary data")
            ContainerDb(cache, "Cache", "ElastiCache Redis", "Session cache")
        }
    }
}

Rel(lb, app1, "Routes to")
Rel(lb, app2, "Routes to")
Rel(app1, db, "Queries")
Rel(app2, db, "Queries")
Rel(app1, cache, "Caches")
Rel(app2, cache, "Caches")
@enduml"""
    results.append(generate_diagram(
        client, validator, "c4plantuml", deployment_source,
        os.path.join(output_dir, "deployment.svg"),
        "deployment",
    ))

    # 5. API request flow
    print("5. API Request Flow")
    api_flow = """graph TD
    A[Client Request] --> B[Load Balancer]
    B --> C[API Gateway]
    C --> D{Authenticated?}
    D -->|No| E[401 Unauthorized]
    D -->|Yes| F{Route}
    F --> G[Users Service]
    F --> H[Billing Service]
    F --> I[Auth Service]
    G --> J[(PostgreSQL)]
    H --> J
    I --> K[(Redis)]"""
    results.append(generate_diagram(
        client, validator, "mermaid", api_flow,
        os.path.join(output_dir, "api-flow.svg"),
        "api-flow",
    ))

    # Summary
    total = len(results)
    succeeded = sum(1 for r in results if r)
    print(f"\n{'=' * 40}")
    print(f"Generated {succeeded}/{total} diagrams")
    print(f"Output directory: {output_dir}")

    # Generate an index file
    index_path = os.path.join(output_dir, "index.md")
    with open(index_path, "w") as f:
        f.write("# Project Diagrams\n\n")
        f.write("Auto-generated documentation diagrams.\n\n")
        diagrams = [
            ("Architecture", "architecture.svg"),
            ("Database Schema", "database-schema.svg"),
            ("Authentication Flow", "auth-flow.svg"),
            ("Deployment", "deployment.svg"),
            ("API Request Flow", "api-flow.svg"),
        ]
        for title, filename in diagrams:
            f.write(f"## {title}\n\n")
            f.write(f"![{title}]({filename})\n\n")

    print(f"Index file: {index_path}")


if __name__ == "__main__":
    main()
