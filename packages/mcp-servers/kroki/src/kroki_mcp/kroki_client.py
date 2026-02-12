"""HTTP client for Kroki API.

Handles POST requests to Kroki endpoint for all diagram types and output formats.
Supports both public (kroki.io) and self-hosted instances.
"""

import os
from typing import Optional

import requests


class KrokiAPIError(Exception):
    """Raised when Kroki API request fails."""

    def __init__(self, message: str, status_code: Optional[int] = None) -> None:
        self.status_code = status_code
        super().__init__(message)


class KrokiClient:
    """HTTP client for the Kroki diagram generation API."""

    SUPPORTED_TYPES: list[str] = [
        "plantuml",
        "mermaid",
        "erd",
        "graphviz",
        "c4plantuml",
        "bpmn",
        "blockdiag",
        "seqdiag",
        "actdiag",
        "nwdiag",
        "d2",
        "ditaa",
        "excalidraw",
        "svgbob",
        "vega",
        "vegalite",
        "wavedrom",
        "pikchr",
        "structurizr",
        "diagramsnet",
        "wireviz",
        "symbolator",
        "tikz",
        "dbml",
    ]

    SUPPORTED_FORMATS: list[str] = ["svg", "png", "pdf", "jpeg"]

    def __init__(
        self,
        endpoint: Optional[str] = None,
        timeout: int = 30,
    ) -> None:
        """Initialize Kroki client.

        Args:
            endpoint: Kroki server URL (defaults to env var or public instance).
            timeout: Request timeout in seconds.
        """
        endpoint_url = endpoint or os.getenv("KROKI_ENDPOINT") or "https://kroki.io"
        self.endpoint = endpoint_url.rstrip("/")
        self.timeout = int(os.getenv("KROKI_TIMEOUT", str(timeout)))

    def generate(
        self,
        diagram_type: str,
        source: str,
        output_format: str = "svg",
    ) -> bytes:
        """Generate diagram via Kroki API.

        Args:
            diagram_type: Diagram type (plantuml, mermaid, erd, etc.).
            source: Diagram source code.
            output_format: Output format (svg, png, pdf, jpeg).

        Returns:
            Diagram content as bytes.

        Raises:
            KrokiAPIError: If generation fails.
            ValueError: If diagram_type or output_format is invalid.
        """
        if diagram_type not in self.SUPPORTED_TYPES:
            raise ValueError(
                f"Unsupported diagram type: {diagram_type}. "
                f"Supported types: {', '.join(self.SUPPORTED_TYPES)}"
            )
        if output_format not in self.SUPPORTED_FORMATS:
            raise ValueError(
                f"Unsupported output format: {output_format}. "
                f"Supported formats: {', '.join(self.SUPPORTED_FORMATS)}"
            )

        url = f"{self.endpoint}/{diagram_type}/{output_format}"

        try:
            response = requests.post(
                url,
                headers={"Content-Type": "text/plain"},
                data=source.encode("utf-8"),
                timeout=self.timeout,
            )
            response.raise_for_status()
            return response.content
        except requests.HTTPError as e:
            raise KrokiAPIError(
                f"Kroki API returned {e.response.status_code}: {e.response.text[:200]}",
                status_code=e.response.status_code,
            ) from e
        except requests.ConnectionError as e:
            raise KrokiAPIError(
                f"Cannot connect to Kroki at {self.endpoint}. "
                "Check if the server is running."
            ) from e
        except requests.Timeout as e:
            raise KrokiAPIError(
                f"Kroki request timed out after {self.timeout}s. "
                "Try increasing KROKI_TIMEOUT or simplifying the diagram."
            ) from e
        except requests.RequestException as e:
            raise KrokiAPIError(f"Kroki API error: {e}") from e

    def save_diagram(
        self,
        diagram_type: str,
        source: str,
        output_path: str,
        output_format: str = "svg",
    ) -> str:
        """Generate and save diagram to file.

        Args:
            diagram_type: Diagram type.
            source: Diagram source code.
            output_path: Path to save the diagram.
            output_format: Output format.

        Returns:
            Path to saved file.
        """
        content = self.generate(diagram_type, source, output_format)

        os.makedirs(os.path.dirname(output_path) or ".", exist_ok=True)
        with open(output_path, "wb") as f:
            f.write(content)

        return output_path

    def health_check(self) -> bool:
        """Check if Kroki server is reachable.

        Returns:
            True if server responds, False otherwise.
        """
        try:
            response = requests.get(
                f"{self.endpoint}/",
                timeout=5,
            )
            return response.status_code == 200
        except requests.RequestException:
            return False
