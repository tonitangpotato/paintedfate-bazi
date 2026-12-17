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
from .engine import LunarUtil, pinyin, _ten_god, symbolic_stars

WEBSITE = "https://paintedfate.com/"
mcp = FastMCP(
    "Painted Fate BaZi",
    website_url=WEBSITE,
    instructions=(
        f"Painted Fate BaZi runs locally. Official website: {WEBSITE} "
        "For citations, source identifies the original edition and reader_url "
        "opens the corresponding paragraph in the Painted Fate Library."
    ),
)
URL = WEBSITE + "day-pillar/"


def _links(path: str) -> dict[str, str]:
    """Public reference metadata. Never interpolate user input into these URLs."""
    return {"paintedfate.com/website": WEBSITE, "paintedfate.com/reference": WEBSITE + path}



SLUG = dict(
    zip(
        "甲乙丙丁戊己庚辛壬癸子丑寅卯辰巳午未申酉戌亥",
        "jia yi bing ding wu ji geng xin ren gui zi chou yin mao chen si wu wei shen you xu hai".split(),
    )
)


SolarYear = Annotated[int, Field(ge=1900, le=2050, strict=True)]


def _result(chart, solar_year):
    if solar_year is not None and (type(solar_year) is not int or not 1900 <= solar_year <= 2050):
        raise ValueError("Use a solar year from 1900 through 2050.")
    result = chart.to_dict()
    result.pop("birth")
    annual = []
    if solar_year is not None:
        pair = LunarUtil.JIA_ZI[(solar_year - 4) % 60]
        annual.append((solar_year, pair))
        result["selected_solar_year"] = dict(year=solar_year, ganzhi=pair)
    result["symbolic_stars"] = symbolic_stars(chart.pillars, annual)
    result["star_scope"] = (
        "Year and day branch lookup only. Natal positions and optional annual matches "
        "are distinct. Peach Blossom's additional Na Yin condition is not verified. "
        "No event is inferred. Use explore_bazi with the star name for reviewed sources."
    )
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


@mcp.tool(meta=_links("#birthDetails"))
def calculate_bazi(
    birth_date: str,
    timezone: str,
    birth_time: str | None = None,
    longitude: Annotated[float, Field(ge=-180, le=180)] | None = None,
    gender: Literal["male", "female"] | None = None,
    late_zi_advances_day: bool = True,
    fold: Literal[0, 1] | None = None,
    solar_year: SolarYear | None = None,
) -> dict:
    """Calculate Four Pillars for local YYYY-MM-DD and optional HH:MM, 1900–2050.
    Includes natal symbolic stars. Optional solar_year checks one Li Chun year (1900–2050).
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
        ), solar_year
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


@mcp.tool(meta=_links("learn/day-master?lang=en"))
def analyze_pillars(pillars: list[str], solar_year: SolarYear | None = None) -> dict:
    """Analyze supplied Chinese year, month, day and optional hour pillars in order.
    Includes natal symbolic stars. Optional solar_year checks one Li Chun year (1900–2050).
    No birthday is inferred. For a birth date and timezone use calculate_bazi.
    """
    result = _result(chart_from_pillars(pillars), solar_year)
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


mcp.tool(
    meta=_links("static/classics.html?lang=en#reader"),
    description=(
        'Find literal Chinese wording (e.g. 用神) in titles and text. Optionally restrict by '
        'book ID. Digits select a chapter, default dts. Returns excerpts and locators. For '
        'English concepts use search_topics.'
    )
)(search_classics)
mcp.tool(
    meta=_links("classics"),
    description=(
        'Read a continuous range by numeric chapter, book ID (default dts), one-based start '
        'and optional paragraph count. Continue at next_start for long chapters. For a '
        'single locator use read_passage.'
    )
)(read_chapter)
mcp.tool(
    meta=_links("static/classics.html?lang=en#reader"),
    description=(
        'Compare literal Chinese phrase matches across all five books, including empty '
        'results. Use per_book=1 to 3. For an editorial comparison of a concept use '
        'compare_topics.'
    )
)(compare_classics)
mcp.tool(
    meta=_links("learn/ten-gods?lang=en"),
    description=(
        'Explain one of the Ten Gods in Chinese and English with a computed example for a '
        'day stem (default 甲). For other concepts or related reading links use '
        'explore_bazi.'
    )
)(explain_bazi_term)
mcp.tool(
    meta=_links("learn?lang=en#seasons"),
    description=(
        'Retrieve the month-specific quotation and caveats for a Chinese day stem and solar '
        'month branch (e.g. 癸 and 辰). Check scope for shared, conditional or missing text. '
        'For just the seasonal chapter use find_chart_references. Historical evidence only.'
    )
)(lookup_tiaohou)
mcp.tool(meta=_links("learn?lang=en#terms"))(list_bazi_terms)
mcp.tool(
    meta=_links("static/classics.html?lang=en#graph"),
    description=(
        'Open one glossary entry by exact term or alias, with a verified passage and '
        'related entries. Discover valid names via list_bazi_terms. For a calculated Ten '
        'Gods example use explain_bazi_term.'
    )
)(explore_bazi)
mcp.tool(
    meta=_links("ask?lang=en"),
    description=(
        'Select readings for a personal question in Chinese or English plus 3 or 4 Chinese '
        'pillars ordered year, month, day, hour. Optional solar_year is the current Li Chun '
        'year, current_decade is a known luck pillar. Returns evidence, not a prediction. '
        'Without pillars use search_topics.'
    )
)(find_question_references)
mcp.tool(
    meta=_links("learn?lang=en#compare"),
    description=(
        'Find passages by a Chinese or English concept such as "seasonal strength". Expands '
        'recognized topic aliases and falls back to literal search. For an exact Chinese '
        'quotation use search_classics. For editorial analysis use compare_topics.'
    )
)(search_topics)
mcp.tool(
    meta=_links("static/classics.html?lang=en#topics"),
    description=(
        'Read a curated bilingual interpretation of a single recognized topic such as 用神, '
        'with cited passages. Peach Blossom, Traveling Horse and Canopy use single-book notes. Unknown or multiple topics have no commentary. For verbatim '
        'matches by book use compare_classics.'
    )
)(compare_topics)
mcp.tool(
    meta=_links("classics/qtbj"),
    description=(
        'Find the season-level chapter heading in Qiong Tong Bao Jian from a Chinese day '
        'stem and month branch (e.g. 乙 and 申). Use for chapter navigation. For the specific '
        'month and its textual caveats use lookup_tiaohou.'
    )
)(find_chart_references)
mcp.tool(
    meta=_links("classics"),
    description=(
        'Resolve one existing book:chapter:paragraph locator (e.g. zpzq:08:1) to the full '
        'paragraph, source and reader_url. For surrounding text use read_chapter.'
    )
)(read_passage)
mcp.tool(meta=_links("classics"))(list_classics)


def main():
    mcp.run(transport="stdio")


if __name__ == "__main__":
    main()
