# ADR 0004: Use unique prefixes and WordPress's own HTTP and cache in the plugin

| | |
|---|---|
| Status | Accepted |
| Recorded | 2026-12-21 |
| Deciders | Maintainers (Shalom Design S2dio) |

## Context

WordPress.org requires unique prefixes for functions, classes, constants and options, forbids brand-first names unless the submitter owns
the brand, and expects plugins to use WordPress's own APIs. The shared PHP core is written to be framework-neutral.

## Decision

The WordPress plugin uses the slug `bible-brain-players`, the prefix `BBPlay_` for classes, `BBPLAY_` for constants, the option
`bbplay_settings` and the REST namespace `bible-brain-players/v1`. It has its own small client (`BBPlay_API`) that uses
`wp_remote_get` and transients, while the browser-side player is the shared one.

## Consequences

- The plugin fits WordPress review rules and works next to other plugins.
- The proxy logic exists twice in PHP (WordPress client and shared core). Both are covered by the same endpoint contract and by tests of the
  shared core; the WordPress client is checked by lint and manual tests (see [known gaps](../specs/test-plan.md#7-known-gaps)).
- Renaming later would break stored settings, so the prefixes are treated as stable within a major version.

## Alternatives considered

- *Use the shared core inside WordPress.* Rejected: it would bypass WordPress's HTTP, caching and escaping conventions and complicate review.

## Related

[Architecture description](../specs/architecture-description.md) | [All decisions](README.md)
