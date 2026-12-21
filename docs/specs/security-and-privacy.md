# Security and privacy notes

| | |
|---|---|
| Document type | Specification (threat model and data inventory) |
| Audience | Security reviewers, site owners, partner organizations, anyone completing a privacy review |
| Applies to | Version 1.1.x |
| Last reviewed | 2026-12-21 |

This page explains what the toolkit protects, how, and what it leaves to the site owner. To report a vulnerability, follow
[SECURITY.md](../../SECURITY.md). This is a technical description, not legal advice.

## 1. Assets

| Asset | Why it matters |
|---|---|
| Bible Brain API key | Gives access to the site owner's quota; leaking it lets others spend it |
| Visitor's browser session | Should not be exposed to injected content |
| Visitor's privacy | Listening to Scripture can be sensitive in some regions |
| Site availability | Players should not take a site down or exhaust its quota |

## 2. Trust boundaries

1. **Browser to proxy.** The browser is untrusted. All input is validated on the server.
2. **Proxy to Bible Brain.** The proxy is trusted and holds the key. Answers from Bible Brain are treated as data, trimmed and
   encoded before the browser shows them.
3. **Browser to media hosting.** The browser loads audio and video directly from the signed links, so the media host sees the
   visitor's address in the normal way.

## 3. Threats and controls

| Threat | Control | Evidence |
|---|---|---|
| Key exposed to the browser or in logs of responses | The key is added on the server only and never appears in a response, header or error text | `test_key_never_reaches_the_browser`, `test_wrong_upstream_key_gives_clean_error` |
| Injection through parameters (path or query manipulation toward Bible Brain) | Identifiers reduced to `[A-Za-z0-9_-]`, country and media matched to fixed values, chapter cast to integer | `test_validation_rejects_bad_input` |
| Cross-site scripting from Scripture text or API fields | Text is inserted with `textContent`; the only `innerHTML` uses in the player clear a container with an empty string. Formatted text has its HTML removed on the server | Code review of `shared/bible-brain-players.js`, `test_formatted_text_is_stripped_of_html` |
| Abuse of the proxy to spend the owner's quota | Per-visitor rate limit (300 per 5 minutes), caching, optional country list, origin allow-list | `test_responses_are_cached`, `test_origin_restriction` |
| Abuse of the proxy from other websites | `allowed_origins` restricts cross-origin use. The default is `*` for ease of testing and must be restricted in production | `test_origin_restriction`, [SECURITY.md](../../SECURITY.md) |
| Information leak through errors | Errors are generic JSON; detail only when `debug` is on | `test_wrong_upstream_key_gives_clean_error` |
| MIME sniffing | `X-Content-Type-Options: nosniff` on proxy responses | `test_security_headers` |
| Cache or config files read over the web | `.htaccess` files protect `cache/` and config on Apache; other servers need the folders blocked | [Operations guide](../operations.md) |
| Key stolen from a desktop machine | The downloader saves the key only when the person ticks "Remember key", in a file readable by its owner | `main.py` |
| Compromised dependency or build action | The player has no runtime dependencies; hls.js is bundled with a stated version and license; Dependabot proposes updates to actions and test tools | `.github/dependabot.yml` |
| Cache poisoning through shared keys | Cache keys are derived from validated parameters only | `BibleBrainCore.php` |

## 4. Residual risks (decisions left to the site owner)

- The default origin policy of the standalone proxy is open. Restrict it.
- The proxy's rate limit identifies visitors by IP address. Behind a shared address (for example a mobile carrier) many visitors can
  share one allowance. Raise the limit if this causes complaints.
- Signed media links work for anyone who has them until they expire. They are not a way to restrict content to certain people.
- The Bible Brain API takes the key as a query parameter, so a redirect to another host would carry it. The proxy follows at most three redirects, only over HTTP or HTTPS, and the upstream address is set only by the administrator. Keep `api_base` at its default. See finding A-02 in the [test report](test-report.md#7-layer-4---practical-testing-methods).
- The site owner decides how the key is stored (CMS settings, `config.php` or environment). Keep it out of version control.

## 5. Privacy: data inventory

| Data | Where | Purpose | Kept for |
|---|---|---|---|
| Playback speed, text size, last selected country, language and version | The visitor's browser, local storage keys `bbp_rate`, `bbp_fs`, `bbp_sel_*` | Remember choices on that device | Until the visitor clears the browser data |
| Request parameters (country, language, version, book, chapter) | Sent from the proxy to Bible Brain | Get the content | Not stored by the toolkit; cached answers hold content, not visitor data |
| Visitor IP address | Used in memory and as a hashed key for the rate limit counter | Rate limiting | Minutes (the counter window) |
| Analytics events | Pushed to `window.dataLayer` only if the site has it | Site owner's own analytics | Decided by the site owner's tag tool |
| API key | Server settings or file | Call Bible Brain | Until the owner removes it |

Not collected: names, e-mail addresses, accounts, cookies, device fingerprints.

**Third parties.** (1) Bible Brain API, run by Faith Comes By Hearing, receives the proxy's requests with the owner's key and the
content parameters, but not visitor data. (2) Bible Brain's media hosting receives the visitor's browser requests for audio and
video. (3) Optionally, jsDelivr serves hls.js in a build that does not bundle it and has the matching setting turned on. The
WordPress.org release bundles hls.js, so no request goes to jsDelivr.

**For the site owner's privacy notice.** If you publish players, mention that media is loaded from Bible Brain's servers, that your
site stores no visitor data in the toolkit, and that choices are kept in the visitor's browser. The plugin's `readme.txt` has an
"External services" and "Privacy" section you can adapt.

## 6. Secure development practice

- Never commit a key, personal data or Scripture text. Tests use a mock server and public-domain samples.
- Validate on the server; never rely on the browser.
- Review new dependencies for license compatibility (GPL-2.0-or-later) and for maintenance.
- Security fixes are released as soon as possible and recorded in the [changelog](../../CHANGELOG.md).
