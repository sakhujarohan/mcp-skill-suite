#!/usr/bin/env python3
"""Generate multiple diagrams from templates in batch.

This script generates one diagram per template using default variables,
saving all results to a specified output directory.

Usage:
    python examples/advanced/batch-generation.py [output_dir]
"""

import os
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent.parent / "packages" / "mcp-servers" / "kroki" / "src"))

from kroki_mcp.kroki_client import KrokiClient, KrokiAPIError
from kroki_mcp.templates import TemplateLibrary
from kroki_mcp.validator import DiagramValidator


def main() -> None:
    output_dir = sys.argv[1] if len(sys.argv) > 1 else "/tmp/kroki-diagrams/batch"
    os.makedirs(output_dir, exist_ok=True)

    lib = TemplateLibrary()
    client = KrokiClient()
    validator = DiagramValidator()

    templates = lib.list_templates()
    total = len(templates)
    succeeded = 0
    failed = 0
    skipped = 0

    print(f"Batch generating {total} diagrams to {output_dir}")
    print(f"Using endpoint: {client.endpoint}")
    print(f"{'=' * 60}")

    start_time = time.time()

    for i, template_info in enumerate(templates, 1):
        name = template_info.name
        print(f"\n[{i}/{total}] {name} ({template_info.diagram_type})")

        # Render with defaults
        try:
            source, diagram_type = lib.render_template(name)
        except Exception as e:
            print(f"  SKIP: Render failed: {e}")
            skipped += 1
            continue

        # Validate
        result = validator.validate(diagram_type, source)
        if not result.valid:
            print(f"  SKIP: Validation failed:")
            for error in result.errors:
                print(f"    Line {error.line}: {error.message}")
            skipped += 1
            continue

        if result.warnings:
            for w in result.warnings:
                print(f"  Warning: {w.message}")

        # Generate SVG
        output_path = os.path.join(output_dir, f"{name}.svg")
        try:
            path = client.save_diagram(diagram_type, source, output_path, "svg")
            file_size = os.path.getsize(path)
            print(f"  OK: {path} ({file_size:,} bytes)")
            succeeded += 1
        except KrokiAPIError as e:
            print(f"  FAIL: {e}")
            failed += 1
        except Exception as e:
            print(f"  FAIL: Unexpected error: {e}")
            failed += 1

    elapsed = time.time() - start_time

    print(f"\n{'=' * 60}")
    print(f"Batch generation complete in {elapsed:.1f}s")
    print(f"  Succeeded: {succeeded}")
    print(f"  Failed:    {failed}")
    print(f"  Skipped:   {skipped}")
    print(f"  Total:     {total}")
    print(f"  Output:    {output_dir}")


if __name__ == "__main__":
    main()
