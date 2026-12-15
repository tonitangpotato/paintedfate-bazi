"""Offline, edition-specific Chinese text search with reversible passage locators."""

from __future__ import annotations

from collections import defaultdict
from functools import lru_cache
from hashlib import sha256
from importlib.resources import files
import json
import re
from opencc import OpenCC


@lru_cache(maxsize=1)
def _catalog():
    return json.loads(
        files(__package__).joinpath("catalog.json").read_text(encoding="utf8")
    )


def list_classics() -> list[dict]:
    """List searchable books, edition IDs, chapter counts and textual limitations."""
    return [
        dict(
            book_id=k,
            **{f: v for f, v in b.items() if f != "files"},
            unit="volume" if k == "smth" else "section",
            chapters=sum(f["count"] for f in b["files"]),
        )
        for k, b in _catalog().items()
    ]


@lru_cache(maxsize=1)
def _cc():
    return OpenCC("t2s")


@lru_cache(maxsize=16000)
def _char(c):
    # One character at a time keeps normalized offsets aligned with source text.
    s = _cc().convert(c)
    return s if len(s) == 1 else c


def _norm(s):
    return "".join(map(_char, s))


def _book(key):
    key = _norm(key.strip().lower().strip("《》"))
    for k, b in _catalog().items():
        if key in (k, b["title"]):
            return k
    raise ValueError("Unknown book. Use list_classics for IDs.")


@lru_cache(maxsize=16)
def _load(filename, expected):
    data = files(__package__).joinpath(filename).read_bytes()
    if sha256(data).hexdigest() != expected:
        raise ValueError("Corpus checksum mismatch: " + filename)
    return json.loads(data)


def _rows(key):
    for source in _catalog()[key]["files"]:
        for row in _load(source["file"], source["sha256"]):
            yield source, row


def _meta(key, source, row):
    book = _catalog()[key]
    return dict(
        book_id=key,
        book=("滴天髓 · Di Tian Sui" if key == "dts" else book["title"]),
        edition=book["edition"],
        note=book["note"],
        status=book["status"],
        chapter=row["id"],
        title=row["title"],
        source=source["source"],
        revision=source["revision"],
        attribution=book["attribution"],
        license=book["license"],
    )


def _chapter(key, n):
    for src, row in _rows(key):
        if int(row["id"]) == n:
            return src, row
    raise ValueError("Unknown chapter. Use list_classics for chapter ranges.")


def read_chapter(
    chapter: int, book: str = "dts", start: int = 1, paragraphs: int | None = None
) -> dict:
    """Read numbered paragraphs (one-based). Defaults to Di Tian Sui. Follow next_start for long texts."""
    key = _book(book)
    src, row = _chapter(key, chapter)
    lines = row["text"].splitlines()
    if not 1 <= start <= len(lines) or (
        paragraphs is not None and not 1 <= paragraphs <= 500
    ):
        raise ValueError("Check paragraph start and count (1–500).")
    selected = []
    size = 0
    for line in lines[start - 1 : start - 1 + (paragraphs or len(lines))]:
        if selected and size + len(line) > 6000:
            break
        selected.append(line)
        size += len(line) + 1
    end = start + len(selected) - 1
    return dict(
        **_meta(key, src, row),
        text="\n".join(selected),
        start=start,
        end=end,
        total_paragraphs=len(lines),
        next_start=end + 1 if end < len(lines) else None,
    )


@lru_cache(maxsize=1)
def _index():
    # Character postings bound the candidate set. Verify phrase and rank on original order.
    passages = []
    postings = defaultdict(list)
    for key in _catalog():
        for src, row in _rows(key):
            for n, line in enumerate(row["text"].splitlines(), 1):
                if not line.strip():
                    continue
                title = _norm(row["title"]) if n == 1 else ""
                body = _norm(line)
                for c in set(title + body):
                    postings[c].append(len(passages))
                passages.append((key, src, row, n, line, title, body))
    return passages, postings


def _hit(key, src, row, n, line, offset, where):
    start = max(0, offset - 45)
    return dict(
        **_meta(key, src, row),
        paragraph=n,
        locator=f"{key}:{row['id']}:{n}",
        matched_in=where,
        excerpt=line[start : start + 175],
    )


def search_classics(query: str, limit: int = 5, book: str | None = None) -> list[dict]:
    """Find exact Chinese text across books, optionally restricted by book ID. Digits select a chapter (default dts)."""
    if not 1 <= limit <= 20 or not 1 <= len(query.strip()) <= 80:
        raise ValueError("Use 1–80 characters and a limit from 1 to 20.")
    q = _norm(query.strip())
    only = _book(book) if book is not None else None
    if q.isdecimal():
        key = only or "dts"
        for src, row in _rows(key):
            if int(row["id"]) == int(q):
                return [
                    _hit(key, src, row, 1, row["text"].splitlines()[0], 0, "chapter")
                ]
        return []
    passages, postings = _index()
    candidates = min((postings.get(c, ()) for c in q), key=len)
    hits = []
    for i in candidates:
        key, src, row, n, line, title, body = passages[i]
        if only and only != key:
            continue
        pos = body.find(q)
        if q not in title and pos < 0:
            continue
        rank = 0 if title == q else 1 if q in title else 2
        hits.append((rank, i, pos))
    # Prefer one passage per book at equal relevance, then fill in source order.
    seen = set()
    ranked = []
    for rank, i, pos in sorted(hits):
        pair = (rank, passages[i][0])
        ranked.append((rank, pair in seen, i, pos))
        seen.add(pair)
    ranked.sort()
    return [
        _hit(*passages[i][:5], pos, "title" if rank < 2 else "text")
        for rank, _, i, pos in ranked[:limit]
    ]


def read_passage(locator: str) -> dict:
    """Resolve an exact search locator such as dts:17:1 to one source paragraph."""
    m = re.fullmatch(r"([a-z]+):(\d{1,3}):(\d{1,6})", locator)
    if not m:
        raise ValueError("Expected book:chapter:paragraph")
    return read_chapter(int(m[2]), m[1], int(m[3]), 1)


def find_chart_references(day_stem: str, month_branch: str) -> dict:
    """Locate the seasonal section of Qiong Tong Bao Jian. Returns a reading guide, never a remedy ranking."""
    if day_stem not in tuple("甲乙丙丁戊己庚辛壬癸") or month_branch not in tuple(
        "寅卯辰巳午未申酉戌亥子丑"
    ):
        raise ValueError("Expected one Chinese day stem and one Chinese month branch.")
    season = "春夏秋冬"["寅卯辰巳午未申酉戌亥子丑".index(month_branch) // 3]
    element = "木木火火土土金金水水"["甲乙丙丁戊己庚辛壬癸".index(day_stem)]
    heading = "三" + season + day_stem + element
    matches = search_classics(heading, 1, "qtbj")
    if not matches or matches[0]["title"] != heading:
        raise LookupError("No verified heading")
    return dict(
        day_stem=day_stem,
        month_branch=month_branch,
        scope="season",
        reference=matches[0],
    )


def compare_classics(query: str, per_book: int = 1) -> list[dict]:
    """Show verbatim evidence side by side, including books with no literal match. No inferred agreement."""
    if not 1 <= per_book <= 3:
        raise ValueError("Choose 1 to 3 hits per book.")
    if query.strip().isdecimal():
        raise ValueError("Compare a phrase, not edition-specific chapter numbers.")
    return [
        dict(
            book_id=key, title=b["title"], matches=search_classics(query, per_book, key)
        )
        for key, b in _catalog().items()
    ]


# Modern explanations. The associated passages illustrate historical usage.
_TERMS = {
    "bijian": ("比肩", "Friend", "与日主同五行", "shares an element with", "06:2"),
    "jiecai": ("劫财", "Rob Wealth", "与日主同五行", "shares an element with", "08:3"),
    "shishen": ("食神", "Eating God", "日主所生", "is produced by", "37:1"),
    "shangguan": ("伤官", "Hurting Officer", "日主所生", "is produced by", "41:1"),
    "piancai": ("偏财", "Indirect Wealth", "日主所克", "is controlled by", "33:1"),
    "zhengcai": ("正财", "Direct Wealth", "日主所克", "is controlled by", "33:1"),
    "qisha": ("七杀", "Seven Killings", "克日主", "controls", "39:1"),
    "zhengguan": ("正官", "Direct Officer", "克日主", "controls", "31:1"),
    "pianyin": ("偏印", "Indirect Resource", "生助日主", "produces", "35:1"),
    "zhengyin": ("正印", "Direct Resource", "生助日主", "produces", "35:1"),
}


def explain_bazi_term(term: str, day_stem: str = "甲") -> dict:
    """Explain a Ten Gods key or name in Chinese and English, with a calculated example and related historical passage."""
    from .engine import STEMS, STEM_INFO, _ten_god

    if day_stem not in tuple(STEMS):
        raise ValueError("Expected one Chinese day stem")
    name = _norm(term.strip()).casefold()
    name = {"七煞": "七杀", "偏官": "七杀"}.get(name, name)
    for key, (zh, en, relation, english, ref) in _TERMS.items():
        if name not in (key, zh, en.casefold()):
            continue
        other = next(s for s in STEMS if _ten_god(day_stem, s) == key)
        same = STEM_INFO[day_stem][1] == STEM_INFO[other][1]
        polarity = "同" if same else "异"
        locator = "zpzq:" + ref
        return dict(
            key=key,
            name_zh=zh,
            name_en=en,
            explanation_zh=f"{relation}，与日主阴阳相{polarity}。以{day_stem}为日主，{other}是{zh}。",
            explanation_en=f"The other stem {english} the Day Master. Its polarity is the {'same' if same else 'opposite'}. For {day_stem}, {other} is {en}.",
            day_stem=day_stem,
            other_stem=other,
            locator=locator,
            related_passage=read_passage(locator),
        )
    raise ValueError("Expected a Ten Gods key, Chinese name, or English name")
