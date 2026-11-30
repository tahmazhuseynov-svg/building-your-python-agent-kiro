---
name: "architecture-guidelines"
description: "The team's architecture rules from docs/adr/: layered architecture, repository pattern, configuration, dependency injection. Load when reviewing Python application code for architecture violations."
---

Cite each finding by guideline name and ADR number. The ADR files in `docs/adr/` are the source of truth; re-read the matching ADR before reporting a finding.

## Layered architecture (ADR-001, Accepted)

- Entrypoints (route handlers, CLI commands, a script's `main()`) parse input and format output only.
- Business logic lives in a service module.
- Violation: an entrypoint that contains business logic or performs data access directly.

## Repository pattern (ADR-003, status: Superseded)

- Services get data only through a repository. Only repositories may depend on `ApiClient`, an HTTP client, or a database/ORM.
- Violation: a service that imports or references `ApiClient`, builds its own HTTP client, or calls a database/ORM directly.
- ADR-003 is marked **Superseded** and no successor ADR exists in `docs/adr/`. Still report violations, but state in the finding that the ADR is superseded and ask the team to confirm the rule is current.

## Configuration (ADR-002, Accepted)

- Configuration and secrets come from environment variables via a single config module.
- Violation: a hardcoded configuration value, or `os.environ` access outside the config module.
- A hardcoded API key, token, or password is also a security finding; report it as `[HIGH]`.

## Dependency injection (ADR-004, Accepted)

- Dependencies are passed in through the constructor or function parameters.
- Violation: a module-level global instance, a singleton, or a `ServiceLocator`-style registry lookup.

## Severity

- `[HIGH]` — the violation breaks a layer boundary or exposes a secret: a service calling `ApiClient` directly, data access in an entrypoint, a hardcoded secret, a ServiceLocator.
- `[LOW]` — the code bends a guideline without breaking a boundary, such as a non-secret config value hardcoded in a service.
