# Diagram Types Reference

All diagram types supported by the Kroki MCP server, with descriptions and examples.

## PlantUML

**Type identifier:** `plantuml`
**Complexity:** Medium
**Best for:** Sequence diagrams, class diagrams, component diagrams, activity diagrams

PlantUML is the most versatile option, supporting many UML diagram types.

```
@startuml
Alice -> Bob: Authentication Request
Bob --> Alice: Authentication Response
Alice -> Bob: Another request
Bob --> Alice: Another response
@enduml
```

## Mermaid

**Type identifier:** `mermaid`
**Complexity:** Low
**Best for:** Flowcharts, simple sequences, ER diagrams, Gantt charts

Mermaid has a simple syntax and is widely supported in Markdown renderers.

```
graph TD
    A[Start] --> B{Decision}
    B -->|Yes| C[Action 1]
    B -->|No| D[Action 2]
    C --> E[End]
    D --> E
```

## ERD

**Type identifier:** `erd`
**Complexity:** Low
**Best for:** Database schemas, data modeling, entity-relationship diagrams

Purpose-built for database entity-relationship diagrams.

```
[Customer]
*id
name
email

[Order]
*id
+customer_id
total
status

Customer 1--* Order
```

Attribute prefixes:
- `*` -- primary key
- `+` -- foreign key
- `~` -- derived attribute
- No prefix -- regular attribute

## GraphViz

**Type identifier:** `graphviz`
**Complexity:** Medium
**Best for:** Dependency graphs, network topologies, state machines, organizational charts

Uses the DOT language for directed and undirected graphs.

```
digraph G {
    rankdir=LR
    A -> B -> C
    A -> D -> C
    B -> D
}
```

## C4 with PlantUML

**Type identifier:** `c4plantuml`
**Complexity:** Medium
**Best for:** System architecture, microservices, C4 model diagrams

C4 architecture diagrams using PlantUML with the C4 library.

```
@startuml
!include https://raw.githubusercontent.com/plantuml-stdlib/C4-PlantUML/master/C4_Container.puml

Person(user, "User")
Container(web, "Web App", "React")
Container(api, "API", "FastAPI")
ContainerDb(db, "DB", "PostgreSQL")

Rel(user, web, "Uses")
Rel(web, api, "Calls")
Rel(api, db, "Reads/Writes")
@enduml
```

## BPMN

**Type identifier:** `bpmn`
**Complexity:** Medium
**Best for:** Business processes, workflow automation

Business Process Model and Notation diagrams in XML format.

## D2

**Type identifier:** `d2`
**Complexity:** Low
**Best for:** Software architecture, quick diagrams

Modern, declarative diagram language with clean syntax.

```
server: Web Server
database: PostgreSQL
cache: Redis

server -> database: queries
server -> cache: reads
```

## BlockDiag

**Type identifier:** `blockdiag`
**Complexity:** Low
**Best for:** Simple block diagrams, system overviews

```
blockdiag {
    A -> B -> C
    A -> D -> C
}
```

## SeqDiag

**Type identifier:** `seqdiag`
**Complexity:** Low
**Best for:** Basic sequence diagrams

A simpler alternative to PlantUML for sequence diagrams.

```
seqdiag {
    browser -> webserver -> database
    browser <-- webserver <-- database
}
```

## ActDiag

**Type identifier:** `actdiag`
**Complexity:** Low
**Best for:** Activity flow diagrams

```
actdiag {
    write -> convert -> load
    lane user {
        write
    }
    lane system {
        convert
        load
    }
}
```

## NwDiag

**Type identifier:** `nwdiag`
**Complexity:** Low
**Best for:** Network topologies, infrastructure diagrams

```
nwdiag {
    network internet {
        web01 [address = "210.x.x.1"]
        web02 [address = "210.x.x.2"]
    }
    network internal {
        web01 [address = "172.x.x.1"]
        db01 [address = "172.x.x.100"]
    }
}
```

## Ditaa

**Type identifier:** `ditaa`
**Complexity:** Low
**Best for:** Quick ASCII-style sketches

Converts ASCII art to diagrams.

```
+--------+   +--------+   +--------+
|        |   |        |   |        |
| Client +-->+ Server +-->+  DB    |
|        |   |        |   |        |
+--------+   +--------+   +--------+
```

## SVGBob

**Type identifier:** `svgbob`
**Complexity:** Low
**Best for:** ASCII art to SVG conversion

Similar to ditaa but produces cleaner SVG output.

## Excalidraw

**Type identifier:** `excalidraw`
**Complexity:** Medium
**Best for:** Hand-drawn style diagrams, informal presentations

Takes Excalidraw JSON format as input.

## DBML

**Type identifier:** `dbml`
**Complexity:** Low
**Best for:** Database schemas (alternative to ERD)

Database Markup Language for schema definitions.

```
Table users {
    id integer [pk, increment]
    username varchar
    email varchar
    created_at timestamp
}

Table posts {
    id integer [pk, increment]
    author_id integer [ref: > users.id]
    title varchar
    content text
}
```

## Output Format Compatibility

All types support SVG output. Other formats may have limitations:

| Format | Support | Notes |
|--------|---------|-------|
| SVG | All types | Default, recommended |
| PNG | All types | Fixed resolution |
| PDF | Most types | Some types may not support |
| JPEG | Most types | Not recommended for diagrams |
