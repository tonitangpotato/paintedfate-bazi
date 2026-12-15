"""Local search of the selected Di Tian Sui chapters. Preserve original script."""

from functools import lru_cache
from importlib.resources import files
import json
from opencc import OpenCC

SOURCE = "https://zh.wikisource.org/wiki/滴天髓"
LICENSE = "https://creativecommons.org/licenses/by-sa/4.0/"
BOOK = "滴天髓 · Di Tian Sui"


@lru_cache(maxsize=1)
def _index():
    cc = OpenCC("t2s")
    data = json.loads(
        files(__package__).joinpath("ditiansui.json").read_text(encoding="utf8")
    )
    return cc, [
        (row, cc.convert(row["title"]), cc.convert(row["text"])) for row in data
    ]


def _source(row):
    return dict(
        book=BOOK,
        chapter=row["id"],
        title=row["title"],
        source=SOURCE,
        attribution="Chinese Wikisource contributors, selected and segmented by Painted Fate",
        license=LICENSE,
    )


def read_chapter(chapter: int) -> dict:
    """Read one chapter by its local edition number from 1 to 42."""
    for row, _, _ in _index()[1]:
        if int(row["id"]) == chapter:
            return dict(**_source(row), text=row["text"])
    raise ValueError("Use a chapter number from 1 through 42.")


def search_classics(query: str, limit: int = 5) -> list[dict]:
    """Search Chinese terms or a chapter number. Titles precede body matches."""
    if not 1 <= limit <= 20 or not 1 <= len(query.strip()) <= 80:
        raise ValueError("Use 1–80 characters and a limit from 1 to 20.")
    cc, index = _index()
    q = cc.convert(query.strip())
    matches = []
    for row, title, body in index:
        exact = q in title or q in (row["id"], str(int(row["id"])))
        offset = body.find(q)
        if exact or offset >= 0:
            start = max(0, offset - 40)
            matches.append(
                (
                    not exact,
                    dict(**_source(row), excerpt=row["text"][start : start + 175]),
                )
            )
    return [item for _, item in sorted(matches, key=lambda pair: pair[0])[:limit]]
