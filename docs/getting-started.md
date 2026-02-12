# Getting Started

This guide walks you through installing the Kroki MCP server, configuring it, generating your first diagram, and using templates.

## Prerequisites

- Python 3.10 or later
- pip package manager
- Internet access (for the public Kroki instance) or a self-hosted Kroki server

## 1. Install

Clone the repository and install the package:

```bash
git clone https://github.com/yourusername/mcp-skill-suite.git
cd mcp-skill-suite

python -m venv venv
source venv/bin/activate

pip install -e packages/mcp-servers/kroki
```

Verify the installation:

```bash
kroki-mcp --help
```

## 2. Configure

The server works with zero configuration using the public Kroki instance at `https://kroki.io`. For custom settings, set environment variables:

```bash
export KROKI_ENDPOINT=https://kroki.io   # or http://localhost:8000
export KROKI_TIMEOUT=30
export KROKI_OUTPUT_DIR=/tmp/kroki-diagrams
```

See [Configuration](../packages/mcp-servers/kroki/docs/configuration.md) for all options.

## 3. Generate Your First Diagram

### Using Python Directly

```python
from kroki_mcp.kroki_client import KrokiClient

client = KrokiClient()

# Generate a simple PlantUML sequence diagram
source = """@startuml
Alice -> Bob: Hello
Bob --> Alice: Hi there
@enduml"""

svg_content = client.generate("plantuml", source, "svg")
print(svg_content.decode("utf-8"))
```

### Using MCP Tools

When connected through an MCP client (like Claude), the tools are available directly:

```
generate_diagram(
    diagram_type="plantuml",
    source="@startuml\nAlice -> Bob: Hello\nBob --> Alice: Hi\n@enduml"
)
```

## 4. Use Templates

Templates provide pre-built diagram structures that you customize with variables.

### List Available Templates

```python
from kroki_mcp.templates import TemplateLibrary

lib = TemplateLibrary()
for t in lib.list_templates():
    print(f"{t.name} ({t.category}): {t.description}")
```

### Generate from a Template

```python
from kroki_mcp.templates import TemplateLibrary
from kroki_mcp.kroki_client import KrokiClient

lib = TemplateLibrary()
client = KrokiClient()

# Render the e-commerce database template
source, diagram_type = lib.render_template(
    "ecommerce-database",
    include_reviews=True,
    include_wishlists=False,
)

# Generate the diagram
svg = client.generate(diagram_type, source, "svg")

# Save to file
with open("/tmp/ecommerce-erd.svg", "wb") as f:
    f.write(svg)

print("Saved to /tmp/ecommerce-erd.svg")
```

## 5. Validate Before Generating

Catch syntax errors before sending to the Kroki API:

```python
from kroki_mcp.validator import DiagramValidator

validator = DiagramValidator()
result = validator.validate("plantuml", "Alice -> Bob: Hello")

if not result.valid:
    for error in result.errors:
        print(f"Line {error.line}: {error.message}")
    for suggestion in result.suggestions:
        print(f"Suggestion: {suggestion}")
```

## Next Steps

- [Claude Integration](guides/claude-integration.md) -- use with Claude Desktop or Claude Code
- [Template Creation](guides/template-creation.md) -- build custom templates
- [API Reference](../packages/mcp-servers/kroki/docs/api-reference.md) -- all 7 MCP tools
- [Tutorials](tutorials/01-first-diagram.md) -- step-by-step guides
