"""Branch tests for the ZIP job using a scripted fake API (no network). They cover the paths the mock-server tests do not reach:
JSON text output, three chapter-list shapes, missing books, fallback to the 66-book canon, authorisation errors and paged file lists.
Design technique: decision-table testing of the text crawler and the file lister (docs/specs/test-plan.md)."""
import io, os, sys, tempfile, threading, unittest, zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, "packages", "downloader"))
import main as dl  # noqa: E402


class FakeApi:
    """Returns scripted answers by path prefix; a value that is an ApiError is raised."""

    def __init__(self, routes):
        self.routes, self.calls = routes, []

    def get(self, path, params=None, retries=3):
        self.calls.append((path, dict(params or {})))
        for prefix, val in self.routes:
            if path.startswith(prefix):
                v = val(path, params) if callable(val) else val
                if isinstance(v, Exception):
                    raise v
                return v
        raise dl.ApiError("not found", 404)


def verses(*texts):
    return {"data": [{"verse_start": i + 1, "verse_text": t} for i, t in enumerate(texts)]}


class Crawler(unittest.TestCase):
    def crawl(self, api, ftype="text_plain"):
        job = dl.ZipJob(api, tempfile.gettempdir(), lambda f, m: None, threading.Event())
        buf = io.BytesIO()
        with zipfile.ZipFile(buf, "w") as zf:
            n = job._crawl_text(zf, "TESTV", ftype)
        with zipfile.ZipFile(buf) as zf:
            return n, {i: zf.read(i).decode("utf-8") for i in zf.namelist()}

    def test_three_chapter_list_shapes(self):
        """Chapters as an integer count, as a list of numbers and as a list of objects all work."""
        books = {"data": [{"book_id": "jhn", "chapters": 2}, {"book_id": "mrk", "chapters": [1, 3]}, {"book_id": "luk", "chapters": [{"chapter": 2}]}]}
        api = FakeApi([("/bibles/filesets/TESTV/books", books), ("/bibles/filesets/TESTV/", verses("In the beginning", "second"))])
        n, files = self.crawl(api)
        self.assertEqual(n, 3)
        self.assertEqual(sorted(files), ["TESTV/41_MRK.txt", "TESTV/42_LUK.txt", "TESTV/43_JHN.txt"])
        self.assertIn("Chapter 1", files["TESTV/43_JHN.txt"])
        self.assertIn("Chapter 2", files["TESTV/43_JHN.txt"])
        self.assertIn("Chapter 3", files["TESTV/41_MRK.txt"])

    def test_json_output_keeps_raw_rows(self):
        """text_json stores one JSON line per chapter with a .json extension."""
        api = FakeApi([("/bibles/filesets/TESTV/books", {"data": [{"book_id": "JHN", "chapters": [1]}]}), ("/bibles/filesets/TESTV/", verses("x"))])
        n, files = self.crawl(api, "text_json")
        self.assertEqual(list(files), ["TESTV/43_JHN.json"])
        self.assertIn("verse_text", files["TESTV/43_JHN.json"])

    def test_book_missing_from_fileset_is_skipped(self):
        """A 404 on the first chapter of a book means the book is not in the fileset; other books continue."""
        def chapter(path, params):
            return dl.ApiError("none", 404) if "/MRK/" in path else verses("ok")
        api = FakeApi([("/bibles/filesets/TESTV/books", {"data": [{"book_id": "MRK", "chapters": [1, 2]}, {"book_id": "JHN", "chapters": [1]}]}), ("/bibles/filesets/TESTV/", chapter)])
        n, files = self.crawl(api)
        self.assertEqual((n, list(files)), (1, ["TESTV/43_JHN.txt"]))

    def test_failed_later_chapter_is_skipped_not_fatal(self):
        """A 404 on chapter 2 (not the first) leaves the other chapters in the file."""
        def chapter(path, params):
            return dl.ApiError("gap", 404) if path.endswith("/2") else verses("ok")
        api = FakeApi([("/bibles/filesets/TESTV/books", {"data": [{"book_id": "JHN", "chapters": [1, 2, 3]}]}), ("/bibles/filesets/TESTV/", chapter)])
        _, files = self.crawl(api)
        text = files["TESTV/43_JHN.txt"]
        self.assertIn("Chapter 1", text)
        self.assertNotIn("Chapter 2", text)
        self.assertIn("Chapter 3", text)

    def test_falls_back_to_the_canon_when_the_book_list_fails(self):
        """If the books call fails with 404, all 66 books are tried (chapter counts from the built-in canon)."""
        calls = {"n": 0}

        def chapter(path, params):
            calls["n"] += 1
            return verses("v")
        api = FakeApi([("/bibles/filesets/TESTV/books", dl.ApiError("gone", 404)), ("/bibles/filesets/TESTV/", chapter)])
        n, files = self.crawl(api)
        self.assertEqual(n, 66)
        self.assertEqual(calls["n"], sum(c for _, c in dl.CANON))
        self.assertIn("TESTV/01_GEN.txt", files)

    def test_authorisation_errors_stop_the_crawl(self):
        """401 or 403 on the book list or on a chapter is raised, not swallowed."""
        for where in ("books", "chapter"):
            for code in (401, 403):
                if where == "books":
                    api = FakeApi([("/bibles/filesets/TESTV/books", dl.ApiError("denied", code))])
                else:
                    api = FakeApi([("/bibles/filesets/TESTV/books", {"data": [{"book_id": "JHN", "chapters": [1]}]}), ("/bibles/filesets/TESTV/", dl.ApiError("denied", code))])
                with self.assertRaises(dl.ApiError) as cm:
                    self.crawl(api)
                self.assertEqual(cm.exception.code, code)

    def test_empty_chapters_write_no_file(self):
        """Chapters with no verses produce no file for that book."""
        api = FakeApi([("/bibles/filesets/TESTV/books", {"data": [{"book_id": "JHN", "chapters": [1]}]}), ("/bibles/filesets/TESTV/", {"data": []})])
        self.assertEqual(self.crawl(api)[0], 0)


class FileLister(unittest.TestCase):
    def lister(self, api):
        return dl.ZipJob(api, tempfile.gettempdir(), lambda f, m: None, threading.Event())._list_files("FS", "audio", "dbp-prod")

    def test_paged_lists_are_merged_without_duplicates(self):
        """total_pages of 3 means pages 2 and 3 are fetched; repeated URLs are kept once."""
        pages = {None: ["http://h/a.mp3", "http://h/b.mp3"], 2: ["http://h/b.mp3", "http://h/c.mp3"], 3: ["http://h/d.mp3"]}

        def download(path, params):
            return {"data": [{"path": u} for u in pages[(params or {}).get("page")]], "meta": {"pagination": {"total_pages": 3}}}
        files = self.lister(FakeApi([("/download/FS", download)]))
        self.assertEqual(files, ["http://h/a.mp3", "http://h/b.mp3", "http://h/c.mp3", "http://h/d.mp3"])

    def test_falls_back_to_the_fileset_endpoint(self):
        """If /download fails with 404 the fileset endpoint is used instead."""
        api = FakeApi([("/download/FS", dl.ApiError("no", 404)), ("/bibles/filesets/FS", {"data": [{"path": "http://h/x.mp3"}]})])
        self.assertEqual(self.lister(api), ["http://h/x.mp3"])

    def test_nothing_found_returns_an_empty_list(self):
        """Both endpoints empty gives an empty list, not an error."""
        api = FakeApi([("/download/FS", {"data": []}), ("/bibles/filesets/FS", {"data": []})])
        self.assertEqual(self.lister(api), [])

    def test_forbidden_is_raised(self):
        """A licence refusal (403) is shown to the user, not hidden."""
        with self.assertRaises(dl.ApiError):
            self.lister(FakeApi([("/download/FS", dl.ApiError("no", 403))]))


if __name__ == "__main__":
    unittest.main()
