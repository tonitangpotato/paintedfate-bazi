import asyncio
import json
import unittest
from paintedfate_bazi import server


class SymbolicStarTests(unittest.TestCase):
    def test_tools_and_evidence(self):
        async def call(name, args):
            reply = await server.mcp.call_tool(name, args)
            return reply[1] if isinstance(reply, tuple) else json.loads(reply[0].text)

        async def run():
            tools = {t.name: t for t in await server.mcp.list_tools()}
            assert len(tools) == 15
            for k in ("calculate_bazi", "analyze_pillars"):
                assert "solar_year" in tools[k].inputSchema["properties"]
            for tool, args in (("analyze_pillars", dict(pillars=["己巳", "丙子", "己巳"])),
                               ("calculate_bazi", dict(birth_date="1990-01-04", timezone="Asia/Shanghai"))):
                result = await call(tool, dict(args, solar_year=2009))
                assert len(result["pillars"]) == 3 and "luck_pillars" not in result
                assert result["selected_solar_year"]["ganzhi"] == "己丑"
                star = result["symbolic_stars"]["canopy"]
                assert star["years"] == [2009] and not star["natal"] and len(star["rules"]) == 2
            for alias, locator in [("Xian Chi", "smth:02:234"), ("驛馬", "smth:03:40"), ("華葢", "smth:02:231")]:
                node = await call("explore_bazi", {"term": alias})
                assert node["star_note"][0]["locator"] == node["locator"] == locator
                if alias == "Xian Chi":
                    assert "納音" in node["star_note"][1]["quote"]
                assert server.search_topics(alias)[0]["locator"] == locator
                assert server.compare_topics(alias)["status"] == "matched"
        asyncio.run(run())


    def test_no_implicit_year_or_made_up_match(self):
        pillars = ["甲戌", "丙寅", "庚戌"]
        out = server.analyze_pillars(pillars)
        assert out["symbolic_stars"]["canopy"]["natal"] == ["year", "day"]
        assert "selected_solar_year" not in out and "birth" not in out
        for year in [1899, 2051, True]:
            with self.assertRaises(ValueError):
                server.analyze_pillars(pillars, year)
