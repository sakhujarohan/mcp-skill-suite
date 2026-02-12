"""Tests for the DiagramValidator.

Tests all validator types: PlantUML, Mermaid, ERD, GraphViz, and the
generic fallback validator.
"""

from pathlib import Path

import pytest

from kroki_mcp.validator import DiagramValidator

FIXTURES = Path(__file__).parent / "fixtures"
VALID = FIXTURES / "valid_diagrams"
INVALID = FIXTURES / "invalid_diagrams"


@pytest.fixture
def validator() -> DiagramValidator:
    return DiagramValidator()


# ---------------------------------------------------------------------------
# Helper
# ---------------------------------------------------------------------------


def _read(path: Path) -> str:
    return path.read_text()


# ===========================================================================
# PlantUML Validator
# ===========================================================================


class TestPlantUMLValidator:

    def test_valid_diagram(self, validator: DiagramValidator) -> None:
        source = _read(VALID / "plantuml_class.puml")
        result = validator.validate("plantuml", source)
        assert result.valid is True
        assert len(result.errors) == 0

    def test_missing_startuml(self, validator: DiagramValidator) -> None:
        source = "class User {\n    +String name\n}\n@enduml"
        result = validator.validate("plantuml", source)
        assert result.valid is False
        assert any("@startuml" in e.message for e in result.errors)

    def test_missing_enduml(self, validator: DiagramValidator) -> None:
        source = "@startuml\nclass User {\n    +String name\n}"
        result = validator.validate("plantuml", source)
        assert result.valid is False
        assert any("@enduml" in e.message for e in result.errors)

    def test_missing_both_tags(self, validator: DiagramValidator) -> None:
        """Fixture file: plantuml_no_tags.puml has no @startuml or @enduml."""
        source = _read(INVALID / "plantuml_no_tags.puml")
        result = validator.validate("plantuml", source)
        assert result.valid is False
        assert len(result.errors) >= 2
        messages = " ".join(e.message for e in result.errors)
        assert "@startuml" in messages
        assert "@enduml" in messages

    def test_empty_body(self, validator: DiagramValidator) -> None:
        source = "@startuml\n@enduml"
        result = validator.validate("plantuml", source)
        assert result.valid is True  # No errors, just a warning
        assert any("empty" in w.message.lower() for w in result.warnings)

    def test_unbalanced_braces(self, validator: DiagramValidator) -> None:
        source = "@startuml\nclass User {\n    +String name\n@enduml"
        result = validator.validate("plantuml", source)
        assert result.valid is False
        assert any("brace" in e.message.lower() for e in result.errors)

    def test_c4plantuml_uses_plantuml_validator(
        self, validator: DiagramValidator
    ) -> None:
        """c4plantuml should route to the PlantUML validator."""
        source = '@startuml\nPerson(user, "User")\n@enduml'
        result = validator.validate("c4plantuml", source)
        assert result.valid is True


# ===========================================================================
# Mermaid Validator
# ===========================================================================


class TestMermaidValidator:

    def test_valid_flowchart(self, validator: DiagramValidator) -> None:
        source = _read(VALID / "mermaid_flowchart.mmd")
        result = validator.validate("mermaid", source)
        assert result.valid is True
        assert len(result.errors) == 0

    def test_valid_sequence_diagram(self, validator: DiagramValidator) -> None:
        source = "sequenceDiagram\n    Alice->>Bob: Hello\n    Bob->>Alice: Hi"
        result = validator.validate("mermaid", source)
        assert result.valid is True
        assert len(result.errors) == 0

    def test_missing_type_declaration(self, validator: DiagramValidator) -> None:
        source = _read(INVALID / "mermaid_no_type.mmd")
        result = validator.validate("mermaid", source)
        assert result.valid is False
        assert any("type" in e.message.lower() for e in result.errors)

    def test_missing_direction(self, validator: DiagramValidator) -> None:
        source = "graph\n    A --> B"
        result = validator.validate("mermaid", source)
        # Should be valid (direction is a warning, not an error)
        assert result.valid is True
        assert any("direction" in w.message.lower() for w in result.warnings)

    def test_flowchart_with_direction(self, validator: DiagramValidator) -> None:
        source = "flowchart LR\n    A --> B"
        result = validator.validate("mermaid", source)
        assert result.valid is True
        assert not any("direction" in w.message.lower() for w in result.warnings)


# ===========================================================================
# ERD Validator
# ===========================================================================


class TestERDValidator:

    def test_valid_erd(self, validator: DiagramValidator) -> None:
        source = _read(VALID / "erd_simple.erd")
        result = validator.validate("erd", source)
        assert result.valid is True
        assert len(result.errors) == 0

    def test_no_entities(self, validator: DiagramValidator) -> None:
        source = _read(INVALID / "erd_no_entities.erd")
        result = validator.validate("erd", source)
        assert result.valid is False
        assert any("entity" in e.message.lower() for e in result.errors)

    def test_no_relationships(self, validator: DiagramValidator) -> None:
        source = "[User]\n*id\nname\nemail"
        result = validator.validate("erd", source)
        # No relationships is a warning, not an error
        assert result.valid is True
        assert any("relationship" in w.message.lower() for w in result.warnings)

    def test_entities_with_relationships(self, validator: DiagramValidator) -> None:
        source = "[A]\n*id\n\n[B]\n*id\n\nA 1--* B"
        result = validator.validate("erd", source)
        assert result.valid is True
        assert len(result.errors) == 0
        assert not any("relationship" in w.message.lower() for w in result.warnings)


# ===========================================================================
# GraphViz Validator
# ===========================================================================


class TestGraphVizValidator:

    def test_valid_digraph(self, validator: DiagramValidator) -> None:
        source = _read(VALID / "graphviz_simple.dot")
        result = validator.validate("graphviz", source)
        assert result.valid is True
        assert len(result.errors) == 0

    def test_missing_graph_type(self, validator: DiagramValidator) -> None:
        source = "{\n    A -> B\n}"
        result = validator.validate("graphviz", source)
        assert result.valid is False
        assert any(
            "graph type" in e.message.lower() or "digraph" in e.message.lower()
            for e in result.errors
        )

    def test_unbalanced_braces(self, validator: DiagramValidator) -> None:
        source = _read(INVALID / "graphviz_unbalanced.dot")
        result = validator.validate("graphviz", source)
        assert result.valid is False
        assert any("brace" in e.message.lower() for e in result.errors)

    def test_wrong_edge_operator(self, validator: DiagramValidator) -> None:
        """Using '--' in digraph should produce a warning."""
        source = "digraph G {\n    A -- B\n}"
        result = validator.validate("graphviz", source)
        # It's valid but has a warning about edge operator
        assert any("--" in w.message for w in result.warnings)

    def test_valid_undirected_graph(self, validator: DiagramValidator) -> None:
        source = "graph G {\n    A -- B\n    B -- C\n}"
        result = validator.validate("graphviz", source)
        assert result.valid is True
        assert len(result.errors) == 0


# ===========================================================================
# Generic Validator (fallback)
# ===========================================================================


class TestGenericValidator:

    def test_valid_content(self, validator: DiagramValidator) -> None:
        source = "some valid content\nfor an unknown diagram type"
        result = validator.validate("unknown_type", source)
        assert result.valid is True
        assert len(result.errors) == 0

    def test_empty_content(self, validator: DiagramValidator) -> None:
        result = validator.validate("unknown_type", "")
        assert result.valid is False
        assert any("empty" in e.message.lower() for e in result.errors)

    def test_whitespace_only(self, validator: DiagramValidator) -> None:
        result = validator.validate("unknown_type", "   \n\n  \t ")
        assert result.valid is False
        assert any("empty" in e.message.lower() for e in result.errors)


# ===========================================================================
# ValidationResult shape
# ===========================================================================


class TestValidationResult:

    def test_model_dump_keys(self, validator: DiagramValidator) -> None:
        source = "@startuml\nclass A {}\n@enduml"
        result = validator.validate("plantuml", source)
        dumped = result.model_dump()
        assert "valid" in dumped
        assert "errors" in dumped
        assert "warnings" in dumped
        assert "suggestions" in dumped

    def test_error_has_severity(self, validator: DiagramValidator) -> None:
        source = "class A {}"
        result = validator.validate("plantuml", source)
        assert len(result.errors) > 0
        for err in result.errors:
            assert err.severity == "error"
