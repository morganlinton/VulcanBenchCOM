"""The site search index must match the pages and all shortcuts must resolve."""

import json
import unittest
from urllib.parse import urlsplit

import build_search as search


class SearchTests(unittest.TestCase):
    def test_published_search_index_is_current(self):
        self.assertEqual(search.CATALOG.read_text(), search.build(),
                         "Run python3 scripts/build_search.py")

    def test_catalog_covers_the_site_without_duplicate_links(self):
        data = json.loads(search.CATALOG.read_text())
        self.assertEqual(len(data), len({row["path"] for row in data}))
        pages = set()
        for row in data:
            target = urlsplit(row["path"])
            self.assertFalse(target.scheme or target.netloc)
            self.assertTrue(row["title"].strip())
            page = search.ROOT / target.path
            self.assertTrue(page.is_file())
            if target.fragment:
                self.assertIn(f'id="{target.fragment}"', page.read_text())
            else:
                pages.add(page)
        expected = {page for page in search.ROOT.rglob("*.html")
                    if page.name != "404.html" and not {".git", "node_modules", "play"} & set(page.parts)}
        self.assertEqual(expected, pages)


if __name__ == "__main__":
    unittest.main()
