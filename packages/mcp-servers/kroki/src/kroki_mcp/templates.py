"""Template library management.

Loads diagram templates from JSON files, renders them with Jinja2
variable substitution, and provides category-based browsing.
"""

import json
from pathlib import Path
from typing import Dict, List, Optional

from jinja2 import Template as Jinja2Template
from pydantic import BaseModel


class TemplateInfo(BaseModel):
    """Summary information about a template."""

    name: str
    description: str
    category: str
    diagram_type: str
    variables: Dict[str, Dict[str, object]]


class Template(BaseModel):
    """Full template including source code."""

    name: str
    description: str
    diagram_type: str
    category: str
    variables: Dict[str, Dict[str, object]]
    template: str


class TemplateLibrary:
    """Manages loading, browsing, and rendering diagram templates."""

    CATEGORIES: list[str] = [
        "databases",
        "architecture",
        "workflows",
        "patterns",
        "cloud",
    ]

    def __init__(self, template_dir: Optional[str] = None) -> None:
        """Initialize template library.

        Args:
            template_dir: Custom template directory. Defaults to the
                package's bundled templates directory.
        """
        if template_dir:
            self.template_dir = Path(template_dir)
        else:
            self.template_dir = Path(__file__).parent.parent.parent / "templates"

        self.templates: Dict[str, Template] = self._load_templates()

    def _load_templates(self) -> Dict[str, Template]:
        """Load all templates from JSON files in the template directory."""
        templates: Dict[str, Template] = {}

        if not self.template_dir.exists():
            return templates

        for json_file in sorted(self.template_dir.rglob("*.json")):
            try:
                with open(json_file) as f:
                    data = json.load(f)
                template = Template(**data)
                templates[template.name] = template
            except (json.JSONDecodeError, Exception) as e:
                # Skip invalid template files
                print(f"Warning: Failed to load template {json_file}: {e}")

        return templates

    def list_templates(
        self, category: Optional[str] = None
    ) -> List[TemplateInfo]:
        """List available templates.

        Args:
            category: Optional category filter (databases, architecture,
                workflows, patterns, cloud).

        Returns:
            List of template summary objects.
        """
        templates = list(self.templates.values())

        if category:
            templates = [t for t in templates if t.category == category]

        return [
            TemplateInfo(
                name=t.name,
                description=t.description,
                category=t.category,
                diagram_type=t.diagram_type,
                variables=t.variables,
            )
            for t in templates
        ]

    def get_template(self, name: str) -> Template:
        """Get a template by name.

        Args:
            name: Template name.

        Returns:
            The full template object.

        Raises:
            KeyError: If template not found.
        """
        if name not in self.templates:
            available = ", ".join(sorted(self.templates.keys()))
            raise KeyError(
                f"Template '{name}' not found. Available templates: {available}"
            )

        return self.templates[name]

    def render_template(self, name: str, **variables: object) -> tuple[str, str]:
        """Render a template with variable substitution.

        Args:
            name: Template name.
            **variables: Variable values to substitute.

        Returns:
            Tuple of (rendered_source, diagram_type).
        """
        template = self.get_template(name)

        # Merge provided variables with defaults
        render_vars: Dict[str, object] = {}
        for var_name, var_config in template.variables.items():
            if var_name in variables:
                render_vars[var_name] = variables[var_name]
            elif isinstance(var_config, dict) and "default" in var_config:
                render_vars[var_name] = var_config["default"]

        # Render with Jinja2
        jinja_template = Jinja2Template(template.template)
        rendered = jinja_template.render(**render_vars)

        return rendered, template.diagram_type

    def get_categories(self) -> List[Dict[str, object]]:
        """Get available categories with template counts.

        Returns:
            List of category info dicts.
        """
        result: List[Dict[str, object]] = []
        for cat in self.CATEGORIES:
            count = sum(
                1 for t in self.templates.values() if t.category == cat
            )
            if count > 0:
                result.append({"name": cat, "template_count": count})
        return result
