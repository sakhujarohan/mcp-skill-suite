#!/bin/bash
# Setup script for mcp-skill-suite
#
# Creates a virtual environment, installs dependencies, and validates templates.
#
# Usage:
#   ./scripts/setup.sh

set -euo pipefail

REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
VENV_DIR="${REPO_ROOT}/venv"
KROKI_PKG="${REPO_ROOT}/packages/mcp-servers/kroki"

echo "============================================"
echo " mcp-skill-suite Setup"
echo "============================================"
echo ""

# Check Python version
PYTHON=""
for candidate in python3.12 python3.11 python3.10 python3; do
    if command -v "$candidate" &>/dev/null; then
        version=$("$candidate" -c "import sys; print(f'{sys.version_info.major}.{sys.version_info.minor}')")
        major=$("$candidate" -c "import sys; print(sys.version_info.major)")
        minor=$("$candidate" -c "import sys; print(sys.version_info.minor)")
        if [ "$major" -ge 3 ] && [ "$minor" -ge 10 ]; then
            PYTHON="$candidate"
            break
        fi
    fi
done

if [ -z "$PYTHON" ]; then
    echo "ERROR: Python 3.10 or later is required."
    echo "Install Python from https://www.python.org/downloads/"
    exit 1
fi

echo "Using Python: $PYTHON ($($PYTHON --version))"

# Create virtual environment
if [ -d "$VENV_DIR" ]; then
    echo "Virtual environment already exists at ${VENV_DIR}"
else
    echo "Creating virtual environment..."
    "$PYTHON" -m venv "$VENV_DIR"
    echo "Virtual environment created at ${VENV_DIR}"
fi

# Activate virtual environment
echo "Activating virtual environment..."
source "${VENV_DIR}/bin/activate"

# Upgrade pip
echo "Upgrading pip..."
pip install --quiet --upgrade pip

# Install the kroki-mcp package with dev dependencies
echo "Installing kroki-mcp with dev dependencies..."
pip install --quiet -e "${KROKI_PKG}[dev]"

# Verify installation
echo ""
echo "Verifying installation..."
python -c "from kroki_mcp.server import mcp; print('  kroki_mcp: OK')"
python -c "from kroki_mcp.kroki_client import KrokiClient; print('  KrokiClient: OK')"
python -c "from kroki_mcp.validator import DiagramValidator; print('  DiagramValidator: OK')"
python -c "from kroki_mcp.templates import TemplateLibrary; print('  TemplateLibrary: OK')"

# Validate templates
echo ""
echo "Validating templates..."
TEMPLATE_DIR="${KROKI_PKG}/templates"
if [ -d "$TEMPLATE_DIR" ]; then
    template_count=$(find "$TEMPLATE_DIR" -name "*.json" | wc -l | tr -d ' ')
    echo "  Found ${template_count} template files"

    python -c "
from kroki_mcp.templates import TemplateLibrary
lib = TemplateLibrary()
templates = lib.list_templates()
print(f'  Loaded {len(templates)} templates successfully')
for cat in lib.get_categories():
    print(f'    {cat[\"name\"]}: {cat[\"template_count\"]} templates')
"
else
    echo "  WARNING: Template directory not found at ${TEMPLATE_DIR}"
fi

# Check Kroki connectivity
echo ""
echo "Checking Kroki connectivity..."
python -c "
from kroki_mcp.kroki_client import KrokiClient
client = KrokiClient()
reachable = client.health_check()
print(f'  Endpoint: {client.endpoint}')
print(f'  Reachable: {reachable}')
if not reachable:
    print('  NOTE: The public Kroki instance may be temporarily unavailable.')
    print('        You can self-host with: docker run -d -p 8000:8000 yuzutech/kroki')
"

echo ""
echo "============================================"
echo " Setup complete!"
echo "============================================"
echo ""
echo "To activate the virtual environment:"
echo "  source ${VENV_DIR}/bin/activate"
echo ""
echo "To run the MCP server:"
echo "  kroki-mcp"
echo ""
echo "To run tests:"
echo "  ./scripts/run-tests.sh"
echo ""
