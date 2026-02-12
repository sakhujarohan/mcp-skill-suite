"""Tests for KrokiClient.

All HTTP calls are mocked -- no real network requests are made.
"""

import os
from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest
import requests

from kroki_mcp.kroki_client import KrokiClient, KrokiAPIError

# ===========================================================================
# Initialization
# ===========================================================================


class TestKrokiClientInit:

    def test_default_endpoint(self) -> None:
        """Without env var or argument, defaults to public Kroki instance."""
        with patch.dict(os.environ, {}, clear=True):
            # Remove KROKI_ENDPOINT if present
            os.environ.pop("KROKI_ENDPOINT", None)
            os.environ.pop("KROKI_TIMEOUT", None)
            client = KrokiClient()
        assert client.endpoint == "https://kroki.io"

    def test_custom_endpoint(self) -> None:
        client = KrokiClient(endpoint="http://localhost:8000")
        assert client.endpoint == "http://localhost:8000"

    def test_custom_endpoint_strips_trailing_slash(self) -> None:
        client = KrokiClient(endpoint="http://localhost:8000/")
        assert client.endpoint == "http://localhost:8000"

    def test_env_var_endpoint(self) -> None:
        with patch.dict(os.environ, {"KROKI_ENDPOINT": "http://my-kroki:9000"}):
            client = KrokiClient()
        assert client.endpoint == "http://my-kroki:9000"

    def test_default_timeout(self) -> None:
        with patch.dict(os.environ, {}, clear=True):
            os.environ.pop("KROKI_TIMEOUT", None)
            client = KrokiClient()
        assert client.timeout == 30

    def test_custom_timeout(self) -> None:
        client = KrokiClient(timeout=60)
        assert client.timeout == 60

    def test_env_var_timeout(self) -> None:
        with patch.dict(os.environ, {"KROKI_TIMEOUT": "45"}):
            client = KrokiClient()
        assert client.timeout == 45


# ===========================================================================
# Generate
# ===========================================================================


class TestGenerate:

    def test_validates_diagram_type(self) -> None:
        client = KrokiClient()
        with pytest.raises(ValueError, match="Unsupported diagram type"):
            client.generate("invalid_type", "source")

    def test_validates_output_format(self) -> None:
        client = KrokiClient()
        with pytest.raises(ValueError, match="Unsupported output format"):
            client.generate("plantuml", "source", output_format="gif")

    @patch("kroki_mcp.kroki_client.requests.post")
    def test_successful_generate_returns_bytes(self, mock_post: MagicMock) -> None:
        mock_response = MagicMock()
        mock_response.content = b"<svg>diagram</svg>"
        mock_response.raise_for_status = MagicMock()
        mock_post.return_value = mock_response

        client = KrokiClient()
        result = client.generate("plantuml", "@startuml\nA -> B\n@enduml", "svg")

        assert result == b"<svg>diagram</svg>"
        mock_post.assert_called_once()
        call_args = mock_post.call_args
        assert "plantuml/svg" in call_args[0][0]

    @patch("kroki_mcp.kroki_client.requests.post")
    def test_generate_sends_correct_headers(self, mock_post: MagicMock) -> None:
        mock_response = MagicMock()
        mock_response.content = b"result"
        mock_response.raise_for_status = MagicMock()
        mock_post.return_value = mock_response

        client = KrokiClient()
        client.generate("mermaid", "graph TD\n    A-->B", "svg")

        call_kwargs = mock_post.call_args
        assert call_kwargs[1]["headers"]["Content-Type"] == "text/plain"

    @patch("kroki_mcp.kroki_client.requests.post")
    def test_generate_http_error(self, mock_post: MagicMock) -> None:
        mock_response = MagicMock()
        mock_response.status_code = 400
        mock_response.text = "Bad Request: syntax error"
        mock_response.raise_for_status.side_effect = requests.HTTPError(
            response=mock_response
        )
        mock_post.return_value = mock_response

        client = KrokiClient()
        with pytest.raises(KrokiAPIError) as exc_info:
            client.generate("plantuml", "bad source", "svg")
        assert exc_info.value.status_code == 400

    @patch("kroki_mcp.kroki_client.requests.post")
    def test_generate_connection_error(self, mock_post: MagicMock) -> None:
        mock_post.side_effect = requests.ConnectionError("Connection refused")

        client = KrokiClient()
        with pytest.raises(KrokiAPIError, match="Cannot connect"):
            client.generate("plantuml", "@startuml\n@enduml", "svg")

    @patch("kroki_mcp.kroki_client.requests.post")
    def test_generate_timeout_error(self, mock_post: MagicMock) -> None:
        mock_post.side_effect = requests.Timeout("timed out")

        client = KrokiClient()
        with pytest.raises(KrokiAPIError, match="timed out"):
            client.generate("plantuml", "@startuml\n@enduml", "svg")


# ===========================================================================
# Save Diagram
# ===========================================================================


class TestSaveDiagram:

    @patch("kroki_mcp.kroki_client.requests.post")
    def test_save_creates_file(self, mock_post: MagicMock, tmp_path: Path) -> None:
        mock_response = MagicMock()
        mock_response.content = b"<svg>saved</svg>"
        mock_response.raise_for_status = MagicMock()
        mock_post.return_value = mock_response

        client = KrokiClient()
        output = tmp_path / "output.svg"
        result_path = client.save_diagram(
            "plantuml", "@startuml\nA->B\n@enduml", str(output), "svg"
        )

        assert result_path == str(output)
        assert output.exists()
        assert output.read_bytes() == b"<svg>saved</svg>"

    @patch("kroki_mcp.kroki_client.requests.post")
    def test_save_creates_parent_directories(
        self, mock_post: MagicMock, tmp_path: Path
    ) -> None:
        mock_response = MagicMock()
        mock_response.content = b"<svg>nested</svg>"
        mock_response.raise_for_status = MagicMock()
        mock_post.return_value = mock_response

        client = KrokiClient()
        output = tmp_path / "sub" / "dir" / "diagram.svg"
        result_path = client.save_diagram(
            "graphviz", "digraph G { A -> B }", str(output), "svg"
        )

        assert result_path == str(output)
        assert output.exists()


# ===========================================================================
# Health Check
# ===========================================================================


class TestHealthCheck:

    @patch("kroki_mcp.kroki_client.requests.get")
    def test_healthy_server(self, mock_get: MagicMock) -> None:
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_get.return_value = mock_response

        client = KrokiClient()
        assert client.health_check() is True

    @patch("kroki_mcp.kroki_client.requests.get")
    def test_unhealthy_server(self, mock_get: MagicMock) -> None:
        mock_response = MagicMock()
        mock_response.status_code = 503
        mock_get.return_value = mock_response

        client = KrokiClient()
        assert client.health_check() is False

    @patch("kroki_mcp.kroki_client.requests.get")
    def test_unreachable_server(self, mock_get: MagicMock) -> None:
        mock_get.side_effect = requests.ConnectionError("refused")

        client = KrokiClient()
        assert client.health_check() is False


# ===========================================================================
# KrokiAPIError
# ===========================================================================


class TestKrokiAPIError:

    def test_has_status_code(self) -> None:
        error = KrokiAPIError("Server error", status_code=500)
        assert error.status_code == 500
        assert str(error) == "Server error"

    def test_status_code_defaults_to_none(self) -> None:
        error = KrokiAPIError("Connection failed")
        assert error.status_code is None

    def test_inherits_from_exception(self) -> None:
        error = KrokiAPIError("test")
        assert isinstance(error, Exception)


# ===========================================================================
# Supported Types / Formats
# ===========================================================================


class TestSupportedConstants:

    def test_supported_types_is_nonempty(self) -> None:
        assert len(KrokiClient.SUPPORTED_TYPES) > 10

    def test_common_types_present(self) -> None:
        for t in ("plantuml", "mermaid", "erd", "graphviz", "c4plantuml"):
            assert t in KrokiClient.SUPPORTED_TYPES

    def test_supported_formats(self) -> None:
        assert set(KrokiClient.SUPPORTED_FORMATS) == {"svg", "png", "pdf", "jpeg"}
