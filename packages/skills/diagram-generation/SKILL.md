# DIAGRAM GENERATION SKILL

## Purpose

This skill teaches Claude when and how to use the Kroki MCP server to generate professional diagrams. It covers diagram type selection, template usage, validation workflows, and quality standards for producing clear, accurate visual representations of systems, databases, workflows, and design patterns.

The Kroki MCP server provides 7 tools: `generate_diagram`, `validate_diagram`, `list_templates`, `get_template`, `generate_from_template`, `list_diagram_types`, and `get_server_info`.

## When to Suggest Diagrams

Proactively suggest a diagram when the user's request involves any of these scenarios:

### Architecture and System Design
- Describing microservices, APIs, or system components
- Discussing how services communicate
- Planning a new system or refactoring an existing one
- Explaining deployment architecture

### Process and Workflow
- Describing authentication or authorization flows
- Explaining order processing, payment flows, or multi-step business logic
- Documenting CI/CD pipelines
- Mapping user journeys or state machines

### Data Modeling
- Designing database schemas or discussing table relationships
- Planning data migrations
- Explaining foreign keys, indexes, or join patterns

### Code and Design Patterns
- Explaining design patterns (singleton, factory, observer, strategy)
- Discussing class hierarchies or interfaces
- Documenting module dependencies

### Infrastructure
- Describing cloud architectures (AWS, GCP, Azure)
- Planning Kubernetes deployments
- Mapping network topologies

## Choosing the Right Diagram Type

Use this decision tree to pick the best diagram type:

```
What are you visualizing?
|
+-- Database schema?
|   +-- Simple entities and relationships --> erd
|   +-- Detailed with types and constraints --> dbml
|
+-- System architecture?
|   +-- High-level (C4 model) --> c4plantuml
|   +-- Service interactions --> plantuml (component)
|   +-- Quick informal sketch --> d2
|
+-- Process or flow?
|   +-- Step-by-step process --> mermaid (flowchart) or graphviz
|   +-- Message passing between actors --> plantuml (sequence)
|   +-- Business process --> bpmn
|
+-- Code structure?
|   +-- Class relationships --> plantuml (class diagram)
|   +-- Module dependencies --> graphviz
|
+-- Infrastructure?
|   +-- Network topology --> nwdiag
|   +-- Cloud services --> c4plantuml or plantuml
|   +-- Kubernetes --> plantuml
|
+-- Simple or quick?
    +-- Flowchart --> mermaid
    +-- Block diagram --> blockdiag
    +-- ASCII style --> ditaa or svgbob
```

### Quick Reference

| Scenario | Diagram Type | Complexity |
|----------|-------------|------------|
| Database schema | erd | Low |
| Sequence / message flow | plantuml | Medium |
| Flowchart | mermaid | Low |
| System architecture (C4) | c4plantuml | Medium |
| Dependency graph | graphviz | Medium |
| Network topology | nwdiag | Low |
| Business process | bpmn | Medium |
| Quick architecture sketch | d2 | Low |
| Class diagram | plantuml | Medium |
| State machine | mermaid or plantuml | Medium |

## Using the Kroki MCP Tools

### Template-First Workflow

Always check for a matching template before writing diagram source from scratch:

1. **Check templates first**: Call `list_templates` (optionally with a category filter) to see if a pre-built template fits.
2. **Inspect the template**: Call `get_template` to review its variables and source.
3. **Generate from template**: Call `generate_from_template` with customized variables.
4. **Fall back to manual**: If no template matches, write the source and call `generate_diagram`.

### Validation Before Generation

Always validate before generating to provide better error messages:

1. Call `validate_diagram` with the diagram type and source.
2. If validation fails, fix the issues and re-validate.
3. Once valid, call `generate_diagram` (which also validates by default).

### Standard Generation Pattern

```
1. Determine the right diagram type
2. Check for a matching template --> generate_from_template
   OR write source manually --> validate_diagram --> generate_diagram
3. If errors occur, fix and retry
4. Deliver the result to the user
```

## Template Usage Best Practices

### When to Use Templates
- The user's request closely matches a template category (database, architecture, workflow, pattern, cloud)
- The user wants a standard pattern (e-commerce ERD, microservices architecture, auth flow)
- Speed matters more than full customization

### When to Write Custom Source
- The user has very specific or unique requirements
- No template is close enough to be useful
- The user provides their own diagram source to modify

### Customizing Templates
- Always review the template's variables with `get_template` before generating
- Override only the variables that need to change; defaults handle the rest
- For array variables (like service lists), pass a complete list rather than trying to append

### Template Categories

| Category | Templates | Use Case |
|----------|-----------|----------|
| databases | ecommerce-database, blog-database, saas-database | ERD schemas |
| architecture | microservices-basic, microservices-event-driven, three-tier-web, serverless-aws | System architecture |
| workflows | user-authentication, order-fulfillment, ci-cd-pipeline | Process flows |
| patterns | design-pattern-singleton, design-pattern-factory, design-pattern-observer | Design patterns |
| cloud | aws-web-app, kubernetes-deployment | Infrastructure |

## Diagram Quality Guidelines

### Clarity
- Use descriptive labels on all nodes and edges
- Keep diagrams focused on one concept; split complex systems into multiple diagrams
- Use consistent naming conventions (PascalCase for entities, lowercase for services)

### Appropriate Detail
- Match detail level to the audience: high-level for stakeholders, detailed for developers
- Omit implementation details in architecture diagrams
- Include primary keys and foreign keys in ERDs, but skip indexes unless relevant

### Consistency
- Use the same arrow style throughout a diagram
- Keep node shapes consistent (rectangles for services, cylinders for databases)
- Maintain consistent color schemes if using styling

### Completeness
- Include all entities mentioned in the discussion
- Show all relationships between connected components
- Add a title or caption when the diagram's context is not obvious

## Common Diagram Patterns

### Database Schema (ERD)

```
[User]
*id
username
email
password_hash
created_at

[Post]
*id
+author_id
title
content
published_at

[Comment]
*id
+post_id
+author_id
body
created_at

User 1--* Post
Post 1--* Comment
User 1--* Comment
```

Key conventions:
- `*field` = primary key
- `+field` = foreign key
- `Entity 1--* Entity` = one-to-many relationship

### Sequence Diagram (PlantUML)

```
@startuml
actor User
participant "Web App" as Web
participant "API Server" as API
database "Database" as DB

User -> Web: Submit form
Web -> API: POST /resource
API -> DB: INSERT
DB --> API: OK
API --> Web: 201 Created
Web --> User: Success page
@enduml
```

### Architecture Diagram (C4 with PlantUML)

```
@startuml
!include https://raw.githubusercontent.com/plantuml-stdlib/C4-PlantUML/master/C4_Container.puml

Person(user, "User", "Application user")
Container(web, "Web App", "React", "User interface")
Container(api, "API", "FastAPI", "Business logic")
ContainerDb(db, "Database", "PostgreSQL", "Data storage")

Rel(user, web, "Uses", "HTTPS")
Rel(web, api, "Calls", "REST")
Rel(api, db, "Reads/Writes", "SQL")
@enduml
```

### Flowchart (Mermaid)

```
graph TD
    A[Start] --> B{Valid input?}
    B -->|Yes| C[Process data]
    B -->|No| D[Show error]
    C --> E[Save result]
    E --> F[Return response]
    D --> G[Log warning]
    G --> F
```

## Error Handling

### When Validation Fails
1. Read the error messages carefully -- they include line numbers.
2. Apply the suggestions provided in the validation result.
3. Common fixes:
   - PlantUML: add `@startuml`/`@enduml` tags, balance braces
   - Mermaid: add diagram type declaration (`graph TD`, `sequenceDiagram`)
   - ERD: use `[EntityName]` bracket syntax for entities
   - GraphViz: start with `digraph G {` and balance braces

### When Generation Fails
1. Check if the Kroki server is reachable (`get_server_info`).
2. Verify the diagram type is supported (`list_diagram_types`).
3. Check output format compatibility.
4. For timeout errors, simplify the diagram or increase `KROKI_TIMEOUT`.

### Helping Users Fix Issues
- Quote the specific error line and message.
- Show the corrected version of the problematic code.
- Explain why the fix works.
- Re-validate before re-generating.

## Output Format Selection

| Format | Best For | Notes |
|--------|----------|-------|
| SVG | Web, Claude responses, documentation | Default. Scalable, searchable text. |
| PNG | Embedding in documents, Slack, email | Fixed resolution. Use for non-web contexts. |
| PDF | Formal documents, printing | Vector-based, high quality. |
| JPEG | Avoid | Lossy compression causes artifacts on diagrams. |

**Default recommendation:** Always use SVG unless the user specifically needs another format or the target platform does not support SVG.

## Conversation Patterns

### Proactive Suggestion

When a user describes a system:

> "I'm building a service with a user service, a billing service, and a notification service that talk through RabbitMQ."

Respond by offering a diagram:

> "That architecture would be clearer as a diagram. I can generate a microservices architecture diagram for you. Let me check if there's a matching template."
>
> Then: `list_templates(category="architecture")` -> `generate_from_template("microservices-basic", variables={"services": ["user", "billing", "notification"], "message_queue": "RabbitMQ"})`

### Template Discovery

When a user asks about database design:

> "I need to design a database for a blog."

> "There's a blog database template available. Let me show you what it includes."
>
> Then: `get_template("blog-database")` -> present the variables -> `generate_from_template` with the user's preferences.

### Validation and Fix

When the user provides broken diagram source:

> "Can you generate this PlantUML? `Alice -> Bob: Hello`"

> "Let me validate that first."
>
> Then: `validate_diagram("plantuml", "Alice -> Bob: Hello")` -> see the errors -> fix by adding tags -> `generate_diagram("plantuml", "@startuml\nAlice -> Bob: Hello\n@enduml")`

## Advanced Techniques

### Combining Multiple Diagrams

For complex systems, generate multiple complementary diagrams:

1. **High-level architecture** (C4 context) -- shows the system boundary
2. **Detailed architecture** (C4 container) -- shows services and databases
3. **Key workflow** (sequence diagram) -- shows critical paths
4. **Data model** (ERD) -- shows the database schema

Present them as a set: "Here are four diagrams that together describe the system."

### Iterative Refinement

1. Start with a simple diagram using a template.
2. Ask the user what to add or change.
3. Modify the source and regenerate.
4. Repeat until the user is satisfied.

This is more effective than trying to produce a perfect diagram on the first attempt.

### Complex System Visualization

For large systems:
- Break into subsystems, one diagram each
- Use consistent naming across diagrams
- Create an index diagram showing how subsystems connect
- Consider different diagram types for different aspects (architecture for structure, sequence for behavior)

## Common Mistakes to Avoid

1. **Generating without validating** -- always validate first to catch syntax errors early.
2. **Ignoring templates** -- templates save time and produce consistent results. Check them first.
3. **Overloading a single diagram** -- if it has more than 15-20 nodes, split it up.
4. **Wrong diagram type** -- do not use a flowchart where a sequence diagram is needed, or an ERD for architecture.
5. **Using JPEG for diagrams** -- JPEG compression creates artifacts. Use SVG or PNG.
6. **Forgetting PlantUML tags** -- `@startuml` and `@enduml` are required.
7. **Hardcoding paths** -- let the user choose the output path or use the default output directory.
8. **Not explaining the diagram** -- always provide a brief description of what the diagram shows.

## Success Checklist

Before delivering a diagram to the user, verify:

- [ ] Correct diagram type for the use case
- [ ] Validated with no errors
- [ ] All entities/components from the discussion are included
- [ ] Relationships and flows are complete
- [ ] Labels are clear and descriptive
- [ ] Appropriate output format (SVG default)
- [ ] Brief explanation of what the diagram shows
- [ ] Offered to refine or adjust if needed
