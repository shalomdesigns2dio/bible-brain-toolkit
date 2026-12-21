# Test analysis and report

| | |
|---|---|
| Document type | Test report (analysis, execution results and findings) |
| Style | Organised in the manner of ISO/IEC/IEEE 29119-3 (test status and completion report), scaled to this project |
| Audience | Maintainers, reviewers, partners, release managers |
| Applies to | Version 1.1.0 plus the test additions of 2026-12-21 |
| Last reviewed | 2026-12-21 |

## 1. Summary

The toolkit was analysed and tested against four layers of software-testing practice: the ISO/IEC/IEEE 29119 family, product quality
and static review standards, safety-critical industry standards, and practical testing methods. This report says what was done, what
was found, what was fixed and what is still open.

| Measure | Before | After |
|---|---|---|
| Automated tests | 85 | 140 |
| Automated check steps in `scripts/test_all.py` | 11 | 11 (the new tests run inside the existing steps) |
| Failed tests | 0 | 0 |
| Defects and weaknesses found and fixed | - | 5 (section 7) |
| Weaknesses accepted and documented | - | 3 (section 7) |

**Verdict.** On the evidence below the product is **fit for a controlled release** as an unofficial community toolkit. It has **not**
been tested on live WordPress, Drupal or Joomla sites, against the live Bible Brain API, or by an independent reviewer. Those are the
main remaining risks (section 9).

This is an assessment aligned with the standards named here. It is not a certification and not a claim of conformance.

## 2. Scope, items and environment

Test items are listed in the [test plan](test-plan.md#2-test-items). Execution environment for this report: Linux container, Python 3.13,
PHP 8.3 CLI, Node 22, Chromium (Playwright), a mock Bible Brain API, and no network access to the live API.

## 3. Layer 1 - ISO/IEC/IEEE 29119 (test processes, documentation, techniques)

| Part | Topic | How it was applied | Evidence |
|---|---|---|---|
| 29119-1 | Concepts | Test items, levels (unit, integration, system), types (functional, non-functional) are named in the plan | [Test plan](test-plan.md) |
| 29119-2 | Test processes | Plan, design, implement, execute, report, with the repository as the test management record; results from `python scripts/test_all.py` | This report |
| 29119-3 | Test documentation | Test plan, procedures (MT-01 to MT-08), traceability matrix and this completion report | [Test plan](test-plan.md), [Requirements](requirements.md) |
| 29119-4 | Test techniques | See the table below | Test names in the table |
| 29119-5 | Keyword-driven testing | Not used. The suite is code-driven | - |

Techniques from 29119-4 and where they were used:

| Technique | Where | Example test |
|---|---|---|
| Equivalence partitioning | Chapter, cache hours, country lists | `test_cache_hours_are_clamped`, `test_allowed_countries_parsing` |
| Boundary value analysis | Chapter 0, 1, 200, 201, huge, negative; 20,000 character identifiers; rate limit of 3 | `test_boundary_values_for_chapter_and_lengths`, `test_rate_limiter_boundaries` |
| Decision table testing | Text crawler and file lister paths (list shapes, missing books, fallbacks, authorisation errors) | `test_three_chapter_list_shapes`, `test_falls_back_to_the_canon_when_the_book_list_fails`, `test_paged_lists_are_merged_without_duplicates` |
| Error guessing | Hostile file names, injection strings, arrays instead of text, garbage API shapes | `test_zip_entries_cannot_escape_the_folder`, `test_array_and_nested_parameters`, `test_collect_and_extract_survive_garbage` |
| Random (fuzz) testing, fixed seed | 300 random proxy requests, 2,000 random file names | `test_fuzzed_parameters_never_break_the_proxy`, `test_safe_name_is_always_a_safe_file_name` |
| Fault injection (a form of scenario testing) | Upstream 500, HTML, empty, null, wrong shape, 404, closed port, redirect, offline browser | `test_upstream_failures_become_clean_errors`, `test_unreachable_upstream`, `test_going_offline_shows_a_message_and_recovers` |
| Scenario testing | Switch language while audio plays; use own proxy; generator on demo data | `test_switching_language_stops_the_audio_and_only_one_plays_at_a_time` |
| Structural (statement and function coverage) | Measured, section 6 | Section 6 |

## 4. Layer 2 - Product quality and static review

### 4.1 ISO/IEC 25010 quality characteristics

Rating scale: **Good** (evidence in automated tests), **Fair** (evidence is partial), **Open** (not yet tested).

| Characteristic | Sub-characteristic | Rating | Evidence and remaining gap |
|---|---|---|---|
| Functional suitability | Completeness, correctness | Good | All 24 functional requirements have tests or recorded inspection ([requirements](requirements.md)). Content correctness depends on Bible Brain |
| Performance efficiency | Time behaviour, capacity | Good | `test_widget_is_ready_quickly_on_a_local_server`, `test_page_makes_a_small_number_of_requests`. Player script is 17 KB and style sheet 2 KB compressed (`test_download_size_budget`). No load test of the proxy under many visitors (open) |
| Compatibility | Co-existence, interoperability | Fair | WordPress prefixes and own REST namespace; PHP 7.4 syntax check passes (`test_php_74_targets_use_no_php8_only_syntax`). Not run beside other plugins or on live CMS (open) |
| Usability | Accessibility, operability, error protection | Good, not audited | Names, focus, 24 px and 44 px targets, contrast, reflow, reduced motion are tested (section 5). No screen-reader session with real users (open) |
| Reliability | Fault tolerance, recoverability | Good | Fault injection (section 3), cache corruption and recovery (`test_corrupt_and_expired_cache_files_are_ignored`), failures are not cached (`test_failed_answers_are_not_cached`) |
| Security | Confidentiality, integrity, accountability | Good, not pen-tested | Key never reaches the browser, validation, injection, XSS, security headers, origin allow-list, rate limit. No external penetration test (open) |
| Maintainability | Modularity, analysability, testability | Good | Single source of truth, code reference generated from comments, 140 tests. A few long functions (section 4.3) |
| Portability | Adaptability, installability | Fair | Installs checked by build and syntax tests only; manual procedures MT-01 to MT-03 still to be recorded |

### 4.2 Static analysis results

| Tool | Scope | Result |
|---|---|---|
| ESLint 10 (rules: undefined names, redeclarations, unreachable code, `eval`, implied eval, strict equality) | Player, demo site scripts | 0 real errors (one reported error was a missing `Response` global in the rule set, not a defect). 16 warnings, all unused catch variables and one `hasOwnProperty` call. Accepted as style notes |
| mypy | Downloader and scripts | 2 minor type notes: an untyped list in `test_all.py` and the optional `tkinter` import. No defects |
| Python AST checks | All Python files | 2 unused imports found and removed (`messagebox`, `io`, `shutil`). No bare `except:`, no `eval`, `exec`, `pickle`, `shell=True` in product code |
| `php -l` on 21 files | All PHP | Pass |
| PHP 7.4 compatibility scan (tokenizer) | Shared core, WordPress, standalone proxy | Pass: no `match`, nullsafe, enum, readonly, attributes or PHP 8 string helpers |
| Dangerous-function scan | PHP | No `eval`, `unserialize`, `shell_exec`, `system`, `passthru`. `file_put_contents` only writes cache files with a hashed name |

### 4.3 Complexity hot spots (review targets)

| Function | Approx. cyclomatic complexity | Lines | Assessment |
|---|---|---|---|
| `ZipJob._crawl_text` (downloader) | 30 | 51 | Highest. Now covered by seven branch tests; a refactor into smaller functions is recommended |
| `cli` (downloader) | 17 | 66 | Acceptable, covered by command-line tests |
| `collect_filesets` (downloader) | 15 | 17 | Acceptable |
| `prepare` in `make_wporg_package.py` | 23 | 105 | Release tool, not shipped to users |
| `do_GET` in `tests/helpers.py` | 31 | 50 | Test mock only |

### 4.4 Review (ISO/IEC 20246 work product reviews)

A technical review of every source file was done during the documentation work (one-line comment for every function) and again for
this report (injection points, file writes, network calls, error messages). **Limitation:** the author and the reviewer are the same
AI assistant, so this is not an independent review. An independent human review is recommended before wide distribution.

## 5. Accessibility results (WCAG 2.2 level AA checks that can be automated)

Run on the reader, audio and video widgets (`tests/js/test_quality.py`).

| WCAG criterion | Check | Result |
|---|---|---|
| 1.1.1 Non-text content | Images have `alt` | Pass (`test_no_duplicate_ids_and_images_have_alt`) |
| 1.4.3 Contrast (minimum) | Text at least 4.5:1, large text 3:1 | Pass (`test_text_contrast_meets_aa`) |
| 1.4.10 Reflow | No sideways scroll at 320 px | Pass (`test_reflows_at_320_px_and_200_percent_zoom`) |
| 2.1.1 Keyboard, 2.4.7 Focus visible | Tab reaches every control; focus ring shown | Pass (`test_keyboard_reaches_every_control_with_a_visible_focus_ring`) |
| 2.3.3 Animation from interactions | Reduced motion respected | Pass (`test_reduced_motion_is_respected`) |
| 2.5.8 Target size (minimum) | 24 by 24 px | Pass after fix F-03 (`test_touch_targets_are_at_least_24_px`) |
| 4.1.1 Parsing | Unique ids | Pass |
| 4.1.2 Name, role, value | Every control has a name | Pass after fix F-02 (`test_every_control_has_an_accessible_name`) |
| Project rule NFR-08 | Controls at least 44 px high | Pass (`test_visible_buttons_and_selects_are_44_px_high`) |

Automated checks find only a part of accessibility problems. A review with a screen reader and with oral-community users (audio first)
is still needed.

## 6. Layer 3 - Safety-critical standards: applicability and proportional practice

Standards in this layer (for example ISO 26262 road vehicles, IEC 61508 functional safety, DO-178C airborne software, IEC 62304 medical
device software, EN 50128 railways) apply to products whose failure can hurt people. The Bible Brain Toolkit has **no safety function**,
so **none of these standards applies, and no level (ASIL, SIL, DAL, software safety class) is claimed.**

Some of their disciplines are cheap and useful anywhere, so they were applied in proportion:

| Discipline | Applied how | Result |
|---|---|---|
| Requirements-based testing and traceability | Every requirement lists its evidence | [Requirements](requirements.md) |
| Structural coverage measurement | Statement coverage of the downloader logic (standard-library `trace`), function coverage of the player script (Chromium profiler) | Below |
| Robustness (abnormal input) testing | Fuzzing, boundary values, injection | Section 3 |
| Fault injection and fail-safe behaviour | Upstream failure gives a message, never a blank box, never a cached error | Section 3 |
| Hazard analysis (light) | Hazards considered: key disclosure, script injected into a host page, audio that cannot be stopped, missing copyright line, clashes with the host site | Tests: `test_key_never_reaches_the_browser`, `test_hostile_server_text_is_never_executed`, `test_stop_all_pauses_playing_audio`. The copyright line and host-site clashes are covered by inspection only |
| Independence of verification | Not achieved (same assistant wrote and tested) | Gap, section 9 |
| Modified condition and decision coverage | Not measured. Not justified for this product | Not applicable |

Structural coverage measured on 2026-12-21:

| Item | Measure | Result |
|---|---|---|
| Downloader logic, without the Tk window (352 statements) | Statement coverage, in-process tests | 77.6 percent. The command-line paths run in a separate process and are not counted, so the true figure is higher |
| Downloader window class | Statement coverage | Low by design. The window needs a display and is covered by a build test only |
| Player script | Function coverage (192 functions) in the widget and quality browser suites | 78.1 percent. The demo-site suite also runs the player but was not included in this measure |
| PHP proxy core and wrappers | None | No coverage tool (Xdebug or PCOV) is installed here. Behaviour is covered by 33 tests through the real proxy. Measuring PHP coverage in CI is recommended |

Coverage is a guide to what has not been tried, not proof of quality.

## 7. Layer 4 - Practical testing methods

| Method | How it was used |
|---|---|
| Test pyramid | Many fast unit and integration tests (79), fewer browser tests (53), a small set of manual procedures |
| Risk-based testing | Effort went first to the key (confidentiality), the proxy (the only server code), downloads (writes files) and accessibility (audience) |
| Shift left | All checks run in CI on every push |
| Exploratory testing | Hostile server data, offline mode, rapid clicking and tab-through were tried by hand first, then turned into tests |
| Mutation sanity checks (manual) | Three deliberate breaks were made and each was caught: removing the video label, shrinking the checkbox, restoring the old file-name code. The test failed each time, so these tests can fail |
| Security testing in the manner of OWASP WSTG | Injection, XSS, information leakage, error handling, CORS, rate limiting, cache and file access |
| Regression testing | Every defect below now has a test that fails without the fix |

### Findings and fixes

| ID | Finding | Severity | Status | Evidence |
|---|---|---|---|---|
| F-01 | Downloader: a file name taken from a URL could be `..` or contain a backslash, colon or control character, giving unsafe ZIP entry names (path traversal when unzipped on Windows) | Medium (needs a hostile or compromised API) | Fixed in `ZipJob._download_files` | `test_zip_entries_cannot_escape_the_folder` (fails without the fix) |
| F-02 | Video element had no accessible name (WCAG 4.1.2) | Low | Fixed: the clip title is set as `aria-label` | `test_every_control_has_an_accessible_name` |
| F-03 | "Auto-play next" checkboxes were 20 px, under the 24 px WCAG 2.2 minimum | Low | Fixed: 24 px | `test_touch_targets_are_at_least_24_px` |
| F-04 | The proxy followed an unlimited number of redirects and any scheme. A redirect carries the API key in the address | Low (the upstream is trusted) | Hardened: three redirects, HTTP and HTTPS only | `test_redirect_to_other_host_does_not_carry_the_key_off_site` (clean answer check), code review |
| F-05 | Unused imports in the downloader, a script and a test | Info | Fixed | Static analysis |
| A-01 | The proxy checks chapters in the range 1 to 200 only, not per book. A chapter that does not exist is answered by the upstream (404) | Info | Accepted: the upstream is the authority | `test_boundary_values_for_chapter_and_lengths` |
| A-02 | A redirect to a different host would still carry the key in the address, because the key is a query parameter of the Bible Brain API | Low | Accepted: the upstream address is set only by the administrator and the upstream is trusted. Keep `api_base` at the default | Section 4.2 and [security notes](security-and-privacy.md) |
| A-03 | The standalone proxy does not block `cache/` and `config.php` on servers other than Apache | Medium if ignored | Accepted and documented: the [operations guide](../operations.md#3-secure-the-installation) says to deny both on nginx | `test_cache_directory_and_config_are_not_downloadable` checks the shipped files |

## 8. Result of the full run

`python scripts/test_all.py` on 2026-12-21: 11 check steps, 0 failed. Tests by area:

| Area | Folder | Tests |
|---|---|---|
| Downloader (unit, command line, branches, robustness) | `tests/downloader` | 46 |
| Proxy (integration, robustness, fault injection, PHP compatibility) | `tests/php` | 33 |
| Browser (widgets, demo site, accessibility, XSS, resilience, budgets) | `tests/js` | 53 |
| Documentation (links, anchors, test names, dashes, OpenAPI) | `tests/docs` | 8 |
| **Total** | | **140** |

## 9. Residual risks and recommendations

| Priority | Recommendation |
|---|---|
| High | Install and run the WordPress, Drupal and Joomla packages on test sites and record MT-01 to MT-03 |
| High | Run a read-only check against the live Bible Brain API with a project key, to confirm the answer shapes (a nightly job is suggested) |
| High | Ask a second person for an independent code and security review |
| Medium | Add PHP statement coverage in CI (PCOV) and a Firefox and WebKit run in Playwright |
| Medium | Add axe-core to the browser tests and run a screen-reader session in at least one language (Hindi or Malayalam) |
| Medium | Run an OWASP ZAP baseline scan against the demo site and the standalone proxy |
| Medium | Load test the standalone proxy (for example 50 visitors a second) and record the numbers |
| Low | Refactor `ZipJob._crawl_text` into smaller functions |
| Low | Native-speaker review of the interface translations |

## 10. How to reproduce

```text
python scripts/test_all.py                              # everything (needs Playwright, PHP)
python -m unittest discover -s tests/downloader -v      # downloader
python -m unittest discover -s tests/php -v             # proxy
python -m unittest discover -s tests/js -v              # browser
python -m unittest discover -s tests/docs -v            # documents
```
