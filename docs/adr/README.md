# Architecture decision records

| | |
|---|---|
| Document type | Explanation (decision log) |
| Format | One page per decision, in the style of Michael Nygard's decision records |
| Audience | Maintainers and reviewers who ask "why is it like this?" |

These records were written on 2026-12-21 from the project's history, so their dates show when they were recorded, not when the decision was made. New decisions are recorded when they are taken, using [the template](../templates/adr-template.md). A record is never deleted; a later record can supersede it.

| Record | Title | Status |
|---|---|---|
| [0001](0001-single-source-of-truth.md) | Keep one source of truth for the player and proxy core | Accepted |
| [0002](0002-server-side-proxy-for-the-api-key.md) | Call Bible Brain only from a server-side proxy | Accepted |
| [0003](0003-vanilla-javascript.md) | Write the player in plain JavaScript without a framework or build step | Accepted |
| [0004](0004-wordpress-prefixes-and-native-client.md) | Use unique prefixes and WordPress's own HTTP and cache in the plugin | Accepted |
| [0005](0005-static-demo-with-api-shim.md) | Run the demo site on a static host with an in-browser API shim | Accepted |
| [0006](0006-audio-and-video-first.md) | Put audio and video first, then text | Accepted |
| [0007](0007-documentation-as-code.md) | Keep documentation in the repository and generate what can be generated | Accepted |
| [0008](0008-unofficial-status-and-attribution.md) | State the unofficial status and the AI assistance | Accepted |
