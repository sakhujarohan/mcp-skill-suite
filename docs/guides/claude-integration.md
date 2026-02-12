# Claude Integration Guide

This guide explains how to connect the Kroki MCP server with Claude Desktop and Claude Code.

## Claude Desktop

### Configuration

Add the Kroki MCP server to your Claude Desktop configuration file.

**macOS:** `~/Library/Application Support/Claude/claude_desktop_config.json`
**Windows:** `%APPDATA%\Claude\claude_desktop_config.json`
**Linux:** `~/.config/claude/claude_desktop_config.json`

```json
{
  "mcpServers": {
    "kroki": {
      "command": "kroki-mcp",
      "env": {
        "KROKI_ENDPOINT": "https://kroki.io",
        "KROKI_TIMEOUT": "30",
        "KROKI_OUTPUT_DIR": "/tmp/kroki-diagrams"
      }
    }
  }
}
```

If you installed in a virtual environment, use the full path to the executable:

```json
{
  "mcpServers": {
    "kroki": {
      "command": "/path/to/venv/bin/kroki-mcp",
      "env": {
        "KROKI_ENDPOINT": "https://kroki.io"
      }
    }
  }
}
```

### Verification

After restarting Claude Desktop, you should see the Kroki tools listed when you click the tools icon. Try asking Claude:

> "What diagram tools do you have available?"

Claude should respond with the 7 Kroki MCP tools.

### Usage Examples

Once connected, you can interact naturally:

> "Generate an ERD for a blog with users, posts, and comments."

> "Show me a sequence diagram for JWT authentication."

> "What templates are available for database schemas?"

## Claude Code

### Configuration

In your project, create or edit `.mcp.json` in the project root:

```json
{
  "mcpServers": {
    "kroki": {
      "command": "kroki-mcp",
      "env": {
        "KROKI_ENDPOINT": "https://kroki.io",
        "KROKI_TIMEOUT": "30",
        "KROKI_OUTPUT_DIR": "/tmp/kroki-diagrams"
      }
    }
  }
}
```

Alternatively, if using the project from the monorepo:

```json
{
  "mcpServers": {
    "kroki": {
      "command": "python",
      "args": ["-m", "kroki_mcp.server"],
      "env": {
        "PYTHONPATH": "./packages/mcp-servers/kroki/src",
        "KROKI_ENDPOINT": "https://kroki.io"
      }
    }
  }
}
```

### Using with the Diagram Generation Skill

For the best experience, also install the diagram generation skill. Copy or symlink the skill file:

```bash
# From the project root
mkdir -p .claude/skills
cp packages/skills/diagram-generation/SKILL.md .claude/skills/diagram-generation.md
```

This teaches Claude when to suggest diagrams and how to use the tools effectively.

## Self-Hosted Kroki for Privacy

If you do not want diagram source code sent to the public Kroki instance, run Kroki locally:

```bash
docker run -d -p 8000:8000 yuzutech/kroki
```

Then update your MCP configuration:

```json
{
  "mcpServers": {
    "kroki": {
      "command": "kroki-mcp",
      "env": {
        "KROKI_ENDPOINT": "http://localhost:8000"
      }
    }
  }
}
```

See the [self-hosting guide](self-hosting-kroki.md) for a full Docker Compose setup.

## Tips

- **Template-first workflow**: Ask Claude to check templates before writing diagrams from scratch. Templates produce consistent, tested output.
- **Validation**: The server validates diagrams automatically before generating. If you see validation errors, Claude can fix them and retry.
- **SVG output**: SVG is the default format and works best for inline display. Use PNG if you need to embed in documents.
- **Save to file**: Specify a `save_path` when you want to keep the diagram. Otherwise, SVG content is returned directly.
