import unittest
from paintedfate_bazi import find_question_references, read_passage

CHART = ["庚午", "戊寅", "壬子"]


def refs(q, chart=CHART):
    return find_question_references(q, chart, 2026, "甲申")


class QuestionTests(unittest.TestCase):
    def test_career(self):
        for q in (
            "今年适合跳槽吗？",
            "今年適合換工作嗎",
            "Should I switch jobs this year?",
        ):
            hits = refs(q)
            self.assertEqual([h["term"] for h in hits], ["七杀", "流年", "大运"])
            self.assertIn("月柱天干戊", hits[0]["reason_zh"])
            self.assertIn("2026", hits[1]["reason_en"])
            for hit in hits:
                self.assertEqual(hit["passage"], read_passage(hit["locator"]))
        self.assertEqual(refs("换工作", ["甲午", "甲午", "甲午"]), [])
        self.assertEqual(
            refs("换工作", ["甲午", "甲午", "甲午", "辛未"])[0]["layer"], "hour"
        )

    def test_other_questions(self):
        for q, expected in [
            ("明年收入怎么样", "正财"),
            ("salary next year", "正财"),
            ("留学", "偏印"),
            ("graduate school", "偏印"),
            ("想搬家", "驿马"),
            ("should I move abroad?", "驿马"),
            ("dating", "六冲"),
            ("什么时候适合谈恋爱", "六冲"),
        ]:
            self.assertEqual(refs(q)[0]["term"], expected, q)
        self.assertEqual(
            refs("和父母怎么相处", ["甲子", "乙丑", "甲午"])[0]["term"], "六合"
        )
        self.assertEqual(refs("最近财运如何")[0]["layer"], "hidden")
        self.assertEqual(refs("涨薪")[0]["intent"], "income")
        self.assertEqual(
            [r["term"] for r in refs("今年跳槽和涨薪")], ["七杀", "偏财", "流年"]
        )

    def test_boundaries(self):
        for q in [
            "今年工作如何？",
            "睡不好怎么办",
            "我不想换工作",
            "not changing jobs",
            "收入要不要投资股票",
            "medical school exams",
            "明年出行安全吗",
        ]:
            self.assertEqual(refs(q), [], q)
        for q in ("今年和明年收入", "2029年收入", "今年搬家还是明年搬家"):
            self.assertFalse(any(h["match"] == "timing" for h in refs(q)))
        self.assertFalse(any(h["layer"] == "decade" for h in refs("明年跳槽")))
        self.assertEqual(refs("偏官和七杀是同一个词吗")[0]["match"], "explicit")
        self.assertEqual(len(refs("七杀和偏官，正财，驿马，今年搬家")), 3)
        self.assertEqual(refs("不想换工作，只问收入")[0]["intent"], "income")
        self.assertFalse(
            any(
                h["match"] == "timing"
                for h in find_question_references("今年跳槽", CHART)
            )
        )
        for q in ("", "a" * 401):
            with self.assertRaises(ValueError):
                refs(q)
        with self.assertRaises(ValueError):
            find_question_references("今年跳槽", CHART, 2026, "甲丑")
