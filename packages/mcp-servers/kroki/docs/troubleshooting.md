# Troubleshooting

Common issues and their solutions when using the Kroki MCP server.

## Connection Errors

### Cannot connect to Kroki server

**Symptom:** `Generation failed: Cannot connect to Kroki at https://kroki.io`

**Causes and fixes:**

1. **No internet connection** -- verify network access:
   ```bash
   curl -s https://kroki.io/ | head -c 100
   ```

2. **Self-hosted Kroki is not running** -- start the Kroki container:
   ```bash
   docker ps | grep kroki
   docker start kroki  # if stopped
   ```

3. **Wrong endpoint URL** -- check your environment variable:
   ```bash
   echo $KROKI_ENDPOINT
   ```

4. **Firewall blocking requests** -- ensure outbound HTTPS (443) or the self-hosted port (8000) is open.

### Kroki server returns HTTP errors

**Symptom:** `Kroki API returned 400: ...`

| Status Code | Meaning | Fix |
|-------------|---------|-----|
| 400 | Invalid diagram source | Check syntax with `validate_diagram` first |
| 404 | Unknown diagram type | Use `list_diagram_types` to see supported types |
| 413 | Diagram source too large | Simplify the diagram |
| 500 | Kroki internal error | Check Kroki server logs |

## Validation Failures

### PlantUML: Missing @startuml / @enduml

**Symptom:**
```
Validation failed: Missing @startuml opening tag
```

**Fix:** Wrap your diagram in the required tags:

```
@startuml
Alice -> Bob: Hello
Bob --> Alice: Hi
@enduml
```

### Mermaid: Missing diagram type declaration

**Symptom:**
```
Validation failed: Missing or invalid diagram type declaration
```

**Fix:** Start with a valid Mermaid diagram type:

```
graph TD
  A[Start] --> B[Process] --> C[End]
```

Valid types: `graph`, `flowchart`, `sequenceDiagram`, `classDiagram`, `stateDiagram`, `erDiagram`, `gantt`, `pie`, `gitgraph`, `journey`, `mindmap`, `timeline`.

### ERD: No entity declarations found

**Symptom:**
```
Validation failed: No entity declarations found
```

**Fix:** Use bracket syntax for entities:

```
[User]
*id
name
email

[Post]
*id
+author_id
title

User 1--* Post
```

### GraphViz: Missing graph type

**Symptom:**
```
Validation failed: Missing graph type declaration
```

**Fix:** Start with `graph` or `digraph`:

```
digraph G {
  A -> B -> C
}
```

## Template Errors

### Template not found

**Symptom:** `Template error: Template 'my-template' not found`

**Fix:**

1. Check available templates:
   ```
   Use the list_templates tool to see all available templates
   ```

2. Verify the template name matches exactly (case-sensitive).

3. If using a custom `TEMPLATE_DIR`, verify the path:
   ```bash
   ls $TEMPLATE_DIR
   ```

### Template rendering errors

**Symptom:** Jinja2 template errors during `generate_from_template`

**Fix:**

1. Check that variable names match the template's expected variables (use `get_template` to see them).
2. Ensure variable types match (boolean, string, array).
3. Check that array variables are passed as lists, not strings.

## Timeout Issues

### Request timed out

**Symptom:** `Kroki request timed out after 30s`

**Causes and fixes:**

1. **Complex diagram** -- simplify the diagram or increase the timeout:
   ```bash
   export KROKI_TIMEOUT=60
   ```

2. **Slow network** -- if using the public instance, consider self-hosting:
   ```bash
   docker run -d -p 8000:8000 yuzutech/kroki
   export KROKI_ENDPOINT=http://localhost:8000
   ```

3. **Kroki server overloaded** -- wait and retry, or use a dedicated instance.

## Format Errors

### Unsupported diagram type

**Symptom:** `Invalid input: Unsupported diagram type: <type>`

**Fix:** Use `list_diagram_types` to check the supported types. Common mistakes:

| Wrong | Correct |
|-------|---------|
| `puml` | `plantuml` |
| `dot` | `graphviz` |
| `c4` | `c4plantuml` |
| `er` | `erd` |

### Unsupported output format

**Symptom:** `Invalid input: Unsupported output format: <format>`

**Fix:** Use one of: `svg`, `png`, `pdf`, `jpeg`.

Note: Not all diagram types support all formats. SVG is the safest choice and works with every type.

## File Saving Issues

### Permission denied when saving

**Symptom:** `[Errno 13] Permission denied: '/path/to/file'`

**Fix:**

1. Ensure the output directory is writable.
2. Check the `KROKI_OUTPUT_DIR` environment variable.
3. Use a directory in your home folder or `/tmp`.

### Output directory does not exist

The server creates the output directory automatically. If it fails, ensure the parent directory exists and is writable.

## Getting Help

If your issue is not listed here:

1. Check the Kroki documentation: https://kroki.io/
2. Verify with `get_server_info` that the server is configured correctly.
3. Use `validate_diagram` before `generate_diagram` to catch syntax issues early.
4. Open an issue on GitHub with:
   - The diagram type and source code
   - The error message
   - Your `KROKI_ENDPOINT` value
   - Output of `get_server_info`
