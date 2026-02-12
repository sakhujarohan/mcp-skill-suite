# MCP Tools Reference

Complete reference for all 7 tools provided by the Kroki MCP server.

## Overview

| Tool | Description |
|------|-------------|
| `generate_diagram` | Generate a diagram image via the Kroki API |
| `validate_diagram` | Validate diagram syntax without generating |
| `list_templates` | Browse available templates by category |
| `get_template` | Get template details and variable definitions |
| `generate_from_template` | Generate a diagram from a template with variables |
| `list_diagram_types` | List all supported diagram types |
| `get_server_info` | Get server configuration and status |

## generate_diagram

Generates a diagram by sending source code to the Kroki API. Optionally validates syntax first and saves output to a file.

**Parameters:**

| Name | Type | Required | Default | Description |
|------|------|----------|---------|-------------|
| `diagram_type` | string | Yes | -- | Kroki diagram type identifier |
| `source` | string | Yes | -- | Diagram source code |
| `output_format` | string | No | `"svg"` | svg, png, pdf, jpeg |
| `validate` | bool | No | `true` | Pre-validate syntax |
| `save_path` | string | No | `null` | File path to save output |

**Returns:** SVG string (for svg format), or save confirmation message (for other formats). On error, returns a descriptive error string.

**Validation errors include:**
- Line numbers pointing to the issue
- Specific error messages
- Auto-fix suggestions

## validate_diagram

Runs syntax validation for a specific diagram type. Supports PlantUML, Mermaid, ERD, and GraphViz with type-specific rules. Other types get generic validation (non-empty check).

**Parameters:**

| Name | Type | Required | Description |
|------|------|----------|-------------|
| `diagram_type` | string | Yes | Diagram type to validate against |
| `source` | string | Yes | Source code to validate |

**Returns:** Dictionary with:
- `valid` (bool) -- overall validity
- `errors` (list) -- error objects: `{line, message, severity}`
- `warnings` (list) -- warning objects: `{line, message, severity}`
- `suggestions` (list) -- auto-fix suggestion strings

**Validation rules by type:**

| Type | Checks |
|------|--------|
| plantuml | @startuml/@enduml tags, balanced braces, arrow consistency, empty body |
| mermaid | Diagram type declaration, graph direction, balanced brackets, empty body |
| erd | Entity declarations `[Name]`, attribute syntax, relationships |
| graphviz | Graph/digraph declaration, balanced braces, edge operator consistency |
| (other) | Non-empty source |

## list_templates

Lists available templates, optionally filtered by category.

**Parameters:**

| Name | Type | Required | Default | Description |
|------|------|----------|---------|-------------|
| `category` | string | No | `null` | Filter: databases, architecture, workflows, patterns, cloud |

**Returns:** List of template summary objects with `name`, `description`, `category`, `diagram_type`, `variables`.

## get_template

Returns full details for a single template.

**Parameters:**

| Name | Type | Required | Description |
|------|------|----------|-------------|
| `name` | string | Yes | Template name |

**Returns:** Full template object with all fields including the template source code. Returns `{"error": "..."}` if not found.

## generate_from_template

Renders a template with provided variables (or defaults) and generates the diagram.

**Parameters:**

| Name | Type | Required | Default | Description |
|------|------|----------|---------|-------------|
| `template_name` | string | Yes | -- | Template to render |
| `variables` | dict | No | `{}` | Variable values |
| `output_format` | string | No | `"svg"` | svg, png, pdf, jpeg |
| `save_path` | string | No | `null` | File path to save |

**Returns:** Same as `generate_diagram`.

**Workflow:**
1. Loads the template by name
2. Merges provided variables with template defaults
3. Renders with Jinja2
4. Validates the rendered source
5. Generates via Kroki API

## list_diagram_types

Returns metadata for all diagram types supported by the Kroki server.

**Parameters:** None.

**Returns:** List of objects with `type`, `description`, `complexity`, `best_for`.

Currently supported types: plantuml, mermaid, erd, graphviz, c4plantuml, bpmn, d2, blockdiag, seqdiag, actdiag, nwdiag, ditaa, svgbob, excalidraw, dbml.

## get_server_info

Returns current server configuration, health status, and feature list.

**Parameters:** None.

**Returns:** Dictionary with version, endpoint, timeout, server_reachable, supported_diagram_types count, supported_output_formats, template_count, template_categories, and features list.
