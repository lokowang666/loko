# CLAUDE.md

This file provides guidance for AI assistants (Claude and others) working in this repository.

## Repository Overview

**Repository:** lokowang666/loko  
**Status:** Newly initialized — no source code has been committed yet.

This CLAUDE.md was created to establish a foundation for AI-assisted development. Update each section as the project grows.

---

## Current State

The repository is empty. When adding code, update this file to reflect:
- Project purpose and description
- Technology stack chosen
- Directory structure established
- Build and test commands

---

## Development Branch

Active development happens on feature branches. The designated branch for the current task is tracked in the session. Always confirm the target branch before pushing.

**Never push directly to `main` without explicit permission.**

---

## Git Workflow

```bash
# Check current branch before starting work
git branch

# Create a new feature branch from main
git checkout -b feature/your-feature-name

# Stage specific files (avoid git add -A to prevent committing secrets)
git add path/to/file

# Commit with a descriptive message
git commit -m "feat: brief description of what and why"

# Push and set upstream
git push -u origin feature/your-feature-name
```

### Commit Message Conventions

Use the conventional commits format:
- `feat:` — new feature
- `fix:` — bug fix
- `refactor:` — code change that neither fixes a bug nor adds a feature
- `docs:` — documentation changes only
- `test:` — adding or updating tests
- `chore:` — maintenance tasks, dependency updates

---

## Project Structure

_To be filled in once the project is initialized._

```
loko/
├── CLAUDE.md          # This file
├── README.md          # User-facing documentation (add when project is ready)
├── .gitignore         # Add before committing any secrets or build artifacts
└── ...                # Source code, config, tests to be added
```

---

## Tech Stack

_To be documented once the stack is chosen._

| Layer | Technology | Notes |
|-------|-----------|-------|
| — | — | Not yet determined |

---

## Build & Run

_To be filled in once build tooling is configured._

```bash
# Example placeholders — replace with real commands
# npm install        # Install dependencies
# npm run dev        # Start development server
# npm run build      # Production build
# npm test           # Run test suite
```

---

## Testing

_To be documented once a test framework is chosen._

- Run all tests: `<command>`
- Run a single test: `<command>`
- Coverage report: `<command>`

### Conventions

- Tests should live adjacent to source files or in a dedicated `tests/` or `__tests__/` directory.
- Every new feature or bug fix should be accompanied by tests.
- Do not commit code that breaks existing tests.

---

## Environment & Configuration

_To be documented once configuration is established._

- Copy `.env.example` to `.env` for local development (never commit `.env`).
- Secrets and API keys must never be committed. Use environment variables or a secrets manager.

---

## Code Conventions

_To be established once the language and linting tools are chosen._

General principles to follow regardless of stack:

1. **Minimal changes** — only modify what the task requires. Do not refactor surrounding code without being asked.
2. **No speculative abstractions** — don't build helpers or utilities for hypothetical future use.
3. **No unnecessary comments** — only comment where the logic is non-obvious.
4. **Secure by default** — validate at system boundaries (user input, external APIs). Avoid introducing XSS, SQL injection, command injection, or other OWASP Top 10 vulnerabilities.
5. **No backwards-compatibility hacks** — if something is confirmed unused, delete it cleanly.

---

## AI Assistant Guidelines

When working in this repository, AI assistants should:

1. **Read before editing** — always read a file before modifying it.
2. **Prefer editing over creating** — extend existing files rather than creating new ones when possible.
3. **Check the branch** — confirm the correct development branch before committing or pushing.
4. **Confirm destructive actions** — ask before deleting files, force-pushing, or resetting history.
5. **Keep commits focused** — one logical change per commit; do not batch unrelated changes.
6. **Update this file** — when significant architectural decisions are made, update the relevant sections of CLAUDE.md.
7. **Do not create a PR** unless explicitly asked by the user.

---

## Updating This File

This file should be kept current. Update it when:
- The tech stack is decided
- A build system is configured
- Test infrastructure is added
- New conventions are established
- The directory structure becomes non-trivial

_Last updated: 2026-04-13_
