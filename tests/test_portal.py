"""Regression checks for the standalone reader, run without network access."""
import json
from pathlib import Path
import runpy
import unittest
from unittest.mock import patch

build = runpy.run_path(str(Path(__file__).resolve().parents[1] / "portal/build.py"))


class PortalTest(unittest.TestCase):
    def test_offline_references(self):
        with patch("urllib.request.urlopen", side_effect=AssertionError):
            page = build["render"]({})
        self.assertNotIn("fetch(", page)
        self.assertNotIn("account-menu", page)
        data = json.loads(page.split('<script id="library" type="application/json">')[1].split("</script>")[0])
        self.assertEqual(len(data["books"]), 5)
        passages = {f"{key}:{row['id']}:{i}": line
                    for key, rows in data["books"].items() for row in rows
                    for i, line in enumerate(row["text"].split("\n"), 1)}
        index = data["index"]
        self.assertEqual(len(index["reading-graph"]), 30)
        for term in index["reading-graph"]:
            self.assertTrue(passages[term["locator"]])
        for topic in index["reading-topics"]:
            for locator in topic["locators"]:
                self.assertTrue(passages[locator])
        self.assertEqual(len(index["tiaohou"]), 120)
        for item in index["tiaohou"].values():
            if item["locator"]:
                line = passages[item["locator"]]
                self.assertGreater(item["length"], 0)
                self.assertLessEqual(item["start"] + item["length"], len(line))

    def test_changed_edition_is_rejected(self):
        with self.assertRaises(ValueError):
            build["checked"](b"[]", build["EDITION_HASHES"]["zw1"], "zw1")
