# Architecture Decision Records (ADR)

We record significant technical and product decisions as small, versioned markdown files.

## Why

- Share context behind choices
- Avoid repeating the same debates
- Create a changelog of our architecture

## Where

All ADRs live in `docs/adr/` and are numbered sequentially:

- 0001-record-architecture-decisions.md
- 0002-choose-fastapi-for-backend.md
- 0003-vector-store-chroma-for-mvp.md

## Status lifecycle

- **Proposed** → under discussion
- **Accepted** → agreed and in progress/implemented
- **Rejected** → considered but not chosen
- **Superseded by #NNNN** → replaced by a newer ADR
- **Deprecated** → no longer recommended for new work

## How to create

Use the helper script (recommended):

# create a new ADR with the given title

./scripts/new-adr.sh "Choose FastAPI for backend"
or copy 0000-template.md and rename with the next number.

Good practice
One decision per ADR

Keep the Context tight; prefer links over long quotes

Be explicit about Consequences (trade-offs)

Link related ADRs (e.g., “see also #0002”)

---
