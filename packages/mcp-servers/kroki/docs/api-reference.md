# API Reference

The Kroki MCP server exposes 7 tools through the MCP protocol. Each tool is documented below with its parameters, return types, and usage examples.

## generate_diagram

Generate a diagram using the Kroki API.

### Parameters

| Name | Type | Required | Default | Description |
|------|------|----------|---------|-------------|
| `diagram_type` | string | Yes | -- | Diagram type: plantuml, mermaid, erd, graphviz, c4plantuml, d2, etc. |
| `source` | string | Yes | -- | Diagram source code |
| `output_format` | string | No | `"svg"` | Output format: svg, png, pdf, jpeg |
| `validate` | bool | No | `true` | Validate syntax before generating |
| `save_path` | string | No | `null` | File path to save the diagram |

### Returns

- **SVG format**: Returns the SVG content as a string
- **Other formats**: Saves to file and returns `"Diagram saved to: <path>"`
- **Validation failure**: Returns error details with line numbers and suggestions
- **API failure**: Returns `"Generation failed: <error>"`

### Examples

**Basic PlantUML diagram:**

```json
{
  "diagram_type": "plantuml",
  "source": "@startuml\nAlice -> Bob: Hello\nBob --> Alice: Hi\n@enduml"
}
```

**Save as PNG:**

```json
{
  "diagram_type": "mermaid",
  "source": "graph TD\n  A[Start] --> B[End]",
  "output_format": "png",
  "save_path": "/tmp/my-diagram.png"
}
```

**Skip validation:**

```json
{
  "diagram_type": "erd",
  "source": "[User]\n*id\nname\nemail",
  "validate": false
}
```

---

## validate_diagram

Validate diagram syntax without generating an image. Useful for checking source code before committing to generation.

### Parameters

| Name | Type | Required | Description |
|------|------|----------|-------------|
| `diagram_type` | string | Yes | Diagram type: plantuml, mermaid, erd, graphviz |
| `source` | string | Yes | Diagram source code to validate |

### Returns

A dictionary with:

| Field | Type | Description |
|-------|------|-------------|
| `valid` | bool | Whether the diagram is valid |
| `errors` | list | List of error objects with `line`, `message`, `severity` |
| `warnings` | list | List of warning objects with `line`, `message`, `severity` |
| `suggestions` | list | List of auto-fix suggestion strings |

### Example

**Request:**

```json
{
  "diagram_type": "plantuml",
  "source": "Alice -> Bob: Hello"
}
```

**Response:**

```json
{
  "valid": false,
  "errors": [
    {"line": 1, "message": "Missing @startuml opening tag", "severity": "error"},
    {"line": 1, "message": "Missing @enduml closing tag", "severity": "error"}
  ],
  "warnings": [],
  "suggestions": [
    "Add @startuml at the beginning of the diagram",
    "Add @enduml at the end of the diagram"
  ]
}
```

---

## list_templates

Browse available diagram templates, optionally filtered by category.

### Parameters

| Name | Type | Required | Default | Description |
|------|------|----------|---------|-------------|
| `category` | string | No | `null` | Category filter: databases, architecture, workflows, patterns, cloud |

### Returns

A list of template summary objects, each containing:

| Field | Type | Description |
|-------|------|-------------|
| `name` | string | Template identifier |
| `description` | string | What the template generates |
| `category` | string | Template category |
| `diagram_type` | string | Kroki diagram type |
| `variables` | dict | Available variables with types and defaults |

### Examples

**List all templates:**

```json
{}
```

**Filter by category:**

```json
{
  "category": "databases"
}
```

**Sample response:**

```json
[
  {
    "name": "ecommerce-database",
    "description": "E-commerce database schema with products, orders, customers, and payments",
    "category": "databases",
    "diagram_type": "erd",
    "variables": {
      "include_reviews": {"type": "boolean", "default": true},
      "include_wishlists": {"type": "boolean", "default": false}
    }
  }
]
```

---

## get_template

Get detailed information about a specific template, including its full source and variable definitions.

### Parameters

| Name | Type | Required | Description |
|------|------|----------|-------------|
| `name` | string | Yes | Template name (e.g., `ecommerce-database`, `microservices-basic`) |

### Returns

A dictionary with the full template, including:

| Field | Type | Description |
|-------|------|-------------|
| `name` | string | Template identifier |
| `description` | string | Template description |
| `diagram_type` | string | Kroki diagram type |
| `category` | string | Template category |
| `variables` | dict | Variable definitions with types and defaults |
| `template` | string | Jinja2 template source code |

If the template is not found, returns `{"error": "Template '<name>' not found. Available templates: ..."}`.

### Example

```json
{
  "name": "user-authentication"
}
```

---

## generate_from_template

Generate a diagram from a template with custom variable values. Renders the template with Jinja2, then generates the diagram via Kroki.

### Parameters

| Name | Type | Required | Default | Description |
|------|------|----------|---------|-------------|
| `template_name` | string | Yes | -- | Name of the template to use |
| `variables` | dict | No | `{}` | Template variable values (uses defaults if omitted) |
| `output_format` | string | No | `"svg"` | Output format: svg, png, pdf, jpeg |
| `save_path` | string | No | `null` | File path to save the diagram |

### Returns

Same as `generate_diagram` -- returns SVG content or a save confirmation message.

### Examples

**Use template with defaults:**

```json
{
  "template_name": "ecommerce-database"
}
```

**Customize template variables:**

```json
{
  "template_name": "ecommerce-database",
  "variables": {
    "include_reviews": true,
    "include_wishlists": true
  },
  "output_format": "png",
  "save_path": "/tmp/ecommerce-erd.png"
}
```

**Microservices with custom services:**

```json
{
  "template_name": "microservices-basic",
  "variables": {
    "services": ["auth", "billing", "notifications", "analytics"],
    "database": "MongoDB",
    "message_queue": "Kafka"
  }
}
```

---

## list_diagram_types

List all diagram types supported by Kroki with descriptions, complexity levels, and best use cases.

### Parameters

None.

### Returns

A list of diagram type objects, each containing:

| Field | Type | Description |
|-------|------|-------------|
| `type` | string | Diagram type identifier |
| `description` | string | What the diagram type is for |
| `complexity` | string | Complexity level: low, medium |
| `best_for` | list | List of recommended use cases |

### Example Response

```json
[
  {
    "type": "plantuml",
    "description": "UML diagrams (class, sequence, component, activity, etc.)",
    "complexity": "medium",
    "best_for": ["sequence diagrams", "class diagrams", "component diagrams"]
  },
  {
    "type": "mermaid",
    "description": "Flowcharts, sequence, ER, Gantt, and more",
    "complexity": "low",
    "best_for": ["flowcharts", "simple sequences", "ER diagrams"]
  },
  {
    "type": "erd",
    "description": "Entity-Relationship Diagrams for database schemas",
    "complexity": "low",
    "best_for": ["database schemas", "data modeling"]
  }
]
```

---

## get_server_info

Get the current Kroki MCP server configuration and status.

### Parameters

None.

### Returns

A dictionary with:

| Field | Type | Description |
|-------|------|-------------|
| `version` | string | Server version |
| `endpoint` | string | Kroki API endpoint URL |
| `timeout` | int | Request timeout in seconds |
| `server_reachable` | bool | Whether the Kroki server responds |
| `supported_diagram_types` | int | Number of supported diagram types |
| `supported_output_formats` | list | Available output formats |
| `template_count` | int | Number of loaded templates |
| `template_categories` | list | Available template categories with counts |
| `features` | list | List of enabled features |

### Example Response

```json
{
  "version": "1.0.0",
  "endpoint": "https://kroki.io",
  "timeout": 30,
  "server_reachable": true,
  "supported_diagram_types": 24,
  "supported_output_formats": ["svg", "png", "pdf", "jpeg"],
  "template_count": 15,
  "template_categories": [
    {"name": "databases", "template_count": 3},
    {"name": "architecture", "template_count": 4},
    {"name": "workflows", "template_count": 3},
    {"name": "patterns", "template_count": 3},
    {"name": "cloud", "template_count": 2}
  ],
  "features": [
    "diagram_generation",
    "syntax_validation",
    "template_library",
    "jinja2_templating",
    "file_saving"
  ]
}
```
