"""Robustness and security tests for the Bible Brain Downloader logic (no window needed).

Techniques: property-style checks with a fixed seed, error guessing (hostile file names, malformed API shapes),
fault injection (HTTP 500 then success, closed port) and information-leak checks. See docs/specs/test-plan.md.
"""
import io, json, os, random, shutil, sys, tempfile, threading, unittest, urllib.error, zipfile
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from unittest import mock

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, "tests"))
sys.path.insert(0, os.path.join(ROOT, "packages", "downloader"))
import main as dl  # noqa: E402

KEY = "SECRET-KEY-123"


class Flaky(BaseHTTPRequestHandler):
    """Answers 500 a set number of times, then a valid JSON body; counts the calls."""
    fail_first = 0
    status_always = None
    calls = 0

    def log_message(self, *a):
        pass

    def do_GET(self):
        Flaky.calls += 1
        code = Flaky.status_always or (500 if Flaky.calls <= Flaky.fail_first else 200)
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        self.wfile.write(json.dumps({"data": [], "error": {"message": "nope"}} if code != 200 else {"data": [], "meta": {"pagination": {"total_pages": 1}}}).encode())


class SafeNameProperties(unittest.TestCase):
    def test_safe_name_is_always_a_safe_file_name(self):
        """For 2000 random strings: non-empty, only [A-Za-z0-9._-], never starts or ends with a dot, never a path."""
        rnd = random.Random(29119)
        alphabet = "abcXYZ019 ._-/\\:*?\"<>|\x00\x1f\u00e9\u0d2e\u0939%;&'"
        for _ in range(2000):
            s = "".join(rnd.choice(alphabet) for _ in range(rnd.randint(0, 40)))
            out = dl.safe_name(s)
            self.assertRegex(out, r"^[A-Za-z0-9_-][A-Za-z0-9._-]*[A-Za-z0-9_-]$|^[A-Za-z0-9_-]$", repr(s) + " -> " + out)
            self.assertNotIn("/", out)
            self.assertNotIn("\\", out)

    def test_strip_tags_handles_odd_input(self):
        """None, empty, unclosed and nested tags never raise."""
        for s in (None, "", "<", "a<b", "<<b>>x", "<a href='x>y</a>", "x" * 100000):
            self.assertIsInstance(dl.strip_tags(s), str)


class MalformedApiShapes(unittest.TestCase):
    def test_collect_and_extract_survive_garbage(self):
        """Wrong types and nesting from the API never crash the shape helpers."""
        garbage = [None, 1, "x", [], {}, [None], {"a": None}, {"data": "str"}, [[[]]], {"data": [{"filesets": None}]}, {"data": [1, 2]}, [{"id": 5}], {"filesets": {"dbp-prod": "x"}}]
        for g in garbage:
            for fn in (dl.collect_filesets, dl.extract_files, dl.group_languages):
                try:
                    fn(g if fn is not dl.group_languages else (g if isinstance(g, list) else [g]))
                except (TypeError, AttributeError, KeyError) as e:
                    self.fail("%s(%r) raised %r" % (fn.__name__, g, e))


class HostileFileNames(unittest.TestCase):
    def test_zip_entries_cannot_escape_the_folder(self):
        """File names taken from URLs with traversal, backslashes, drive letters or control characters stay inside fileset/."""
        urls = ["http://h/a/..", "http://h/a/.", "http://h/a/..%2f..%2fevil.mp3", "http://h/a/..\\..\\evil.mp3", "http://h/a/C:\\win\\x.mp3",
                "http://h/a/na%00me.mp3", "http://h/a/", "http://h/a/ok.mp3", "http://h/b/ok.mp3"]
        job = dl.ZipJob(None, tempfile.gettempdir(), lambda f, m: None, threading.Event())
        buf = io.BytesIO()
        with mock.patch.object(job, "_fetch", return_value=b"x"):
            with zipfile.ZipFile(buf, "w") as zf:
                job._download_files(zf, "HINDOVN2DA", urls)
        with zipfile.ZipFile(buf) as zf:
            names = zf.namelist()
        self.assertEqual(len(names), len(urls))
        self.assertEqual(len(set(names)), len(names), "duplicate names would overwrite each other")
        for n in names:
            self.assertTrue(n.startswith("HINDOVN2DA/"), n)
            rest = n[len("HINDOVN2DA/"):]
            for bad in ("/", "\\", ":", "\x00"):
                self.assertNotIn(bad, rest, n)
            self.assertNotEqual(rest.strip("."), "", n)

    def test_fileset_id_is_validated_before_any_network_or_disk_use(self):
        """Traversal and odd IDs are rejected before a file or request is made."""
        out = tempfile.mkdtemp()
        try:
            job = dl.ZipJob(None, out, lambda f, m: None, threading.Event())
            for bad in ("../x", "a/b", "ab", "A" * 41, "x y z", "id;rm", "", "id\n"):
                with self.assertRaises(dl.ApiError, msg=repr(bad)):
                    job.run(bad)
            self.assertEqual(os.listdir(out), [])
        finally:
            shutil.rmtree(out, ignore_errors=True)


class NetworkFaults(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.srv = ThreadingHTTPServer(("127.0.0.1", 0), Flaky)
        cls.base = "http://127.0.0.1:%d" % cls.srv.server_address[1]
        threading.Thread(target=cls.srv.serve_forever, daemon=True).start()

    @classmethod
    def tearDownClass(cls):
        cls.srv.shutdown()
        cls.srv.server_close()

    def setUp(self):
        Flaky.calls, Flaky.fail_first, Flaky.status_always = 0, 0, None
        p = mock.patch("time.sleep", lambda s: None)
        p.start()
        self.addCleanup(p.stop)

    def test_temporary_server_error_is_retried_then_succeeds(self):
        """HTTP 500 twice, then 200: the call succeeds on the third attempt."""
        Flaky.fail_first = 2
        self.assertIn("data", dl.BBApi(KEY, self.base).get("/x"))
        self.assertEqual(Flaky.calls, 3)

    def test_persistent_server_error_stops_after_three_attempts(self):
        """HTTP 500 always: exactly three tries, then a clear ApiError."""
        Flaky.status_always = 500
        with self.assertRaises(dl.ApiError):
            dl.BBApi(KEY, self.base).get("/x")
        self.assertEqual(Flaky.calls, 3)

    def test_client_errors_are_not_retried(self):
        """401, 403, 404 and 422 fail at once (one call)."""
        for code in (400, 401, 403, 404, 422):
            Flaky.calls, Flaky.status_always = 0, code
            with self.assertRaises(dl.ApiError) as cm:
                dl.BBApi(KEY, self.base).get("/x")
            self.assertEqual((Flaky.calls, cm.exception.code), (1, code))

    def test_closed_port_error_does_not_reveal_the_key(self):
        """A connection failure gives a readable message that never contains the API key."""
        with self.assertRaises(dl.ApiError) as cm:
            dl.BBApi(KEY, "http://127.0.0.1:1").get("/x")
        self.assertNotIn(KEY, str(cm.exception))
        self.assertIn("Network problem", str(cm.exception))

    def test_cancel_is_honoured_between_files(self):
        """Pressing Cancel stops the job at the next file and raises Cancelled."""
        ev = threading.Event()
        job = dl.ZipJob(None, tempfile.gettempdir(), lambda f, m: ev.set() if m.startswith("Downloading") else None, ev)
        with mock.patch.object(job, "_fetch", return_value=b"x"):
            with zipfile.ZipFile(io.BytesIO(), "w") as zf:
                with self.assertRaises(dl.Cancelled):
                    job._download_files(zf, "HINDOVN2DA", ["http://h/a.mp3", "http://h/b.mp3", "http://h/c.mp3"])


class CommandLine(unittest.TestCase):
    def run_cli(self, *args):
        import subprocess
        r = subprocess.run([sys.executable, os.path.join(ROOT, "packages", "downloader", "main.py")] + list(args), capture_output=True, text=True, timeout=60,
                           env=dict(os.environ, BIBLE_BRAIN_KEY=""))
        return r.returncode, r.stdout + r.stderr

    def test_unknown_option_and_missing_values_fail_cleanly(self):
        """Bad arguments give a non-zero exit and a usage message, never a Python traceback."""
        for args in (["--nope"], ["--fileset"], ["--list-filesets"], ["--fileset", "../x", "--key", "k"]):
            code, out = self.run_cli(*args)
            self.assertNotEqual(code, 0, args)
            self.assertNotIn("Traceback", out, args)


if __name__ == "__main__":
    unittest.main()
