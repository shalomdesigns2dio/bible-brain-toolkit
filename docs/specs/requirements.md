# Software requirements specification

| | |
|---|---|
| Document type | Specification (requirements) |
| Style | Follows the content and quality criteria of ISO/IEC/IEEE 29148 (requirements engineering), scaled to this project |
| Audience | Maintainers, contributors, reviewers, partner organizations that host or adapt the toolkit |
| Applies to | Version 1.1.x |
| Owner | Shalom Design S2dio (SDS) |
| Last reviewed | 2026-12-21 |

## 1. Purpose and scope

The Bible Brain Toolkit puts Bible audio, video and text from the [Bible Brain](https://4.dbt.io/) service on websites and on a
desktop computer, in the language each visitor chooses. It is built for ministries and organizations that serve **oral and
mobile-first communities**, so listening and watching come first and reading second.

**In scope.** A shared player (reader, audio, video), a server-side proxy, wrappers for WordPress, Drupal, Joomla and plain HTML5,
an embed code generator, a desktop and command line downloader, a demo website and the documentation.

**Out of scope.** Hosting Scripture content (it comes from Bible Brain), managing licenses on behalf of users, user accounts,
payments, and a Bible study or search engine.

**Unofficial status.** This is a community project of Shalom Design S2dio (SDS). It is not published or supported by Faith Comes
By Hearing.

## 2. Stakeholders and users

| Stakeholder | Need |
|---|---|
| Visitor (listener, viewer, reader) | Find Scripture in their own language fast, on a cheap phone, and use it without an account |
| Site owner or ministry web editor | Add a player in minutes without programming; keep the API key safe |
| Developer or integrator | A documented, stable interface and a codebase that is easy to change |
| Translator | Add or correct interface languages without touching code |
| Content owner (Bible Brain and rights holders) | Copyright lines shown, licenses respected, quota protected |
| Maintainer and host (SDS) | Few moving parts, automated checks, clear release process |

## 3. Definitions

See the [glossary](../style/glossary.md). Key terms: *fileset* (one edition of a version, for example the audio New Testament),
*proxy* (the server part that holds the API key), *DBP* (Digital Bible Platform, the API behind Bible Brain).

## 4. Functional requirements

Each requirement has a stable identifier, one testable statement ("shall") and a verification method (Test, Inspection or
Demonstration). The last column names the automated test where one exists. Test names are listed in the [test plan](test-plan.md).

| ID | Requirement | Verify | Evidence |
|---|---|---|---|
| FR-01 | The product shall provide three players: a Bible reader, an audio player and a video player. | Test | `test_reader_shows_text_and_navigates`, `test_audio_player_plays_and_changes_chapter`, `test_video_clip_list` |
| FR-02 | A visitor shall be able to choose country, then language, then version, then edition, and the lists shall follow each other. | Test | `test_reader_selector_cascade` |
| FR-03 | The integrator shall be able to hide the selectors and lock a player to one version. | Test | `test_reader_without_selector_is_locked` |
| FR-04 | The audio player shall offer play and pause, 15 second skips, speed control, previous and next chapter, and optional automatic play of the next chapter. | Test | `test_audio_player_plays_and_changes_chapter` |
| FR-05 | When the version provides verse timings, the reader shall highlight the verse being read aloud. | Test | `test_audio_plays_and_the_reader_highlights_verses` |
| FR-06 | The video player shall list clips, switch between them, and offer automatic play of the next clip. HLS streams shall play through hls.js where the browser has no native support. | Test | `test_video_clip_switching` |
| FR-07 | The reader shall let the visitor change the text size and shall show verse numbers. | Test | `test_font_size_buttons` |
| FR-08 | Only one audio or video element shall play at a time, and replacing a player on a page shall stop its sound. | Test | `test_switching_language_stops_the_audio_and_only_one_plays_at_a_time` |
| FR-09 | Players shall offer share buttons for WhatsApp, Telegram, Facebook and a copy-link button, and a shared link shall open the same passage (deep link). | Test | `test_audio_share_links` |
| FR-10 | Players shall offer optional reflection questions that invite the visitor to tell the passage back and respond. | Test | `test_reflection_prompts_present` |
| FR-11 | Players shall push `bbp_*` events to `window.dataLayer` when the site provides it, and shall send nothing anywhere by themselves. | Test | `test_dataLayer_events` |
| FR-12 | The interface shall be available in English, Hindi, Bengali, Nepali, Sinhala, Urdu and Malayalam, chosen from the page language, and right-to-left scripts shall display right to left. | Test | `test_all_bundled_locales_are_registered`, `test_page_language_switches_labels`, `test_urdu_is_right_to_left` |
| FR-13 | The proxy shall provide the endpoints `countries`, `catalog`, `books`, `text`, `audio`, `timestamps`, `video` and `copyright`, with the JSON shapes of the [API reference](../api/proxy-api.md). | Test | `test_countries_sorted`, `test_catalog_filters_by_media`, `test_text_chapter`, `test_audio_and_timestamps`, `test_video_clips_have_titles_and_books` |
| FR-14 | The proxy shall reject malformed input with status 400 and unknown endpoints with 404, and shall return errors as `{code, message}` JSON. | Test | `test_validation_rejects_bad_input`, `test_unknown_endpoint` |
| FR-15 | The proxy shall cache answers and rate-limit each visitor (300 requests per 5 minutes by default, answer 429 above that). | Test | `test_responses_are_cached` |
| FR-16 | The proxy shall support an allow-list of origins for cross-origin use. | Test | `test_origin_restriction`, `test_open_origin_default` |
| FR-17 | The WordPress plugin shall provide the shortcodes `[bb_reader]`, `[bb_audio]`, `[bb_video]` and a settings page. | Demonstration | Install on WordPress, see [test plan](test-plan.md#6-manual-test-procedures) |
| FR-18 | The Drupal module shall provide a player block, a settings form and a proxy route. | Demonstration | as above |
| FR-19 | The Joomla plugin shall replace `{bbp reader\|audio\|video ...}` tags in content with players and provide a proxy route. | Demonstration | as above |
| FR-20 | The HTML5 embed shall work on any site with PHP through `bbp-proxy.php`, configured by one file or environment variables. | Test | `test_status`, proxy tests |
| FR-21 | The embed code generator shall build a live preview and ready-to-paste code for HTML5, iframe, WordPress, Joomla and Drupal from the visitor's choices. | Test | `test_generator_runs_on_demo_data` |
| FR-22 | The downloader shall list Bible versions by country and language, download a fileset (audio or text) into one ZIP file, support cancel without leaving partial files, never overwrite an existing ZIP, and offer the same through a command line. | Test | `test_audio_download`, `test_text_crawl`, `test_cancel_leaves_no_part_file`, `test_existing_zip_not_overwritten`, `test_download` |
| FR-23 | A demo website shall show every player working on sample data without a server or an API key, and shall let a visitor try their own proxy. | Test | `test_players_load_with_sample_data_and_no_errors`, `test_own_proxy_shows_server_content_then_resets` |
| FR-24 | Every page of the demo website shall show the same About text in its footer. | Test | `test_footer_about_text_is_identical_on_every_page` |

## 5. Non-functional requirements

| ID | Category | Requirement | Verify | Evidence |
|---|---|---|---|---|
| NFR-01 | Security | The API key shall never appear in any response body, header or browser request. | Test | `test_key_never_reaches_the_browser`, `test_fuzzed_parameters_never_break_the_proxy` |
| NFR-02 | Security | Text from the API shall be inserted into pages as text, not as HTML. | Test, Inspection | `test_hostile_server_text_is_never_executed`, code review, [security notes](security-and-privacy.md) |
| NFR-03 | Security | Proxy parameters shall be validated before any upstream call. | Test | `test_validation_rejects_bad_input`, `test_injection_strings_are_neutralised_before_the_upstream_call`, `test_array_and_nested_parameters` |
| NFR-04 | Security | The proxy shall send `X-Content-Type-Options: nosniff` and shall keep upstream error detail out of responses unless debug is on. | Test | `test_security_headers`, `test_wrong_upstream_key_gives_clean_error` |
| NFR-05 | Privacy | The product shall set no cookies and shall not track visitors. Player choices shall be kept only in the browser's local storage. | Inspection | [Security and privacy](security-and-privacy.md) |
| NFR-06 | Privacy | The downloader shall store the API key only when the person ticks "Remember key", in a file readable only by its owner. | Inspection | `main.py`, [SECURITY.md](../../SECURITY.md) |
| NFR-07 | Performance | The player shall have no framework dependency, and demo media shall stay small enough for cheap phones. | Test | `test_demo_media_is_small_enough_for_phones`, `test_download_size_budget` |
| NFR-08 | Accessibility | Interactive controls shall be at least 44 px high, shall be keyboard operable and shall have text labels. Pages shall not scroll sideways at phone width. | Test, Inspection | `test_no_horizontal_scroll_on_phone`, `test_selector_fields_share_the_row`, `test_visible_buttons_and_selects_are_44_px_high`, `test_every_control_has_an_accessible_name`, `test_keyboard_reaches_every_control_with_a_visible_focus_ring`, `test_text_contrast_meets_aa` |
| NFR-09 | Accessibility | Players shall respect the reduced-motion preference. | Test, Inspection | `test_reduced_motion_is_respected`, `bible-brain-players.css` |
| NFR-10 | Compatibility | The product shall run on WordPress 5.8+ (PHP 7.4+), the standalone proxy (PHP 7.4+), Drupal 10.2+ and 11 (PHP 8.1+), Joomla 4.4 and 5 (PHP 8.1+), and the downloader on Python 3.8+ with Tkinter or the command line. | Test | CI matrix, `php -l` on all PHP files, `test_php_74_targets_use_no_php8_only_syntax` |
| NFR-11 | Maintainability | The player, proxy core, generator and translations shall have one source (`shared/`) and the copies shall be checked in CI. | Test | `scripts/sync_shared.py --check` |
| NFR-12 | Maintainability | Every function, class and method shall carry a one-line description, and the code reference shall be generated from them. | Test | `scripts/build_code_reference.py --check` |
| NFR-13 | Legal | The player shall show the Bible Brain credit and the copyright line of the version. All places that name the developer shall also say the project is unofficial and not supported by Faith Comes By Hearing. | Inspection | Footers, plugin headers, [NOTICE.md](../../NOTICE.md) |
| NFR-14 | Legal | The code shall be licensed GPL-2.0-or-later, and bundled libraries shall be compatible (hls.js: Apache-2.0). | Inspection | [LICENSE](../../LICENSE), [NOTICE.md](../../NOTICE.md) |
| NFR-15 | Localisability | Adding a language shall need only a JSON file in `shared/i18n/` and a build step. | Demonstration | [Localization](../localization.md) |
| NFR-16 | Reliability | When the proxy fails, the player shall show a message and not a blank box. | Test | `test_proxy_failure_shows_message_not_a_blank_box`, `test_going_offline_shows_a_message_and_recovers`, `test_upstream_failures_become_clean_errors` |

## 6. Constraints and assumptions

- Content, quotas and license terms are set by Bible Brain and by the owner of each Bible version. Each version has its own
  license. Site owners are responsible for following it.
- The product uses the Bible Brain API version 4 (`https://4.dbt.io/api`). Changes by the provider can require changes here.
- Every site owner needs their own free API key.
- Translations other than English are drafts until reviewed by native speakers.
- The product was tested with a mock of the Bible Brain API and in Chromium. It has not yet been tested by the maintainers on live
  WordPress, Drupal and Joomla sites or against the live Bible Brain API (see the [test plan](test-plan.md#7-known-gaps)).

## 7. Traceability

The table in section 4 and 5 links each requirement to its test. The reverse view (test to requirement) is in the
[test plan](test-plan.md#5-traceability). A requirement without evidence in these tables is a gap and is listed in
[known gaps](test-plan.md#7-known-gaps).

## 8. Change control

Requirements change through a pull request that updates this page, the tests and the [changelog](../../CHANGELOG.md) together.
Identifiers are never reused.
