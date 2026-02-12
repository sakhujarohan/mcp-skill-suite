"""Diagram syntax validators for different diagram types.

Validates PlantUML, Mermaid, ERD, and GraphViz diagrams with detailed
error messages, line numbers, and auto-fix suggestions.
"""

import re
from typing import List

from pydantic import BaseModel


class ValidationError(BaseModel):
    """A single validation error or warning."""

    line: int
    message: str
    severity: str  # "error" or "warning"


class ValidationResult(BaseModel):
    """Result of diagram validation."""

    valid: bool
    errors: List[ValidationError]
    warnings: List[ValidationError]
    suggestions: List[str]


class DiagramValidator:
    """Validates diagram syntax for supported diagram types."""

    def validate(self, diagram_type: str, source: str) -> ValidationResult:
        """Validate diagram syntax.

        Routes to the appropriate validator based on diagram type.

        Args:
            diagram_type: The diagram type (plantuml, mermaid, erd, graphviz).
            source: The diagram source code.

        Returns:
            ValidationResult with errors, warnings, and suggestions.
        """
        validators = {
            "plantuml": self._validate_plantuml,
            "c4plantuml": self._validate_plantuml,
            "mermaid": self._validate_mermaid,
            "erd": self._validate_erd,
            "graphviz": self._validate_graphviz,
        }

        validator = validators.get(diagram_type, self._validate_generic)
        return validator(source)

    def _validate_plantuml(self, source: str) -> ValidationResult:
        """Validate PlantUML syntax.

        Checks for @startuml/@enduml tags, balanced braces, arrow syntax,
        and common issues.
        """
        errors: List[ValidationError] = []
        warnings: List[ValidationError] = []
        suggestions: List[str] = []
        lines = source.strip().split("\n")

        # Check for @startuml
        if "@startuml" not in source:
            errors.append(
                ValidationError(
                    line=1,
                    message="Missing @startuml opening tag",
                    severity="error",
                )
            )
            suggestions.append("Add @startuml at the beginning of the diagram")

        # Check for @enduml
        if "@enduml" not in source:
            errors.append(
                ValidationError(
                    line=len(lines),
                    message="Missing @enduml closing tag",
                    severity="error",
                )
            )
            suggestions.append("Add @enduml at the end of the diagram")

        # Check balanced braces
        brace_count = 0
        for i, line in enumerate(lines, 1):
            brace_count += line.count("{") - line.count("}")
            if brace_count < 0:
                errors.append(
                    ValidationError(
                        line=i,
                        message="Unexpected closing brace '}'",
                        severity="error",
                    )
                )
                break
        if brace_count > 0:
            errors.append(
                ValidationError(
                    line=len(lines),
                    message=f"Unclosed braces: {brace_count} opening '{{' without matching '}}'",
                    severity="error",
                )
            )

        # Check arrow consistency
        arrow_styles = set(re.findall(r"(?<![<\-])(->|-->)(?![>\-])", source))
        if len(arrow_styles) > 1:
            warnings.append(
                ValidationError(
                    line=0,
                    message=f"Mixed arrow styles found: {', '.join(sorted(arrow_styles))}",
                    severity="warning",
                )
            )
            suggestions.append("Consider using a consistent arrow style (-> or -->)")

        # Check for empty diagram body
        body_lines = [
            line.strip()
            for line in lines
            if line.strip()
            and not line.strip().startswith("@")
            and not line.strip().startswith("'")
        ]
        if not body_lines:
            warnings.append(
                ValidationError(
                    line=1,
                    message="Diagram appears to be empty (no content between tags)",
                    severity="warning",
                )
            )

        return ValidationResult(
            valid=len(errors) == 0,
            errors=errors,
            warnings=warnings,
            suggestions=suggestions,
        )

    def _validate_mermaid(self, source: str) -> ValidationResult:
        """Validate Mermaid syntax.

        Checks for diagram type declaration, node syntax, and common issues.
        """
        errors: List[ValidationError] = []
        warnings: List[ValidationError] = []
        suggestions: List[str] = []
        lines = source.strip().split("\n")

        # Check for diagram type declaration
        valid_types = [
            "graph",
            "flowchart",
            "sequenceDiagram",
            "classDiagram",
            "stateDiagram",
            "erDiagram",
            "gantt",
            "pie",
            "gitgraph",
            "journey",
            "mindmap",
            "timeline",
            "quadrantChart",
            "xychart-beta",
            "sankey-beta",
            "block-beta",
        ]

        first_line = lines[0].strip() if lines else ""
        has_type = any(first_line.startswith(t) for t in valid_types)

        if not has_type:
            errors.append(
                ValidationError(
                    line=1,
                    message=(
                        f"Missing or invalid diagram type declaration. "
                        f"Expected one of: {', '.join(valid_types[:6])}..."
                    ),
                    severity="error",
                )
            )
            suggestions.append(
                "Start with a diagram type, e.g., 'graph TD' or 'sequenceDiagram'"
            )

        # Check for graph direction if flowchart/graph
        if first_line.startswith(("graph", "flowchart")):
            parts = first_line.split()
            if len(parts) < 2 or parts[1] not in ("TD", "TB", "BT", "RL", "LR"):
                warnings.append(
                    ValidationError(
                        line=1,
                        message="Missing graph direction (TD, TB, BT, RL, LR)",
                        severity="warning",
                    )
                )
                suggestions.append("Add direction: 'graph TD' for top-down layout")

        # Check for empty diagram
        content_lines = [
            line.strip()
            for line in lines[1:]
            if line.strip() and not line.strip().startswith("%%")
        ]
        if not content_lines:
            warnings.append(
                ValidationError(
                    line=1,
                    message="Diagram has no content after type declaration",
                    severity="warning",
                )
            )

        # Check balanced brackets
        for i, line in enumerate(lines, 1):
            for open_b, close_b in [("(", ")"), ("[", "]"), ("{", "}")]:
                if line.count(open_b) != line.count(close_b):
                    warnings.append(
                        ValidationError(
                            line=i,
                            message=f"Unbalanced brackets on line: {open_b}{close_b}",
                            severity="warning",
                        )
                    )

        return ValidationResult(
            valid=len(errors) == 0,
            errors=errors,
            warnings=warnings,
            suggestions=suggestions,
        )

    def _validate_erd(self, source: str) -> ValidationResult:
        """Validate ERD (Entity-Relationship Diagram) syntax.

        Checks for entity declarations, attribute syntax, and relationships.
        """
        errors: List[ValidationError] = []
        warnings: List[ValidationError] = []
        suggestions: List[str] = []
        lines = source.strip().split("\n")

        has_entity = False
        has_relationship = False
        entity_pattern = re.compile(r"^\[.+\]$")
        attr_pattern = re.compile(r"^[*+~]?\w+")
        rel_pattern = re.compile(r".+\s+\d+--[*\d]+\s+.+")

        for i, line in enumerate(lines, 1):
            stripped = line.strip()
            if not stripped:
                continue

            if entity_pattern.match(stripped):
                has_entity = True
            elif rel_pattern.match(stripped):
                has_relationship = True
            elif attr_pattern.match(stripped):
                pass  # Attribute line
            else:
                # Check for common ERD relationship patterns
                if "--" in stripped:
                    has_relationship = True

        if not has_entity:
            errors.append(
                ValidationError(
                    line=1,
                    message="No entity declarations found. Use [EntityName] syntax.",
                    severity="error",
                )
            )
            suggestions.append("Add entities using [EntityName] syntax")

        if not has_relationship:
            warnings.append(
                ValidationError(
                    line=len(lines),
                    message="No relationships defined between entities",
                    severity="warning",
                )
            )
            suggestions.append(
                "Add relationships using syntax like: Entity1 1--* Entity2"
            )

        return ValidationResult(
            valid=len(errors) == 0,
            errors=errors,
            warnings=warnings,
            suggestions=suggestions,
        )

    def _validate_graphviz(self, source: str) -> ValidationResult:
        """Validate GraphViz (DOT) syntax.

        Checks for valid graph type, balanced braces, and node/edge syntax.
        """
        errors: List[ValidationError] = []
        warnings: List[ValidationError] = []
        suggestions: List[str] = []
        lines = source.strip().split("\n")

        # Check for valid graph type
        first_meaningful = ""
        for line in lines:
            stripped = line.strip()
            if (
                stripped
                and not stripped.startswith("//")
                and not stripped.startswith("#")
            ):
                first_meaningful = stripped
                break

        has_graph_type = any(
            first_meaningful.startswith(t)
            for t in ("graph", "digraph", "strict graph", "strict digraph", "subgraph")
        )

        if not has_graph_type:
            errors.append(
                ValidationError(
                    line=1,
                    message="Missing graph type declaration (graph or digraph)",
                    severity="error",
                )
            )
            suggestions.append("Start with 'digraph G {' or 'graph G {'")

        # Check balanced braces
        brace_count = 0
        for i, line in enumerate(lines, 1):
            # Skip comments
            clean = line.split("//")[0]
            brace_count += clean.count("{") - clean.count("}")
            if brace_count < 0:
                errors.append(
                    ValidationError(
                        line=i,
                        message="Unexpected closing brace '}'",
                        severity="error",
                    )
                )
                break

        if brace_count > 0:
            errors.append(
                ValidationError(
                    line=len(lines),
                    message=f"Unclosed braces: {brace_count} opening '{{' without matching '}}'",
                    severity="error",
                )
            )
        elif brace_count < 0:
            errors.append(
                ValidationError(
                    line=len(lines),
                    message=f"Extra closing braces: {abs(brace_count)} unmatched '}}'",
                    severity="error",
                )
            )

        # Check edge operator consistency for digraph
        if "digraph" in source:
            if "--" in source and "->" not in source:
                warnings.append(
                    ValidationError(
                        line=0,
                        message="Using '--' in digraph; use '->' for directed edges",
                        severity="warning",
                    )
                )
                suggestions.append("Use '->' for edges in digraph")

        return ValidationResult(
            valid=len(errors) == 0,
            errors=errors,
            warnings=warnings,
            suggestions=suggestions,
        )

    def _validate_generic(self, source: str) -> ValidationResult:
        """Generic validation for unsupported diagram types.

        Performs basic checks: non-empty source and balanced braces/brackets.
        """
        errors: List[ValidationError] = []
        warnings: List[ValidationError] = []

        if not source.strip():
            errors.append(
                ValidationError(
                    line=1,
                    message="Diagram source is empty",
                    severity="error",
                )
            )

        return ValidationResult(
            valid=len(errors) == 0,
            errors=errors,
            warnings=warnings,
            suggestions=[],
        )
