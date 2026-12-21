# Operations guide

| | |
|---|---|
| Document type | How-to guide (administration) |
| Audience | Site administrators and hosting partners who run the toolkit in production |
| Applies to | Version 1.1.x |
| Last reviewed | 2026-12-21 |

This guide covers running the toolkit after the first install: where the settings are, how to keep it safe and fast, and what to do
when something goes wrong. For the first install, start with [Getting started](getting-started.md).

## 1. What runs where

| Platform | Settings are stored in | Proxy address | Cache |
|---|---|---|---|
| WordPress | Option `bbplay_settings` (Settings > Bible Brain Players) | `/wp-json/bible-brain-players/v1/<endpoint>` | Transients (WordPress cache) |
| Drupal | Configuration `bible_brain.settings` | `/bible-brain/api/<endpoint>` | Drupal cache bin |
| Joomla | Plugin parameters | `/index.php?bbapi=<endpoint>` | Files in the Joomla cache folder |
| Standalone | `config.php` or environment variables | `bbp-proxy.php?ep=<endpoint>` | Files in `cache/` |

See the [API reference](api/proxy-api.md) for the endpoints.

## 2. Settings that matter in production

| Setting | Recommended | Why |
|---|---|---|
| API key | Your own, kept out of version control | The key is yours and uses your quota |
| Cache hours | 12 (default); raise to 24 to 72 for a busy site | Fewer upstream calls, same content |
| Allowed origins (standalone) | Your own sites, comma separated | The default `*` lets any site use your quota |
| Allowed countries | Only the countries you serve, if you want to limit the catalog | Smaller lists, fewer calls |
| Rate limit | 300 per 5 minutes per visitor (default) | Raise it if many visitors share one address |
| Debug | Off | Debug shows technical messages to visitors |

Standalone settings and their environment variables are listed in the [option reference](reference.md#standalone-proxy-settings-configphp).

## 3. Secure the installation

1. Serve the site over HTTPS.
2. Keep the key in `config.php` outside the web root (or in the environment), not in a page and not in Git.
3. Block web access to `cache/` and `config.php`. The package ships `.htaccess` files for Apache. For nginx, deny both locations
   in the server block.
4. Set `allowed_origins` to your own sites.
5. Keep the CMS, PHP and this toolkit up to date. Subscribe to the repository's releases.
6. Check [SECURITY.md](../SECURITY.md) for how to report a problem.

## 4. Update

1. Read the [changelog](../CHANGELOG.md) for the new version, especially "Changed".
2. Back up your settings (see section 6).
3. Install the new ZIP over the old one (WordPress: Plugins > Add New > Upload, or replace the folder; Drupal and Joomla: use their
   update tools; standalone: replace the files but keep `config.php`).
4. Clear the cache (section 5) and open a page with a player. Settings are kept within a major version.
5. If something breaks, reinstall the previous ZIP (see [rollback](process/release-process.md#rollback)).

## 5. Clear the cache

| Platform | How |
|---|---|
| WordPress | Settings > Bible Brain Players > "Clear cache" |
| Drupal | Performance page "Clear all caches", or `drush cr` |
| Joomla | System > Clear Cache |
| Standalone | Delete the files named `bbc_*.json` in `cache/`, or call `bbp-proxy.php?ep=flush&token=YOUR_TOKEN` when you set `flush_token` in `config.php` |

Clear the cache after changing the key to a different account, or when Bible Brain has published new content that you need at once.

## 6. Back up and restore

Back up only what is yours: the settings and the key. Content is cached and can be rebuilt.

- WordPress: export the `bbplay_settings` option with your usual database backup.
- Drupal: `drush config:export` (the key is in `bible_brain.settings`; protect the export).
- Joomla: back up the plugin parameters with the database.
- Standalone: copy `config.php`.

## 7. Monitor

| Check | How | Expected |
|---|---|---|
| Is the standalone proxy alive? | `bbp-proxy.php?ep=status` | `{"ok":true,"key_set":true,...}` |
| Do the catalog calls work? | `...ep=countries` | A list of countries |
| Are visitors being limited? | Look for HTTP 429 in the web server log | Rare |
| Is the quota healthy? | The usage page of your Bible Brain account | Well below the limit |

Add the status address to your uptime monitor. The toolkit writes no log files of its own.

## 8. Rotate or revoke the key

1. Request a new key at [Request a free API key](https://4.dbt.io/api_key/request).
2. Save it in the settings (or `config.php`).
3. Clear the cache and test a player.
4. Revoke the old key with Bible Brain if it may have been exposed.

## 9. Uninstall

- WordPress: deactivate and delete the plugin. The settings and cached answers are removed.
- Drupal and Joomla: uninstall the module or plugin through the admin screens.
- Standalone: delete the files. No data remains elsewhere.

## 10. Troubleshooting

See [Troubleshooting](troubleshooting.md). When you report a problem, include the page address, the version of the toolkit and your CMS,
and the message the player shows. Never include your key.

## 11. Responsibilities

You are responsible for following the license of every Bible version you publish and for keeping the copyright line visible. The
toolkit is an unofficial community project; Faith Comes By Hearing does not support it, so ask in this project's issue tracker, and
contact Bible Brain only about your key and content licenses.
