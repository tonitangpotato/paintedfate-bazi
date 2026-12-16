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


def _reader_url(key, row, paragraph):
    """Build a public citation from edition coordinates only, entirely offline."""
    return f"https://paintedfate.com/classics/{key}/{row['id']}#p{paragraph}"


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
        reader_url=_reader_url(key, row, start),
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
        reader_url=_reader_url(key, row, n),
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


# Chinese Wikisource 2294674. Per seasonal chapter, three months in order.
# Each anchor is (one-based paragraph, inclusive character start, exclusive end).
_QTBJ_SHA = "0f4b46a14e0ede223b9cd36bccc75db8d1de02c79015c019b47cffff9b6048b4"
_TIAOHOU = {
    3: ((2, 0, 16), (8, 0, 15), (9, 0, 19)),  # 三春甲木
    4: ((1, 0, 16), (5, 16, 26), (5, 27, 48)),  # 三夏甲木
    5: ((6, 0, 20), (7, 0, 24), (14, 0, 19)),  # 三秋甲木
    6: ((1, 0, 26), (5, 0, 20), (9, 0, 46)),  # 三冬甲木
    7: ((2, 0, 22), (5, 0, 23), (10, 0, 14)),  # 三春乙木
    8: ((3, 0, 30), (6, 0, 59), (9, 0, 19)),  # 三夏乙木
    9: ((2, 68, 88), (6, 0, 63), (13, 0, 16)),  # 三秋乙木
    10: ((1, 0, 25), (3, 0, 46), None),  # 三冬乙木
    12: ((4, 0, 24), (14, 0, 14), (21, 0, 28)),  # 三春丙火
    13: ((4, 0, 26), (9, 0, 9), (14, 0, 21)),  # 三夏丙火
    14: ((1, 0, 46), (4, 0, 27), (9, 0, 28)),  # 三秋丙火
    15: ((1, 0, 17), (4, 0, 26), (9, 0, 33)),  # 三冬丙火
    16: ((1, 0, 31), (8, 0, 28), (12, 0, 28)),  # 三春丁火
    17: ((1, 0, 18), (4, 0, 16), (10, 0, 31)),  # 三夏丁火
    18: ((5, 0, 39), (2, 26, 59), (2, 60, 66)),  # 三秋丁火
    19: ((6, 0, 23), (5, 0, 25), (6, 0, 23)),  # 三冬丁火
    21: ((1, 35, 47), (1, 35, 47), (1, 48, 67)),  # 三春戊土
    22: ((1, 0, 49), (6, 0, 29), (11, 0, 21)),  # 三夏戊土
    23: ((1, 0, 24), (3, 0, 29), (7, 0, 39)),  # 三秋戊土
    24: ((1, 0, 24), (4, 0, 18), (4, 0, 18)),  # 三冬戊土
    25: ((1, 0, 26), (5, 0, 42), (11, 0, 27)),  # 三春己土
    26: ((1, 0, 29), (1, 0, 29), (1, 0, 29)),  # 三夏己土
    27: ((1, 0, 67), (6, 0, 12), (7, 18, 33)),  # 三秋己土
    28: ((1, 0, 63), (1, 0, 63), (1, 0, 63)),  # 三冬己土
    29: ((1, 0, 46), (8, 40, 59), (14, 0, 33)),  # 三春庚金
    30: ((1, 0, 63), (6, 0, 24), (9, 0, 24)),  # 三夏庚金
    31: ((1, 0, 23), (5, 0, 19), (10, 0, 33)),  # 三秋庚金
    32: ((1, 0, 19), (4, 0, 22), (8, 0, 40)),  # 三冬庚金
    33: ((4, 0, 26), (6, 0, 20), (11, 0, 24)),  # 三春辛金
    34: ((1, 0, 23), (4, 0, 30), (7, 0, 29)),  # 三夏辛金
    35: ((3, 0, 44), (4, 0, 22), (12, 0, 29)),  # 三秋辛金
    36: ((3, 36, 50), (4, 0, 38), (8, 0, 29)),  # 三冬辛金
    38: ((1, 0, 29), (6, 0, 42), (11, 0, 30)),  # 三春壬水
    39: ((1, 0, 36), (6, 0, 33), (9, 0, 43)),  # 三夏壬水
    40: ((4, 0, 14), (9, 0, 14), (12, 0, 14)),  # 三秋壬水
    41: ((3, 37, 51), (8, 0, 10), (12, 0, 14)),  # 三冬壬水
    42: ((4, 0, 20), (6, 0, 31), (8, 0, 47)),  # 三春癸水
    43: ((1, 0, 15), (3, 0, 64), (6, 0, 127)),  # 三夏癸水
    44: ((1, 0, 65), (4, 0, 9), (6, 0, 9)),  # 三秋癸水
    45: ((1, 0, 29), (4, 0, 47), (9, 0, 23)),  # 三冬癸水
}

_SCOPE = {
    "month": (
        "本月原文选段，须结合上下文。",
        "Month excerpt. Read the surrounding conditions.",
    ),
    "joint": (
        "两月合论，未分列两个月的取法。",
        "The text discusses two months together.",
    ),
    "conditional": (
        "仅论特定格局，不能推及整月。",
        "Only a specific configuration is described.",
    ),
    "season": (
        "仅引季节总论，未据此推算逐月次序。",
        "Seasonal context only. No monthly order inferred.",
    ),
    "missing": (
        "此篇两处标作十一月，未找到明确的十二月段落。",
        "Two sections say month eleven. No explicit month twelve passage identified.",
    ),
}

_CAVEATS = {
    "乙午": (
        "分上、下半月，并另论金水多的情形。",
        "Distinguishes half-months and charts with abundant Metal and Water.",
    ),
    "乙酉": (
        "白露后与秋分后分论。",
        "Distinguishes White Dew from the period after the autumn equinox.",
    ),
    "癸辰": (
        "清明后与谷雨后分论。",
        "Distinguishes Clear Brightness from the period after Grain Rain.",
    ),
    "癸未": ("上、下半月分论。", "Distinguishes the two halves of the month."),
    "壬未": (
        "同段两处次序有别，保留两说。",
        "Two orderings occur in this paragraph. Both are preserved.",
    ),
    "戊戌": ("见金时另有取法。", "The passage gives a separate case for Metal."),
}


def lookup_tiaohou(day_stem: str, month_branch: str) -> dict:
    """Look up Qiong Tong Bao Jian by day stem and solar month branch. Return historical evidence, never a personal recommendation. Check scope and caveats."""
    if _catalog()["qtbj"]["files"][0]["sha256"] != _QTBJ_SHA:
        raise LookupError("Review monthly anchors for the new edition")
    heading = find_chart_references(day_stem, month_branch)["reference"]
    chapter = int(heading["chapter"])
    month = "寅卯辰巳午未申酉戌亥子丑".index(month_branch)
    anchor = _TIAOHOU[chapter][month % 3]
    pair = day_stem + month_branch
    if anchor is None:
        scope = "missing"
    elif pair in {"戊寅", "戊卯", "戊子", "戊丑"}:
        scope = "joint"
    elif pair in {"丁子", "己酉"}:
        scope = "conditional"
    elif chapter in {19, 26, 28} or pair == "己申":
        scope = "season"
    else:
        scope = "month"

    zh, en = _SCOPE[scope]
    if pair in _CAVEATS:
        a, b = _CAVEATS[pair]
        zh += a
        en += " " + b
    locator = passage = quote = None
    if anchor is not None:
        n, start, end = anchor
        locator = f"qtbj:{chapter:02}:{n}"
        passage = read_passage(locator)
        quote = passage["text"][start:end]
        if not quote or passage["title"] != heading["title"]:
            raise LookupError("Missing monthly evidence")
    return dict(
        day_stem=day_stem,
        month_branch=month_branch,
        month_name="正 二 三 四 五 六 七 八 九 十 十一 十二".split()[month] + "月",
        scope=scope,
        note_zh=zh,
        note_en=en,
        locator=locator,
        excerpt=quote,
        passage=passage,
        season_reference=heading,
    )
