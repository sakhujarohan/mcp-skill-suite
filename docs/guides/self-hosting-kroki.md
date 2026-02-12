# Self-Hosting Kroki

This guide covers running your own Kroki instance for privacy, performance, or offline use.

## Why Self-Host?

- **Privacy**: Diagram source code stays on your infrastructure.
- **Performance**: No network latency to `kroki.io`.
- **Reliability**: No dependency on external services.
- **Offline**: Works without internet access.

## Quick Start with Docker

Run a single Kroki container:

```bash
docker run -d \
  --name kroki \
  -p 8000:8000 \
  yuzutech/kroki
```

Verify it is running:

```bash
curl http://localhost:8000/
```

Configure the MCP server to use it:

```bash
export KROKI_ENDPOINT=http://localhost:8000
```

## Docker Compose Setup

For a complete setup with the Kroki MCP server, use the provided Docker Compose file:

```bash
cd deployment/docker
docker compose up -d
```

This starts two services:
- **kroki** on port 8000 -- the Kroki diagram rendering API
- **kroki-mcp** on port 8080 -- the MCP server, pre-configured to use the local Kroki instance

### docker-compose.yml

```yaml
version: "3.8"

services:
  kroki:
    image: yuzutech/kroki
    ports:
      - "8000:8000"
    restart: unless-stopped
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:8000/"]
      interval: 10s
      timeout: 5s
      retries: 3

  kroki-mcp:
    build:
      context: ../..
      dockerfile: deployment/docker/Dockerfile
    ports:
      - "8080:8080"
    environment:
      KROKI_ENDPOINT: http://kroki:8000
      KROKI_TIMEOUT: "15"
    depends_on:
      kroki:
        condition: service_healthy
    restart: unless-stopped
```

## Kroki with Companion Containers

The default `yuzutech/kroki` image supports many diagram types out of the box. For diagram types that require additional rendering engines, add companion containers:

```yaml
version: "3.8"

services:
  kroki:
    image: yuzutech/kroki
    ports:
      - "8000:8000"
    environment:
      KROKI_MERMAID_HOST: mermaid
      KROKI_BPMN_HOST: bpmn
      KROKI_EXCALIDRAW_HOST: excalidraw
    depends_on:
      - mermaid
      - bpmn
      - excalidraw

  mermaid:
    image: yuzutech/kroki-mermaid
    expose:
      - "8002"

  bpmn:
    image: yuzutech/kroki-bpmn
    expose:
      - "8003"

  excalidraw:
    image: yuzutech/kroki-excalidraw
    expose:
      - "8004"
```

This enables full support for Mermaid, BPMN, and Excalidraw diagram types.

## Resource Requirements

| Component | CPU | Memory | Disk |
|-----------|-----|--------|------|
| kroki | 0.5 core | 512 MB | Minimal |
| kroki-mermaid | 0.5 core | 512 MB | Minimal |
| kroki-bpmn | 0.25 core | 256 MB | Minimal |
| kroki-excalidraw | 0.25 core | 256 MB | Minimal |

For light usage, a single `yuzutech/kroki` container with 512 MB of memory is sufficient.

## Health Checks

Verify the Kroki instance is healthy:

```bash
# Simple health check
curl -f http://localhost:8000/

# Generate a test diagram
curl -X POST http://localhost:8000/plantuml/svg \
  -H "Content-Type: text/plain" \
  -d '@startuml
Alice -> Bob: test
@enduml'
```

From within the MCP server, use the `get_server_info` tool -- it reports `server_reachable: true` when the Kroki instance is accessible.

## Security Considerations

- Kroki does not require authentication by default. Place it behind a reverse proxy if exposing outside your network.
- Use Docker networking to keep Kroki internal (do not publish port 8000 if only the MCP server needs it).
- For TLS, terminate SSL at a reverse proxy (nginx, Caddy, Traefik) in front of Kroki.

## Updating

Pull the latest Kroki images periodically:

```bash
docker compose pull
docker compose up -d
```
