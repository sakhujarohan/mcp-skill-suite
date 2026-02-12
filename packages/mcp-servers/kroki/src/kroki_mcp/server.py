"""Kroki MCP Server - Advanced diagram generation with validation and templates.

Provides 7 MCP tools for generating, validating, and managing diagrams
via the Kroki API with built-in template support.
"""

import os
from typing import Optional

from mcp.server.fastmcp import FastMCP

from .kroki_client import KrokiClient, KrokiAPIError
from .templates import TemplateLibrary
from .validator import DiagramValidator

mcp = FastMCP("kroki-mcp")

# Initialize components
_client: Optional[KrokiClient] = None
_validator: Optional[DiagramValidator] = None
_template_lib: Optional[TemplateLibrary] = None


def _get_client() -> KrokiClient:
    global _client
    if _client is None:
        _client = KrokiClient()
    return _client


def _get_validator() -> DiagramValidator:
    global _validator
    if _validator is None:
        _validator = DiagramValidator()
    return _validator


def _get_template_lib() -> TemplateLibrary:
    global _template_lib
    if _template_lib is None:
        template_dir = os.getenv("TEMPLATE_DIR") or None
        _template_lib = TemplateLibrary(template_dir=template_dir)
    return _template_lib


@mcp.tool()
def generate_diagram(
    diagram_type: str,
    source: str,
    output_format: str = "svg",
    validate: bool = True,
    save_path: Optional[str] = None,
) -> str:
    """Generate a diagram using the Kroki API.

    Args:
        diagram_type: Diagram type (plantuml, mermaid, erd, graphviz, c4plantuml, etc.)
        source: Diagram source code
        output_format: Output format - svg, png, pdf, or jpeg (default: svg)
        validate: Whether to validate syntax before generating (default: True)
        save_path: Optional file path to save the diagram

    Returns:
        Success message with file path, or the SVG content for svg format
    """
    client = _get_client()

    # Validate first if requested
    if validate:
        validator = _get_validator()
        result = validator.validate(diagram_type, source)
        if not result.valid:
            error_msgs = [f"  Line {e.line}: {e.message}" for e in result.errors]
            suggestion_msgs = [f"  - {s}" for s in result.suggestions]
            return (
                f"Validation failed for {diagram_type} diagram:\n"
                f"\nErrors:\n" + "\n".join(error_msgs)
                + (
                    f"\n\nSuggestions:\n" + "\n".join(suggestion_msgs)
                    if suggestion_msgs
                    else ""
                )
            )

    try:
        if save_path:
            path = client.save_diagram(diagram_type, source, save_path, output_format)
            return f"Diagram saved to: {path}"
        else:
            content = client.generate(diagram_type, source, output_format)
            if output_format == "svg":
                return content.decode("utf-8")
            else:
                # For binary formats, save to default output dir
                output_dir = os.getenv("KROKI_OUTPUT_DIR", "/tmp/kroki-diagrams")
                os.makedirs(output_dir, exist_ok=True)
                filename = f"diagram.{output_format}"
                path = os.path.join(output_dir, filename)
                with open(path, "wb") as f:
                    f.write(content)
                return f"Diagram saved to: {path}"
    except KrokiAPIError as e:
        return f"Generation failed: {e}"
    except ValueError as e:
        return f"Invalid input: {e}"


@mcp.tool()
def validate_diagram(diagram_type: str, source: str) -> dict:
    """Validate diagram syntax without generating.

    Checks syntax rules specific to the diagram type and returns
    detailed errors, warnings, and auto-fix suggestions.

    Args:
        diagram_type: Diagram type (plantuml, mermaid, erd, graphviz)
        source: Diagram source code to validate

    Returns:
        Validation result with valid, errors, warnings, and suggestions
    """
    validator = _get_validator()
    result = validator.validate(diagram_type, source)
    return result.model_dump()


@mcp.tool()
def list_templates(category: Optional[str] = None) -> list:
    """List available diagram templates.

    Browse the template library, optionally filtered by category.

    Args:
        category: Optional category filter (databases, architecture,
            workflows, patterns, cloud)

    Returns:
        List of templates with name, description, category, and variables
    """
    lib = _get_template_lib()
    templates = lib.list_templates(category=category)
    return [t.model_dump() for t in templates]


@mcp.tool()
def get_template(name: str) -> dict:
    """Get detailed information about a specific template.

    Returns the template's metadata, available variables with types
    and defaults, and the template source.

    Args:
        name: Template name (e.g., 'ecommerce-database', 'microservices-basic')

    Returns:
        Template details including variables, diagram type, and source
    """
    lib = _get_template_lib()
    try:
        template = lib.get_template(name)
        return template.model_dump()
    except KeyError as e:
        return {"error": str(e)}


@mcp.tool()
def generate_from_template(
    template_name: str,
    variables: Optional[dict] = None,
    output_format: str = "svg",
    save_path: Optional[str] = None,
) -> str:
    """Generate a diagram from a template with variable customization.

    Renders a template with the provided variables (or defaults),
    then generates the diagram via Kroki.

    Args:
        template_name: Name of the template to use
        variables: Dict of template variable values (optional, uses defaults)
        output_format: Output format - svg, png, pdf, or jpeg (default: svg)
        save_path: Optional file path to save the diagram

    Returns:
        Success message with file path or SVG content
    """
    lib = _get_template_lib()
    vars_dict = variables or {}

    try:
        rendered_source, diagram_type = lib.render_template(
            template_name, **vars_dict
        )
    except KeyError as e:
        return f"Template error: {e}"

    return generate_diagram(
        diagram_type=diagram_type,
        source=rendered_source,
        output_format=output_format,
        validate=True,
        save_path=save_path,
    )


@mcp.tool()
def list_diagram_types() -> list:
    """List all supported diagram types with descriptions.

    Returns a reference of every diagram type supported by Kroki,
    including descriptions, complexity levels, and best use cases.

    Returns:
        List of diagram types with metadata
    """
    return [
        {
            "type": "plantuml",
            "description": "UML diagrams (class, sequence, component, activity, etc.)",
            "complexity": "medium",
            "best_for": ["sequence diagrams", "class diagrams", "component diagrams"],
        },
        {
            "type": "mermaid",
            "description": "Flowcharts, sequence, ER, Gantt, and more",
            "complexity": "low",
            "best_for": ["flowcharts", "simple sequences", "ER diagrams"],
        },
        {
            "type": "erd",
            "description": "Entity-Relationship Diagrams for database schemas",
            "complexity": "low",
            "best_for": ["database schemas", "data modeling"],
        },
        {
            "type": "graphviz",
            "description": "Directed and undirected graphs using DOT language",
            "complexity": "medium",
            "best_for": ["dependency graphs", "network topologies", "state machines"],
        },
        {
            "type": "c4plantuml",
            "description": "C4 architecture diagrams (context, container, component)",
            "complexity": "medium",
            "best_for": ["system architecture", "microservices", "C4 model"],
        },
        {
            "type": "bpmn",
            "description": "Business Process Model and Notation diagrams",
            "complexity": "medium",
            "best_for": ["business processes", "workflow automation"],
        },
        {
            "type": "d2",
            "description": "Modern, declarative diagram language",
            "complexity": "low",
            "best_for": ["software architecture", "quick diagrams"],
        },
        {
            "type": "blockdiag",
            "description": "Simple block diagrams",
            "complexity": "low",
            "best_for": ["simple architectures", "block diagrams"],
        },
        {
            "type": "seqdiag",
            "description": "Simple sequence diagrams",
            "complexity": "low",
            "best_for": ["basic sequences"],
        },
        {
            "type": "actdiag",
            "description": "Activity diagrams",
            "complexity": "low",
            "best_for": ["activity flows"],
        },
        {
            "type": "nwdiag",
            "description": "Network diagrams",
            "complexity": "low",
            "best_for": ["network topologies", "infrastructure"],
        },
        {
            "type": "ditaa",
            "description": "ASCII art to diagram conversion",
            "complexity": "low",
            "best_for": ["quick sketches", "ASCII-based diagrams"],
        },
        {
            "type": "svgbob",
            "description": "ASCII to SVG conversion",
            "complexity": "low",
            "best_for": ["ASCII art", "text-based diagrams"],
        },
        {
            "type": "excalidraw",
            "description": "Hand-drawn style diagrams",
            "complexity": "medium",
            "best_for": ["informal diagrams", "presentations"],
        },
        {
            "type": "dbml",
            "description": "Database Markup Language for schemas",
            "complexity": "low",
            "best_for": ["database schemas", "ERD alternative"],
        },
    ]


@mcp.tool()
def get_server_info() -> dict:
    """Get Kroki MCP server configuration and status.

    Returns the current server configuration, endpoint info,
    template count, and available features.

    Returns:
        Server configuration and status information
    """
    client = _get_client()
    lib = _get_template_lib()

    healthy = client.health_check()
    templates = lib.list_templates()
    categories = lib.get_categories()

    return {
        "version": "1.0.0",
        "endpoint": client.endpoint,
        "timeout": client.timeout,
        "server_reachable": healthy,
        "supported_diagram_types": len(KrokiClient.SUPPORTED_TYPES),
        "supported_output_formats": KrokiClient.SUPPORTED_FORMATS,
        "template_count": len(templates),
        "template_categories": categories,
        "features": [
            "diagram_generation",
            "syntax_validation",
            "template_library",
            "jinja2_templating",
            "file_saving",
        ],
    }


def main() -> None:
    """Run the Kroki MCP server."""
    mcp.run()


if __name__ == "__main__":
    main()
