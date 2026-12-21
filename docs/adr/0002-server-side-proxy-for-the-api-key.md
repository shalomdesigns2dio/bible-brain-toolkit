# ADR 0002: Call Bible Brain only from a server-side proxy

| | |
|---|---|
| Status | Accepted |
| Recorded | 2026-12-21 |
| Deciders | Maintainers (Shalom Design S2dio) |

## Context

Bible Brain needs a secret API key for every request. A key placed in browser code can be read by any visitor and used to spend the
owner's quota. Sites also need caching so that a busy page does not exhaust the quota.

## Decision

Browsers never call Bible Brain. They call a small proxy that the site owner runs (inside the CMS plugin, or the standalone
`bbp-proxy.php`). The proxy adds the key, validates input, reshapes the answer, caches it and rate-limits visitors. Audio and video are
streamed by the browser directly from signed links the proxy returns.

## Consequences

- The key never reaches a browser. Automated tests check that it appears in no response, header or request.
- Hosting needs PHP (or a CMS that provides it). The downloader is the exception because it runs on the person's own computer.
- One proxy can serve players on other websites when their origin is allowed.
- The proxy interface is a public contract and is versioned (see the [API reference](../api/proxy-api.md)).

## Alternatives considered

- *Key in the page's JavaScript.* Rejected: insecure.
- *Each visitor supplies a key.* Rejected: not realistic for the audience.
- *A hosted service run by the project.* Rejected: creates cost, central data and a single point of failure; the project keeps no visitor data by design.

## Related

[Architecture description](../specs/architecture-description.md) | [All decisions](README.md)
