#!/usr/bin/env python3
"""Generate a diagram from a template using TemplateLibrary.

This example demonstrates browsing templates, inspecting variables,
and generating a customized diagram.

Usage:
    python examples/basic/use-template.py
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent.parent / "packages" / "mcp-servers" / "kroki" / "src"))

from kroki_mcp.kroki_client import KrokiClient, KrokiAPIError
from kroki_mcp.templates import TemplateLibrary
from kroki_mcp.validator import DiagramValidator


def main() -> None:
    lib = TemplateLibrary()
    client = KrokiClient()
    validator = DiagramValidator()

    # List all templates
    print("Available templates:")
    print(f"{'Name':30s} {'Category':15s} {'Type':12s} Description")
    print("-" * 90)
    for t in lib.list_templates():
        print(f"{t.name:30s} {t.category:15s} {t.diagram_type:12s} {t.description}")

    # List categories
    print(f"\nCategories:")
    for cat in lib.get_categories():
        print(f"  {cat['name']}: {cat['template_count']} templates")

    # Inspect a specific template
    template_name = "blog-database"
    print(f"\n{'=' * 60}")
    print(f"Template: {template_name}")
    print(f"{'=' * 60}")

    template = lib.get_template(template_name)
    print(f"Description: {template.description}")
    print(f"Diagram type: {template.diagram_type}")
    print(f"Variables:")
    for var_name, var_config in template.variables.items():
        print(f"  {var_name}: {var_config}")

    # Render with custom variables
    print(f"\nRendering with include_comments=True, include_tags=True, include_media=True...")
    source, diagram_type = lib.render_template(
        template_name,
        include_comments=True,
        include_tags=True,
        include_media=True,
    )

    print(f"\nRendered source ({len(source)} chars):")
    print(source[:300])
    if len(source) > 300:
        print("...")

    # Validate
    result = validator.validate(diagram_type, source)
    print(f"\nValidation: {'PASS' if result.valid else 'FAIL'}")
    if result.warnings:
        for w in result.warnings:
            print(f"  Warning: {w.message}")

    # Generate
    if result.valid:
        try:
            output_path = "/tmp/kroki-diagrams/blog-database.svg"
            path = client.save_diagram(diagram_type, source, output_path, "svg")
            print(f"\nDiagram saved to: {path}")
        except KrokiAPIError as e:
            print(f"\nGeneration failed: {e}")
    else:
        print("\nSkipping generation due to validation errors.")
        for error in result.errors:
            print(f"  Error: {error.message}")


if __name__ == "__main__":
    main()
