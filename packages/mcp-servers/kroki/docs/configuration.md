# Configuration

All configuration is done through environment variables. No configuration files are required.

## Environment Variables

### KROKI_ENDPOINT

The URL of the Kroki API server.

| Property | Value |
|----------|-------|
| Default | `https://kroki.io` |
| Required | No |

**Public instance (default):**

```bash
export KROKI_ENDPOINT=https://kroki.io
```

**Self-hosted instance:**

```bash
export KROKI_ENDPOINT=http://localhost:8000
```

**Self-hosted on a remote server:**

```bash
export KROKI_ENDPOINT=https://kroki.internal.example.com
```

The trailing slash is stripped automatically, so both `http://localhost:8000` and `http://localhost:8000/` work.

### KROKI_TIMEOUT

Request timeout in seconds for Kroki API calls.

| Property | Value |
|----------|-------|
| Default | `30` |
| Required | No |

For complex diagrams or slow connections, increase the timeout:

```bash
export KROKI_TIMEOUT=60
```

For fast local instances, you can reduce it:

```bash
export KROKI_TIMEOUT=10
```

### KROKI_OUTPUT_DIR

Default directory for saving generated diagrams when no explicit path is provided.

| Property | Value |
|----------|-------|
| Default | `/tmp/kroki-diagrams` |
| Required | No |

```bash
export KROKI_OUTPUT_DIR=/home/user/diagrams
```

The directory is created automatically if it does not exist.

### TEMPLATE_DIR

Path to a custom template directory. When set, templates are loaded from this directory instead of the bundled templates.

| Property | Value |
|----------|-------|
| Default | Bundled package templates |
| Required | No |

```bash
export TEMPLATE_DIR=/home/user/my-templates
```

Custom templates must follow the same JSON format as the bundled templates. See the [template creation guide](../../../../docs/guides/template-creation.md) for details.

## Configuration Examples

### Development with Public Kroki

Minimal setup using the public Kroki instance:

```bash
# .env
KROKI_ENDPOINT=https://kroki.io
KROKI_TIMEOUT=30
KROKI_OUTPUT_DIR=/tmp/kroki-diagrams
```

### Production with Self-Hosted Kroki

For privacy and performance, run your own Kroki instance:

```bash
# .env
KROKI_ENDPOINT=http://kroki:8000
KROKI_TIMEOUT=15
KROKI_OUTPUT_DIR=/var/lib/kroki/output
TEMPLATE_DIR=/etc/kroki-mcp/templates
```

### Docker Compose

When using Docker Compose, set variables in the `docker-compose.yml`:

```yaml
services:
  kroki-mcp:
    environment:
      KROKI_ENDPOINT: http://kroki:8000
      KROKI_TIMEOUT: "15"
      KROKI_OUTPUT_DIR: /output
```

### CI/CD Pipelines

In GitHub Actions or similar CI systems:

```yaml
env:
  KROKI_ENDPOINT: https://kroki.io
  KROKI_TIMEOUT: "60"
  KROKI_OUTPUT_DIR: ${{ runner.temp }}/diagrams
```

## Programmatic Configuration

You can also configure the client directly in Python code:

```python
from kroki_mcp.kroki_client import KrokiClient

# Override environment variables
client = KrokiClient(
    endpoint="http://localhost:8000",
    timeout=60,
)
```

```python
from kroki_mcp.templates import TemplateLibrary

# Use custom template directory
lib = TemplateLibrary(template_dir="/path/to/templates")
```
