# Template Creation Guide

This guide explains how to create custom diagram templates for the Kroki MCP server.

## Template Format

Templates are JSON files with Jinja2 template strings. Each file defines a single template.

### Required Fields

```json
{
  "name": "my-template",
  "description": "A brief description of what this template generates",
  "diagram_type": "plantuml",
  "category": "architecture",
  "variables": {},
  "template": "diagram source code with {{ jinja2 }} variables"
}
```

| Field | Type | Description |
|-------|------|-------------|
| `name` | string | Unique template identifier (lowercase, hyphens, no spaces) |
| `description` | string | Human-readable description |
| `diagram_type` | string | Kroki diagram type (plantuml, mermaid, erd, graphviz, etc.) |
| `category` | string | One of: databases, architecture, workflows, patterns, cloud |
| `variables` | object | Variable definitions with types and defaults |
| `template` | string | Diagram source with Jinja2 placeholders |

## Variable Definitions

Each variable is an entry in the `variables` object with a configuration dict:

```json
{
  "variables": {
    "service_name": {
      "type": "string",
      "description": "Name of the service",
      "default": "MyService"
    },
    "include_logging": {
      "type": "boolean",
      "description": "Include logging component",
      "default": true
    },
    "services": {
      "type": "array",
      "description": "List of service names",
      "default": ["auth", "api", "worker"]
    }
  }
}
```

### Supported Types

| Type | Jinja2 Usage | Example Default |
|------|-------------|-----------------|
| `string` | `{{ variable }}` | `"PostgreSQL"` |
| `boolean` | `{% if variable %}` | `true` |
| `array` | `{% for item in variable %}` | `["a", "b"]` |
| `integer` | `{{ variable }}` | `3` |

## Jinja2 Template Syntax

### String Substitution

```
Container(db, "Database", "{{ database }}", "Stores data")
```

### Conditionals

```
{% if include_cache %}
Container(cache, "Cache", "Redis", "Caching layer")
{% endif %}
```

### Loops

```
{% for service in services %}
Container({{ service }}, "{{ service|title }} Service", "Python", "Handles {{ service }}")
{% endfor %}
```

### Filters

Common Jinja2 filters:
- `{{ name|title }}` -- capitalize first letter of each word
- `{{ name|upper }}` -- uppercase
- `{{ name|lower }}` -- lowercase
- `{{ items|length }}` -- count items
- `{{ items|join(', ') }}` -- join list elements

## Complete Example

Here is a complete custom template for a REST API architecture:

```json
{
  "name": "rest-api-architecture",
  "description": "REST API architecture with configurable middleware and database",
  "diagram_type": "c4plantuml",
  "category": "architecture",
  "variables": {
    "api_name": {
      "type": "string",
      "description": "Name of the API",
      "default": "My API"
    },
    "framework": {
      "type": "string",
      "description": "Web framework",
      "default": "FastAPI"
    },
    "database": {
      "type": "string",
      "description": "Database system",
      "default": "PostgreSQL"
    },
    "include_cache": {
      "type": "boolean",
      "description": "Include Redis cache",
      "default": true
    },
    "middleware": {
      "type": "array",
      "description": "Middleware components",
      "default": ["auth", "rate_limit", "cors"]
    }
  },
  "template": "@startuml\n!include https://raw.githubusercontent.com/plantuml-stdlib/C4-PlantUML/master/C4_Container.puml\n\nPerson(client, \"API Client\", \"Consumes the API\")\n\nSystem_Boundary(api, \"{{ api_name }}\") {\n    Container(gateway, \"API Gateway\", \"{{ framework }}\", \"Request routing\")\n{% for mw in middleware %}\n    Container({{ mw }}, \"{{ mw|title }}\", \"Middleware\", \"{{ mw|title }} handling\")\n{% endfor %}\n    Container(app, \"Application Logic\", \"{{ framework }}\", \"Business rules\")\n    ContainerDb(db, \"Database\", \"{{ database }}\", \"Persistent storage\")\n{% if include_cache %}\n    ContainerDb(cache, \"Cache\", \"Redis\", \"Response caching\")\n{% endif %}\n}\n\nRel(client, gateway, \"Calls\", \"HTTPS\")\n{% for mw in middleware %}\nRel(gateway, {{ mw }}, \"Routes through\", \"Internal\")\n{% endfor %}\nRel(gateway, app, \"Forwards to\", \"Internal\")\nRel(app, db, \"Reads/Writes\", \"SQL\")\n{% if include_cache %}\nRel(app, cache, \"Caches\", \"Redis\")\n{% endif %}\n\n@enduml"
}
```

## File Location

Place template files in the appropriate category directory:

```
packages/mcp-servers/kroki/templates/
    databases/       # ERD and data model templates
    architecture/    # System architecture templates
    workflows/       # Sequence diagrams and flowcharts
    patterns/        # Design pattern templates
    cloud/           # Cloud infrastructure templates
```

Or use a custom directory by setting the `TEMPLATE_DIR` environment variable.

## Validation Checklist

Before using a template:

1. **Valid JSON** -- ensure the file parses without errors.
2. **Correct diagram_type** -- must be a type supported by Kroki.
3. **All variables have defaults** -- the template should render with no user input.
4. **Template renders correctly** -- generate a diagram with defaults and verify the output.
5. **Variable names are descriptive** -- use clear names and include descriptions.
6. **Description is accurate** -- the description should tell users what they will get.

## Testing a Template

Use the `validate-templates.py` script to check all templates:

```bash
python scripts/validate-templates.py
```

Or test a single template programmatically:

```python
from kroki_mcp.templates import TemplateLibrary

lib = TemplateLibrary()
template = lib.get_template("rest-api-architecture")

# Render with defaults
source, diagram_type = lib.render_template("rest-api-architecture")
print(source)
```
