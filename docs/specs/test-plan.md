# Test plan

| | |
|---|---|
| Document type | Specification (test plan and procedures) |
| Style | Organized as a test plan in the manner of ISO/IEC/IEEE 29119-3 (test documentation), scaled to this project |
| Audience | Contributors, reviewers, release managers |
| Applies to | Version 1.1.x |
| Last reviewed | 2026-12-21 |

## 1. Purpose

Show, with repeatable evidence, that each [requirement](requirements.md) is met before a release, and say plainly what is **not**
yet tested.

## 2. Test items

| Item | Location |
|---|---|
| Player engine | `shared/bible-brain-players.js`, `shared/bible-brain-players.css` |
| Proxy core and standalone proxy | `shared/php/BibleBrainCore.php`, `packages/html5-embed/bbp-proxy.php` |
| Embed code generator | `shared/generator.html` |
| Demo website | `site/` |
| Downloader | `packages/downloader/main.py` |
| Build and release scripts | `scripts/` |
| WordPress, Drupal and Joomla wrappers | `packages/wordpress`, `packages/drupal`, `packages/joomla` |
| Documentation | `docs/`, `README.md` and the other top-level documents |

## 3. Approach

| Level | What | Tool | Runs |
|---|---|---|---|
| Static checks | PHP syntax (`php -l`), JavaScript syntax (`node --check`), Python syntax | `scripts/test_all.py` | Every push |
| Consistency checks | Shared files copied everywhere, translations baked in, version numbers agree, demo site up to date, code reference up to date | `sync_shared.py --check`, `build_locales.py --check`, `check_versions.py`, `build_site.py --check`, `build_code_reference.py --check` | Every push |
| Unit tests | Downloader functions and command line, with a mock Bible Brain server | `unittest`, `tests/downloader` | Every push |
| Integration tests | The real PHP proxy running under `php -S` against a mock Bible Brain API | `unittest`, `tests/php/test_proxy.py` | Every push |
| Robustness and security tests | Fuzzing, injection strings, array parameters, upstream faults, cache corruption, rate limit, PHP 7.4 syntax | `tests/php/test_robustness.py`, `tests/downloader/test_downloader_robustness.py` | Every push |
| Branch tests | Text crawler and file lister decision paths with a scripted fake API | `tests/downloader/test_downloader_branches.py` | Every push |
| Quality tests | Accessibility (WCAG 2.2 AA checks), script injection, offline and rapid use, size and time budgets | `tests/js/test_quality.py` | Every push |
| System tests | Real Chromium driving the players, the generator and the demo site | Playwright, `tests/js` | Every push |
| Documentation tests | Links resolve, listed tests exist, the API specification matches the code | `tests/docs` | Every push |
| Manual tests | CMS installs and live-API checks | Procedures in section 6 | Before a release |

The results, techniques, coverage and findings of the latest analysis are in the [test report](test-report.md).

Principles: tests use a **mock** of the Bible Brain API and public-domain sample text, never live data or keys; a test that
protects a past bug is named after the behaviour it protects (for example the one-player-at-a-time test).

## 4. Environment

| Item | Version used by the maintainers |
|---|---|
| Python | 3.13 locally; the downloader is also run on 3.8, 3.10 and 3.13 in CI (Ubuntu 22.04 runner) |
| PHP | 8.3 for tests; code is written for 7.4+ |
| Node | 22 (syntax checks only; the player has no Node build step) |
| Browser | Chromium through Playwright (no H.264, so the demo falls back to WebM) |

Run everything with `python scripts/test_all.py`. Add `--fast` to skip the browser tests.

## 5. Traceability

| Test file | Verifies |
|---|---|
| `tests/js/test_widgets.py` | FR-01 to FR-12, FR-21 (partly), NFR-08, NFR-16: reader, audio, video, selectors, share, reflection, analytics, translations, right-to-left |
| `tests/php/test_proxy.py` | FR-13 to FR-16, FR-20, NFR-01, NFR-03, NFR-04: endpoints, validation, cache, rate limit, origins, key secrecy, headers |
| `tests/js/test_site.py` | FR-08, FR-21, FR-23, FR-24, NFR-07, NFR-08: demo page, generator, own proxy, media size, footer, one-at-a-time |
| `tests/downloader/test_downloader.py` | FR-22, NFR-06 (partly): paging, downloads, text crawl, cancel, existing files, command line |
| `tests/docs/test_docs.py` | NFR-12 and the documentation set: links, test names, API specification |

The forward view (requirement to test) is in the evidence columns of the [requirements](requirements.md). The documentation test
fails when a test name written in a specification no longer exists.

## 6. Manual test procedures

Run these before each release. They need a real site and a real key; record the date, versions and result in the pull request.

**MT-01 WordPress install (FR-17).** Install the ZIP on a clean WordPress 6.x site. Activate. Save the key under Settings > Bible
Brain Players and press "Test connection" (expect success). Add `[bb_audio country="IN" language="hin" bible="HINDOV"]` to a page.
Expect: selectors appear, audio plays, the copyright line shows.

**MT-02 Drupal install (FR-18).** Install the module on Drupal 10.2+ or 11. Save the key in the settings form. Place the "Bible
Brain player" block. Expect the same as MT-01.

**MT-03 Joomla install (FR-19).** Install the plugin on Joomla 4.4 or 5, enable it, save the key, put `{bbp audio country="IN"
language="hin"}` in an article. Expect the same as MT-01.

**MT-04 Standalone proxy (FR-20).** Copy `packages/html5-embed` to a PHP host, copy `config.sample.php` to `config.php` with the key.
Open `bbp-proxy.php?ep=status` (expect `key_set: true`), then `example.html`.

**MT-05 Key secrecy (NFR-01).** On any install, open the browser's developer tools, use every player and search the Network tab for the
key. Expect no match.

**MT-06 Phone check (NFR-08).** Open a page with all three players on a real phone. Expect no sideways scroll, readable text,
controls that are easy to hit, working audio in the background with the lock-screen controls.

**MT-07 Right-to-left and translations (FR-12).** Set the page language to Urdu and to Hindi. Expect translated labels, and right
to left layout for Urdu.

**MT-08 Live content licensing (NFR-13).** For every version used on the site, check its license in Bible Brain and confirm the
copyright line is visible under the player.

## 7. Known gaps

These are not covered by automated or recorded manual tests at version 1.1.0. They are not hidden, so reviewers can help.

1. The WordPress, Drupal and Joomla packages are syntax-checked and share tested code, but have **not been run on live sites by the
   maintainers** (MT-01 to MT-03 are still to be done and recorded).
2. The **live Bible Brain API** has not been exercised in the automated tests, only a mock. Response shapes follow the API
   documentation and may need adjustment.
3. Interface translations (other than English) are drafts without a native-speaker review.
4. Only Chromium is automated. Safari (native HLS) and Firefox are checked by hand when possible.
5. The Docker development setup (`docker/`) has not been tested.
6. A screen reader review and an independent accessibility audit have not been done. Automated WCAG 2.2 AA checks pass (see the
   [test report](test-report.md#5-accessibility-results-wcag-22-level-aa-checks-that-can-be-automated)), but this is not a conformance claim.
7. The newer GitHub Action versions take effect when a workflow runs on GitHub; they could not be run in the build sandbox.
8. No independent human review, no penetration test, no load test and no PHP coverage measure have been done. See the
   [test report](test-report.md#9-residual-risks-and-recommendations).

## 8. Pass criteria and release gate

A release is ready when: `python scripts/test_all.py` reports no failed checks; the manual procedures MT-01 to MT-08 are recorded
as done or the gap is stated in the release notes; the [changelog](../../CHANGELOG.md) has an entry; and the version numbers agree
(`scripts/check_versions.py`).

## 9. Defect handling

A defect is reported as an issue (or privately for security issues, see [SECURITY.md](../../SECURITY.md)). A fix includes a test that
fails without the fix whenever the defect can be reproduced in the automated environment, and a changelog line.
