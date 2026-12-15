import unittest
from unittest.mock import patch
from paintedfate_bazi import graph, compare_topics, read_passage


class GraphTests(unittest.TestCase):
    def test_edges_and_sources(self):
        items = graph.list_bazi_terms()
        self.assertEqual(len(items), 30)
        self.assertEqual(len({i["category"] for i in items}), 6)
        for item in items:
            term = item["term"]
            node = graph.explore_bazi(term)
            self.assertEqual(read_passage(node["locator"]), node["passage"])
            for alias in [item["name_en"], *node["aliases"]]:
                self.assertEqual(graph.explore_bazi(alias)["term"], term)
            self.assertTrue(node["related"])
            for edge in node["related"]:
                reverse = graph.explore_bazi(edge["term"])["related"]
                self.assertTrue(
                    any(
                        e["term"] == term and e["relation"] == edge["relation"]
                        for e in reverse
                    )
                )
            if node["comparison_topic"]:
                self.assertEqual(
                    compare_topics(node["comparison_topic"])["status"], "matched"
                )

    def test_mentions(self):
        self.assertEqual(
            graph.mentioned_terms("偏官和七殺、大運和流年？"), ["七杀", "大运", "流年"]
        )
        self.assertEqual(
            graph.mentioned_terms("正官格和正官，偏财格"), ["官格", "正官", "财格"]
        )
        self.assertEqual(
            graph.mentioned_terms("Does the Travelling Horse affect my annual luck?"),
            ["驿马", "流年"],
        )
        self.assertEqual(
            graph.mentioned_terms("今年工作如何？ daily peer review, companions"), []
        )
        self.assertEqual(graph.mentioned_terms("seven killingsworth"), [])
        for s in ("", "神", "大运与流年"):
            with self.assertRaises(ValueError):
                graph.explore_bazi(s)
        with patch.dict(graph._DIGESTS, {"dts:09:2": "invalid"}):
            with self.assertRaises(LookupError):
                graph.explore_bazi("大运")
