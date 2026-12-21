"""Documentation checks: links, anchors, test names, dashes and the OpenAPI description.

These checks need only the Python standard library, so they run in CI as they are.
"""
import glob
import os
import re
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SKIP = ("node_modules", os.sep + "dist" + os.sep, os.sep + ".git" + os.sep, os.sep + "vendor" + os.sep)
LONG_DASHES = ("\u2014", "\u2013")


def md_files():
    """Return every Markdown file of the project that is written by hand."""
    out = []
    for f in glob.glob(os.path.join(ROOT, "**", "*.md"), recursive=True):
        if not any(s in f for s in SKIP):
            out.append(f)
    return sorted(out)


def read(path):
    """Read a UTF-8 text file and close it."""
    with open(path, encoding="utf-8") as fh:
        return fh.read()


def slug(heading):
    """Build the GitHub anchor for a heading."""
    h = re.sub(r"`", "", heading.strip().lower())
    h = re.sub(r"[^\w\- ]", "", h)
    return h.replace(" ", "-")


def anchors(path):
    """Collect heading anchors and explicit <a id> anchors of a Markdown file."""
    text = read(path)
    text = re.sub(r"```.*?```", "", text, flags=re.S)
    found = {slug(m.group(1)) for m in re.finditer(r"^#{1,6}\s+(.*)$", text, flags=re.M)}
    found |= set(re.findall(r'<a id="([^"]+)"', text))
    return found


class DocumentationTests(unittest.TestCase):
    """Checks that keep the documentation true."""

    def test_documentation_hub_exists(self):
        """The hub and the standards map are present."""
        for rel in ("docs/README.md", "docs/standards/standards-map.md", "docs/operations.md", "CITATION.cff"):
            self.assertTrue(os.path.exists(os.path.join(ROOT, rel)), rel)

    def test_relative_links_and_anchors_resolve(self):
        """Every relative Markdown link points at a file and an anchor that exist."""
        problems = []
        for f in md_files():
            text = read(f)
            text = re.sub(r"```.*?```", "", text, flags=re.S)
            for m in re.finditer(r"\[[^\]]*\]\(([^)\s]+)(?:\s+\"[^\"]*\")?\)", text):
                target = m.group(1)
                if re.match(r"^(https?:|mailto:|//)", target):
                    continue
                path, _, frag = target.partition("#")
                full = os.path.normpath(os.path.join(os.path.dirname(f), path)) if path else f
                if not full.startswith(ROOT):
                    continue  # a GitHub-relative link such as ../../releases
                if not os.path.exists(full):
                    problems.append("%s -> %s (missing file)" % (os.path.relpath(f, ROOT), target))
                    continue
                if frag and full.endswith(".md") and frag not in anchors(full):
                    problems.append("%s -> %s (missing anchor)" % (os.path.relpath(f, ROOT), target))
        self.assertEqual(problems, [], "\n".join(problems))

    def test_named_tests_exist(self):
        """Every test name quoted in docs/specs exists in the tests folder."""
        corpus = ""
        for f in glob.glob(os.path.join(ROOT, "tests", "**", "*.py"), recursive=True):
            corpus += read(f)
        missing = []
        for f in glob.glob(os.path.join(ROOT, "docs", "specs", "*.md")):
            for name in set(re.findall(r"`(test_[a-z0-9_]+)`", read(f))):
                if "def %s(" % name not in corpus:
                    missing.append("%s: %s" % (os.path.basename(f), name))
        self.assertEqual(missing, [], "\n".join(missing))

    def test_no_long_dashes_in_documents_or_comments(self):
        """No em or en dash appears in documents, specs, code comments or the changelog."""
        problems = []
        patterns = ["**/*.md", "shared/**/*.js", "shared/**/*.php", "scripts/*.py", "packages/**/*.php",
                    "packages/downloader/main.py", "docs/api/openapi.yaml", "CITATION.cff"]
        seen = set()
        for pat in patterns:
            for f in glob.glob(os.path.join(ROOT, pat), recursive=True):
                if f in seen or any(s in f for s in SKIP):
                    continue
                seen.add(f)
                try:
                    text = read(f)
                except UnicodeDecodeError:
                    continue
                if f.endswith(".js") and "LOCALES" in text:
                    # translations may hold language-specific punctuation; check comment lines only
                    lines = [l for l in text.splitlines() if l.lstrip().startswith("//")]
                    text = "\n".join(lines)
                if any(d in text for d in LONG_DASHES):
                    problems.append(os.path.relpath(f, ROOT))
        self.assertEqual(problems, [], "Long dashes found in: " + ", ".join(problems))

    def test_openapi_paths_match_proxy_endpoints(self):
        """The OpenAPI paths equal the endpoints the proxy core handles, plus status and flush."""
        spec = read(os.path.join(ROOT, "docs", "api", "openapi.yaml"))
        documented = set(re.findall(r"^  /([a-z]+):\s*$", spec, flags=re.M))
        core = read(os.path.join(ROOT, "shared", "php", "BibleBrainCore.php"))
        handled = set(re.findall(r"case '([a-z]+)':", core))
        self.assertTrue(handled, "no endpoints found in the core")
        self.assertEqual(handled | {"status", "flush"}, documented)

    def test_openapi_header(self):
        """The OpenAPI file declares version 3.1 and the toolkit version."""
        spec = read(os.path.join(ROOT, "docs", "api", "openapi.yaml"))
        self.assertRegex(spec, r"(?m)^openapi:\s*3\.1")
        ver = re.search(r"(?m)^\s+version:\s*['\"]?([0-9.]+)", spec)
        self.assertTrue(ver)

    def test_documents_have_a_header_block(self):
        """Every document in the specification and process folders starts with the header table."""
        bad = []
        for pat in ("docs/specs/*.md", "docs/process/*.md", "docs/operations.md", "docs/standards/*.md", "docs/README.md"):
            for f in glob.glob(os.path.join(ROOT, pat)):
                head = read(f)[:600]
                if "Document type" not in head:
                    bad.append(os.path.relpath(f, ROOT))
        self.assertEqual(bad, [], ", ".join(bad))

    def test_changelog_mentions_documentation(self):
        """The changelog records the documentation set."""
        text = read(os.path.join(ROOT, "CHANGELOG.md"))
        self.assertIn("code reference", text.lower())


if __name__ == "__main__":
    unittest.main()
