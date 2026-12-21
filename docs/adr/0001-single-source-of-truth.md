# ADR 0001: Keep one source of truth for the player and proxy core

| | |
|---|---|
| Status | Accepted |
| Recorded | 2026-12-21 |
| Deciders | Maintainers (Shalom Design S2dio) |

## Context

The same player must run in WordPress, Drupal, Joomla, plain HTML5 and the demo site. The proxy logic must behave the same in the
Drupal module, the Joomla plugin and the standalone proxy. Copy-pasting code into each package would let the copies drift, and a
fix in one place would be missing elsewhere.

## Decision

Put the player (`bible-brain-players.js` and `.css`), the proxy core (`php/BibleBrainCore.php`), the code generator and the translations
in `shared/`. `scripts/sync_shared.py` copies them into every package, and `--check` fails continuous integration when a copy differs.
Platform packages contain only platform-specific code.

## Consequences

- A fix lands once and reaches every platform after a sync.
- Contributors must not edit the copies. The repository documents this and the check enforces it.
- The repository holds several identical files, which increases its size slightly.
- WordPress keeps its own PHP client (see [ADR 0004](0004-wordpress-prefixes-and-native-client.md)); only the JavaScript is shared there.

## Alternatives considered

- *Separate copies per package, edited by hand.* Rejected: drift.
- *A package manager (npm, Composer) and a bundler.* Rejected for now: adds tools that many contributors and hosts do not have, and the
  players have no dependencies to manage.
- *Git submodules.* Rejected: harder for contributors.

## Related

[Architecture description](../specs/architecture-description.md) | [All decisions](README.md)
