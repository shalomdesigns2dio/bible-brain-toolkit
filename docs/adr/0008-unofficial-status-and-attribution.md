# ADR 0008: State the unofficial status and the AI assistance

| | |
|---|---|
| Status | Accepted |
| Recorded | 2026-12-21 |
| Deciders | Maintainers (Shalom Design S2dio) |

## Context

The toolkit is developed and hosted by Shalom Design S2dio (SDS) with the help of AI tools. It uses the Bible Brain API of Faith Comes By Hearing
but is not published or supported by it. Readers, partners and reviewers need to know who stands behind the software and how it was made.

## Decision

Every place that names the developer also says that this is an unofficial community project that is not published or supported by Faith Comes
By Hearing, credits Bible Brain as the source of the Scripture content with links, and discloses that most code was written with AI
assistance and reviewed by people (see the [README](../../README.md#developer-and-ai-assistance)). A test keeps the About text identical on the website pages.

## Consequences

- Clear expectations for users and for Faith Comes By Hearing.
- The notice must be kept when the project is adapted by others (see [NOTICE.md](../../NOTICE.md)).

## Alternatives considered

- *No notice.* Rejected: could be mistaken for an official product.

## Related

[Architecture description](../specs/architecture-description.md) | [All decisions](README.md)
