# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [1.0.0] - 2026-02-12

### Added
- **Kroki MCP Server** with 7 tools: `generate_diagram`, `validate_diagram`, `list_templates`, `get_template`, `generate_from_template`, `list_diagram_types`, `get_server_info`
- **Diagram validators** for PlantUML, Mermaid, ERD, GraphViz with detailed error messages and auto-fix suggestions
- **Template library** with 15 templates across 5 categories:
  - Databases (3): e-commerce, blog, SaaS
  - Architecture (4): microservices basic, event-driven, three-tier web, serverless AWS
  - Workflows (3): user authentication, order fulfillment, CI/CD pipeline
  - Patterns (3): singleton, factory, observer
  - Cloud (2): AWS web app, Kubernetes deployment
- **Jinja2 template rendering** with variable substitution, conditionals, and loops
- **Diagram generation skill** for Claude with decision trees, quality guidelines, and conversation patterns
- **Comprehensive test suite** with 116 tests and 92% code coverage
- **Documentation**: installation, configuration, API reference, troubleshooting, tutorials
- **Docker support** with Dockerfile and docker-compose.yml for self-hosted Kroki
- **Example scripts**: basic usage, batch generation, documentation pipeline
- **GitHub Actions** CI/CD with test and lint workflows
- **Utility scripts**: setup, test runner, template validator
- Support for both public (kroki.io) and self-hosted Kroki endpoints
- Support for 24 diagram types and 4 output formats (SVG, PNG, PDF, JPEG)
