# Release process

| | |
|---|---|
| Document type | How-to and policy |
| Style | Configuration and release practice in the spirit of ISO/IEC/IEEE 12207 and IEEE 828, kept lightweight |
| Audience | Maintainers |
| Last reviewed | 2026-12-21 |

## Versioning

The project follows [Semantic Versioning 2.0.0](https://semver.org/). The number lives in the file `VERSION` and
`scripts/check_versions.py` fails when a package disagrees.

| Change | Version part |
|---|---|
| Incompatible change to the [proxy API](../api/proxy-api.md), a shortcode or tag option, or a setting | Major |
| New option, endpoint, language or player feature that keeps old pages working | Minor |
| Bug fix, documentation, comments, translation fix | Patch |

## Changelog

[CHANGELOG.md](../../CHANGELOG.md) follows [Keep a Changelog](https://keepachangelog.com/). Every user-visible change has one line
under Added, Changed, Fixed or Removed. `scripts/release_notes.py` prints the section for the release page.

## Steps

1. Create a branch. Make the change in `shared/` (never the copies), then run `python scripts/sync_shared.py`.
2. Update tests, [requirements](../specs/requirements.md) if behaviour changes, and the changelog.
3. Run `python scripts/test_all.py` and fix failures.
4. Update docs that the change touches. Run `python scripts/build_code_reference.py` when comments changed.
5. Open a pull request. A reviewer checks the checklist in the pull request template.
6. For a release: raise the number in `VERSION`, move changelog entries under the new version and date, run
   `python scripts/check_versions.py`, then tag `vX.Y.Z`. The release workflow builds the ZIP files and publishes the notes.
7. Run the [manual test procedures](../specs/test-plan.md#6-manual-test-procedures) that apply and record the result.
8. Update the demo website (see [website hosting](../website-hosting.md)) and the listings in
   [docs/submission](../submission/README.md) when they apply.

## Build outputs

| Command | Output |
|---|---|
| `python scripts/build.py` | Installable ZIP files in `dist/` (WordPress, Drupal, Joomla, HTML5 embed, downloader) |
| `python scripts/build_website.py` | Upload-ready demo website and ZIP in `dist/` |
| `python scripts/make_wporg_package.py` | WordPress.org submission package |
| `python scripts/build_code_reference.py` | `docs/api/code-reference.md` |

`dist/` is generated and not committed.

## Rollback

Releases are tags, so a bad release is replaced by a new patch release. Site owners can reinstall the previous ZIP; settings are
kept because option names do not change within a major version.
