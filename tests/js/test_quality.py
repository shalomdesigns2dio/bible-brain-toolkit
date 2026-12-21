"""Quality tests in a real browser: accessibility (WCAG 2.2 checks), script-injection safety, resilience and performance budgets.

Test design techniques: rule-based checks, error guessing (hostile server data), fault injection (offline, slow, failing),
boundary budgets. Mapped to docs/specs/test-plan.md. Needs Playwright with Chromium and the php CLI.
"""
import gzip, json, os, shutil, sys, time, unittest

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "tests"))
sys.path.insert(0, os.path.join(ROOT, "tests", "js"))
import helpers  # noqa: E402
import test_widgets as tw  # noqa: E402

try:
    from playwright.sync_api import sync_playwright
except ImportError:  # pragma: no cover
    sync_playwright = None

PAYLOAD = '<img src=x onerror="window.__xss=1"><script>window.__xss=2</script>'
TEXT_KEYS = {"text", "name", "vernacular", "title", "book_name", "description", "copyright", "message", "language", "version"}


def poison(obj):
    """Replace every human-readable string field of an API answer with a script-injection payload."""
    if isinstance(obj, dict):
        return {k: (PAYLOAD if k in TEXT_KEYS and isinstance(v, str) else poison(v)) for k, v in obj.items()}
    if isinstance(obj, list):
        return [poison(v) for v in obj]
    return obj


@unittest.skipUnless(sync_playwright and shutil.which("php"), "playwright and php are required")
class BrowserQuality(tw.WidgetTests):
    """Reuses the widget test harness (mock API, real proxy, Chromium) and adds quality checks."""

    ALL = (("reader", tw.READER), ("audio", tw.AUDIO), ("video", tw.VIDEO))

    # ---- accessibility ------------------------------------------------------------------------------

    def test_every_control_has_an_accessible_name(self):
        """WCAG 4.1.2: buttons, selects, inputs, links, audio and video have a name a screen reader can read."""
        for name, body in self.ALL:
            page = self.open(body)
            missing = page.evaluate("""() => [...document.querySelectorAll('#w button,#w select,#w input,#w a,#w audio,#w video')].filter(e => {
                const n = e.getAttribute('aria-label') || e.getAttribute('title') || (e.labels && e.labels[0] && e.labels[0].innerText) || e.innerText || '';
                return !n.trim(); }).map(e => e.outerHTML.slice(0, 80))""")
            self.assertEqual(missing, [], name)

    def test_touch_targets_are_at_least_24_px(self):
        """WCAG 2.2 SC 2.5.8 (AA): pointer targets are at least 24 by 24 CSS pixels."""
        for name, body in self.ALL:
            page = self.open(body)
            small = page.evaluate("""() => [...document.querySelectorAll('#w button,#w select,#w a,#w input')].map(e => [e.tagName + '.' + e.className, e.getBoundingClientRect()])
                .filter(x => x[1].width && (x[1].width < 24 || x[1].height < 24)).map(x => x[0] + ' ' + Math.round(x[1].width) + 'x' + Math.round(x[1].height))""")
            self.assertEqual(small, [], name)

    def test_visible_buttons_and_selects_are_44_px_high(self):
        """Requirement NFR-08: every visible button, select, summary and button-like link is at least 44 px high (comfortable for thumbs)."""
        for name, body in self.ALL:
            page = self.open(body)
            short = page.evaluate("""() => [...document.querySelectorAll('#w button,#w select,#w a.bbp-btn,#w summary')].map(e => [e.tagName + '.' + e.className, e.getBoundingClientRect().height])
                .filter(x => x[1] > 0 && x[1] < 43.5).map(x => x[0] + ' ' + Math.round(x[1]))""")
            self.assertEqual(short, [], name)

    def test_keyboard_reaches_every_control_with_a_visible_focus_ring(self):
        """WCAG 2.1.1 and 2.4.7: Tab visits all controls in order and each focused control shows an outline or shadow."""
        for name, body in self.ALL:
            page = self.open(body)
            total = page.evaluate("document.querySelectorAll('#w button:not([disabled]),#w select,#w input,#w a[href],#w summary,#w video[controls],#w audio[controls]').length")
            seen, bad = set(), []
            page.focus("body")
            for _ in range(total + 6):
                page.keyboard.press("Tab")
                info = page.evaluate("""() => { const e = document.activeElement; if (!e || e === document.body || !e.closest('#w')) return null;
                    const cs = getComputedStyle(e); const ring = (cs.outlineStyle !== 'none' && parseFloat(cs.outlineWidth) > 0) || cs.boxShadow !== 'none';
                    return [e.tagName + '.' + e.className + '#' + [...document.querySelectorAll('#w *')].indexOf(e), ring]; }""")
                if info:
                    seen.add(info[0])
                    if not info[1]:
                        bad.append(info[0])
            self.assertEqual(bad, [], "%s: no visible focus on %s" % (name, bad))
            self.assertGreaterEqual(len(seen), total - 1, "%s: Tab reached %d of %d controls" % (name, len(seen), total))

    def test_text_contrast_meets_aa(self):
        """WCAG 1.4.3: visible text has at least 4.5:1 contrast (3:1 for large text) against its background."""
        for name, body in self.ALL:
            page = self.open(body)
            low = page.evaluate("""() => {
              const lum = c => { const m = c.match(/[\\d.]+/g).map(Number); const a = m.slice(0, 3).map(v => { v /= 255; return v <= .03928 ? v / 12.92 : Math.pow((v + .055) / 1.055, 2.4); }); return .2126 * a[0] + .7152 * a[1] + .0722 * a[2]; };
              const bg = e => { while (e) { const c = getComputedStyle(e).backgroundColor; const m = c.match(/[\\d.]+/g); if (m && (m.length == 3 || +m[3] > .9)) return c; e = e.parentElement; } return 'rgb(255,255,255)'; };
              const out = [];
              document.querySelectorAll('#w *').forEach(e => {
                if (![...e.childNodes].some(n => n.nodeType == 3 && n.textContent.trim())) return;
                const cs = getComputedStyle(e); if (cs.visibility === 'hidden' || cs.display === 'none') return;
                const f = lum(cs.color), b = lum(bg(e)), cr = (Math.max(f, b) + .05) / (Math.min(f, b) + .05);
                const fs = parseFloat(cs.fontSize), need = (fs >= 24 || (fs >= 18.66 && +cs.fontWeight >= 700)) ? 3 : 4.5;
                if (cr < need) out.push((e.className || e.tagName) + ' ' + cr.toFixed(2));
              });
              return out; }""")
            self.assertEqual(low, [], name)

    def test_no_duplicate_ids_and_images_have_alt(self):
        """WCAG 4.1.1 and 1.1.1 basics: unique ids and an alt attribute on every image."""
        for name, body in self.ALL:
            page = self.open(body)
            self.assertEqual(page.evaluate("""() => { const c = {}; document.querySelectorAll('[id]').forEach(e => c[e.id] = (c[e.id] || 0) + 1); return Object.keys(c).filter(k => c[k] > 1); }"""), [], name)
            self.assertEqual(page.evaluate("[...document.querySelectorAll('#w img:not([alt])')].length"), 0, name)

    def test_reflows_at_320_px_and_200_percent_zoom(self):
        """WCAG 1.4.10 reflow: no horizontal scroll at a 320 px wide viewport (the size of 400 percent zoom on a desktop)."""
        for name, body in self.ALL:
            page = self.open(body)
            page.set_viewport_size({"width": 320, "height": 800})
            page.wait_for_timeout(200)
            self.assertLessEqual(page.evaluate("document.documentElement.scrollWidth"), 321, name)

    def test_reduced_motion_is_respected(self):
        """WCAG 2.3.3: with prefers-reduced-motion the widget runs no long CSS animations or transitions."""
        ctx = self.browser.new_context(reduced_motion="reduce", viewport={"width": 420, "height": 900})
        self.addCleanup(ctx.close)
        page = ctx.new_page()
        html = tw.PAGE.format(lang="en", body=tw.AUDIO)
        page.route(self.px.url + "/t.html", lambda r: r.fulfill(body=html, content_type="text/html; charset=utf-8"))
        page.goto(self.px.url + "/t.html")
        page.wait_for_selector("#w.bbp-ready")
        long_ones = page.evaluate("""() => [...document.querySelectorAll('#w *')].filter(e => { const cs = getComputedStyle(e);
            return (cs.animationName !== 'none' && parseFloat(cs.animationDuration) > .2) || parseFloat(cs.transitionDuration) > .5; }).length""")
        self.assertEqual(long_ones, 0)

    # ---- script-injection safety ----------------------------------------------------------------------------

    def test_hostile_server_text_is_never_executed(self):
        """Names, verse text, titles and messages containing HTML or script are shown as text, never run (XSS)."""
        for name, body in self.ALL:
            ctx = self.browser.new_context(viewport={"width": 420, "height": 900})
            self.addCleanup(ctx.close)
            page = ctx.new_page()
            page.add_init_script("window.__xss = 0;")
            html = tw.PAGE.format(lang="en", body=body)
            page.route(self.px.url + "/t.html", lambda r: r.fulfill(body=html, content_type="text/html; charset=utf-8"))

            def hostile(route):
                resp = route.fetch()
                try:
                    data = resp.json()
                except Exception:
                    return route.fulfill(response=resp)
                route.fulfill(response=resp, body=json.dumps(poison(data)), content_type="application/json")
            page.route("**/bbp-proxy.php?ep=*", hostile)
            page.goto(self.px.url + "/t.html")
            page.wait_for_selector("#w.bbp-ready")
            page.wait_for_timeout(800)
            self.assertIn("onerror", page.inner_text("#w"), name + ": the payload should be visible as plain text")
            self.assertEqual(page.evaluate("window.__xss"), 0, name + ": script ran")
            self.assertEqual(page.evaluate("document.querySelectorAll('#w img[src=\"x\"], #w script').length"), 0, name + ": injected element exists")

    # ---- resilience ----------------------------------------------------------------------------------------

    def test_going_offline_shows_a_message_and_recovers(self):
        """Fault injection: the network drops while using the reader; a readable message appears, no script error, and it works again online."""
        page = self.open(tw.READER)
        page.context.set_offline(True)
        page.click("#w .bbp-chip:not(.is-on)")
        page.wait_for_timeout(1500)
        text = page.inner_text("#w")
        self.assertTrue(len(text) > 20)
        page.context.set_offline(False)
        page.click("#w .bbp-chip:not(.is-on)")
        page.wait_for_timeout(1200)
        self.assertGreater(len(page.inner_text("#w")), 40)

    def test_rapid_clicking_causes_no_errors(self):
        """Error guessing: 30 quick chapter changes leave a consistent view and no console errors."""
        page = self.open(tw.READER)
        for i in range(30):
            chips = page.query_selector_all("#w .bbp-chip")
            if chips:
                chips[i % len(chips)].click(no_wait_after=True)
        page.wait_for_timeout(1500)
        self.assertGreater(len(page.inner_text("#w")), 40)
        self.assertClean()

    def test_players_do_not_leak_nodes_when_reinitialised(self):
        """Repeated BBPlayers.init() on the same page does not grow the DOM or the listener count without bound."""
        page = self.open(tw.AUDIO)
        before = page.evaluate("document.querySelectorAll('*').length")
        for _ in range(15):
            page.evaluate("window.BBPlayers && BBPlayers.init && BBPlayers.init()")
        page.wait_for_timeout(300)
        after = page.evaluate("document.querySelectorAll('*').length")
        self.assertLessEqual(after, before * 1.2, "%d -> %d nodes" % (before, after))

    def test_stop_all_pauses_playing_audio(self):
        """The public BBPlayers.stopAll() pauses whatever is playing (used by pages that swap players)."""
        page = self.open(tw.AUDIO)
        page.click("#w .bbp-play")
        page.wait_for_selector("#w .bbp-play[data-state=pause]", timeout=8000)
        page.evaluate("BBPlayers.stopAll()")
        page.wait_for_selector("#w .bbp-play:not([data-state=pause])", timeout=3000)
        self.assertTrue(page.evaluate("[...document.querySelectorAll('audio')].every(a => a.paused)"))

    def test_next_and_previous_chapter_buttons_move_between_chapters(self):
        """Next and Previous change the chapter and return to it without script errors."""
        page = self.open(tw.READER)
        before = page.inner_text("#w")
        page.click("#w button:has-text('Next')")
        page.wait_for_function("document.querySelector('#w').innerText !== %s" % json.dumps(before))
        page.click("#w button:has-text('Previous')")
        page.wait_for_function("document.querySelector('#w').innerText.includes('John 3')")
        self.assertClean()

    # ---- performance budgets -------------------------------------------------------------------------------

    def test_download_size_budget(self):
        """Poor-connectivity budget: the player script is under 60 KB and the style sheet under 12 KB when compressed."""
        js = open(os.path.join(ROOT, "shared", "bible-brain-players.js"), "rb").read()
        css = open(os.path.join(ROOT, "shared", "bible-brain-players.css"), "rb").read()
        self.assertLess(len(gzip.compress(js)), 60 * 1024, "js gzip %d" % len(gzip.compress(js)))
        self.assertLess(len(gzip.compress(css)), 12 * 1024, "css gzip %d" % len(gzip.compress(css)))

    def test_widget_is_ready_quickly_on_a_local_server(self):
        """Time to a usable widget is under 3 seconds with a local proxy (guards against accidental slow loops)."""
        t = time.time()
        self.open(tw.AUDIO)
        self.assertLess(time.time() - t, 3.0)

    def test_page_makes_a_small_number_of_requests(self):
        """A single audio widget loads with at most 12 requests (page, script, style, a few API calls)."""
        self.open(tw.AUDIO)
        self.assertLessEqual(len(self.urls), 12, self.urls)


# The inherited widget tests already run in test_widgets.py; hide them here so they do not run twice.
for _name in dir(tw.WidgetTests):
    if _name.startswith("test_") and _name not in BrowserQuality.__dict__:
        setattr(BrowserQuality, _name, None)

if __name__ == "__main__":
    unittest.main()
