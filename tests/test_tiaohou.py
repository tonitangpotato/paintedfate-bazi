import unittest
from collections import Counter
from unittest.mock import patch
from paintedfate_bazi import lookup_tiaohou, read_passage


class TestSeasonalEvidence(unittest.TestCase):
    def test_all_pairs(self):
        counts = Counter()
        for stem in "甲乙丙丁戊己庚辛壬癸":
            for i, branch in enumerate("寅卯辰巳午未申酉戌亥子丑"):
                with self.subTest(pair=stem + branch):
                    hit = lookup_tiaohou(stem, branch)
                    scope = hit["scope"]
                    counts[scope] += 1
                    self.assertIn(
                        "春夏秋冬"[i // 3] + stem, hit["season_reference"]["title"]
                    )
                    if scope == "missing":
                        self.assertEqual(stem + branch, "乙丑")
                        for key in ("passage", "locator", "excerpt"):
                            self.assertIsNone(hit[key])
                        continue
                    p = read_passage(hit["locator"])
                    self.assertEqual(p, hit["passage"])
                    self.assertIn(hit["excerpt"], p["text"])
                    self.assertEqual(p["revision"], "2294674")
                    self.assertTrue(p["license"] and p["source"])
                    if scope in ("month", "conditional"):
                        month = (
                            "正 二 三 四 五 六 七 八 九 十 十一 十二".split()[i] + "月"
                        )
                        self.assertEqual(month, hit["month_name"])
                        self.assertIn(
                            month if stem + branch != "壬丑" else "腊月", hit["excerpt"]
                        )
        self.assertEqual(
            counts, dict(month=104, joint=4, conditional=2, season=9, missing=1)
        )

    def test_exceptions(self):
        for pair, wanted in {
            "甲午": ["五月先癸后丁"],
            "甲未": ["先丁后庚"],
            "乙酉": ["白露", "秋分"],
            "癸辰": ["清明", "谷雨"],
            "壬未": ["先用辛金癸水", "先辛后甲"],
            "戊戌": ["见金先用癸水"],
            "癸未": ["上半月", "下半月"],
            "己丑": ["但丁不能解冻除寒"],
        }.items():
            hit = lookup_tiaohou(*pair)
            for term in wanted:
                self.assertIn(term, hit["excerpt"])
        for pair in ("戊卯", "戊寅", "戊丑", "戊子"):
            self.assertEqual(lookup_tiaohou(*pair)["scope"], "joint")
        for pair in ("丁子", "己酉"):
            self.assertEqual(lookup_tiaohou(*pair)["scope"], "conditional")

    def test_invalid_input_and_edition_change(self):
        for args in [("甲", ""), ("甲乙", "子"), ("甲", "十二月"), ("木", "乙")]:
            with self.assertRaises(ValueError):
                lookup_tiaohou(*args)
        with patch("paintedfate_bazi.classics._QTBJ_SHA", "stale"):
            with self.assertRaises(LookupError):
                lookup_tiaohou("甲", "子")
