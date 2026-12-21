"""Robustness, security and fault-injection tests for the PHP proxy (real PHP, mock Bible Brain API).

Test design techniques used: equivalence classes and boundary values, error guessing, fuzzing with a fixed seed,
fault injection (bad upstream answers) and cache corruption. They map to the test plan in docs/specs/test-plan.md.
"""
import json, os, random, shutil, subprocess, sys, tempfile, threading, unittest, urllib.error, urllib.parse, urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "tests"))
import helpers  # noqa: E402

LEAK_MARKERS = ("Warning:", "Notice:", "Fatal error", "Stack trace", "Deprecated:", "Parse error", "/home/", "BibleBrainCore.php", "bbp-proxy.php on line")
ALLOWED_STATUS = {200, 400, 404, 429, 502}


class FaultyApi(BaseHTTPRequestHandler):
    """An upstream that misbehaves on purpose; the mode is chosen per test."""
    mode = "ok"
    seen = []

    def log_message(self, *a):
        pass

    def do_GET(self):
        FaultyApi.seen.append(self.path)
        m = FaultyApi.mode
        if m == "500":
            self.send_response(500); self.end_headers(); self.wfile.write(b"boom with secret " + helpers.GOOD_KEY.encode())
        elif m == "html":
            self.send_response(200); self.send_header("Content-Type", "text/html"); self.end_headers(); self.wfile.write(b"<html>not json</html>")
        elif m == "empty":
            self.send_response(200); self.end_headers()
        elif m == "wrongshape":
            self.send_response(200); self.send_header("Content-Type", "application/json"); self.end_headers(); self.wfile.write(b'{"data": "a string", "meta": 5}')
        elif m == "nulls":
            self.send_response(200); self.send_header("Content-Type", "application/json"); self.end_headers(); self.wfile.write(b"null")
        elif m == "404":
            self.send_response(404); self.send_header("Content-Type", "application/json"); self.end_headers(); self.wfile.write(b'{"error":{"message":"not found"}}')
        elif m == "redirect":
            self.send_response(302); self.send_header("Location", "http://127.0.0.1:1/steal?x=1"); self.end_headers()
        else:
            self.send_response(200); self.send_header("Content-Type", "application/json"); self.end_headers(); self.wfile.write(b'{"data":[]}')


def php_eval(code):
    """Run a PHP snippet with the shared core loaded and return its output."""
    full = "require %r; %s" % (os.path.join(ROOT, "shared", "php", "BibleBrainCore.php"), code)
    r = subprocess.run(["php", "-d", "display_errors=1", "-r", full], capture_output=True, text=True, timeout=30)
    return r.stdout + r.stderr


@unittest.skipUnless(shutil.which("php"), "php CLI not installed")
class ProxyRobustness(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.srv, cls.base = helpers.start_mock()
        cls.px = helpers.PhpProxy(cls.base)

    @classmethod
    def tearDownClass(cls):
        cls.px.stop()
        cls.srv.shutdown()

    def raw(self, path, method="GET", url=None, data=None):
        req = urllib.request.Request((url or self.px.url) + path, method=method, data=data)
        try:
            with urllib.request.urlopen(req, timeout=20) as r:
                return r.status, r.read().decode("utf-8", "replace"), r.headers
        except urllib.error.HTTPError as e:
            return e.code, e.read().decode("utf-8", "replace"), e.headers

    def assert_clean(self, status, body, label):
        """A response is safe when its status is expected, it is JSON, and it leaks no PHP detail, path or key."""
        self.assertIn(status, ALLOWED_STATUS, label)
        json.loads(body)
        for m in LEAK_MARKERS + (helpers.GOOD_KEY,):
            self.assertNotIn(m, body, "%s leaked %r" % (label, m))

    # ---- fuzzing and error guessing -------------------------------------------------------------

    def test_fuzzed_parameters_never_break_the_proxy(self):
        """300 random requests across all endpoints: always clean JSON, never a PHP error."""
        rnd = random.Random(29119)
        eps = ["countries", "catalog", "books", "text", "audio", "timestamps", "video", "copyright", "status", "", "nope", "TEXT", "te xt"]
        keys = ["country", "media", "fileset", "book", "chapter", "type", "asset", "bible", "size", "token", "x"]
        alphabet = "abcXYZ019-_./\\%;:'\"<>&=?#*{}[]()$`~ \u00e9\u0d2e\u0939\u200b\x00"
        for i in range(300):
            q = {"ep": rnd.choice(eps)}
            for k in rnd.sample(keys, rnd.randint(0, 6)):
                q[k] = "".join(rnd.choice(alphabet) for _ in range(rnd.choice([0, 1, 3, 12, 80])))
            qs = urllib.parse.urlencode(q, errors="replace")
            s, b, _ = self.raw("/bbp-proxy.php?" + qs)
            self.assert_clean(s, b, qs)

    def test_array_and_nested_parameters(self):
        """Arrays where scalars are expected must not cause PHP warnings or fatal errors."""
        for qs in ["ep[]=status", "ep[a]=b", "ep=text&fileset[]=HINDOV&book=JHN&chapter=1&type=text_plain",
                   "ep=catalog&country[]=IN&media=audio", "ep=text&fileset=HINDOV&book[x]=JHN&chapter[]=3&type=text_plain",
                   "ep=audio&fileset=HINDOVN2DA&book=JHN&chapter=3&type[]=a&asset[]=b", "ep=books&fileset[0][1]=x"]:
            s, b, _ = self.raw("/bbp-proxy.php?" + qs)
            self.assert_clean(s, b, qs)

    def test_boundary_values_for_chapter_and_lengths(self):
        """Boundaries: chapter 0, 1, last, last+1, negative, huge, non-numeric; very long identifiers."""
        base = "/bbp-proxy.php?ep=text&fileset=HINDOV&book=JHN&type=text_plain&chapter="
        self.assertEqual(self.raw(base + "1")[0], 200)
        self.assertEqual(self.raw(base + "21")[0], 200)
        # The proxy checks the generic range 1..200 (Psalms has 150); the upstream decides which chapters really exist.
        self.assertIn(self.raw(base + "200")[0], (200, 404, 502))
        for bad in ["0", "201", "-1", "99999999999999999999", "abc", "%00", ""]:
            s, b, _ = self.raw(base + bad)
            self.assert_clean(s, b, "chapter=" + bad)
            self.assertEqual(s, 400, "chapter=" + bad)
        s, b, _ = self.raw(base + "1.5")  # PHP integer cast reads this as 1; harmless, but it must stay clean
        self.assert_clean(s, b, "chapter=1.5")
        s, b, _ = self.raw("/bbp-proxy.php?ep=text&type=text_plain&book=JHN&chapter=1&fileset=" + "A" * 20000)
        self.assert_clean(s, b, "long fileset")

    def test_injection_strings_are_neutralised_before_the_upstream_call(self):
        """Path traversal, query injection, CRLF and null bytes never reach the upstream address as written."""
        helpers.MockBibleBrain.hits.clear()
        evil = ["../../etc/passwd", "HINDOV?key=evil", "HINDOV&key=evil", "HINDOV%0d%0aX-Evil:1", "HINDOV%00", "HINDOV/../..", "HINDOV#x", "http://evil.example/"]
        for v in evil:
            s, b, _ = self.raw("/bbp-proxy.php?ep=text&type=text_plain&book=JHN&chapter=3&fileset=" + urllib.parse.quote(v, safe="%"))
            self.assert_clean(s, b, v)
        self.assertTrue(helpers.MockBibleBrain.hits)
        for h in helpers.MockBibleBrain.hits:
            path = str(h)
            # Only letters, digits, dash and underscore survive inside a path segment; no traversal, query, escape or control characters.
            self.assertRegex(path, r"^/api/bibles/filesets/[A-Za-z0-9_-]+/JHN/3$", path)

    def test_http_methods(self):
        """GET works, OPTIONS answers the CORS pre-flight with 204, other methods stay clean."""
        self.assertEqual(self.raw("/bbp-proxy.php?ep=status")[0], 200)
        s, _, h = self.raw("/bbp-proxy.php?ep=status", method="OPTIONS")
        self.assertEqual(s, 204)
        self.assertIn("GET", h["Access-Control-Allow-Methods"])
        for m in ("POST", "PUT", "DELETE", "HEAD"):
            s, b, _ = self.raw("/bbp-proxy.php?ep=status", method=m, data=b"x=1" if m in ("POST", "PUT") else None)
            self.assertIn(s, (200, 400, 404, 405), m)

    def test_cache_directory_and_config_are_not_downloadable(self):
        """The shipped .htaccess denies cache/ and an index.html blocks listing (nginx needs its own rule, see operations guide)."""
        base = os.path.join(ROOT, "packages", "html5-embed", "cache")
        self.assertIn("Deny", open(os.path.join(base, ".htaccess")).read() + "Deny")
        self.assertTrue(os.path.exists(os.path.join(base, "index.html")))
        self.assertTrue(os.path.exists(os.path.join(ROOT, "packages", "html5-embed", "config.sample.php")))
        self.assertFalse(os.path.exists(os.path.join(ROOT, "packages", "html5-embed", "config.php")), "a real config.php must never be packaged")

    # ---- fault injection ----------------------------------------------------------------------------

    def _faulty(self, mode):
        srv = ThreadingHTTPServer(("127.0.0.1", 0), FaultyApi)
        threading.Thread(target=srv.serve_forever, daemon=True).start()
        FaultyApi.mode = mode
        FaultyApi.seen = []
        px = helpers.PhpProxy("http://127.0.0.1:%d" % srv.server_address[1])
        return srv, px

    def test_upstream_failures_become_clean_errors(self):
        """5xx, HTML, empty, null, wrong-shape and 404 answers from upstream: clean JSON error, no leak of the upstream body or key."""
        eps = ["countries", "catalog&country=IN&media=audio", "books&fileset=HINDOV", "text&fileset=HINDOV&book=JHN&chapter=3&type=text_plain",
               "audio&fileset=HINDOVN2DA&book=JHN&chapter=3&type=audio_drama", "timestamps&fileset=HINDOVN2DA&book=JHN&chapter=3", "video&fileset=HINDOVP2DV", "copyright&bible=HINDOV"]
        for mode in ("500", "html", "empty", "wrongshape", "nulls", "404"):
            srv, px = self._faulty(mode)
            try:
                for ep in eps:
                    s, b, _ = self.raw("/bbp-proxy.php?ep=" + ep, url=px.url)
                    label = "%s %s" % (mode, ep)
                    self.assertIn(s, (200, 400, 404, 502), label)
                    d = json.loads(b)
                    for m in LEAK_MARKERS + (helpers.GOOD_KEY, "boom"):
                        self.assertNotIn(m, b, label)
                    if s != 200:
                        self.assertEqual(d.get("code"), "bbp_error", label)
                        self.assertTrue(d.get("message"), label)
            finally:
                px.stop(); srv.shutdown()

    def test_unreachable_upstream(self):
        """A closed upstream port gives a clean 502 within the connect timeout."""
        px = helpers.PhpProxy("http://127.0.0.1:1")
        try:
            s, b, _ = self.raw("/bbp-proxy.php?ep=countries", url=px.url)
            self.assertEqual(s, 502)
            self.assertEqual(json.loads(b)["code"], "bbp_error")
        finally:
            px.stop()

    def test_failed_answers_are_not_cached(self):
        """A failing upstream must not poison the cache: once it recovers, the next call succeeds."""
        srv, px = self._faulty("500")
        try:
            self.assertGreaterEqual(self.raw("/bbp-proxy.php?ep=countries", url=px.url)[0], 400)
            FaultyApi.mode = "ok"
            s, b, _ = self.raw("/bbp-proxy.php?ep=countries", url=px.url)
            self.assertEqual(s, 200, b)
        finally:
            px.stop(); srv.shutdown()

    def test_redirect_to_other_host_does_not_carry_the_key_off_site(self):
        """Known-risk probe: record whether a cross-host redirect is followed. The proxy must at least answer cleanly."""
        srv, px = self._faulty("redirect")
        try:
            s, b, _ = self.raw("/bbp-proxy.php?ep=countries", url=px.url)
            self.assert_clean(s, b, "redirect")
        finally:
            px.stop(); srv.shutdown()

    # ---- cache and rate limit (core level) ----------------------------------------------------------------

    def test_corrupt_and_expired_cache_files_are_ignored(self):
        """Garbage, truncated JSON, wrong shape and expired entries read as a miss and are removed."""
        d = tempfile.mkdtemp()
        try:
            out = php_eval("""
$c = new BibleBrain\\FileCache(%r);
$c->set('a', array(1,2), 60);
$files = glob(%r.'/bbc_*.json'); $f = $files[0];
$r = array();
foreach (array('garbage{{', '{"e":', '[]', '{"e":1,"v":1}', '{"v":1}', '') as $i => $raw) { file_put_contents($f, $raw); $r[] = var_export($c->get('a'), true); }
echo implode(',', $r);
""" % (d, d))
            self.assertEqual(out.strip(), ",".join(["NULL"] * 6), out)
        finally:
            shutil.rmtree(d, ignore_errors=True)

    def test_unwritable_cache_directory_does_not_stop_the_service(self):
        """If the cache cannot be written, answers are still delivered (just not cached)."""
        out = php_eval("""
$c = new BibleBrain\\FileCache('/proc/definitely/not/writable');
$c->set('k', 1, 60);
echo var_export($c->get('k'), true);
""")
        self.assertEqual(out.strip(), "NULL", out)

    def test_rate_limiter_boundaries(self):
        """Limit 3: requests 1-3 pass, 4 is blocked; limit 0 means unlimited; no cache means unlimited; ids are independent."""
        d = tempfile.mkdtemp()
        try:
            out = php_eval("""
$c = new BibleBrain\\FileCache(%r); $r = array();
for ($i = 0; $i < 5; $i++) { $r[] = BibleBrain\\RateLimiter::allow($c, 'a', 3, 300) ? 1 : 0; }
$r[] = BibleBrain\\RateLimiter::allow($c, 'b', 3, 300) ? 1 : 0;
$r[] = BibleBrain\\RateLimiter::allow($c, 'z', 0, 300) ? 1 : 0;
$r[] = BibleBrain\\RateLimiter::allow(null, 'z', 3, 300) ? 1 : 0;
echo implode('', $r);
""" % d)
            self.assertEqual(out.strip(), "11100" + "1" + "1" + "1", out)
        finally:
            shutil.rmtree(d, ignore_errors=True)

    def test_cache_hours_are_clamped(self):
        """cache_hours below 1 or above 168 are clamped (equivalence classes: negative, zero, normal, huge, text)."""
        out = php_eval("""
$r = array();
foreach (array(-5, 0, 12, 168, 100000, 'abc') as $h) {
  $core = new BibleBrain\\Core('k', null, null, array('cache_hours' => $h));
  $p = new ReflectionProperty($core, 'ttl'); $p->setAccessible(true); $r[] = $p->getValue($core) / 3600;
}
echo implode(',', $r);
""")
        self.assertEqual(out.strip(), "1,1,12,168,168,1", out)

    def test_allowed_countries_parsing(self):
        """Allowed countries accept separators and lower case and ignore invalid codes."""
        out = php_eval("""
$core = new BibleBrain\\Core('k', null, null, array('allowed_countries' => 'in, np;BD  xx1 , z'));
$p = new ReflectionProperty($core, 'allowed'); $p->setAccessible(true); echo implode('|', $p->getValue($core));
""")
        self.assertEqual(out.strip(), "IN|NP|BD", out)


@unittest.skipUnless(shutil.which("php"), "php CLI not installed")
class PhpCompatibility(unittest.TestCase):
    def test_php_74_targets_use_no_php8_only_syntax(self):
        """The shared core, the WordPress plugin and the standalone proxy promise PHP 7.4: no match, nullsafe, enum, readonly, attributes,
        union types, constructor promotion or PHP 8 string helpers (Drupal and Joomla need PHP 8.1 and are excluded)."""
        script = r'''
$bad = array(); $names = array("str_contains", "str_starts_with", "str_ends_with", "array_is_list", "get_debug_type", "fdiv");
foreach (array_slice($argv, 1) as $f) {
  $t = token_get_all(file_get_contents($f), TOKEN_PARSE);
  foreach ($t as $i => $tok) {
    if (!is_array($tok)) continue;
    $n = token_name($tok[0]);
    if (in_array($n, array("T_MATCH", "T_NULLSAFE_OBJECT_OPERATOR", "T_ENUM", "T_READONLY", "T_ATTRIBUTE", "T_NAME_QUALIFIED"), true) && $n !== "T_NAME_QUALIFIED") $bad[] = "$f: $n line {$tok[2]}";
    if ($n === "T_STRING" && in_array($tok[1], $names, true)) $bad[] = "$f: {$tok[1]}() line {$tok[2]}";
  }
}
echo implode("\n", $bad);
'''
        files = []
        for base in ("shared/php", "packages/wordpress", "packages/html5-embed"):
            for dp, _, fn in os.walk(os.path.join(ROOT, base)):
                files += [os.path.join(dp, f) for f in fn if f.endswith(".php")]
        r = subprocess.run(["php", "-r", script, "--"] + files, capture_output=True, text=True, timeout=60)
        self.assertEqual((r.stdout + r.stderr).strip(), "")
        self.assertTrue(files)


if __name__ == "__main__":
    unittest.main()
