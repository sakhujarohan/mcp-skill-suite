# Multi-stage build for kroki-mcp server
# Stage 1: Build
FROM python:3.11-slim AS builder

WORKDIR /build

# Copy only what's needed for installation
COPY packages/mcp-servers/kroki/pyproject.toml packages/mcp-servers/kroki/setup.py* ./packages/mcp-servers/kroki/
COPY packages/mcp-servers/kroki/src/ ./packages/mcp-servers/kroki/src/
COPY packages/mcp-servers/kroki/templates/ ./packages/mcp-servers/kroki/templates/

RUN pip install --no-cache-dir --prefix=/install ./packages/mcp-servers/kroki

# Stage 2: Runtime
FROM python:3.11-slim

LABEL maintainer="mcp-skill-suite"
LABEL description="Kroki MCP Server - Diagram generation with validation and templates"

# Copy installed packages from builder
COPY --from=builder /install /usr/local

# Copy templates into the image
COPY --from=builder /build/packages/mcp-servers/kroki/templates/ /app/templates/

WORKDIR /app

# Create output directory
RUN mkdir -p /output

# Environment defaults
ENV KROKI_ENDPOINT=https://kroki.io
ENV KROKI_TIMEOUT=30
ENV KROKI_OUTPUT_DIR=/output
ENV TEMPLATE_DIR=/app/templates

EXPOSE 8080

# Run the MCP server
CMD ["kroki-mcp"]
