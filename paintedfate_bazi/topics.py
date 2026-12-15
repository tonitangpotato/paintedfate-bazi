"""Offline concept retrieval. Curated comparisons and source text remain separate."""

from functools import lru_cache
from hashlib import sha256
import re

from .classics import _hit, _index, _norm, read_passage, search_classics

INDEX_VERSION = "concepts-1"
# Concept keys, recognition phrases, editorial notes, paragraph anchors.
# Anchor titles are never inferred from numeric order.
_TOPICS = {
    "月令": (
        (
            "月令",
            "提纲",
            "令星",
            "月支当令",
            "出生月份",
            "出生的月份",
            "month command",
            "month branch",
            "month of birth",
            "birth month",
        ),
        "《滴天髓》由月令追问哪一藏干用事。《三命通会》在讨论支中所藏时强调提纲。",
        "Di Tian Sui asks which hidden stem is active. San Ming Tong Hui stresses the month when discussing hidden stems.",
        ("dts:17:2", "smth:02:70"),
    ),
    "旺衰": (
        (
            "旺衰",
            "衰旺",
            "强弱",
            "得令",
            "失令",
            "得时",
            "失时",
            "身强身弱",
            "身旺身弱",
            "seasonal strength",
            "day master strength",
            "strong or weak",
            "in season",
        ),
        "《子平真诠》把得时与助力分开。《滴天髓》提醒，旺中可藏衰，衰中也可有旺。",
        "Zi Ping Zhen Quan distinguishes season from support. Di Tian Sui cautions that apparent strength can conceal weakness and vice versa.",
        ("zpzq:06:2", "dts:12:2"),
    ),
    "七杀": (
        (
            "七杀",
            "七煞",
            "偏官",
            "seven killings",
            "seven killers",
            "indirect officer",
            "qi sha",
            "qisha",
        ),
        "《渊海子平》点明七杀又名偏官，列出制伏等条件。《子平真诠》着重说明制得其宜时如何为用。",
        "Yuan Hai Zi Ping identifies the two names and lists conditions. Zi Ping Zhen Quan explains how restraint can make the influence useful.",
        ("yhzp:15:1", "zpzq:39:1"),
    ),
    "用神": (
        (
            "用神",
            "取用",
            "扶抑",
            "体用",
            "useful god",
            "useful element",
            "yong shen",
            "yongshen",
        ),
        "《子平真诠》从日干与月令的关系分格局。《滴天髓》此处讨论体用与扶抑的分寸。两段所问不同。",
        "Zi Ping Zhen Quan classifies patterns from the day stem and month. Di Tian Sui considers the balance of support and restraint.",
        ("zpzq:08:1", "dts:10:1"),
    ),
    "调候": (
        (
            "调候",
            "寒暖",
            "冷暖",
            "气候",
            "寒热",
            "climate adjustment",
            "seasonal adjustment",
            "cold and warmth",
            "tiao hou",
            "tiaohou",
        ),
        "《子平真诠》把气候与月令用神合看。《滴天髓》谈寒暖的限度。《穷通宝鉴》以早春之木举例，适用范围更窄。",
        "Zi Ping Zhen Quan considers climate alongside the month. Di Tian Sui discusses excess. Qiong Tong Bao Jian gives a narrower early-spring Wood example.",
        ("zpzq:14:1", "dts:16:1", "qtbj:03:1"),
    ),
    "伤官见官": (
        (
            "伤官见官",
            "伤官遇官",
            "伤官和正官",
            "伤官与正官",
            "hurting officer meets officer",
            "hurting officer and direct officer",
        ),
        "《渊海子平》论伤官未尽时见官的风险。《子平真诠》另列金水调候的例外，不能把前一句套用到所有命局。",
        "Yuan Hai Zi Ping warns about an unresolved configuration. Zi Ping Zhen Quan describes a Metal and Water exception tied to climate.",
        ("yhzp:10:2", "zpzq:14:3"),
    ),
    "食神生财": (
        (
            "食神生财",
            "食神与财",
            "食神和财",
            "食神",
            "eating god",
            "eating god produces wealth",
            "shi shen",
            "shishen",
        ),
        "《渊海子平》用甲、丙、戊说明相生。《子平真诠》进一步要求考察财有没有根。",
        "Yuan Hai Zi Ping illustrates generation through Jia, Bing and Wu. Zi Ping Zhen Quan also considers whether Wealth has roots.",
        ("yhzp:12:1", "zpzq:37:1"),
    ),
    "从格": (
        (
            "从格",
            "真从",
            "从化",
            "从弱",
            "弃命而从",
            "following pattern",
            "follow the dominant",
            "follow structure",
        ),
        "《滴天髓》列出真从所需的条件。《穷通宝鉴》这段限定在正二月甲木，不能推广到其他月份和日干。",
        "Di Tian Sui lists conditions for true following. The Qiong Tong Bao Jian example is limited to Jia Wood in the first two months.",
        ("dts:07:2", "qtbj:03:3"),
    ),
}


# Invalidate commentary if a reviewed paragraph moves or its wording changes.
_REVIEWED = {
    "月令": "1c531f77b921dae8b520c545da1a41921d724aaa17599a0905a19af6354960e9",
    "旺衰": "3787925ebca5db77d48a27b6291de53bbb652ff85c64615390fbe369028f4a68",
    "七杀": "836f996f61712fc97e5da79bb80859f22a300fbe79a53fa3fdacc638e8acc072",
    "用神": "88f2f1d406b786ec39eff3383a36e921f4b4a200d4e0c722db0241f67672ab17",
    "调候": "2e38549e97838c339c79d94e2d9746f96f583a4b5c3a77d8ebb56bbee4a77473",
    "伤官见官": "d7adc103bcae0058ae07a5e30f6eb14917695dfeaff5132db343e255ff465977",
    "食神生财": "ad635241aa5a4653bfbdf447ff1cada9fc429c260696e06b545405479c8eeeeb",
    "从格": "e8b1d780484050a60aa89afec38ea677f31165773621ee4c4ef09e3171f68859",
}


def _reviewed_passages(key):
    result = [dict(locator=r, **read_passage(r)) for r in _TOPICS[key][3]]
    digest = sha256("\n".join(p["text"] for p in result).encode()).hexdigest()
    if digest != _REVIEWED[key]:
        raise LookupError("Review topic passages against the current edition")
    return result


def _query(query):
    q = _norm(" ".join(query.casefold().split()))
    if not 1 <= len(q) <= 80:
        raise ValueError("Use 1–80 characters")
    return q


def _concepts(q):
    # Match whole English terms so e.g. 'officer' cannot match 'officers'.
    return frozenset(
        k
        for k, (terms, *_) in _TOPICS.items()
        if any(
            (re.search(r"\b" + re.escape(t) + r"\b", q) if t.isascii() else t in q)
            for t in terms
        )
    )


@lru_cache(maxsize=1)
def _vectors():
    # Sparse binary paragraph vectors. Editorial anchors add implicit concepts.
    anchors = {}
    patterns = {}
    for k, (terms, _, _, refs) in _TOPICS.items():
        _reviewed_passages(k)
        for ref in refs:
            anchors.setdefault(ref, set()).add(k)
        patterns[k] = re.compile(
            "|".join(re.escape(t) for t in terms if not t.isascii())
        )
    result = []
    for i, (book, _, row, n, _, title, body) in enumerate(_index()[0]):
        loc = f"{book}:{row['id']}:{n}"
        vector = anchors.get(loc, set()) | {
            k for k, p in patterns.items() if p.search(title) or p.search(body)
        }
        if vector:
            result.append((i, loc, frozenset(vector)))
    return tuple(result)


def search_topics(query: str, limit: int = 5) -> list[dict]:
    """Search Chinese or English topic phrases across the classics. Return passages, not predictions. Unrecognized terms use exact search."""
    q = _query(query)
    exact = search_classics(query, limit)
    wanted = _concepts(q)
    if not wanted or (exact and len(q) > 4):
        return [
            dict(h, retrieval="literal", concepts=[], index_version=INDEX_VERSION)
            for h in exact
        ]
    ranks = {h["locator"]: j for j, h in enumerate(exact)}
    corpus = _index()[0]
    scored = []
    for i, loc, vector in _vectors():
        if not wanted <= vector:
            continue
        sim = len(wanted) / (len(wanted) * len(vector)) ** 0.5
        bonus = max(
            (
                2 - 0.1 * _TOPICS[k][3].index(loc)
                for k in wanted
                if loc in _TOPICS[k][3]
            ),
            default=0,
        )
        score = sim + bonus + (0.25 / (1 + ranks[loc]) if loc in ranks else 0)
        scored.append((-score, i, loc))
    out = []
    for _, i, loc in sorted(scored)[:limit]:
        record = corpus[i]
        terms = [t for k in sorted(wanted) for t in _TOPICS[k][0] if not t.isascii()]
        offset = min((record[6].find(t) for t in terms if t in record[6]), default=0)
        h = _hit(*record[:5], offset, "topic")
        out.append(
            dict(
                h,
                retrieval="hybrid",
                concepts=sorted(wanted),
                index_version=INDEX_VERSION,
            )
        )
    return out


def compare_topics(query: str) -> dict:
    """Read a curated bilingual comparison for a single topic, with source passages. Unknown or multiple topics return no commentary."""
    keys = sorted(_concepts(_query(query)))
    if len(keys) != 1:
        return dict(status="ambiguous" if keys else "unknown", topics=keys, passages=[])
    key = keys[0]
    _, zh, en, refs = _TOPICS[key]
    return dict(
        status="matched",
        topics=keys,
        editorial_zh=zh,
        editorial_en=en,
        passages=_reviewed_passages(key),
        index_version=INDEX_VERSION,
    )
