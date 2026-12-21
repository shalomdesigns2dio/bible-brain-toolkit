# Glossary

| | |
|---|---|
| Document type | Reference |
| Audience | Everyone. Terms are used the same way in all pages. |
| Reference | Vocabulary practice follows the idea of ISO/IEC/IEEE 24765 (a shared vocabulary), limited to this project. |

| Term | Meaning |
|---|---|
| Audio Bible | Spoken recordings of Scripture, by chapter. The first choice for oral communities in this project. |
| Asset | An identifier for the content store that holds a fileset on Bible Brain, for example `dbp-prod` (text and audio) or `dbp-vid` (video). |
| Bible Brain | The Scripture content service of Faith Comes By Hearing. The toolkit uses its API (version 4) to get text, audio and video. |
| Bible version | One translation of the Bible in one language, for example HINDOV. Called "version" in the player. |
| Canon | The list of books in order. The toolkit has a built-in 66-book list used as a fallback. |
| Catalog | The list of languages, versions and filesets available for a country and media type. |
| DBP | Digital Bible Platform, the name of the API behind Bible Brain. |
| Deep link | A web address that opens a player on a given passage. |
| Digital Scripture Engagement | Helping people meet Scripture and respond through digital channels. This project supplies players, not the engagement itself. |
| Edition | One recording or text of a version, for example the audio drama New Testament. Technically a fileset. |
| Fileset | A set of files for one edition of one version, with an id such as HINDOVN2DA, a type (text, audio, video) and a size. |
| HLS | HTTP Live Streaming, a video format ending in `.m3u8`. Played natively by Safari and through hls.js elsewhere. |
| hls.js | An open-source library (Apache-2.0) that plays HLS in browsers that lack native support. |
| Media type | `text`, `audio` or `video`. |
| Oral community | A community that mainly receives and shares information by speaking and listening. The toolkit puts audio and video first for them. |
| Player | The visitor-facing component: reader, audio player or video player. |
| Proxy | The server part that holds the API key, checks requests, calls Bible Brain, reshapes the answer and caches it. |
| Rate limit | A cap on how many requests one visitor can make in a time window. Default 300 per 5 minutes. |
| Reader | The text player with chapter picker, text size and optional listen-along audio. |
| Reflection prompts | Questions that invite the listener to tell the passage back and respond. |
| SDS | Shalom Design S2dio, the developer and host of this project. |
| Shared source | The folder `shared/`, the only place to edit the player, proxy core, generator and translations. |
| Signed link | A temporary media address from Bible Brain that stops working after a time. |
| Size code | `C` complete Bible, `NT` New Testament, `OT` Old Testament, `NTP`/`OTP` partial testaments, `P` selected portions, `S` stories. |
| Timestamps | Start times of each verse in an audio chapter, used to highlight verses while audio plays. |
| USFM id | The three-character book code, for example `JHN` for John. |
| Wrapper | The platform-specific package (WordPress, Drupal, Joomla, HTML5) around the shared player and proxy core. |
