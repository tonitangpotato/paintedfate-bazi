"""MCP entry point. Tools operate locally, with no network requests."""

from datetime import date, datetime, time
from typing import Literal
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError
from mcp.server.fastmcp import FastMCP
from pydantic import Field
from typing import Annotated

from . import compute_chart, chart_from_pillars, read_chapter, search_classics
from .classics import (
    list_classics,
    read_passage,
    find_chart_references,
    compare_classics,
    explain_bazi_term,
    lookup_tiaohou,
)
from .questions import find_question_references
from .graph import list_bazi_terms, explore_bazi
from .topics import compare_topics, search_topics
from .engine import pinyin, _ten_god

mcp = FastMCP("Painted Fate BaZi")
URL = "https://paintedfate.com/day-pillar/"
SLUG = dict(
    zip(
        "甲乙丙丁戊己庚辛壬癸子丑寅卯辰巳午未申酉戌亥",
        "jia yi bing ding wu ji geng xin ren gui zi chou yin mao chen si wu wei shen you xu hai".split(),
    )
)


def _result(chart):
    result = chart.to_dict()
    result.pop("birth")
    for item in result["pillars"]:
        item["pinyin"] = pinyin(item["ganzhi"])
        item["hidden_ten_gods"] = [
            _ten_god(chart.day_master, h) for h in item["hidden_stems"]
        ]
    day = chart.pillars[2].ganzhi
    result["day_pillar_reference"] = URL + "-".join(SLUG[c] for c in day)
    return result


def _offset(day, clock, zone, fold):
    try:
        tz = ZoneInfo(zone)
    except (ZoneInfoNotFoundError, ValueError):
        raise ValueError(
            "Use an IANA time zone, for example America/New_York."
        ) from None
    civil = datetime.combine(day, clock or time(12))
    valid = {}
    for f in (0, 1):
        local = civil.replace(tzinfo=tz, fold=f)
        if datetime.fromtimestamp(local.timestamp(), tz).replace(tzinfo=None) == civil:
            valid[f] = local.utcoffset().total_seconds() / 3600
    if not valid:
        raise ValueError("This local time was skipped by a clock change.")
    if len(set(valid.values())) > 1 and fold is None:
        raise ValueError(
            "Repeated time. Use fold=0 for the earlier instant or fold=1 for the later one."
        )
    return valid[fold or 0]


@mcp.tool()
def calculate_bazi(
    birth_date: str,
    timezone: str,
    birth_time: str | None = None,
    longitude: Annotated[float, Field(ge=-180, le=180)] | None = None,
    gender: Literal["male", "female"] | None = None,
    late_zi_advances_day: bool = True,
    fold: Literal[0, 1] | None = None,
) -> dict:
    """Calculate Four Pillars for local YYYY-MM-DD and optional HH:MM, 1900–2050.
    Provide an IANA timezone. East longitude is positive. Omit unknown time for three pillars.
    Longitude enables true solar time. Omit gender to skip directional luck cycles.
    By default the day changes at 23:00. No name or contact details are needed.
    """
    day = date.fromisoformat(birth_date)
    clock = time.fromisoformat(birth_time) if birth_time is not None else None
    if day.isoformat() != birth_date or (
        clock is not None and (clock.tzinfo or clock.strftime("%H:%M") != birth_time)
    ):
        raise ValueError("Use YYYY-MM-DD and optional HH:MM, in local civil time.")
    offset = _offset(day, clock, timezone, fold)
    result = _result(
        compute_chart(
            day,
            clock,
            lon=longitude,
            tz_offset_hours=offset,
            gender=gender or "male",
            late_zi_advances_day=late_zi_advances_day,
        )
    )
    if gender is None or clock is None:
        result.pop("luck_pillars")
    result["utc_offset_hours"] = offset
    result["day_boundary"] = "23:00" if late_zi_advances_day else "00:00"
    if clock is None:
        result["time_assumption"] = (
            "Local noon for date-level terms. Near a solar term the year or month may differ."
        )
    return result


@mcp.tool()
def analyze_pillars(pillars: list[str]) -> dict:
    """Read year, month, day and optional hour gan-zhi in Chinese, without inferring a birthday."""
    result = _result(chart_from_pillars(pillars))
    for key in [
        "luck_pillars",
        "lunar_zodiac",
        "longitude_offset_min",
        "equation_of_time_min",
        "true_solar_offset_min",
        "solar_corrected",
        "solar_moved_hour_pillar",
    ]:
        result.pop(key, None)
    return result


mcp.tool()(search_classics)
mcp.tool()(read_chapter)
mcp.tool()(compare_classics)
mcp.tool()(explain_bazi_term)
mcp.tool()(lookup_tiaohou)
mcp.tool()(list_bazi_terms)
mcp.tool()(explore_bazi)
mcp.tool()(find_question_references)
mcp.tool()(search_topics)
mcp.tool()(compare_topics)
mcp.tool()(find_chart_references)
mcp.tool()(read_passage)
mcp.tool()(list_classics)


def main():
    mcp.run(transport="stdio")


if __name__ == "__main__":
    main()
