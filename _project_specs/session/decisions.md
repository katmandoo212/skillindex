<!--
LOG DECISIONS WHEN:
- Choosing between architectural approaches
- Selecting libraries or tools
- Making security-related choices
- Deviating from standard patterns

This is append-only. Never delete entries.
-->

# Decision Log

Track key architectural and implementation decisions.

## Format
```
## [YYYY-MM-DD] Decision Title

**Decision**: What was decided
**Context**: Why this decision was needed
**Options Considered**: What alternatives existed
**Choice**: Which option was chosen
**Reasoning**: Why this choice was made
**Trade-offs**: What we gave up
**References**: Related code/docs
```

---

## [2026-02-13] Framework Selection

**Decision**: Use Flask with JSON file storage
**Context**: Building a documentation site for skills, needed a simple backend
**Options Considered**: FastAPI, Django, Flask
**Choice**: Flask
**Reasoning**: Lightweight, flexible, sufficient for API-only use case with JSON storage
**Trade-offs**: No built-in admin panel or ORM (Django would provide these)
**References**: pyproject.toml

## [2026-02-13] Data Storage

**Decision**: Use JSON files for skill storage
**Context**: Simple documentation site, no complex relational data
**Options Considered**: SQLite, PostgreSQL, JSON files
**Choice**: JSON files
**Reasoning**: Simple, no database setup required, easy to version control
**Trade-offs**: No query optimization, limited scalability for large datasets
**References**: _project_specs/overview.md