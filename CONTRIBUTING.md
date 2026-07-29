# Contributing to the RMIT AI Career Chatbot

Thanks for helping us build a useful, privacy-respectful tool for the RMIT Vietnam Career Centre. This guide covers setup, workflow, and quality bars.

## Table of contents

- [Scope & principles](#scope--principles)
- [Code of conduct](#code-of-conduct)
- [Before you start](#before-you-start)
- [Local dev setup](#local-dev-setup)
- [Branching, commits, and PRs](#branching-commits-and-prs)
- [Style & tooling](#style--tooling)
- [Testing](#testing)
- [Docs & ADRs](#docs--adrs)
- [Security, privacy & data](#security-privacy--data)
- [CI/CD](#cicd)
- [Labels & estimation](#labels--estimation)
- [Release process](#release-process)
- [Contact](#contact)

## Scope & principles

- Ship a **working MVP by Sep 2025**; avoid scope creep.
- Monorepo, Docker Compose, two Azure VMs (dev/prod). No Kubernetes.
- Cost-aware: prefer free tiers, cache tokens, keep inference costs low.
- Human-in-the-loop: chatbot assists; advisors decide.

## Code of conduct

Be respectful and constructive. No harassment, discrimination, or plagiarism. Review kindly and cite sources where relevant.

## Before you start

1. Find/raise an issue and get assigned.
2. If it affects architecture or interfaces, write/update an **ADR**.
3. For user-visible copy/UI, include a short **UX note** in your PR.

## Local dev setup

**Prereqs:** Docker + Compose, Python 3.11, Node 18+.

```bash
pipx install pre-commit || pip install pre-commit
pre-commit install && pre-commit install --hook-type pre-push

# start dev stack
docker compose -f infra/compose.dev.yml up -d

# quick checks
curl http://localhost:8000/health
```

Stopping:

```bash
docker compose -f infra/compose.dev.yml down -v
```

Env files:

- Copy `.env.dev.example` → `.env.dev`
- Copy `.env.prod.example` for prod use on servers/Key Vault only
- **Never commit real secrets.**

## Branching, commits, and PRs

- **Flow:** branch from `main` → PR → review → squash & merge.
- **Branch names:** `feat/<area>-short-desc`, `fix/<area>-bug`, `chore/...`
- **Conventional Commits:** `feat:`, `fix:`, `docs:`, `chore:`, `refactor:`, `test:`, `ci:`

  - Example: `feat(api): add psychometric results endpoint`

- Keep PRs reasonably small (<\~400 lines diff when possible); split big changes.

**PR checklist**

- [ ] Tests added/updated
- [ ] `pre-commit` passes locally
- [ ] Backwards compatibility preserved (API/DB)
- [ ] Docs/ADR updated if needed
- [ ] No secrets/PII in code, logs, or tests

## Style & tooling

- **Hooks manager:** `pre-commit` at repo root (single source of truth).
- **Python:** `ruff` for lint + format (and/or `black` if preferred), type hints encouraged.
- **Frontend:** `eslint` + `prettier` (via `pnpm`/`yarn`).
- Typical checks:

  ```bash
  pre-commit run --all-files
  ruff check . && ruff format .
  pytest -q
  pnpm -C frontend run lint
  ```

## Testing

- Unit tests for new logic and bug fixes (`pytest`).
- Minimal integration tests for critical API flows and RAG retrieval.
- Frontend: add tests for critical UI (optional for MVP, required for regressions).
- Keep tests fast; mock external services (OCR, embeddings).

## Docs & ADRs

- **ADRs** in `docs/adr/`:

  ```
  # ADR <number>: <title>
  Context
  Decision
  Alternatives
  Consequences
  ```

- Update runbook and pilot materials under `docs/` if your change affects ops or testing.

## Security, privacy & data

- **No real student data** in dev. Use seeded fakes only.
- Enforce **consent gates** before injecting sensitive context into prompts.
- Avoid logging PII; prefer structured JSON logs.
- Pin critical dependencies; avoid abandoned packages.

## CI/CD

- CI (GitHub Actions): lint + tests on PRs/pushes.
- Deploy: manual workflow dispatch to dev/prod (self-hosted runner on Azure VM).
- If repo is **public**, maintainers may enable branch protection; if **private on Free**, follow the PR flow strictly (no direct pushes to `main`).

## Labels & estimation

- **Type:** `type:feat`, `type:fix`, `type:docs`, `type:chore`, `type:infra`
- **Area:** `area:backend`, `area:ai-core`, `area:frontend`, `area:infra`, `area:kb`
- **Size:** `size:S/M/L`
- **Status:** `status:wip`, `status:blocked`, `status:ready for review`

## Release process

- Semantic tags `vMAJOR.MINOR.PATCH` once stable.
- Changelog derives from PR titles + labels.
- Hotfix: branch from tag, PR back to `main`.

## Contact

- Maintainers: tag `@core-maintainers` in PRs needing review.
- Escalation: open an issue with `status:blocked` or ping the team channel.

```
::contentReference[oaicite:0]{index=0}
```
