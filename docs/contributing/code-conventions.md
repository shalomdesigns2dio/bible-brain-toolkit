# Code conventions

| | |
|---|---|
| Document type | Reference and policy |
| Audience | Contributors and reviewers |
| Style | Code-level documentation practice: self-documenting code, a one-line description on every unit, comments that explain why, generated reference, consistent naming and error handling |
| Last reviewed | 2026-12-21 |

## 1. The rule in one sentence

**Every function, class and method has a one-line description above it; every non-obvious decision has a comment that says why.**
`python scripts/build_code_reference.py` turns the one-line descriptions into the [code reference](../api/code-reference.md), so
they are real documentation and not decoration.

## 2. What a good comment says

| Write | Do not write |
|---|---|
| What the unit is for, in plain words ("Rank how well a fileset covers a testament") | What the code already says ("Loop over the array") |
| Why a surprising choice was made ("cache keyed by endpoint, or demo data is reused for a real proxy") | History ("changed by Ana in March") - that is what Git is for |
| Constraints and units ("seconds", "UTC", "0 = best") | Commented-out code - delete it |
| What happens on failure | Long essays - link to a document or an ADR |

Keep each description to one line (about 130 characters). Start with a verb or a noun phrase, end with a period, use present tense.
Comments are written in English in plain language, without long dashes (use ` - `).

## 3. Format by language

**JavaScript** (`shared/bible-brain-players.js`, `site/assets`)

```js
// Cache one promise per endpoint and key so repeated lookups share a request; failed requests are not cached.
function memoGet(base, key, fn) { ... }
```

Plain `//` line above the function. Section banners use the existing `/* --- Title --- */` style. Conservative syntax (`var`, `function`)
for broad browser support (see [ADR 0003](../adr/0003-vanilla-javascript.md)).

**PHP** (`shared/php`, `packages/*`)

```php
/** Fetch every page of a list endpoint (up to $maxPages) and return the combined rows. */
public function paged($path, array $params = array(), $maxPages = 80)
```

A `/** ... */` docblock directly above. Add `@param` or `@return` tags only when the type or meaning is not clear from the name. WordPress
code follows the WordPress coding standards (tabs, Yoda conditions, escaping on output); Drupal code follows Drupal standards; the
shared core is PSR-12-like with 4 spaces and runs on PHP 7.4.

**Python** (`scripts`, `packages/downloader`, `tests`)

```python
def safe_name(s):
    """Make a string safe to use as a file name."""
```

A one-line docstring as the first statement. Longer docstrings put a summary line first, then a blank line, then detail. The downloader must
stay compatible with Python 3.8 and use the standard library only.

**CSS and HTML**: a short comment above each block of rules says which part of the interface it styles.

## 4. Names

- Say what a thing is: `loadCountry`, `filterFilesets`, not `doIt`, `handle2`.
- Prefixes prevent clashes: `bbp-` for CSS classes and events, `bbp_` for options and storage keys, `BBPlay_` and `BBPLAY_` in WordPress,
  `BibleBrain\` for the shared core.
- Files: lowercase with hyphens for web files, `class-bbp-name.php` in WordPress, `snake_case.py` for Python.
- Booleans read as questions: `isNT`, `has_timing`.

## 5. Structure

- Keep functions short and single-purpose. If a function needs a long comment to explain its steps, split it.
- Group related functions under a banner comment.
- Edit shared code only in `shared/`, then run `python scripts/sync_shared.py` ([ADR 0001](../adr/0001-single-source-of-truth.md)).
- No new runtime dependency without a decision record.

## 6. Errors and input

- Validate on the server. The browser is untrusted ([security notes](../specs/security-and-privacy.md)).
- Failures return `{code, message}` with a status code. Messages are written for visitors in plain language and never contain keys or
  internal detail (unless the owner turned debug on).
- Catch an error only where you can do something useful. When you ignore one on purpose, say why in a comment
  (`/* ignore */` is not enough on its own where the reason is not obvious).
- Never print, log or commit secrets.

## 7. Tests

- A new behaviour or a fixed defect gets a test, named after the behaviour ("test_switching_language_stops_the_audio...").
- Tests use the mock server and public-domain samples, never real keys or Scripture text under copyright.
- A requirement that has a test lists its name in the [requirements](../specs/requirements.md) evidence column.

## 8. Git

- Small commits with a first line that says what changed and why it matters, in the present tense ("Stop audio when players are replaced").
- One pull request per change. Fill in the pull request template.
- Do not commit `dist/`, keys, caches or personal files.

## 9. Checks that enforce this

`python scripts/test_all.py` runs: sync check, locale check, version check, site check, code reference check, PHP and JavaScript syntax,
all unit, integration, browser and documentation tests. Continuous integration runs the same command.
