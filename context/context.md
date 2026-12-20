# Ecosystem context catalog

DEV, 2026-12-17. This private documentation layer points to existing canonical
files; it is not a new app or a replacement for the organisational manifest.
Read the [rulebook](../rulebook.md) for authority.

- [Project registry](../manifest.toml): membership, priorities, relationship types.
- [Routing catalog](catalog.toml): project-specific entry points.
- `python3 -B context/resolve.py`: read-only structural validation and dependency order. Reproduce the six fixture tests with `python3 -B context/test_resolve.py`.
- [Audit](audit.md): dated evidence and unresolved issues.
- [Decisions](../decisions.md): status and adoption boundaries.
- AnthroSoftware DEV contains the operational module-audit adapter. Use its
  root AGENTS.md and local context catalog; its authority is limited to that pilot.

Do not require every repo to be open in a session. Resolve only the needed
route. If a necessary checkout, authorised network access, or canonical file
is missing, stop; no guessed substitute. Private evidence, learners' data,
client records and research subjects must remain access-controlled.
