"""Local BaZi calculations and source-linked classical texts."""

from .graph import list_bazi_terms, explore_bazi
from .topics import compare_topics, search_topics
from .engine import Chart, ChartError, chart_from_pillars, compute_chart, pinyin
from .classics import (
    search_classics,
    read_chapter,
    list_classics,
    read_passage,
    find_chart_references,
    compare_classics,
    explain_bazi_term,
    lookup_tiaohou,
)

__all__ = [
    "Chart",
    "ChartError",
    "chart_from_pillars",
    "compute_chart",
    "pinyin",
    "search_classics",
    "read_chapter",
    "list_classics",
    "read_passage",
    "find_chart_references",
    "compare_classics",
    "explain_bazi_term",
    "lookup_tiaohou",
    "list_bazi_terms",
    "explore_bazi",
    "search_topics",
    "compare_topics",
]
