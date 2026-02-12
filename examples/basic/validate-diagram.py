#!/usr/bin/env python3
"""Validate diagram syntax using DiagramValidator.

This example demonstrates validation for multiple diagram types,
showing errors, warnings, and suggestions.

Usage:
    python examples/basic/validate-diagram.py
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent.parent / "packages" / "mcp-servers" / "kroki" / "src"))

from kroki_mcp.validator import DiagramValidator, ValidationResult


def print_result(label: str, diagram_type: str, result: ValidationResult) -> None:
    """Print a validation result in a readable format."""
    status = "PASS" if result.valid else "FAIL"
    print(f"\n{'=' * 60}")
    print(f"[{status}] {label} ({diagram_type})")
    print(f"{'=' * 60}")

    if result.errors:
        print(f"  Errors ({len(result.errors)}):")
        for e in result.errors:
            print(f"    Line {e.line}: {e.message}")

    if result.warnings:
        print(f"  Warnings ({len(result.warnings)}):")
        for w in result.warnings:
            print(f"    Line {w.line}: {w.message}")

    if result.suggestions:
        print(f"  Suggestions:")
        for s in result.suggestions:
            print(f"    - {s}")

    if result.valid and not result.warnings:
        print("  No issues found.")


def main() -> None:
    validator = DiagramValidator()

    # 1. Valid PlantUML diagram
    valid_plantuml = """@startuml
    Alice -> Bob: Hello
    Bob --> Alice: Hi there
    @enduml"""
    result = validator.validate("plantuml", valid_plantuml)
    print_result("Valid PlantUML", "plantuml", result)

    # 2. Invalid PlantUML -- missing tags
    invalid_plantuml = "Alice -> Bob: Hello"
    result = validator.validate("plantuml", invalid_plantuml)
    print_result("PlantUML missing tags", "plantuml", result)

    # 3. Valid Mermaid flowchart
    valid_mermaid = """graph TD
    A[Start] --> B{Decision}
    B -->|Yes| C[Action]
    B -->|No| D[Other action]"""
    result = validator.validate("mermaid", valid_mermaid)
    print_result("Valid Mermaid flowchart", "mermaid", result)

    # 4. Invalid Mermaid -- missing type declaration
    invalid_mermaid = """A --> B
    B --> C"""
    result = validator.validate("mermaid", invalid_mermaid)
    print_result("Mermaid missing type", "mermaid", result)

    # 5. Valid ERD
    valid_erd = """[User]
*id
name
email

[Post]
*id
+user_id
title

User 1--* Post"""
    result = validator.validate("erd", valid_erd)
    print_result("Valid ERD", "erd", result)

    # 6. Invalid ERD -- no entities
    invalid_erd = "just some random text"
    result = validator.validate("erd", invalid_erd)
    print_result("ERD with no entities", "erd", result)

    # 7. Valid GraphViz
    valid_graphviz = """digraph G {
    A -> B
    B -> C
    A -> C
}"""
    result = validator.validate("graphviz", valid_graphviz)
    print_result("Valid GraphViz", "graphviz", result)

    # 8. Invalid GraphViz -- unbalanced braces
    invalid_graphviz = """digraph G {
    A -> B
    B -> C"""
    result = validator.validate("graphviz", invalid_graphviz)
    print_result("GraphViz unbalanced braces", "graphviz", result)

    # Summary
    print(f"\n{'=' * 60}")
    print("Validation examples complete.")
    print("The validator catches common syntax issues before sending")
    print("diagrams to the Kroki API, saving time and API calls.")


if __name__ == "__main__":
    main()
