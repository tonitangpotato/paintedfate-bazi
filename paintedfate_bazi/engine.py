# SPDX-License-Identifier: Apache-2.0
"""Painted Fate | Offline Four Pillars calculation."""

from __future__ import annotations
from dataclasses import dataclass, field, asdict
from datetime import date, time, datetime, timedelta
from typing import Optional
import math
from lunar_python import Solar
from lunar_python.util import LunarUtil

STEMS = "甲乙丙丁戊己庚辛壬癸"
BRANCHES = "子丑寅卯辰巳午未申酉戌亥"
STEM_PINYIN: dict[str, str] = {
    "甲": "Jiǎ",
    "乙": "Yǐ",
    "丙": "Bǐng",
    "丁": "Dīng",
    "戊": "Wù",
    "己": "Jǐ",
    "庚": "Gēng",
    "辛": "Xīn",
    "壬": "Rén",
    "癸": "Guǐ",
}
BRANCH_PINYIN: dict[str, str] = {
    "子": "Zǐ",
    "丑": "Chǒu",
    "寅": "Yín",
    "卯": "Mǎo",
    "辰": "Chén",
    "巳": "Sì",
    "午": "Wǔ",
    "未": "Wèi",
    "申": "Shēn",
    "酉": "Yǒu",
    "戌": "Xū",
    "亥": "Hài",
}


def pinyin(han: str) -> str:
    return " ".join((STEM_PINYIN.get(ch) or BRANCH_PINYIN.get(ch) or ch for ch in han))


STEM_INFO: dict[str, tuple[str, str]] = {
    "甲": ("Wood", "yang"),
    "乙": ("Wood", "yin"),
    "丙": ("Fire", "yang"),
    "丁": ("Fire", "yin"),
    "戊": ("Earth", "yang"),
    "己": ("Earth", "yin"),
    "庚": ("Metal", "yang"),
    "辛": ("Metal", "yin"),
    "壬": ("Water", "yang"),
    "癸": ("Water", "yin"),
}
BRANCH_HIDDEN: dict[str, list[str]] = {
    "子": ["癸"],
    "丑": ["己", "癸", "辛"],
    "寅": ["甲", "丙", "戊"],
    "卯": ["乙"],
    "辰": ["戊", "乙", "癸"],
    "巳": ["丙", "庚", "戊"],
    "午": ["丁", "己"],
    "未": ["己", "丁", "乙"],
    "申": ["庚", "壬", "戊"],
    "酉": ["辛"],
    "戌": ["戊", "辛", "丁"],
    "亥": ["壬", "甲"],
}
BRANCH_ELEMENT: dict[str, str] = {
    "子": "Water",
    "丑": "Earth",
    "寅": "Wood",
    "卯": "Wood",
    "辰": "Earth",
    "巳": "Fire",
    "午": "Fire",
    "未": "Earth",
    "申": "Metal",
    "酉": "Metal",
    "戌": "Earth",
    "亥": "Water",
}
BRANCH_SEASON: dict[str, str] = {
    "寅": "spring",
    "卯": "spring",
    "辰": "spring",
    "巳": "summer",
    "午": "summer",
    "未": "summer",
    "申": "autumn",
    "酉": "autumn",
    "戌": "autumn",
    "亥": "winter",
    "子": "winter",
    "丑": "winter",
}
GENERATES = {
    "Wood": "Fire",
    "Fire": "Earth",
    "Earth": "Metal",
    "Metal": "Water",
    "Water": "Wood",
}
CONTROLS = {
    "Wood": "Earth",
    "Earth": "Water",
    "Water": "Fire",
    "Fire": "Metal",
    "Metal": "Wood",
}
ELEMENT_CN = {"Wood": "木", "Fire": "火", "Earth": "土", "Metal": "金", "Water": "水"}
ELEMENT_TONE = {"Earth": "宫", "Metal": "商", "Wood": "角", "Fire": "徵", "Water": "羽"}
SUPPORTED_YEARS = range(1900, 2051)


class ChartError(ValueError):
    """Invalid input for a chart."""


@dataclass(frozen=True)
class Pillar:
    position: str
    stem: str
    branch: str
    stem_element: str
    stem_polarity: str
    branch_element: str
    hidden_stems: list[str]
    ten_god: Optional[str]
    nayin: str

    @property
    def ganzhi(self) -> str:
        return self.stem + self.branch


@dataclass(frozen=True)
class LuckPillar:
    index: int
    start_age: int
    end_age: int
    start_year: int
    ganzhi: str
    stem: str
    branch: str
    stem_element: str


@dataclass(frozen=True)
class ElementCount:
    wood: int = 0
    fire: int = 0
    earth: int = 0
    metal: int = 0
    water: int = 0

    def as_dict(self) -> dict[str, int]:
        return {
            "Wood": self.wood,
            "Fire": self.fire,
            "Earth": self.earth,
            "Metal": self.metal,
            "Water": self.water,
        }


@dataclass(frozen=True)
class SeasonRelation:
    season_element: str
    day_master_element: str
    kind: str
    phrase_cn: str
    phrase_en: str


@dataclass
class Chart:
    pillars: list[Pillar]
    day_master: str
    day_master_element: str
    day_master_polarity: str
    month_branch: str
    season: str
    season_relation: SeasonRelation
    element_counts: dict[str, int]
    element_weights: dict[str, int]
    luck_pillars: list[LuckPillar]
    zodiac: str
    lunar_zodiac: str
    xun_kong: str
    hour_omitted: bool
    solar_corrected: bool
    true_solar_offset_min: int
    longitude_offset_min: float
    equation_of_time_min: float
    solar_moved_hour_pillar: bool
    tone: str
    birth: dict

    def to_dict(self) -> dict:
        d = asdict(self)
        d["pillars"] = [{**asdict(p), "ganzhi": p.ganzhi} for p in self.pillars]
        return d


def equation_of_time_minutes(d: date) -> float:
    """Apparent minus mean solar time, in minutes."""
    jd = d.toordinal() + 1721424.5 + 0.5
    t = (jd - 2451545.0) / 36525.0
    l0 = (280.46646 + t * (36000.76983 + t * 0.0003032)) % 360.0
    m = 357.52911 + t * (35999.05029 - 0.0001537 * t)
    mr = math.radians(m)
    e = 0.016708634 - t * (4.2037e-05 + 1.267e-07 * t)
    eps = (
        23.0
        + (26.0 + (21.448 - t * (46.815 + t * (0.00059 - t * 0.001813))) / 60.0) / 60.0
    )
    y = math.tan(math.radians(eps / 2.0)) ** 2
    l0r = math.radians(l0)
    minutes = 4.0 * math.degrees(
        y * math.sin(2.0 * l0r)
        - 2.0 * e * math.sin(mr)
        + 4.0 * e * y * math.sin(mr) * math.cos(2.0 * l0r)
        - 0.5 * y * y * math.sin(4.0 * l0r)
        - 1.25 * e * e * math.sin(2.0 * mr)
    )
    return minutes


def solar_offset_minutes(lon: float, tz_offset_hours: float, d: date) -> int:
    """Rounded offset from local civil time to true solar time."""
    meridian = tz_offset_hours * 15.0
    return round((lon - meridian) * 4.0 + equation_of_time_minutes(d))


STAR_TRIADS = {
    frozenset("寅午戌"): {"peach": "卯", "travel": "申", "canopy": "戌"},
    frozenset("巳酉丑"): {"peach": "午", "travel": "亥", "canopy": "丑"},
    frozenset("申子辰"): {"peach": "酉", "travel": "寅", "canopy": "辰"},
    frozenset("亥卯未"): {"peach": "子", "travel": "巳", "canopy": "未"},
}

STAR_NAMES = {"peach": "桃花", "travel": "驿马", "canopy": "华盖"}


def star_rules(pillars):
    """Chart order within each star, traditional table order across stars."""
    anchors = [p for p in pillars if p.position in ("year", "day")]
    for group, targets in STAR_TRIADS.items():
        for key, branch in targets.items():
            for anchor in anchors:
                if anchor.branch in group:
                    yield key, anchor, branch


def star_matches(pillars, target):
    """A branch lookup only. No Na Yin or biographical inference."""
    for key, anchor, branch in star_rules(pillars):
        if target == branch:
            yield key, anchor


def symbolic_stars(pillars, annual=()):
    """Year/day branch lookup. Never infer a life event or a missing hour."""
    result = {key: dict(name=name, rules=[], natal=[], years=[])
              for key, name in STAR_NAMES.items()}
    for key, anchor, target in star_rules(pillars):
        result[key]["rules"].append(dict(position=anchor.position, branch=anchor.branch, target=target))
    annual = list(annual)
    for entry in result.values():
        targets = {rule["target"] for rule in entry["rules"]}
        entry["natal"] = [p.position for p in pillars if p.branch in targets]
        entry["years"] = [year for year, pair in annual if pair[1] in targets]
    return result


def _ten_god(day_stem: str, other: str) -> str:
    """Return a stable relationship key for another stem relative to the day stem."""
    de, dp = STEM_INFO[day_stem]
    oe, op = STEM_INFO[other]
    same_polarity = dp == op
    if oe == de:
        return "bijian" if same_polarity else "jiecai"
    if GENERATES[de] == oe:
        return "shishen" if same_polarity else "shangguan"
    if CONTROLS[de] == oe:
        return "piancai" if same_polarity else "zhengcai"
    if CONTROLS[oe] == de:
        return "qisha" if same_polarity else "zhengguan"
    if GENERATES[oe] == de:
        return "pianyin" if same_polarity else "zhengyin"
    raise AssertionError("unreachable ten-god combination")


def _lunar_zodiac(birth_date: date, chart_zodiac: str) -> str:
    from lunar_python import Solar

    lunar = (
        Solar.fromYmd(birth_date.year, birth_date.month, birth_date.day)
        .getLunar()
        .getYearShengXiao()
    )
    return lunar if lunar != chart_zodiac else ""


def _season_relation(season_el: str, dm_el: str) -> SeasonRelation:
    if season_el == dm_el:
        kind, en = ("same", f"{season_el} reinforces {dm_el}")
    elif CONTROLS[season_el] == dm_el:
        kind, en = ("controls", f"{season_el} controls {dm_el}")
    elif CONTROLS[dm_el] == season_el:
        kind, en = ("drains", f"{dm_el} controls {season_el}")
    elif GENERATES[season_el] == dm_el:
        kind, en = ("supports", f"{season_el} generates {dm_el}")
    else:
        kind, en = ("generates", f"{dm_el} generates {season_el}")
    verb = {
        "controls": "克",
        "supports": "生",
        "generates": "生",
        "drains": "克",
        "same": "同",
    }[kind]
    a, b = (
        (season_el, dm_el)
        if kind in ("controls", "supports", "same")
        else (dm_el, season_el)
    )
    return SeasonRelation(
        season_element=season_el,
        day_master_element=dm_el,
        kind=kind,
        phrase_cn=f"{ELEMENT_CN[a]}{verb}{ELEMENT_CN[b]}",
        phrase_en=en,
    )


class Readings:
    """Compare solar terms at the same instant in UTC+8. Use the local, optionally solar-corrected clock for day and hour."""

    __slots__ = ("local", "term", "converted")

    def __init__(
        self,
        naive: datetime,
        tz_offset_hours: Optional[float],
        clock: Optional[datetime] = None,
    ):
        self.local = Solar.fromYmdHms(
            naive.year, naive.month, naive.day, naive.hour, naive.minute, 0
        ).getLunar()
        clock = clock or naive
        if tz_offset_hours is None:
            self.term = self.local
            self.converted = False
        else:
            bj = clock + timedelta(hours=8 - tz_offset_hours)
            self.term = Solar.fromYmdHms(
                bj.year, bj.month, bj.day, bj.hour, bj.minute, 0
            ).getLunar()
            self.converted = True

    @property
    def year_gz(self) -> str:
        return self.term.getEightChar().getYear()

    @property
    def month_gz(self) -> str:
        return self.term.getEightChar().getMonth()

    @property
    def month_branch(self) -> str:
        return self.month_gz[1]

    @property
    def year_hide(self) -> list:
        return self.term.getEightChar().getYearHideGan()

    @property
    def month_hide(self) -> list:
        return self.term.getEightChar().getMonthHideGan()

    @property
    def year_nayin(self) -> str:
        return self.term.getEightChar().getYearNaYin()

    @property
    def month_nayin(self) -> str:
        return self.term.getEightChar().getMonthNaYin()

    @property
    def zodiac(self) -> str:
        return _zodiac_of(self.year_gz)

    def luck(self, gender: str):
        return self.term.getEightChar().getYun(1 if gender == "male" else 0)

    @property
    def day_gz(self) -> str:
        return self.local.getEightChar().getDay()

    @property
    def day_hide(self) -> list:
        return self.local.getEightChar().getDayHideGan()

    @property
    def day_nayin(self) -> str:
        return self.local.getEightChar().getDayNaYin()

    @property
    def hour_gz(self) -> str:
        return self.local.getEightChar().getTime()

    @property
    def hour_hide(self) -> list:
        return self.local.getEightChar().getTimeHideGan()

    @property
    def hour_nayin(self) -> str:
        return self.local.getEightChar().getTimeNaYin()

    @property
    def xun_kong(self) -> str:
        return self.local.getEightChar().getDayXunKong()


def compute_chart(
    birth_date: date,
    birth_time: Optional[time] = None,
    *,
    lon: Optional[float] = None,
    tz_offset_hours: Optional[float] = None,
    gender: str = "male",
    late_zi_advances_day: bool = True,
) -> Chart:
    """Compute a chart from local civil time. Omit time for a three-pillar chart. The default day boundary is 23:00."""
    if birth_date.year not in SUPPORTED_YEARS:
        raise ChartError(
            f"Year {birth_date.year} outside supported range {SUPPORTED_YEARS.start}-{SUPPORTED_YEARS.stop - 1}"
        )
    hour_omitted = birth_time is None
    offset = 0
    corrected = False
    lon_min = 0.0
    eot_min = 0.0
    if birth_time is not None and lon is not None and (tz_offset_hours is not None):
        offset = solar_offset_minutes(lon, tz_offset_hours, birth_date)
        lon_min = round((lon - tz_offset_hours * 15.0) * 4.0, 1)
        eot_min = round(equation_of_time_minutes(birth_date), 1)
        corrected = True
    naive = datetime.combine(birth_date, birth_time or time(12, 0))
    adjusted = naive + timedelta(minutes=offset) if corrected else naive
    r = Readings(adjusted, tz_offset_hours, clock=naive)
    year_gz, month_gz = (r.year_gz, r.month_gz)
    year_hide, month_hide = (r.year_hide, r.month_hide)
    year_nayin, month_nayin = (r.year_nayin, r.month_nayin)
    day_override: str | None = None
    if late_zi_advances_day and birth_time is not None and (adjusted.hour >= 23):
        nxt = adjusted + timedelta(days=1)
        nec = (
            Solar.fromYmdHms(nxt.year, nxt.month, nxt.day, 12, 0, 0)
            .getLunar()
            .getEightChar()
        )
        day_override = nec.getDayGan() + nec.getDayZhi()
    day_gz = day_override or r.day_gz
    lunar_zodiac = _lunar_zodiac(birth_date, _zodiac_of(year_gz))
    day_hidden = BRANCH_HIDDEN[day_gz[1]] if day_override else r.day_hide
    raw = [
        ("year", year_gz, year_hide, year_nayin),
        ("month", month_gz, month_hide, month_nayin),
        ("day", day_gz, day_hidden, r.day_nayin),
    ]
    if not hour_omitted:
        raw.append(("hour", r.hour_gz, r.hour_hide, r.hour_nayin))
    moved = False
    if corrected and (not hour_omitted):
        moved = Readings(naive, tz_offset_hours).hour_gz != r.hour_gz
    month_branch = r.month_branch
    luck: list[LuckPillar] = []
    try:
        yun = r.luck(gender)
        for i, dy in enumerate(yun.getDaYun()[:9]):
            gz = dy.getGanZhi()
            if not gz:
                continue
            luck.append(
                LuckPillar(
                    index=i,
                    start_age=dy.getStartYear() - birth_date.year,
                    end_age=dy.getStartYear() - birth_date.year + 9,
                    start_year=dy.getStartYear(),
                    ganzhi=gz,
                    stem=gz[0],
                    branch=gz[1],
                    stem_element=STEM_INFO[gz[0]][0],
                )
            )
    except Exception:
        luck = []
    return _assemble(
        raw,
        month_branch,
        luck=luck,
        zodiac=_zodiac_of(year_gz),
        lunar_zodiac=lunar_zodiac,
        xun_kong=r.xun_kong,
        hour_omitted=hour_omitted,
        solar_corrected=corrected,
        true_solar_offset_min=offset,
        longitude_offset_min=lon_min,
        equation_of_time_min=eot_min,
        solar_moved_hour_pillar=moved,
        birth={
            "date": birth_date.isoformat(),
            "time": birth_time.isoformat(timespec="minutes") if birth_time else None,
            "lon": lon,
            "tz_offset_hours": tz_offset_hours,
            "gender": gender,
        },
    )


def _zodiac_of(year_gz: str) -> str:
    return LunarUtil.SHENGXIAO[LunarUtil.ZHI.index(year_gz[1])]


def _assemble(
    raw,
    month_branch: str,
    *,
    luck: list[LuckPillar],
    zodiac: str,
    lunar_zodiac: str,
    xun_kong: str,
    hour_omitted: bool,
    solar_corrected: bool,
    true_solar_offset_min: int,
    longitude_offset_min: float,
    equation_of_time_min: float,
    solar_moved_hour_pillar: bool,
    birth: dict,
) -> Chart:
    day_stem = next((gz for position, gz, _, _ in raw if position == "day"))[0]
    dm_element, dm_polarity = STEM_INFO[day_stem]
    pillars: list[Pillar] = []
    for position, gz, hidden, nayin in raw:
        stem, branch = (gz[0], gz[1])
        el, pol = STEM_INFO[stem]
        pillars.append(
            Pillar(
                position=position,
                stem=stem,
                branch=branch,
                stem_element=el,
                stem_polarity=pol,
                branch_element=BRANCH_ELEMENT[branch],
                hidden_stems=list(hidden),
                ten_god=None if position == "day" else _ten_god(day_stem, stem),
                nayin=nayin,
            )
        )
    counts = {"Wood": 0, "Fire": 0, "Earth": 0, "Metal": 0, "Water": 0}
    weights = {"Wood": 0, "Fire": 0, "Earth": 0, "Metal": 0, "Water": 0}
    for p in pillars:
        counts[p.stem_element] += 1
        counts[p.branch_element] += 1
        weights[p.stem_element] += 1
        for hs in p.hidden_stems:
            weights[STEM_INFO[hs][0]] += 1
    season_el = BRANCH_ELEMENT[month_branch]
    return Chart(
        pillars=pillars,
        day_master=day_stem,
        day_master_element=dm_element,
        day_master_polarity=dm_polarity,
        month_branch=month_branch,
        season=BRANCH_SEASON[month_branch],
        season_relation=_season_relation(season_el, dm_element),
        element_counts=counts,
        element_weights=weights,
        luck_pillars=luck,
        zodiac=zodiac,
        lunar_zodiac=lunar_zodiac,
        xun_kong=xun_kong,
        hour_omitted=hour_omitted,
        solar_corrected=solar_corrected,
        true_solar_offset_min=true_solar_offset_min,
        longitude_offset_min=longitude_offset_min,
        equation_of_time_min=equation_of_time_min,
        solar_moved_hour_pillar=solar_moved_hour_pillar,
        tone=ELEMENT_TONE[dm_element],
        birth=birth,
    )


def chart_from_pillars(pillars: list[str], *, gender: str = "male") -> Chart:
    """Compute structural facts from three or four ordered pillar names, without inferring a birth date."""
    if len(pillars) not in (3, 4):
        raise ChartError(f"expected 3 or 4 pillars, got {len(pillars)}")
    for gz in pillars:
        if gz not in LunarUtil.JIA_ZI:
            raise ChartError(f"{gz!r} is not one of the sixty 干支")
    raw = [
        (position, gz, list(BRANCH_HIDDEN[gz[1]]), LunarUtil.NAYIN[gz])
        for position, gz in zip(("year", "month", "day", "hour"), pillars)
    ]
    zodiac = _zodiac_of(pillars[0])
    return _assemble(
        raw,
        pillars[1][1],
        luck=[],
        zodiac=zodiac,
        lunar_zodiac="",
        xun_kong=LunarUtil.getXunKong(pillars[2]),
        hour_omitted=len(pillars) == 3,
        solar_corrected=False,
        true_solar_offset_min=0,
        longitude_offset_min=0.0,
        equation_of_time_min=0.0,
        solar_moved_hour_pillar=False,
        birth={"date": None, "time": None, "pillars": list(pillars), "gender": gender},
    )
