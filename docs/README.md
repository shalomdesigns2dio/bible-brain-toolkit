# Documentation hub

| | |
|---|---|
| Document type | Index |
| Audience | Everyone: site owners, administrators, developers, translators, reviewers |
| Applies to | Version 1.1.x |
| Last reviewed | 2026-12-21 |

Welcome. The Bible Brain Toolkit helps ministries put audio Bibles, video Bibles and readable text on their own websites, so that
people in oral communities can listen first and read when they are ready. This page helps you find the right document quickly.

## Start here

| I want to... | Read |
|---|---|
| Understand what the toolkit is | [README](../README.md) |
| Install a player in five minutes | [Getting started](getting-started.md) |
| Look up every option | [Reference](reference.md) |
| Fix a problem | [Troubleshooting](troubleshooting.md) |
| Run it in production | [Operations guide](operations.md) |
| Host the demo website | [Website hosting](website-hosting.md) |
| Translate the interface | [Localization](localization.md) |
| Measure use | [Analytics](analytics.md) |

## The four documentation layers

| Layer | Documents |
|---|---|
| 1. Formal standards | [Requirements](specs/requirements.md), [Architecture description](specs/architecture-description.md), [Test plan](specs/test-plan.md), [Test report](specs/test-report.md), [Security and privacy](specs/security-and-privacy.md), [Release process](process/release-process.md), [Standards map](standards/standards-map.md) |
| 2. API and technical specifications | [OpenAPI 3.1](api/openapi.yaml), [Proxy API](api/proxy-api.md), [JavaScript API](api/javascript-api.md) |
| 3. Information architecture and style | This hub, [Style guide](style/documentation-style-guide.md), [Glossary](style/glossary.md), [Templates](templates) |
| 4. Code-level practice | [Code reference](api/code-reference.md), [Code conventions](contributing/code-conventions.md), [Decision records](adr/README.md) |

## Documents by type (Diataxis)

| Type | Purpose | Documents |
|---|---|---|
| Tutorial | Learn by doing | [Getting started](getting-started.md) |
| How-to guide | Reach a goal | [Operations](operations.md), [Website hosting](website-hosting.md), [Localization](localization.md), [Submission kit](submission/README.md), [Release process](process/release-process.md) |
| Reference | Look up facts | [Reference](reference.md), [Proxy API](api/proxy-api.md), [JavaScript API](api/javascript-api.md), [Code reference](api/code-reference.md), [Glossary](style/glossary.md), [Requirements](specs/requirements.md) |
| Explanation | Understand why | [Architecture](architecture.md), [Architecture description](specs/architecture-description.md), [Decision records](adr/README.md), [Security and privacy](specs/security-and-privacy.md), [Roadmap](roadmap.md), [About](about.md) |

## Documents by audience

| Audience | Documents |
|---|---|
| Ministry staff and site owners | Getting started, Reference, Troubleshooting, Analytics |
| Administrators and hosting partners | Operations, Website hosting, Security and privacy |
| Developers and contributors | [Contributing](../CONTRIBUTING.md), Code conventions, Code reference, Architecture description, Decision records, Test plan |
| Reviewers and partners | Requirements, Standards map, Security and privacy, [Notice](../NOTICE.md) |

## Keep the documents true

- Source of truth: facts live in one place and other documents link to it.
- Code reference: regenerate with `python scripts/build_code_reference.py` after changing a comment or a function.
- Checks: `python scripts/test_all.py` runs the documentation checks (links, anchors, test names, dashes, OpenAPI paths).
- Style: see the [style guide](style/documentation-style-guide.md).

## About this project

The Bible Brain Toolkit is developed and hosted by Shalom Design S2dio (SDS). It is an unofficial community project that is not
published or supported by Faith Comes By Hearing. See [README](../README.md#developer-and-ai-assistance) for the developer and
AI-assistance statement.
