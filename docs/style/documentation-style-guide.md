# Documentation style guide

| | |
|---|---|
| Document type | Style guide and information architecture rules |
| Audience | Anyone who writes or edits documentation, interface text or code comments |
| Builds on | The [Google developer documentation style guide](https://developers.google.com/style), the [Microsoft Writing Style Guide](https://learn.microsoft.com/style-guide/welcome/), the [Write the Docs](https://www.writethedocs.org/guide/) guide, the [Diataxis](https://diataxis.fr/) framework and [plain language](https://www.plainlanguage.gov/) practice. Where this page is silent, follow those. |
| Last reviewed | 2026-12-21 |

## 1. Who we write for

| Reader | What they want | Where they start |
|---|---|---|
| Ministry web editor | Put a player on a page without code | [Getting started](../getting-started.md) |
| Site administrator | Install, configure, update, keep safe | [Operations guide](../operations.md) |
| Developer or integrator | Interfaces, options, how things work | [API reference](../api/proxy-api.md), [architecture](../specs/architecture-description.md) |
| Contributor | Change the code and docs correctly | [Contributing](../../CONTRIBUTING.md), [code conventions](../contributing/code-conventions.md) |
| Reviewer or partner | Judge quality, safety and fit | [Requirements](../specs/requirements.md), [security](../specs/security-and-privacy.md), [test plan](../specs/test-plan.md) |

Many readers work on slow connections, translate pages with a tool, or read English as an additional language. Write so that both a
person and a translation tool can follow it.

## 2. Page types (Diataxis)

Every page has one job. Do not mix jobs on one page.

| Type | Job | Written as | Example |
|---|---|---|---|
| Tutorial | Teach by doing, for a beginner | Numbered lessons with a guaranteed result | A first player on a test page |
| How-to guide | Solve one real task | Steps for a goal, no theory | [Website hosting](../website-hosting.md) |
| Reference | Describe facts exactly | Tables, lists, consistent structure | [Option reference](../reference.md), [API reference](../api/proxy-api.md) |
| Explanation | Give understanding and reasons | Prose, diagrams, alternatives | [Architecture](../architecture.md), [ADRs](../adr/README.md) |

Specifications (requirements, architecture description, test plan) are reference and explanation written to a fixed structure.
Templates are in [docs/templates](../templates/).

## 3. Structure of every page

1. A first-level heading in sentence case, one per page.
2. For specifications and reference pages, a small table with document type, audience, version it applies to and the date last
   reviewed.
3. A one or two sentence summary that says what the page is for.
4. Headings in sentence case, never skipping a level, never longer than eight words.
5. Short sections. If a section needs scrolling, split the page or add a table.
6. A "Related" list at the end for pages that belong together.

## 4. Language rules

- **Plain and direct.** Short sentences. One idea each. Prefer everyday words (use, not utilize).
- **Active voice and present tense.** "The proxy adds the key", not "the key is added by the proxy".
- **Address the reader as "you"** in guides. Use "we" only for the project team, and rarely.
- **Imperatives for steps.** "Open Settings." One action per step. Say what the reader should see after the step.
- **Say the same thing the same way.** Use one name for each thing (see the [glossary](glossary.md)). Do not use "version" for the
  software release and the Bible version in the same page without saying which.
- **Be honest about limits.** Say what has not been tested. Do not use "simple", "just", "easily" or "obviously".
- **Respectful and inclusive.** Avoid idioms and jokes that do not translate. Avoid gendered or ableist terms. Use "allow list",
  not "whitelist".
- **Scripture and ministry context.** Refer to people as listeners, viewers, readers, visitors. Name the oral and mobile-first
  context where it matters. Do not make claims about spiritual outcomes.
- **Unofficial notice.** Pages that describe the project or name its developer say that it is an unofficial community project and
  is not published or supported by Faith Comes By Hearing. The About text is identical on every page that shows it.

## 5. Typography and formatting

- **Dashes.** Do not use long dashes (em or en dashes). Use a short hyphen with a space on each side (` - `) to separate parts of a
  sentence. Compound words keep a plain hyphen (one-liner, right-to-left).
- Sentence case for headings and table headers. Capitalize product names as their owners do (Bible Brain, WordPress, Drupal, Joomla).
- Code, file names, commands, option names and values: `code font`. Never use code font for emphasis.
- User interface labels: bold and exact, with the menu path as `Settings > Bible Brain Players`.
- Lists: bullets when order does not matter, numbers when it does. Keep list items parallel.
- Tables for comparing or looking up. Not for layout. Every table has a header row.
- Code blocks have a language tag. Show the smallest working example. Examples use `example.org`, test keys written as
  `YOUR_API_KEY`, and never real keys.
- Dates in `YYYY-MM-DD`. Version numbers as `1.1.0`.
- Line length in source Markdown: wrap at about 130 characters so diffs stay readable.

## 6. Links

- Link text says where the link goes ("see the [API reference](../api/proxy-api.md)"), never "click here".
- Use relative links inside the repository. Every relative link must resolve; `tests/docs/test_docs.py` checks it.
- External links open the official source, not a copy. Check them when the page is reviewed.

## 7. Images and diagrams

- Every image has alt text that says what it shows and why it matters.
- Diagrams are text (Mermaid) so they can be reviewed and translated. Do not put essential information only in a picture.
- Screenshots use sample or mock data, never real keys, people or private sites. They are regenerated by
  `tests/js/screenshots.py`.

## 8. Accessibility of documentation

- Meaningful headings in order, descriptive link text, alt text, tables with headers.
- Do not rely on color alone. Keep contrast high in any figure.
- Keep pages short enough to load on slow connections.

## 9. Translation and localization

Interface text lives in `shared/i18n/*.json`. Keep labels short, avoid sentence building by joining pieces, and expect longer words in
Indic scripts and right-to-left layouts. Translations are drafts until a native speaker has reviewed them; say so. See
[Localization](../localization.md).

## 10. Code comments and docstrings

Comments follow the [code conventions](../contributing/code-conventions.md). In short: one plain line above every function, class and
method saying what it does and why it exists; longer comments explain a decision, not the obvious.

## 11. Review checklist

Before merging a documentation change, check:

- [ ] The page has one job and the right type.
- [ ] Facts match the code and the tests (run `python scripts/test_all.py`).
- [ ] Terms match the glossary.
- [ ] No long dashes. Sentence case headings.
- [ ] Links resolve. Images have alt text.
- [ ] Gaps and untested claims are stated.
- [ ] No keys, personal data or copyrighted Scripture text.
- [ ] The changelog mentions user-visible changes.

## 12. Ownership and updates

Documentation lives with the code and changes in the same pull request. Each reference and specification page has a "last reviewed"
date; reviewers update it when they confirm the page is correct. Out-of-date pages are bugs and are reported like bugs.
