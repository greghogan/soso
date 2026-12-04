import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from check_citations import check_event, literal_citations


class CitationTests(unittest.TestCase):
    def test_missing_work_reported_even_when_other_sources_are_linked(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            base = root / "events/test/2027"
            source = base / "source"
            source.mkdir(parents=True)
            records = [{"id": sid, "title": sid, "url": "https://example.org/" + sid}
                       for sid in ("a", "b")]
            (source / "source-registry.json").write_text(json.dumps(records))
            (source / "lessons.json").write_text(json.dumps([{"id": "observation", "sources": ["a", "b"]}]))
            (base / "study.html").write_text(
                '<article class="lesson" id="observation"><a href="#source-a">A</a></article>'
                '<div class="source-entry" id="source-a"><a href="https://example.org/a">A</a></div>'
                '<div class="source-entry" id="source-b"><a href="https://example.org/b">B</a></div>')
            event = {"path": "events/test/2027", "documents": {
                "study": {"pdf": "study.pdf", "interactive": "study.html"}}}
            with patch("check_citations.ROOT", root), patch("check_citations.pdf_urls", return_value={records[0]["url"]}):
                errors = check_event(root, event)
            self.assertEqual(errors, ["study/observation: missing lesson link to b",
                                      "study/b: companion PDF missing https://example.org/b"])

    def test_literal_tex_citations_keep_escaped_urls_and_ignore_comments(self):
        tex = r"""\href{https://example.org/a\%20b\#page=3}{Title} % \url{https://ignore.example}
        \url{https://example.org/b}  \href{https://example.org/#1}{#2}"""
        self.assertEqual(literal_citations(tex), {"https://example.org/a%20b#page=3", "https://example.org/b"})
