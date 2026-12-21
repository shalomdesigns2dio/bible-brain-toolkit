# Standards map

| | |
|---|---|
| Document type | Reference (conformance and traceability) |
| Audience | Reviewers, partners and auditors who ask how the documentation relates to recognised standards |
| Applies to | Version 1.1.x |
| Last reviewed | 2026-12-21 |

## 1. Honest scope

This project follows the practices of the standards below. It is **aligned with** them, and it is **not certified** or audited against
them. The toolkit is a community project of Shalom Design S2dio (SDS); the standards are used as a checklist for quality, not as a
claim of compliance. Where a standard asks for something this project does not do, the gap is stated.

The documentation is organised in four layers. The [documentation hub](../README.md) shows where each layer lives.

| Layer | Purpose | Main documents |
|---|---|---|
| 1. Formal standards | A common vocabulary for requirements, design, test and user documentation | [Requirements](../specs/requirements.md), [Architecture description](../specs/architecture-description.md), [Test plan](../specs/test-plan.md) |
| 2. API and technical specifications | A precise contract for the proxy and the JavaScript player | [OpenAPI](../api/openapi.yaml), [Proxy API](../api/proxy-api.md), [JavaScript API](../api/javascript-api.md) |
| 3. Information architecture and style | Findable, consistent, accessible writing | [Hub](../README.md), [Style guide](../style/documentation-style-guide.md), [Glossary](../style/glossary.md) |
| 4. Code-level practice | Comments, conventions and generated references | [Code reference](../api/code-reference.md), [Code conventions](../contributing/code-conventions.md), [ADRs](../adr/README.md) |

## 2. Layer 1: formal international standards

| Standard | Subject | How this project applies it | Status |
|---|---|---|---|
| ISO/IEC/IEEE 26511 | Managing user documentation | Documentation plan and ownership in the [style guide](../style/documentation-style-guide.md); review rules in [Contributing](../../CONTRIBUTING.md) | Aligned |
| ISO/IEC/IEEE 26512 | Acquirers and suppliers of user documentation | Not applicable: no external supplier writes the documents | Not applicable |
| ISO/IEC/IEEE 26513 | Testing user documentation | Automated link, anchor and test-name checks in `tests/docs/test_docs.py`; manual procedures in the [test plan](../specs/test-plan.md) | Partly automated |
| ISO/IEC/IEEE 26514 | Design and development of user documentation | Task-based [how-to guides](../getting-started.md), [reference](../reference.md), [troubleshooting](../troubleshooting.md), consistent templates | Aligned |
| ISO/IEC/IEEE 26515 | Agile documentation | Documentation is kept in Git with the code and changed in the same pull request ([ADR 0007](../adr/0007-documentation-as-code.md)) | Aligned |
| ISO/IEC/IEEE 26531 | Content management for documentation | Single source files, generated code reference, no copy-and-paste of facts | Aligned |
| ISO/IEC/IEEE 15289 | Information items of the life cycle | Requirements, architecture, test plan, release process and security notes exist as separate items | Aligned |
| ISO/IEC/IEEE 12207 | Software life-cycle processes | [Release process](../process/release-process.md), CI workflows, change log | Partly aligned |
| ISO/IEC/IEEE 29148 | Requirements engineering | Numbered, testable requirements with evidence in the [requirements specification](../specs/requirements.md) | Aligned |
| ISO/IEC/IEEE 42010 | Architecture description | Stakeholders, views and decisions in the [architecture description](../specs/architecture-description.md) | Aligned |
| IEEE 1016 | Software design description | Architecture description plus the generated [code reference](../api/code-reference.md) | Aligned |
| ISO/IEC/IEEE 29119-3 | Test documentation | [Test plan](../specs/test-plan.md) with traceability to automated tests | Partly aligned |
| ISO/IEC 25010 | Product quality model | Quality attributes become the non-functional requirements (NFR) in the requirements specification | Aligned |
| ISO/IEC/IEEE 24765 | Systems and software vocabulary | Terms are defined once in the [glossary](../style/glossary.md) | Aligned |
| IEEE 828 | Configuration management | Git, tags, semantic versions, `check_versions.py` | Partly aligned |
| WCAG 2.1 / 2.2 (W3C) | Accessible web content | Applied to the player and the demo site; documentation uses headings, alternative text and plain tables | Aligned, not audited |

**Known gaps.** No formal configuration audit, no independent review of the documents, no accessibility audit by a third party, and no
certification of any kind. Translations of the interface are drafts that native speakers should review.

## 3. Layer 2: API and technical specifications

| Practice | Where | Check |
|---|---|---|
| OpenAPI 3.1 description of the proxy | [openapi.yaml](../api/openapi.yaml) | `tests/docs/test_docs.py` compares its paths with the endpoints the proxy handles |
| Human-readable endpoint reference with examples and errors | [Proxy API](../api/proxy-api.md) | Reviewed with each release |
| JavaScript attributes, events and methods | [JavaScript API](../api/javascript-api.md) | Reviewed with each release |
| Semantic Versioning | [Release process](../process/release-process.md) | `check_versions.py` |
| Keep a Changelog | [CHANGELOG](../../CHANGELOG.md) | Release checklist |
| Error model | One shape, `{"code","message"}` | PHP proxy tests |

## 4. Layer 3: information architecture and style

| Practice | Where |
|---|---|
| Diataxis (tutorial, how-to, reference, explanation) | Mapped in the [hub](../README.md) |
| Style rules from the Google developer and Microsoft writing guides, and Write the Docs | [Documentation style guide](../style/documentation-style-guide.md) |
| One header block per document (type, audience, version, review date) | Templates in [docs/templates](../templates) |
| Controlled vocabulary | [Glossary](../style/glossary.md) |
| Plain language and respectful, formal tone | Style guide |

## 5. Layer 4: code-level practice

| Practice | Where | Check |
|---|---|---|
| A one-line comment above every function, method and class | All source files | `scripts/build_code_reference.py --check` fails when a documented item is missing or stale |
| Generated code reference | [code-reference.md](../api/code-reference.md) | Regenerated from the comments |
| Naming and layout conventions | [Code conventions](../contributing/code-conventions.md) | Review |
| Architecture Decision Records | [docs/adr](../adr/README.md) | Review |
| Diagrams as code (Mermaid, C4 style) | [Architecture description](../specs/architecture-description.md) | Rendered by GitHub |

## 6. Testing standards map

The product was analysed and tested against four layers of testing practice. Details and results are in the
[test report](../specs/test-report.md). As above, this is alignment, not certification.

| Layer | Standard or practice | How it is applied | Status |
|---|---|---|---|
| 1. Core international standard | ISO/IEC/IEEE 29119-1 and -2 (concepts, processes) | Test plan, levels, execution, completion report | Aligned |
| | ISO/IEC/IEEE 29119-3 (documentation) | [Test plan](../specs/test-plan.md), [test report](../specs/test-report.md), traceability in the [requirements](../specs/requirements.md) | Aligned |
| | ISO/IEC/IEEE 29119-4 (techniques) | Equivalence classes, boundaries, decision tables, error guessing, fuzzing, fault injection, scenarios, coverage | Aligned |
| | ISO/IEC/IEEE 29119-5 (keyword-driven) | Not used | Not applicable |
| 2. Product quality and static review | ISO/IEC 25010 | Quality characteristics rated with evidence in the test report | Aligned, gaps stated |
| | ISO/IEC 20246 (work product reviews) | Technical review done by the author only | Partly aligned: no independent review |
| | Static analysis | ESLint, mypy, AST checks, `php -l`, PHP 7.4 syntax scan | Aligned |
| | WCAG 2.2 AA | Automated checks of the player; no screen-reader audit | Partly aligned |
| 3. Safety-critical industry | ISO 26262, IEC 61508, DO-178C, IEC 62304, EN 50128 | Not applicable: no safety function, no level claimed. Disciplines borrowed in proportion: traceability, coverage measure, robustness and fault-injection tests, light hazard list | Not applicable |
| 4. Practical methodologies | Test pyramid, risk-based testing, shift-left, exploratory testing, mutation sanity checks, OWASP-style security tests | See the test report, section 7 | Aligned |

## 7. How to keep this map true

When a document is added, renamed or retired, update the table row in the same pull request. When you claim a new standard, add
a row with an honest status, and never mark an item "Aligned" without the evidence in the table.
