# ADR 0007: Keep documentation in the repository and generate what can be generated

| | |
|---|---|
| Status | Accepted |
| Recorded | 2026-12-21 |
| Deciders | Maintainers (Shalom Design S2dio) |

## Context

Documentation that lives apart from the code goes out of date. The project is maintained by a small team and by volunteers.

## Decision

Documents are Markdown files in `docs/`, reviewed in the same pull requests as the code. The code reference is generated from the one-line
comments above every function, class and method. The proxy interface is described in an OpenAPI file that a test compares with the code. Links and
test names written in documents are checked automatically.

## Consequences

- Documents and code change together, and out-of-date pages fail the checks where possible.
- Contributors must write the one-line comment for new code; the style guide and review checklist say so.
- Prose pages still need human review; a "last reviewed" date shows when that happened.

## Alternatives considered

- *A separate wiki.* Rejected: drifts from the code and has no review.
- *A documentation generator service.* Not needed yet; Markdown renders on GitHub.

## Related

[Architecture description](../specs/architecture-description.md) | [All decisions](README.md)
