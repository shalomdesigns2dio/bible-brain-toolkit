# Architecture description

| | |
|---|---|
| Document type | Specification (architecture) |
| Style | Organized by stakeholder concerns and views as in ISO/IEC/IEEE 42010, with context, container and component diagrams in the style of the C4 model |
| Audience | Developers, reviewers, security reviewers, hosting partners |
| Applies to | Version 1.1.x |
| Last reviewed | 2026-12-21 |

The shorter overview with the proxy endpoint table is in [Architecture](../architecture.md). This page is the formal description.

## 1. Stakeholders and concerns

| Concern | Stakeholder | Where it is answered |
|---|---|---|
| Keep the API key secret | Site owner, content owner | Section 4 (security view), [security notes](security-and-privacy.md) |
| One player for every platform | Maintainer | Section 3 (development view), [ADR 0001](../adr/0001-single-source-of-truth.md) |
| Fast on slow phones and networks | Visitor | Section 5 (runtime view), [ADR 0003](../adr/0003-vanilla-javascript.md) |
| Easy to install by non-programmers | Site owner | [Getting started](../getting-started.md) |
| Protect the Bible Brain quota | Content owner, site owner | Caching and rate limit, section 5 |
| Work without a server for demos | Partner, visitor | [ADR 0005](../adr/0005-static-demo-with-api-shim.md) |

## 2. Context view

```mermaid
flowchart LR
  V[Visitor's browser] -->|HTML, JS, CSS| S[Site or CMS with the toolkit]
  V -->|JSON requests| P[Proxy]
  S --- P
  P -->|"API key + request"| BB[(Bible Brain API v4<br/>4.dbt.io)]
  BB -->|"JSON + signed media links"| P
  V -->|audio and video streams| CDN[(Bible Brain media hosting)]
  D[Downloader on a person's computer] -->|own API key| BB
```

External systems: the **Bible Brain API** (content, catalog, licenses) and its **media hosting** (the signed links). The toolkit
stores no Scripture content itself except a short-lived cache of API answers.

## 3. Development view (how the code is organized)

```mermaid
flowchart TB
  subgraph shared["shared/  (single source of truth)"]
    JS[bible-brain-players.js]
    CSS[bible-brain-players.css]
    CORE["php/BibleBrainCore.php<br/>namespace BibleBrain"]
    I18N[i18n/*.json]
    GEN[generator.html]
  end
  SYNC{{scripts/sync_shared.py}}
  shared --> SYNC
  SYNC --> WP["packages/wordpress<br/>(own PHP classes, same JS)"]
  SYNC --> DR[packages/drupal]
  SYNC --> JM[packages/joomla]
  SYNC --> H5[packages/html5-embed]
  SYNC --> SITE[site/ demo]
  DL[packages/downloader<br/>stdlib Python, separate]
```

| Module | Responsibility | Depends on |
|---|---|---|
| `shared/bible-brain-players.js` | All visitor-facing behaviour: selectors, three players, share, reflection, analytics, translations | Browser APIs only (hls.js optional) |
| `shared/php/BibleBrainCore.php` | Request validation, Bible Brain calls, reshaping, caching hooks, rate limit | PHP 7.4, cURL or `allow_url_fopen` |
| `packages/wordpress` | WordPress settings, shortcodes, REST routes. It has its own PHP client (`BBPlay_API`) because WordPress offers HTTP and transient caching natively | WordPress APIs |
| `packages/drupal` | Settings form, block, route; adapts Drupal's HTTP client and cache to the core | Drupal 10.2+ |
| `packages/joomla` | System plugin: proxy route and tag replacement; adapts Joomla to the core | Joomla 4.4/5 |
| `packages/html5-embed` | `bbp-proxy.php` and examples for any PHP host | The core |
| `packages/downloader` | Desktop and command line downloader | Python standard library |
| `site/` | Static demo site with an API shim | Shared player files |
| `scripts/` | Sync, build, translation, packaging and test tools | Python standard library |

Rules that keep this maintainable:

1. Edit `shared/`, never the copies. `scripts/sync_shared.py --check` fails CI when a copy differs.
2. A platform wrapper contains only platform-specific parts (settings, route, tag or block).
3. Names are prefixed to avoid clashes: `BBPlay_*` and `BBPLAY_*` in WordPress, `BibleBrain\` in the core, `bbp-` in CSS, `bbp_` in
   events and options.

## 4. Security view

```mermaid
flowchart LR
  subgraph browser["Browser (untrusted)"]
    PL[Player]
  end
  subgraph server["Your server (trusted)"]
    PX[Proxy: validate, rate limit, cache]
    KEY[(API key)]
  end
  PL -->|"endpoint + safe parameters"| PX
  PX --- KEY
  PX -->|key added here| BB[(Bible Brain)]
```

The trust boundary is the proxy. Everything from the browser is untrusted input: identifiers are reduced to a safe character set,
country and media are matched against fixed values, chapters are integers. The key lives on the server (settings, `config.php` or
environment) and is never in a response. The full analysis is in [security and privacy](security-and-privacy.md).

## 5. Runtime view

### Opening a player

```mermaid
sequenceDiagram
  participant B as Browser (player)
  participant P as Proxy
  participant A as Bible Brain API
  B->>P: GET countries
  P->>A: /countries (key added, cached 7 days)
  A-->>P: rows
  P-->>B: {countries:[...]}
  B->>P: GET catalog?country=IN&media=audio
  P->>A: /bibles (paged, key added, cached)
  P-->>B: {languages:[{versions:[{filesets}]}]}
  B->>P: GET audio?fileset=..&book=JHN&chapter=3
  P->>A: /bibles/filesets/.. (cached 5 min)
  P-->>B: {urls:[signed links]}
  B->>CDN: stream the signed link (not through the proxy)
```

### Failure behaviour

| Failure | What happens |
|---|---|
| No API key saved | Proxy answers 400 with a clear message; the player shows it |
| Wrong key | Bible Brain answers with an error; the proxy returns status 502 with a message and never echoes the key |
| Bible Brain unreachable | The proxy answers 502 with "Could not reach Bible Brain. Please try again shortly." |
| Rate limit | 429 with a wait message |
| No data for a chapter | 404; the player shows "something went wrong" with a retry by selecting again |
| Timing data missing | The reader still works; verse highlighting is simply off |
| Media link expired | Links are requested when a chapter or clip is loaded and are cached for 5 minutes. A page left open for hours should be reloaded, or the chapter chosen again |

The exact cases are covered in `tests/php/test_proxy.py`.

### Caching

| Data | Time | Reason |
|---|---|---|
| Countries, books, copyright | 7 days | Rarely change |
| Catalog and text | 12 hours (setting, up to 168) | Balance freshness and quota |
| Timestamps | 24 hours | Stable once published |
| Audio and video links | 5 minutes | Links are signed and expire |

### Concurrency

The player guards against out-of-order answers with a request token: a late answer for an earlier choice is ignored. Only one
media element plays at a time (`trackMedia` and `stopAll`).

## 6. Deployment view

| Platform | Where the proxy runs | Cache store |
|---|---|---|
| WordPress | Inside the plugin, `wp-json/bible-brain-players/v1` | Transients |
| Drupal | Controller at `/bible-brain/api/{endpoint}` | Drupal cache API |
| Joomla | `index.php?bbapi=...` in the system plugin | File cache in the cache folder |
| Standalone | `bbp-proxy.php` | File cache in `cache/` |
| Demo site | No proxy; `demo-api.js` answers in the browser | None |

One proxy can serve players on other sites when their origin is allowed. The demo website for this project is hosted by SDS as
described in [website hosting](../website-hosting.md).

## 7. Quality attributes and how they are checked

| Attribute (ISO/IEC 25010) | Approach | Check |
|---|---|---|
| Functional suitability | Requirements with tests | [Requirements](requirements.md) |
| Performance efficiency | No framework, lazy media, caching | Demo media size test |
| Compatibility | Prefixes, no globals except `BBPlayers` | CI matrix, lint |
| Usability | Large touch targets, selectors in the visitor's order, plain messages | Browser tests, manual review |
| Reliability | Request tokens, error messages, cached fallbacks | Proxy and browser tests |
| Security | Proxy boundary, validation | Proxy tests, [threat model](security-and-privacy.md) |
| Maintainability | Single source, generated code reference, tests | `test_all.py` |
| Portability | Standard library only; plain PHP core | Multi-platform packaging |

## 8. Decisions

Significant decisions are recorded as [architecture decision records](../adr/README.md).
