import unittest
import sys
from datetime import date
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
from paintedfate_bazi import compute_chart, read_chapter, search_classics
from paintedfate_bazi.server import calculate_bazi, analyze_pillars


def names(result):
    return " ".join(item["ganzhi"] for item in result["pillars"])


class TestCalendar(unittest.TestCase):
    def test_published_examples(self):
        for day, clock, zone, lon, expected in [
            ("2024-02-04", "16:30", "Asia/Shanghai", 121.47, "甲辰 丙寅 戊戌 庚申"),
            ("2024-02-04", "03:35", "America/New_York", -74, "甲辰 丙寅 戊戌 甲寅"),
            ("1996-02-10", "12:00", "Asia/Shanghai", 116.4, "丙子 庚寅 丁丑 丙午"),
            ("1990-06-15", "08:30", "Etc/GMT-8", 75.99, "庚午 壬午 辛亥 辛卯"),
            ("1988-04-03", "01:30", "America/New_York", -74, "戊辰 乙卯 戊子 癸丑"),
            ("1988-07-01", "07:30", "Asia/Shanghai", 116.4, "戊辰 戊午 丁巳 癸卯"),
            ("2000-03-15", "23:30", "Asia/Shanghai", 116.4, "庚辰 己卯 癸酉 壬子"),
        ]:
            with self.subTest(day=day, zone=zone):
                result = calculate_bazi(day, zone, clock, lon)
                self.assertEqual(names(result), expected)
                self.assertNotIn("birth", result)
                self.assertEqual(names(analyze_pillars(expected.split())), expected)

    def test_clock_changes(self):
        with self.assertRaises(ValueError):
            calculate_bazi("2024-03-10", "America/New_York", "02:30")
        repeated = ("2024-11-03", "America/New_York", "01:30")
        with self.assertRaises(ValueError):
            calculate_bazi(*repeated)
        self.assertEqual(
            [calculate_bazi(*repeated, fold=i)["utc_offset_hours"] for i in [0, 1]],
            [-4, -5],
        )

    def test_no_hour_and_midnight_school(self):
        self.assertEqual(len(compute_chart(date(2000, 1, 1)).pillars), 3)
        result = calculate_bazi(
            "2000-03-15", "Asia/Shanghai", "23:30", 116.4, late_zi_advances_day=False
        )
        self.assertEqual(names(result), "庚辰 己卯 壬申 壬子")

    def test_classics(self):
        self.assertEqual(search_classics("月令论"), search_classics("月令論"))
        self.assertEqual(search_classics("月令论")[0]["chapter"], "17")
        for n in range(1, 43):
            self.assertTrue(read_chapter(n)["text"])
        with self.assertRaises(ValueError):
            read_chapter(43)


class TestMCP(unittest.IsolatedAsyncioTestCase):
    async def test_stdio(self):
        params = StdioServerParameters(
            command=sys.executable, args=["-m", "paintedfate_bazi.server"]
        )
        async with stdio_client(params) as streams, ClientSession(*streams) as client:
            init = await client.initialize()
            website = "https://paintedfate.com/"
            self.assertEqual(init.serverInfo.websiteUrl, website)
            self.assertIn(website, init.instructions)
            calls = {
                "calculate_bazi": (
                    {"birth_date": "1996-02-10", "timezone": "Asia/Shanghai"},
                    "ding-chou",
                ),
                "analyze_pillars": ({"pillars": ["丙子", "庚寅", "丁丑"]}, "ding-chou"),
                "search_classics": ({"query": "月令论"}, "月令論"),
                "list_classics": ({}, "滴天髓"),
                "read_passage": ({"locator": "zpzq:08:1"}, "论用神"),
                "find_chart_references": (
                    {"day_stem": "乙", "month_branch": "申"},
                    "三秋乙木",
                ),
                "compare_classics": ({"query": "月令"}, "滴天髓"),
                "explain_bazi_term": ({"term": "偏官"}, "Seven Killings"),
                "list_bazi_terms": ({}, "Traveling Horse"),
                "explore_bazi": ({"term": "驿马"}, "smth:03:40"),
                "find_question_references": (
                    {
                        "question": "今年适合跳槽吗？",
                        "pillars": ["庚午", "戊寅", "壬子"],
                        "solar_year": 2026,
                    },
                    "yhzp:15:1",
                ),
                "search_topics": ({"query": "seasonal strength"}, "zpzq:06:2"),
                "compare_topics": ({"query": "七煞"}, "yhzp:15:1"),
                "lookup_tiaohou": ({"day_stem": "癸", "month_branch": "辰"}, "谷雨后"),
                "read_chapter": ({"chapter": 17}, "月令論"),
            }
            catalog = (await client.list_tools()).tools
            for tool in catalog:
                self.assertEqual(tool.meta["paintedfate.com/website"], website)
                self.assertTrue(tool.meta["paintedfate.com/reference"].startswith(website))
            tools = {t.name: t.description for t in catalog}
            self.assertEqual(set(calls), set(tools))
            for name, alternative in [
                ("search_classics", "search_topics"),
                ("read_passage", "read_chapter"),
                ("compare_classics", "compare_topics"),
                ("find_chart_references", "lookup_tiaohou"),
                ("find_question_references", "search_topics"),
            ]:
                self.assertIn(alternative, tools[name])
            for name, (args, expected) in calls.items():
                output = await client.call_tool(name, args)
                self.assertFalse(output.isError)
                text = "\n".join(part.text for part in output.content)
                self.assertIn(expected, text)
                if name == "read_passage":
                    self.assertIn("https://paintedfate.com/classics/zpzq/08#p1", text)
