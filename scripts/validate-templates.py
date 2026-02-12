#!/usr/bin/env python3
"""Validate all template JSON files.

Checks that every template:
- Is valid JSON
- Has all required fields (name, description, diagram_type, category, variables, template)
- Has a recognized diagram type
- Has a recognized category
- Renders successfully with default variables
- Passes syntax validation after rendering

Usage:
    python scripts/validate-templates.py
    python scripts/validate-templates.py /path/to/custom/templates
"""

import json
import sys
from pathlib import Path

# Add package source to path
sys.path.insert(0, str(Path(__file__).parent.parent / "packages" / "mcp-servers" / "kroki" / "src"))

from kroki_mcp.kroki_client import KrokiClient
from kroki_mcp.templates import TemplateLibrary
from kroki_mcp.validator import DiagramValidator

REQUIRED_FIELDS = {"name", "description", "diagram_type", "category", "variables", "template"}

VALID_CATEGORIES = {"databases", "architecture", "workflows", "patterns", "cloud"}

VALID_DIAGRAM_TYPES = set(KrokiClient.SUPPORTED_TYPES)


def validate_json_file(json_path: Path) -> list[str]:
    """Validate a single template JSON file. Returns list of error messages."""
    errors: list[str] = []

    # Check JSON parsing
    try:
        with open(json_path) as f:
            data = json.load(f)
    except json.JSONDecodeError as e:
        return [f"Invalid JSON: {e}"]

    # Check required fields
    missing = REQUIRED_FIELDS - set(data.keys())
    if missing:
        errors.append(f"Missing required fields: {', '.join(sorted(missing))}")
        return errors  # Cannot continue without required fields

    # Check field types
    if not isinstance(data["name"], str):
        errors.append(f"'name' must be a string, got {type(data['name']).__name__}")
    if not isinstance(data["description"], str):
        errors.append(f"'description' must be a string, got {type(data['description']).__name__}")
    if not isinstance(data["diagram_type"], str):
        errors.append(f"'diagram_type' must be a string, got {type(data['diagram_type']).__name__}")
    if not isinstance(data["category"], str):
        errors.append(f"'category' must be a string, got {type(data['category']).__name__}")
    if not isinstance(data["variables"], dict):
        errors.append(f"'variables' must be an object, got {type(data['variables']).__name__}")
    if not isinstance(data["template"], str):
        errors.append(f"'template' must be a string, got {type(data['template']).__name__}")

    if errors:
        return errors

    # Check diagram type
    if data["diagram_type"] not in VALID_DIAGRAM_TYPES:
        errors.append(
            f"Unknown diagram_type '{data['diagram_type']}'. "
            f"Valid types: {', '.join(sorted(VALID_DIAGRAM_TYPES))}"
        )

    # Check category
    if data["category"] not in VALID_CATEGORIES:
        errors.append(
            f"Unknown category '{data['category']}'. "
            f"Valid categories: {', '.join(sorted(VALID_CATEGORIES))}"
        )

    # Check variables have defaults
    for var_name, var_config in data["variables"].items():
        if not isinstance(var_config, dict):
            errors.append(f"Variable '{var_name}' config must be an object")
            continue
        if "default" not in var_config:
            errors.append(f"Variable '{var_name}' is missing a 'default' value")
        if "type" not in var_config:
            errors.append(f"Variable '{var_name}' is missing a 'type' field")

    return errors


def validate_rendering(lib: TemplateLibrary, validator: DiagramValidator, name: str) -> list[str]:
    """Validate that a template renders correctly with defaults."""
    errors: list[str] = []

    try:
        source, diagram_type = lib.render_template(name)
    except Exception as e:
        return [f"Rendering failed: {e}"]

    if not source.strip():
        errors.append("Template renders to empty string")

    # Validate the rendered source
    result = validator.validate(diagram_type, source)
    if not result.valid:
        for e in result.errors:
            errors.append(f"Validation error on line {e.line}: {e.message}")

    return errors


def main() -> None:
    # Determine template directory
    if len(sys.argv) > 1:
        template_dir = Path(sys.argv[1])
    else:
        template_dir = Path(__file__).parent.parent / "packages" / "mcp-servers" / "kroki" / "templates"

    if not template_dir.exists():
        print(f"ERROR: Template directory not found: {template_dir}")
        sys.exit(1)

    json_files = sorted(template_dir.rglob("*.json"))
    if not json_files:
        print(f"No JSON files found in {template_dir}")
        sys.exit(1)

    print(f"Validating {len(json_files)} template files in {template_dir}")
    print(f"{'=' * 60}")

    total_errors = 0
    lib = TemplateLibrary(template_dir=str(template_dir))
    validator = DiagramValidator()

    for json_file in json_files:
        rel_path = json_file.relative_to(template_dir)

        # Phase 1: JSON structure validation
        errors = validate_json_file(json_file)

        # Phase 2: Rendering validation (only if JSON is valid)
        if not errors:
            with open(json_file) as f:
                data = json.load(f)
            render_errors = validate_rendering(lib, validator, data["name"])
            errors.extend(render_errors)

        # Report
        if errors:
            print(f"\nFAIL: {rel_path}")
            for e in errors:
                print(f"  - {e}")
            total_errors += len(errors)
        else:
            print(f"  OK: {rel_path}")

    print(f"\n{'=' * 60}")
    if total_errors == 0:
        print(f"All {len(json_files)} templates are valid.")
    else:
        print(f"{total_errors} error(s) found across {len(json_files)} templates.")
        sys.exit(1)


if __name__ == "__main__":
    main()
