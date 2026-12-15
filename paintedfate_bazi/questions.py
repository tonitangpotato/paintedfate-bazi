"""Bilingual question-to-passage routing. Evidence selection only, no prediction."""

import re
from .classics import _TERMS
from .engine import LunarUtil, _ten_god, chart_from_pillars
from .graph import _clean, explore_bazi, mentioned_terms

VERSION = "questions-1"

# Editorial reading paths. Recognize specific activities rather than menu labels.
_INTENTS = {
    "work": (
        "工作变动与职责",
        "career changes and responsibility",
        r"跳槽|换(?:工作|个工作|一份工作|岗|个方向)|转(?:职|行|岗)|升职|晋升|求职|找工作|面试|离职|辞职|升迁|升官|调岗|换公司|换份工作|找新工作|换职业|"
        r"\b(?:(?:change|changing|switch|switching|find|finding|quit|leave|leaving|move to) (?:my |a |the |to |another |new ){0,3}(?:jobs?|fields?|careers?|roles?|companies|employers?)|new job|job (?:change|offer|interview|search)|promotions?|promoted|resign|career change)\b",
        ("正官", "七杀", "正印", "偏印"),
    ),
    "income": (
        "收入与积蓄",
        "income and saving",
        r"薪水|收入|涨薪|加薪|工资|存钱|攒钱|留住钱|积蓄|财运|赚到的钱|赚钱|副业|结余|"
        r"\b(?:salary|income|earnings?|earning and saving|saving money|save (?:more |some )?money|savings|side hustle|pay raise)\b",
        ("正财", "偏财"),
    ),
    "study": (
        "学习与进修",
        "study and training",
        r"考研|求学|考试|进修|留学|考证|升学|读研|"
        r"\b(?:studying|study abroad|exams?|graduate school|certification|further education)\b",
        ("正印", "偏印", "食神"),
    ),
    "move": (
        "迁居与远行",
        "relocation and travel",
        r"搬家|搬迁|迁居|去外地|异地求学|出国|外派|移居|远行|换城市|"
        r"\b(?:relocat(?:e|ing|ion)|mov(?:e|ing) (?:abroad|away|house|overseas|to (?:a |another |the |new )?(?:new )?(?:city|country))|a move open doors|study(?:ing)? (?:abroad|away from home))\b",
        ("驿马",),
    ),
    "love": (
        "相识与相处",
        "meeting someone and relationships",
        r"恋爱|脱单|相亲|伴侣|遇见合适的人|遇到合适的人|感情|婚姻|结婚|缘分|"
        r"\b(?:dating|meet someone|romantic relationship|marriage|love last|life partner|marry|getting married)\b",
        ("桃花", "六合", "六冲"),
    ),
    "family": (
        "家人相处",
        "family relationships",
        r"和父母|与父母|父母相处|亲子关系|家庭关系|家人相处|和家人|家里有什么事|"
        r"\b(?:my parents|family relationships?|getting along with family|attention at home)\b",
        ("六合", "六冲"),
    ),
}
# Do not route high-stakes decisions or overtly negative contexts by keyword.
_SKIP = re.compile(
    r"疾病|生病|用药|手术|癌症|怀孕|寿命|事故|出行安全|投资|股票|炒股|买房|贷款|借贷|法律|诉讼|自杀|自残|"
    r"\b(?:medical|illness|surgery|diagnosis|pregnan\w*|accident|safety|suicide|invest\w*|stocks?|loans?|mortgage|legal|lawsuit)\b"
)
_NEG = re.compile(
    r"(?:不想|不打算|不考虑|不准备|不问|不谈|没想过|不需要|不是问|无意|没打算|不|别)(?:再|去|要)?$|"
    r"\b(?:not|never|don't|do not|no|without|no plans to|not planning to|don't want to|do not want to|not interested in|not asking about)(?: a| my)? $"
)
_POS = {
    "year": ("年", "year"),
    "month": ("月", "month"),
    "day": ("日", "day"),
    "hour": ("时", "hour"),
}


def _intents(q):
    found = []
    for key, (_, _, pattern, _) in _INTENTS.items():
        for m in re.finditer(pattern, q):
            if not _NEG.search(q[: m.start()]):
                found.append((m.start(), key))
                break
    return [key for _, key in sorted(found)]


def _years(q, solar_year):
    if solar_year is None:
        return []
    matches = []
    for m in re.finditer(
        r"(?<!\d)(?:19|20)\d{2}(?=年)|(?<!\d)(?:19|20)\d{2}\b|去年|今年|明年|\b(?:last|this|next) year\b",
        q,
    ):
        label = m[0]
        year = (
            int(label)
            if label.isdigit()
            else solar_year
            + {"去年": -1, "last year": -1, "明年": 1, "next year": 1}.get(label, 0)
        )
        if year not in matches:
            matches.append(year)
    return matches


def _facts(chart, year, decade):
    # Only read supplied pillars. Do not synthesize a missing hour or luck cycle.
    layers = [(p.position, p.ganzhi) for p in chart.pillars]
    labels = {k: (zh + "柱", en + " pillar") for k, (zh, en) in _POS.items()}
    if year:
        layers.insert(0, ("annual", LunarUtil.JIA_ZI[(year - 4) % 60]))
        labels["annual"] = (f"{year} 年流年", f"{year} annual pillar")
    if decade:
        layers.append(("decade", decade))
        labels["decade"] = ("当前大运", "current luck decade")
    for pos, pair in layers:
        zh, en = labels[pos]
        if pos != "day":
            yield _TERMS[_ten_god(chart.day_master, pair[0])][
                0
            ], pos, zh + "天干" + pair[0], f"stem {pair[0]} of the {en}"
        for p in chart.pillars:
            if p.position not in ("year", "day") or p.position == pos:
                continue
            for group, horse, peach in (
                ("寅午戌", "申", "卯"),
                ("巳酉丑", "亥", "午"),
                ("申子辰", "寅", "酉"),
                ("亥卯未", "巳", "子"),
            ):
                if p.branch in group and pair[1] in (horse, peach):
                    yield ("驿马" if pair[1] == horse else "桃花"), pos, labels[
                        p.position
                    ][0] + "地支" + p.branch + "与" + zh + "地支" + pair[
                        1
                    ], f"{p.branch} in the {labels[p.position][1]} and {pair[1]} in the {en}"
        for anchor in ("month", "day"):
            if anchor == pos:
                continue
            branch = next(p.branch for p in chart.pillars if p.position == anchor)
            both = {branch, pair[1]}
            for name, pairs in (
                ("六合", "子丑 寅亥 卯戌 辰酉 巳申 午未"),
                ("六冲", "子午 丑未 寅申 卯酉 辰戌 巳亥"),
            ):
                if any(both == set(s) for s in pairs.split()):
                    yield name, anchor + "_contact", labels[anchor][
                        0
                    ] + "地支" + branch + "与" + zh + "地支" + pair[
                        1
                    ], f"{branch} in the {labels[anchor][1]} and {pair[1]} in the {en}"
    for p in chart.pillars:
        for stem in p.hidden_stems:
            zh, en = labels[p.position]
            yield _TERMS[_ten_god(chart.day_master, stem)][
                0
            ], "hidden", zh + "地支" + p.branch + "中所藏的" + stem, f"{stem} hidden in {p.branch} in the {en}"


def select_paths(question, chart, solar_year=None, current_decade=None):
    """Return at most three distinct paths, prioritizing literal terms."""
    q = _clean(question.replace("’", "'"))
    if not 1 <= len(question.strip()) <= 400:
        raise ValueError("Use a question of 1–400 characters")
    if solar_year is not None and not 1900 <= solar_year <= 2050:
        raise ValueError("Invalid solar year")
    if current_decade is not None and current_decade not in LunarUtil.JIA_ZI:
        raise ValueError("Invalid luck pillar")
    picks = {term: dict(match="explicit") for term in mentioned_terms(q)[:3]}
    intents = _intents(q)
    if not intents or len(picks) == 3 or _SKIP.search(q):
        return picks
    years = _years(q, solar_year)
    # Never select one side of a comparison or extend a current decade into another year.
    year = (
        years[0]
        if len(years) == 1
        and 1900 <= years[0] <= 2050
        and abs(years[0] - solar_year) <= 1
        else None
    )
    decade = (
        current_decade
        if (
            years == [solar_year]
            or (
                not years
                and re.search(
                    r"最近|近期|现在|眼下|目前|\b(?:now|currently|lately)\b", q
                )
            )
        )
        else None
    )
    facts = list(_facts(chart, year, decade))
    for intent in intents:
        cn, en, _, wanted = _INTENTS[intent]
        candidates = [
            row
            for row in facts
            if row[0] in wanted
            and row[0] not in picks
            and (
                row[0] not in ("六合", "六冲")
                or row[1] == ("day_contact" if intent == "love" else "month_contact")
            )
        ]
        if candidates:
            term, pos, zh, english = min(
                candidates,
                key=lambda row: (
                    row[1] == "hidden",
                    row[1] not in ("annual", "decade"),
                    wanted.index(row[0]),
                ),
            )
            if term in {v[0] for v in _TERMS.values()}:
                en_term = next(v[1] for v in _TERMS.values() if v[0] == term)
                reason_zh = f"你问到{cn}。以{chart.day_master}为日主，{zh}为{term}。"
                reason_en = f"For {en}, {english} corresponds to {en_term} for a {chart.day_master} Day Master."
            else:
                reason_zh = f"你问到{cn}，可对照{zh}。"
                reason_en = f"For your question about {en}, see {english}."
            picks[term] = dict(
                match="chart",
                intent=intent,
                layer=pos,
                reason_zh=reason_zh,
                reason_en=reason_en,
            )
        if len(picks) == 3:
            return picks
    if year and "流年" not in picks:
        pair = LunarUtil.JIA_ZI[(year - 4) % 60]
        picks["流年"] = dict(
            match="timing",
            layer="annual",
            reason_zh=f"你问的年份按立春起算，对应 {year} 年{pair}。",
            reason_en=f"The requested solar year is {year} ({pair}), starting at Li Chun.",
        )
    if decade and "大运" not in picks and len(picks) < 3:
        picks["大运"] = dict(
            match="timing",
            layer="decade",
            reason_zh=f"命盘列出的当前大运为{decade}。",
            reason_en=f"The chart lists {decade} as the current luck decade.",
        )
    return picks


def find_question_references(
    question: str,
    pillars: list[str],
    solar_year: int | None = None,
    current_decade: str | None = None,
) -> list[dict]:
    """Find related passages for a Chinese or English question and 3–4 pillars in year/month/day/hour order. Optional solar_year is the current Li Chun year. Supply current_decade only when known. No predictions."""
    chart = chart_from_pillars(pillars)
    return [
        dict(**explore_bazi(term), **reason)
        for term, reason in select_paths(
            question, chart, solar_year, current_decade
        ).items()
    ]
