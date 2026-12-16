import unittest

from paintedfate_bazi import classics as c


class CorpusTests(unittest.TestCase):
    def test_catalog_and_all_passage_locators(self):
        counts = {"dts": 42, "smth": 12, "yhzp": 73, "zpzq": 47, "qtbj": 45}
        self.assertEqual(
            {b["book_id"]: b["chapters"] for b in c.list_classics()}, counts
        )
        for key, count in counts.items():
            rows = list(c._rows(key))
            self.assertEqual(
                [int(row["id"]) for _, row in rows], list(range(1, count + 1))
            )
            for src, row in rows:
                self.assertTrue(src["source"].startswith("https://"))
                self.assertTrue(row["text"].strip())
                self.assertNotRegex(
                    row["text"], r"Wikimedia Error|<!DOCTYPE|<html|徐注：|\[编辑\]"
                )
                for i, line in enumerate(row["text"].splitlines(), 1):
                    hit = c.read_passage(f"{key}:{row['id']}:{i}")
                    self.assertEqual(hit["text"], line)
                    self.assertEqual(
                        hit["reader_url"],
                        f"https://paintedfate.com/classics/{key}/{row['id']}#p{i}",
                    )
                    self.assertTrue(hit["license"] and hit["attribution"])
                    self.assertEqual(hit["revision"], src["revision"])

    def test_long_books_paginate_without_loss(self):
        for _, row in c._rows("smth"):
            start = 1
            text = []
            while start:
                page = c.read_chapter(int(row["id"]), "三命通會", start)
                text.append(page["text"])
                self.assertGreaterEqual(page["end"], start)
                start = page["next_start"]
            self.assertGreater(len(text), 1)
            self.assertEqual("\n".join(text), row["text"])

    def test_source_and_search(self):
        self.assertEqual(c.read_chapter(17)["title"], "月令論")
        self.assertEqual(c.search_classics("17")[0]["book_id"], "dts")
        self.assertEqual(c.search_classics("17", book="子平真詮")[0]["book_id"], "zpzq")
        for q, variant in [
            ("月令论", "月令論"),
            ("七杀", "七殺"),
            ("调候", "調候"),
            ("阴阳", "陰陽"),
        ]:
            hits = c.search_classics(q, 20)
            self.assertTrue(hits)
            self.assertEqual(hits, c.search_classics(variant, 20))
            for hit in hits:
                passage = c.read_passage(hit["locator"])
                self.assertEqual(hit["reader_url"], passage["reader_url"])
                self.assertIn(hit["excerpt"], passage["text"])
                target = (
                    passage["title"] if hit["matched_in"] == "title" else hit["excerpt"]
                )
                self.assertIn(q, c._norm(target))
        self.assertEqual(c.search_classics("不存在的词条abc"), [])
        for bad in ["dts:17:0", "smth:13:1", "xyz:1:1", "dts:1:99999", "../.."]:
            with self.assertRaises(ValueError):
                c.read_passage(bad)
        for bad in ["", " " * 5, "甲" * 81]:
            with self.assertRaises(ValueError):
                c.search_classics(bad)
        results = c.compare_classics("月令")
        self.assertEqual(len(results), 5)
        self.assertGreaterEqual(sum(bool(r["matches"]) for r in results), 4)

    def test_all_season_references(self):
        found = set()
        for stem in "甲乙丙丁戊己庚辛壬癸":
            for branch in "寅卯辰巳午未申酉戌亥子丑":
                r = c.find_chart_references(stem, branch)
                self.assertEqual(r["scope"], "season")
                ref = r["reference"]
                self.assertIn(stem, ref["title"])
                self.assertEqual(c.read_passage(ref["locator"])["title"], ref["title"])
                found.add(ref["locator"])
        self.assertEqual(len(found), 40)
        self.assertEqual(
            c.find_chart_references("乙", "申")["reference"]["title"], "三秋乙木"
        )
        with self.assertRaises(ValueError):
            c.find_chart_references("甲乙", "申")
