# Proxy API reference

| | |
|---|---|
| Document type | Reference |
| Audience | Developers who host a proxy, call it from their own code, or build a new platform wrapper |
| Applies to | Version 1.1.x |
| Machine-readable form | [`openapi.yaml`](openapi.yaml) (OpenAPI 3.1) |
| Status | Stable. Breaking changes only in a new major version (see [versioning](../process/release-process.md#versioning)). |

The players talk to a small read-only HTTP interface, the **proxy**. Four packages implement it with identical JSON: the WordPress
plugin, the Drupal module, the Joomla plugin and the standalone `bbp-proxy.php`. This page describes that interface. For the
upstream service, see the [Bible Brain developer documentation](https://www.faithcomesbyhearing.com/bible-brain/developer-documentation).

## Address styles

| Platform | Pattern | Example |
|---|---|---|
| WordPress | `https://site/wp-json/bible-brain-players/v1/<endpoint>` | `.../v1/catalog?country=IN&media=audio` |
| Drupal | `https://site/bible-brain/api/<endpoint>` | `.../api/catalog?country=IN&media=audio` |
| Joomla | `https://site/index.php?bbapi=<endpoint>` | `index.php?bbapi=catalog&country=IN&media=audio` |
| Standalone | `https://host/bible/bbp-proxy.php?ep=<endpoint>` | `bbp-proxy.php?ep=catalog&country=IN&media=audio` |

The player is given the address in its `data-rest` setting and appends the endpoint name itself.

## Endpoints

| Endpoint | Purpose | Required parameters | Server cache |
|---|---|---|---|
| `countries` | Countries that have content | none | 7 days |
| `catalog` | Languages, versions and editions | `country`, `media` (`text`, `audio`, `video`) | cache time (default 12 h) |
| `books` | Books and chapters of a fileset | `fileset` | 7 days |
| `text` | Verses of a chapter | `fileset`, `book`, `chapter`, `type` | cache time |
| `audio` | Signed audio links | `fileset`, `book`, `chapter` | 5 minutes |
| `timestamps` | Verse start times | `fileset`, `book`, `chapter` | 24 hours |
| `video` | Video clips | `fileset` | 5 minutes |
| `copyright` | Copyright line | `bible` | 7 days |
| `status` | Health check (standalone only) | none | none |
| `flush` | Clear the cache (standalone only, needs `token`) | `token` | none |

Full parameter lists, response schemas and examples are in [`openapi.yaml`](openapi.yaml). Open it in any OpenAPI viewer
(for example Swagger Editor) to browse it.

## Behaviour that applies to every endpoint

**Input checking.** Identifiers are reduced to letters, digits, dash and underscore. Country must be two letters and media must be
one of the three allowed values. Anything else returns `400`.

**Authentication.** The caller sends no key. The proxy adds your Bible Brain API key on the server. The key is never part of any
response, header or error message.

**Rate limit.** 300 requests per 5 minutes per visitor address by default. The 301st request returns `429` with
`{"code":"bbp_rate","message":"Too many requests. Please wait a few minutes."}`. The limit protects your Bible Brain quota.

**Caching.** Answers are cached on the server for the times in the table above, so a busy page costs few upstream calls. Signed
links expire, which is why audio and video are cached for minutes only. The standalone proxy also sends
`Cache-Control: public, max-age=300` for `countries`, `catalog`, `books` and `copyright`, and `no-store` for everything else.

**Cross-origin use.** The standalone proxy allows every origin by default (`*`). Set `allowed_origins` (or
`BIBLE_BRAIN_ALLOWED_ORIGINS`) to a comma-separated list of your sites to restrict it, so strangers cannot spend your quota.

**Media.** The proxy never streams audio or video. It returns temporary links and the visitor's browser loads the media directly
from them.

## Errors

Every failure is JSON:

```json
{ "code": "bbp_error", "message": "Invalid request." }
```

| Status | Meaning | Typical cause |
|---|---|---|
| 400 | Bad request | Missing or malformed parameter, or no API key saved yet |
| 404 | Unknown endpoint, or no data for a chapter | Misspelled endpoint name |
| 429 | Rate limit reached | Too many requests from one visitor |
| 502 | Upstream failure | Bible Brain unreachable, or it rejected the key or the request; the message never contains the key |
| 500 | Unexpected server error | Message is generic ("Server error.") unless debug is on |

The player shows the `message` to the visitor, so messages are written in plain language.

## Examples

```bash
# Is the standalone proxy alive, and is a key set? (no upstream call)
curl "https://example.org/bible/bbp-proxy.php?ep=status"

# Which audio versions exist in India?
curl "https://example.org/bible/bbp-proxy.php?ep=catalog&country=IN&media=audio"

# Plain text of John 3 in a given text fileset
curl "https://example.org/bible/bbp-proxy.php?ep=text&fileset=HINDOVN_ET&book=JHN&chapter=3&type=text_plain"
```

Fileset ids above are illustrative. Read real ids from the `catalog` answer.

## Compatibility and change policy

- New optional response fields can appear in a minor version. Clients must ignore fields they do not know.
- Removing or renaming a field, or changing a status code, needs a new major version and is announced in
  [CHANGELOG.md](../../CHANGELOG.md) under "Changed" with a migration note.
- The test suite checks that this page, [`openapi.yaml`](openapi.yaml) and the proxy code list the same endpoints
  (`tests/docs/test_docs.py`).

## Related

- [Architecture description](../specs/architecture-description.md)
- [Security and privacy notes](../specs/security-and-privacy.md)
- [JavaScript API](javascript-api.md)
- [Code reference](code-reference.md)
