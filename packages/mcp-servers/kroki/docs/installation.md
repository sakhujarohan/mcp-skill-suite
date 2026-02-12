# Installation

## Prerequisites

- Python 3.10 or later
- pip (Python package installer)
- Access to a Kroki instance (public or self-hosted)

## Install from Source

Clone the repository and install the package in development mode:

```bash
git clone https://github.com/yourusername/mcp-skill-suite.git
cd mcp-skill-suite

# Create and activate a virtual environment
python -m venv venv
source venv/bin/activate  # Linux/macOS
# venv\Scripts\activate   # Windows

# Install the kroki-mcp package
pip install -e packages/mcp-servers/kroki

# Install with development dependencies
pip install -e "packages/mcp-servers/kroki[dev]"
```

## Dependencies

The following packages are installed automatically:

| Package | Version | Purpose |
|---------|---------|---------|
| mcp | >= 0.9.0 | Official MCP SDK with FastMCP |
| requests | >= 2.31.0 | HTTP client for Kroki API |
| pydantic | >= 2.0.0 | Data validation and settings |
| jinja2 | >= 3.1.0 | Template rendering engine |
| pyyaml | >= 6.0 | YAML configuration support |
| jsonschema | >= 4.0.0 | JSON Schema validation |

### Development Dependencies

Installed with `pip install -e "packages/mcp-servers/kroki[dev]"`:

| Package | Purpose |
|---------|---------|
| pytest | Test framework |
| pytest-asyncio | Async test support |
| pytest-cov | Coverage reporting |
| black | Code formatting |
| ruff | Linting |
| mypy | Type checking |

## Environment Variables

Create a `.env` file or set these environment variables:

```bash
# Kroki API endpoint (default: public instance)
export KROKI_ENDPOINT=https://kroki.io

# Request timeout in seconds (default: 30)
export KROKI_TIMEOUT=30

# Directory for saving generated diagrams
export KROKI_OUTPUT_DIR=/tmp/kroki-diagrams

# Custom template directory (optional)
export TEMPLATE_DIR=
```

A `.env.example` file is provided in the package root for reference.

## Verify Installation

After installation, verify the server starts correctly:

```bash
kroki-mcp --help
```

You can also verify programmatically:

```python
from kroki_mcp.kroki_client import KrokiClient

client = KrokiClient()
print(f"Endpoint: {client.endpoint}")
print(f"Server reachable: {client.health_check()}")
```

## Docker Installation

For containerized deployment, see the [Docker setup](../../../../deployment/docker/) or the [self-hosting guide](../../../../docs/guides/self-hosting-kroki.md).

```bash
cd deployment/docker
docker compose up -d
```

## Next Steps

- [Configuration](configuration.md) -- customize environment variables
- [API Reference](api-reference.md) -- learn the available MCP tools
- [Troubleshooting](troubleshooting.md) -- resolve common issues
