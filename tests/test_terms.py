import unittest
from paintedfate_bazi import explain_bazi_term, read_passage
from paintedfate_bazi.engine import STEMS, _ten_god


class TestTerms(unittest.TestCase):
    def test_all_stem_pairs(self):
        for day in STEMS:
            for other in STEMS:
                key = _ten_god(day, other)
                r = explain_bazi_term(key, day)
                self.assertEqual(other, r["other_stem"])
                self.assertEqual(r["related_passage"], read_passage(r["locator"]))
                for name in ("name_en", "name_zh"):
                    self.assertEqual(r, explain_bazi_term(r[name], day))

    def test_aliases_and_unknowns(self):
        for term in ("七殺", "偏官", "七煞", "seven killings"):
            self.assertEqual(explain_bazi_term(term)["other_stem"], "庚")
        for args in [("",), ("财",), ("劫财", "甲乙")]:
            with self.assertRaises(ValueError):
                explain_bazi_term(*args)
