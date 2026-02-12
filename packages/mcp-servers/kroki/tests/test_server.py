"""Tests for the Kroki MCP server tool functions.

All Kroki API calls are mocked via _get_client patches.
"""

from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest

from kroki_mcp.kroki_client import KrokiClient, KrokiAPIError

# Import the tool functions directly -- they are plain functions that
# can be called outside of the MCP server transport.
from kroki_mcp.server import (
    generate_diagram,
    validate_diagram,
    list_templates as server_list_templates,
    get_template as server_get_template,
    generate_from_template,
    list_diagram_types,
    get_server_info,
)

TEMPLATE_DIR = str(Path(__file__).parent.parent / "templates")


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def _mock_client(
    svg_content: bytes = b"<svg>ok</svg>", healthy: bool = True
) -> MagicMock:
    """Create a mock KrokiClient with sensible defaults."""
    client = MagicMock(spec=KrokiClient)
    client.generate.return_value = svg_content
    client.save_diagram.return_value = "/tmp/out.svg"
    client.health_check.return_value = healthy
    client.endpoint = "https://kroki.io"
    client.timeout = 30
    return client


@pytest.fixture(autouse=True)
def reset_server_singletons():
    """Reset the server-level singleton caches before each test."""
    import kroki_mcp.server as srv

    srv._client = None
    srv._validator = None
    srv._template_lib = None
    yield
    srv._client = None
    srv._validator = None
    srv._template_lib = None


@pytest.fixture(autouse=True)
def set_template_dir(monkeypatch):
    """Point the template library to the real templates directory."""
    monkeypatch.setenv("TEMPLATE_DIR", TEMPLATE_DIR)


# ===========================================================================
# generate_diagram
# ===========================================================================


class TestGenerateDiagram:

    @patch("kroki_mcp.server._get_client")
    def test_returns_svg_content(self, mock_get_client: MagicMock) -> None:
        mock_get_client.return_value = _mock_client(b"<svg>test</svg>")
        result = generate_diagram(
            diagram_type="plantuml",
            source="@startuml\nA -> B\n@enduml",
            output_format="svg",
            validate=False,
        )
        assert "<svg>test</svg>" in result

    @patch("kroki_mcp.server._get_client")
    def test_validation_failure_returns_error_string(
        self, mock_get_client: MagicMock
    ) -> None:
        mock_get_client.return_value = _mock_client()
        result = generate_diagram(
            diagram_type="plantuml",
            source="not valid plantuml",
            output_format="svg",
            validate=True,
        )
        assert "Validation failed" in result

    @patch("kroki_mcp.server._get_client")
    def test_save_path_returns_save_message(self, mock_get_client: MagicMock) -> None:
        mock_client = _mock_client()
        mock_client.save_diagram.return_value = "/tmp/diagram.svg"
        mock_get_client.return_value = mock_client

        result = generate_diagram(
            diagram_type="plantuml",
            source="@startuml\nA -> B\n@enduml",
            output_format="svg",
            validate=False,
            save_path="/tmp/diagram.svg",
        )
        assert "saved to" in result.lower()
        mock_client.save_diagram.assert_called_once()

    @patch("kroki_mcp.server._get_client")
    def test_api_error_returns_message(self, mock_get_client: MagicMock) -> None:
        mock_client = _mock_client()
        mock_client.generate.side_effect = KrokiAPIError(
            "Server error", status_code=500
        )
        mock_get_client.return_value = mock_client

        result = generate_diagram(
            diagram_type="plantuml",
            source="@startuml\nA -> B\n@enduml",
            output_format="svg",
            validate=False,
        )
        assert "Generation failed" in result

    @patch("kroki_mcp.server._get_client")
    def test_value_error_returns_message(self, mock_get_client: MagicMock) -> None:
        mock_client = _mock_client()
        mock_client.generate.side_effect = ValueError("bad format")
        mock_get_client.return_value = mock_client

        result = generate_diagram(
            diagram_type="plantuml",
            source="@startuml\nA -> B\n@enduml",
            output_format="svg",
            validate=False,
        )
        assert "Invalid input" in result


# ===========================================================================
# validate_diagram
# ===========================================================================


class TestValidateDiagram:

    def test_returns_dict(self) -> None:
        result = validate_diagram("plantuml", "@startuml\nA -> B\n@enduml")
        assert isinstance(result, dict)

    def test_valid_diagram_has_valid_true(self) -> None:
        result = validate_diagram("plantuml", "@startuml\nA -> B\n@enduml")
        assert result["valid"] is True

    def test_invalid_diagram_has_valid_false(self) -> None:
        result = validate_diagram("plantuml", "no tags here")
        assert result["valid"] is False

    def test_result_has_expected_keys(self) -> None:
        result = validate_diagram("mermaid", "graph TD\n    A --> B")
        assert "valid" in result
        assert "errors" in result
        assert "warnings" in result
        assert "suggestions" in result


# ===========================================================================
# list_templates
# ===========================================================================


class TestListTemplates:

    def test_returns_list_of_dicts(self) -> None:
        result = server_list_templates()
        assert isinstance(result, list)
        assert all(isinstance(item, dict) for item in result)

    def test_returns_15_templates(self) -> None:
        result = server_list_templates()
        assert len(result) == 15

    def test_template_dict_has_expected_keys(self) -> None:
        result = server_list_templates()
        for item in result:
            assert "name" in item
            assert "description" in item
            assert "category" in item
            assert "diagram_type" in item

    def test_category_filter(self) -> None:
        result = server_list_templates(category="databases")
        assert len(result) == 3
        for item in result:
            assert item["category"] == "databases"


# ===========================================================================
# get_template
# ===========================================================================


class TestGetTemplate:

    def test_returns_dict_for_valid_name(self) -> None:
        result = server_get_template("ecommerce-database")
        assert isinstance(result, dict)
        assert result["name"] == "ecommerce-database"

    def test_has_template_source(self) -> None:
        result = server_get_template("ecommerce-database")
        assert "template" in result
        assert len(result["template"]) > 0

    def test_invalid_name_returns_error_dict(self) -> None:
        result = server_get_template("nonexistent-template")
        assert isinstance(result, dict)
        assert "error" in result

    def test_variables_present(self) -> None:
        result = server_get_template("design-pattern-singleton")
        assert "variables" in result
        assert "class_name" in result["variables"]


# ===========================================================================
# generate_from_template
# ===========================================================================


class TestGenerateFromTemplate:

    @patch("kroki_mcp.server._get_client")
    def test_end_to_end_with_defaults(self, mock_get_client: MagicMock) -> None:
        mock_get_client.return_value = _mock_client(b"<svg>template-result</svg>")

        result = generate_from_template(
            template_name="design-pattern-singleton",
            output_format="svg",
        )
        # Should call generate successfully (the rendered template is valid PlantUML)
        assert "<svg>template-result</svg>" in result

    @patch("kroki_mcp.server._get_client")
    def test_with_custom_variables(self, mock_get_client: MagicMock) -> None:
        mock_get_client.return_value = _mock_client(b"<svg>custom</svg>")

        result = generate_from_template(
            template_name="design-pattern-singleton",
            variables={"class_name": "CacheManager"},
            output_format="svg",
        )
        assert "<svg>custom</svg>" in result

    def test_nonexistent_template_returns_error(self) -> None:
        result = generate_from_template(
            template_name="nonexistent-template",
        )
        assert "Template error" in result

    @patch("kroki_mcp.server._get_client")
    def test_with_save_path(self, mock_get_client: MagicMock) -> None:
        mock_client = _mock_client()
        mock_client.save_diagram.return_value = "/tmp/template.svg"
        mock_get_client.return_value = mock_client

        result = generate_from_template(
            template_name="design-pattern-singleton",
            output_format="svg",
            save_path="/tmp/template.svg",
        )
        assert "saved to" in result.lower()


# ===========================================================================
# list_diagram_types
# ===========================================================================


class TestListDiagramTypes:

    def test_returns_non_empty_list(self) -> None:
        result = list_diagram_types()
        assert isinstance(result, list)
        assert len(result) > 0

    def test_each_item_has_type_key(self) -> None:
        result = list_diagram_types()
        for item in result:
            assert "type" in item
            assert "description" in item

    def test_contains_common_types(self) -> None:
        result = list_diagram_types()
        types = {item["type"] for item in result}
        assert "plantuml" in types
        assert "mermaid" in types
        assert "erd" in types
        assert "graphviz" in types

    def test_item_shape(self) -> None:
        result = list_diagram_types()
        for item in result:
            assert "type" in item
            assert "description" in item
            assert "complexity" in item
            assert "best_for" in item
            assert isinstance(item["best_for"], list)


# ===========================================================================
# get_server_info
# ===========================================================================


class TestGetServerInfo:

    @patch("kroki_mcp.server._get_client")
    def test_returns_expected_keys(self, mock_get_client: MagicMock) -> None:
        mock_get_client.return_value = _mock_client(healthy=True)

        result = get_server_info()
        assert isinstance(result, dict)

        expected_keys = {
            "version",
            "endpoint",
            "timeout",
            "server_reachable",
            "supported_diagram_types",
            "supported_output_formats",
            "template_count",
            "template_categories",
            "features",
        }
        assert expected_keys.issubset(result.keys())

    @patch("kroki_mcp.server._get_client")
    def test_server_reachable_true(self, mock_get_client: MagicMock) -> None:
        mock_get_client.return_value = _mock_client(healthy=True)
        result = get_server_info()
        assert result["server_reachable"] is True

    @patch("kroki_mcp.server._get_client")
    def test_server_reachable_false(self, mock_get_client: MagicMock) -> None:
        mock_get_client.return_value = _mock_client(healthy=False)
        result = get_server_info()
        assert result["server_reachable"] is False

    @patch("kroki_mcp.server._get_client")
    def test_template_count(self, mock_get_client: MagicMock) -> None:
        mock_get_client.return_value = _mock_client()
        result = get_server_info()
        assert result["template_count"] == 15

    @patch("kroki_mcp.server._get_client")
    def test_features_list(self, mock_get_client: MagicMock) -> None:
        mock_get_client.return_value = _mock_client()
        result = get_server_info()
        assert "diagram_generation" in result["features"]
        assert "syntax_validation" in result["features"]
        assert "template_library" in result["features"]

    @patch("kroki_mcp.server._get_client")
    def test_version_present(self, mock_get_client: MagicMock) -> None:
        mock_get_client.return_value = _mock_client()
        result = get_server_info()
        assert result["version"] == "1.0.0"
