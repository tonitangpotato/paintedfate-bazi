"""Small curated regression set. Includes known anchors, not a blind evaluation."""

import unittest
from unittest.mock import patch
from paintedfate_bazi import topics as t

CASES = [
    ("月令", "dts:17:2"),
    ("提綱", "smth:02:70"),
    ("Why does the birth month matter?", "dts:17:2"),
    ("旺衰", "zpzq:06:2"),
    ("得令一定身强吗", "dts:12:2"),
    ("strong or weak", "zpzq:06:2"),
    ("偏官", "yhzp:15:1"),
    ("七煞", "zpzq:39:1"),
    ("Seven Killings", "yhzp:15:1"),
    ("用神", "zpzq:08:1"),
    ("扶抑", "dts:10:1"),
    ("useful god", "zpzq:08:1"),
    ("調候", "zpzq:14:1"),
    ("寒暖", "dts:16:1"),
    ("climate adjustment", "qtbj:03:1"),
    ("傷官見官", "yhzp:10:2"),
    ("伤官遇官有例外吗", "zpzq:14:3"),
    ("食神", "yhzp:12:1"),
    ("食神生財", "zpzq:37:1"),
    ("Eating God", "zpzq:37:1"),
    ("真從", "dts:07:2"),
    ("following pattern", "qtbj:03:3"),
    ("甲木", "qtbj:03:1"),
    ("月令提綱，譬之宅也", "dts:17:1"),
]


def hits(fn):
    return sum(any(p["locator"] == ref for p in fn(q, 5)) for q, ref in CASES)


class TestTopics(unittest.TestCase):
    def test_retrieval(self):
        self.assertGreater(hits(t.search_topics), hits(t.search_classics))
        for q, ref in CASES:
            rows = t.search_topics(q)
            self.assertIn(ref, [h["locator"] for h in rows], q)
            for h in rows:
                self.assertIn(h["excerpt"], t.read_passage(h["locator"])["text"])

    def test_attribution(self):
        for topic in t._TOPICS:
            group = t.compare_topics(topic)
            self.assertEqual(group["status"], "matched")
            books = {p["book_id"] for p in group["passages"]}
            if topic in {"桃花", "驿马", "华盖"}:
                self.assertEqual(books, {"smth"})
            else:
                self.assertGreaterEqual(len(books), 2)
            for h in group["passages"]:
                self.assertTrue(h["source"] and h["license"])
                self.assertEqual(t.read_passage(h["locator"])["text"], h["text"])
        with patch.dict(t._REVIEWED, {"七杀": "changed"}):
            with self.assertRaises(LookupError):
                t.compare_topics("偏官")

    def test_abstain(self):
        for q in (
            "财",
            "神",
            "今天天气好吗",
            "股票代码",
            "notinthiscorpus",
            "七杀和食神",
            "用神与月令",
        ):
            self.assertNotIn("editorial_zh", t.compare_topics(q))
        for q in ("", "x" * 81):
            with self.assertRaises(ValueError):
                t.search_topics(q)
        self.assertFalse(t.search_topics("notinthiscorpus"))
        self.assertEqual(t.search_topics("七殺"), t.search_topics("七杀"))
