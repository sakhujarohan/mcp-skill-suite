# Contributing to MCP Skill Suite

Thank you for your interest in contributing! This guide will help you get started.

## Getting Started

1. Fork the repository
2. Clone your fork
3. Create a feature branch
4. Make your changes
5. Submit a pull request

## Development Setup

```bash
# Clone the repository
git clone https://github.com/sakhujarohan/mcp-skill-suite.git
cd mcp-skill-suite

# Install dependencies
pip install -e "packages/mcp-servers/kroki[dev]"

# Run tests
pytest packages/mcp-servers/kroki/tests
```

## Code Standards

- Python 3.10+
- Type hints required
- PEP 8 compliance (enforced by Black and Ruff)
- Docstrings for all public functions
- Tests required for new features

## Pull Request Process

1. Update documentation for any changed functionality
2. Add tests for new features
3. Ensure all tests pass
4. Update CHANGELOG.md
5. Request review from maintainers

## Adding Templates

See [Template Creation Guide](docs/guides/template-creation.md) for how to contribute new diagram templates.

## Reporting Issues

Use the GitHub issue templates:
- Bug reports
- Feature requests
- Template contributions

## Code of Conduct

Please read our [Code of Conduct](CODE_OF_CONDUCT.md) before contributing.
