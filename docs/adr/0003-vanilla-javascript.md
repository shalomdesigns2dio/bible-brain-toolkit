# ADR 0003: Write the player in plain JavaScript without a framework or build step

| | |
|---|---|
| Status | Accepted |
| Recorded | 2026-12-21 |
| Deciders | Maintainers (Shalom Design S2dio) |

## Context

Many visitors use low-cost phones on slow or metered networks. Sites that adopt the toolkit also need to understand and audit it. A
framework and build chain would add size, supply-chain risk and a barrier for contributors.

## Decision

The player is one self-contained script in conservative syntax (functions and `var`), plus one stylesheet. The only optional dependency is
hls.js for HLS video in browsers without native support. Translations are baked into the script by a small Python script.

## Consequences

- Small files, no runtime dependencies, easy to audit.
- Code is more verbose than with a framework, and structure relies on conventions (see [code conventions](../contributing/code-conventions.md)).
- No bundler means no tree-shaking or minification by default; sizes are kept in check by review.

## Alternatives considered

- *React, Vue or similar.* Rejected: size and tooling.
- *Web Components.* Considered; deferred, because wrappers already mount the player through a simple data attribute contract.

## Related

[Architecture description](../specs/architecture-description.md) | [All decisions](README.md)
