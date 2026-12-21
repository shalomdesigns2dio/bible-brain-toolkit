# JavaScript API reference

| | |
|---|---|
| Document type | Reference |
| Audience | Developers who place players on pages by hand, or build a site that swaps players |
| Applies to | Version 1.1.x, file `bible-brain-players.js` (the same file in every package) |

The player is one self-contained script with no dependencies. It finds player elements on the page and turns each into a reader,
an audio player or a video player.

## Include it

```html
<link rel="stylesheet" href="bible-brain-players.css">
<div class="bbp-audio" data-rest="https://example.org/bible/bbp-proxy.php?ep=" data-country="IN" data-language="hin" data-bible="HINDOV"></div>
<script src="bible-brain-players.js"></script>
```

Video in browsers other than Safari needs [hls.js](https://github.com/video-dev/hls.js) on the page. The
WordPress release bundles it; the other packages document how to add it.

## Configuration

A player is configured either with `data-*` attributes (HTML5 embed) or with one `data-bbp` JSON attribute (the CMS wrappers).
Both give the same result. The full list of options is in the [option reference](../reference.md).

| Setting | Attribute | Meaning |
|---|---|---|
| `type` | class `bbp-reader`, `bbp-audio` or `bbp-video`, or `data-type` | Which player |
| `rest` | `data-rest` | Proxy address (required unless set globally with `window.BBP_REST`) |
| `country`, `language`, `bible`, `fileset`, `book`, `chapter` | `data-country` and so on | Starting selection |
| `selector` | `data-selector` | `yes` shows the country, language and version selectors |
| `share`, `reflect`, `listen` | `data-share`, `data-reflect`, `data-listen` | Optional panels |
| `title`, `prompts`, `lang` | `data-title`, `data-prompts` (questions separated by `\|`), `data-lang` | Heading, reflection questions, interface language |
| `theme` | `data-theme` (`auto`, `light`, `dark`) | Colour scheme (read by the stylesheet) |
| accent colour | CSS variable `--bbp-accent` on the element, for example `style="--bbp-accent:#7E0E2A"` | Highlight colour |

## The `window.BBPlayers` object

| Member | Description |
|---|---|
| `boot()` | Find every unmounted player element and mount it. Runs automatically when the page loads. |
| `mount(element)` | Turn one element into a player. Does nothing when it is already mounted. |
| `stopAll()` | Pause every audio and video element the players created. Call it before you remove or replace players, because a removed player's sound would otherwise keep playing. |

## Global hooks (optional)

| Name | Purpose |
|---|---|
| `window.BBP_REST` | Default proxy address for players without `data-rest` |
| `window.BBP_I18N` | Interface labels from the site (they win over the bundled translations) |
| `window.dataLayer` | When present, analytics events are pushed to it |

## Media behaviour

- Only one audio or video element plays at a time. Starting one pauses the others.
- Selections (speed, text size, last version) are remembered in the browser's local storage only.
- Lock-screen and headset controls (previous, next) use the Media Session API where the browser has it.

## Analytics events

Events are pushed to `window.dataLayer` as `{ event: 'bbp_<name>', bbp_player, bbp_country, bbp_bible, bbp_fileset, bbp_book,
bbp_chapter }`. The list of events and examples for Google Tag Manager are in [analytics](../analytics.md). Nothing is sent
anywhere by the player itself.

## Deep links

A shared link has the form `?bbp-<type>[-n]=COUNTRY.BIBLE.FILESET.BOOK.CHAPTER`, where `n` is the number of the second and later
player of the same type on the page. A page opened with such a link starts at that passage.

## Accessibility

Controls are real buttons and selects with labels, touch targets are at least 44 px, focus is visible, right-to-left scripts are
detected from the text, and the reduced-motion preference is respected. See the [test plan](../specs/test-plan.md) for the checks.

## Related

- [Code reference](code-reference.md) - every function with its one-line description
- [Architecture description](../specs/architecture-description.md)
