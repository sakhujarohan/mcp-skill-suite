# Tutorial: Your First Diagram

This tutorial walks you through generating your first diagram with the Kroki MCP server, step by step.

## What You Will Build

A PlantUML sequence diagram showing a simple authentication flow between a user, a web application, and a backend server.

## Prerequisites

- Python 3.10+ installed
- The kroki-mcp package installed (see [Getting Started](../getting-started.md))

## Step 1: Write the Diagram Source

PlantUML sequence diagrams describe message flows between participants. Here is the source for our authentication flow:

```
@startuml
actor User
participant "Web App" as Web
participant "Auth Server" as Auth
database "User DB" as DB

User -> Web: Enter email and password
Web -> Auth: POST /login (credentials)
Auth -> DB: Find user by email
DB --> Auth: User record

alt Valid password
    Auth --> Web: 200 OK (JWT token)
    Web --> User: Redirect to dashboard
else Invalid password
    Auth --> Web: 401 Unauthorized
    Web --> User: Show error message
end
@enduml
```

## Step 2: Validate the Diagram

Before generating, validate the syntax to catch errors early:

```python
from kroki_mcp.validator import DiagramValidator

source = """@startuml
actor User
participant "Web App" as Web
participant "Auth Server" as Auth
database "User DB" as DB

User -> Web: Enter email and password
Web -> Auth: POST /login (credentials)
Auth -> DB: Find user by email
DB --> Auth: User record

alt Valid password
    Auth --> Web: 200 OK (JWT token)
    Web --> User: Redirect to dashboard
else Invalid password
    Auth --> Web: 401 Unauthorized
    Web --> User: Show error message
end
@enduml"""

validator = DiagramValidator()
result = validator.validate("plantuml", source)

print(f"Valid: {result.valid}")
print(f"Errors: {len(result.errors)}")
print(f"Warnings: {len(result.warnings)}")
```

Expected output:

```
Valid: True
Errors: 0
Warnings: 1
```

The warning is about mixed arrow styles (`->` and `-->`), which is intentional in sequence diagrams (solid arrows for requests, dashed for responses).

## Step 3: Generate the Diagram

Now generate the SVG:

```python
from kroki_mcp.kroki_client import KrokiClient

client = KrokiClient()

svg_content = client.generate("plantuml", source, "svg")

# Save to a file
with open("/tmp/auth-flow.svg", "wb") as f:
    f.write(svg_content)

print(f"Diagram saved to /tmp/auth-flow.svg")
print(f"Size: {len(svg_content)} bytes")
```

## Step 4: Save as PNG

To generate a PNG instead:

```python
path = client.save_diagram(
    diagram_type="plantuml",
    source=source,
    output_path="/tmp/auth-flow.png",
    output_format="png",
)

print(f"PNG saved to {path}")
```

## Step 5: Try Different Diagram Types

### Mermaid Flowchart

```python
mermaid_source = """graph TD
    A[User visits site] --> B{Logged in?}
    B -->|Yes| C[Show dashboard]
    B -->|No| D[Show login page]
    D --> E[User enters credentials]
    E --> F{Valid?}
    F -->|Yes| C
    F -->|No| G[Show error]
    G --> D"""

svg = client.generate("mermaid", mermaid_source, "svg")
with open("/tmp/login-flow.svg", "wb") as f:
    f.write(svg)
```

### ERD

```python
erd_source = """[User]
*id
username
email
created_at

[Session]
*id
+user_id
token
expires_at

User 1--* Session"""

svg = client.generate("erd", erd_source, "svg")
with open("/tmp/user-session-erd.svg", "wb") as f:
    f.write(svg)
```

## Complete Script

Here is the full script combining all steps:

```python
#!/usr/bin/env python3
"""Generate your first diagram with the Kroki MCP server."""

from kroki_mcp.kroki_client import KrokiClient
from kroki_mcp.validator import DiagramValidator

# Define the diagram
source = """@startuml
actor User
participant "Web App" as Web
participant "Auth Server" as Auth
database "User DB" as DB

User -> Web: Enter email and password
Web -> Auth: POST /login (credentials)
Auth -> DB: Find user by email
DB --> Auth: User record

alt Valid password
    Auth --> Web: 200 OK (JWT token)
    Web --> User: Redirect to dashboard
else Invalid password
    Auth --> Web: 401 Unauthorized
    Web --> User: Show error message
end
@enduml"""

# Validate
validator = DiagramValidator()
result = validator.validate("plantuml", source)
print(f"Validation: {'PASS' if result.valid else 'FAIL'}")

if not result.valid:
    for error in result.errors:
        print(f"  Error on line {error.line}: {error.message}")
    exit(1)

# Generate
client = KrokiClient()
path = client.save_diagram("plantuml", source, "/tmp/auth-flow.svg", "svg")
print(f"Diagram saved to {path}")
```

## Next Steps

- [Tutorial 2: Using Templates](02-using-templates.md) -- generate diagrams from pre-built templates
- [API Reference](../../packages/mcp-servers/kroki/docs/api-reference.md) -- all MCP tools
- [Diagram Types](../reference/diagram-types.md) -- explore other diagram types
