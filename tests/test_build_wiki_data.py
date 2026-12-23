"""Unit tests for scripts/build_wiki_data.py."""

from __future__ import annotations

import unittest

from scripts.build_wiki_data import build_wiki_data


class BuildWikiDataTests(unittest.TestCase):
    def test_wiki_bundles_all_expected_pages_and_notebooks(self) -> None:
        data = build_wiki_data()
        self.assertEqual(data["pageCount"], 42)
        self.assertEqual(len(data["sections"]), 6)

        notebooks = [p for p in data["pages"].values() if p["kind"] == "notebook"]
        self.assertEqual(len(notebooks), 8)
        for nb in notebooks:
            self.assertGreater(len(nb["cells"]), 0, nb["path"])

        markdowns = [p for p in data["pages"].values() if p["kind"] == "markdown"]
        self.assertEqual(len(markdowns), 34)
        for md in markdowns:
            self.assertTrue(md["content"].strip(), md["path"])


if __name__ == "__main__":
    unittest.main()
