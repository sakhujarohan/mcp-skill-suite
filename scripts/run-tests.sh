#!/bin/bash
# Run tests with coverage for the kroki-mcp package.
#
# Usage:
#   ./scripts/run-tests.sh            # Run all tests
#   ./scripts/run-tests.sh -v         # Verbose output
#   ./scripts/run-tests.sh -k "test_validate"  # Filter tests

set -euo pipefail

REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
KROKI_TESTS="${REPO_ROOT}/packages/mcp-servers/kroki/tests"
KROKI_SRC="${REPO_ROOT}/packages/mcp-servers/kroki/src"

# Activate venv if it exists and is not already active
VENV_DIR="${REPO_ROOT}/venv"
if [ -d "$VENV_DIR" ] && [ -z "${VIRTUAL_ENV:-}" ]; then
    echo "Activating virtual environment..."
    source "${VENV_DIR}/bin/activate"
fi

# Check that pytest is available
if ! command -v pytest &>/dev/null; then
    echo "ERROR: pytest is not installed."
    echo "Run: pip install -e 'packages/mcp-servers/kroki[dev]'"
    exit 1
fi

echo "============================================"
echo " Running Tests"
echo "============================================"
echo ""
echo "Test directory: ${KROKI_TESTS}"
echo "Source directory: ${KROKI_SRC}"
echo ""

# Run pytest with coverage
pytest "${KROKI_TESTS}" \
    --cov="${KROKI_SRC}/kroki_mcp" \
    --cov-report=term-missing \
    --cov-report=html:"${REPO_ROOT}/htmlcov" \
    "$@"

echo ""
echo "Coverage report saved to: ${REPO_ROOT}/htmlcov/index.html"
