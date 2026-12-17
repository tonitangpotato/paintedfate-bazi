"""Edition-bound reading paths. Edges are editorial, not chart deductions."""

import re
from hashlib import sha256
from .classics import _norm, read_passage

GRAPH_VERSION = "reading-paths-2"
# (category, English label, aliases, locator, anchor, two editorial reading notes)
_NODES = {
    "比肩": (
        "gods",
        "Companion Star",
        "比肩星|bi jian|bijian",
        "zpzq:06:2",
        "比肩",
        "此处比较天干比肩与地支根气的助力。",
        "This passage compares a peer stem with roots in the branches.",
    ),
    "劫财": (
        "gods",
        "Rob Wealth",
        "jie cai|jiecai",
        "yhzp:20:1",
        "劫财",
        "书中以乙见甲为例，说明同五行而阴阳有别。",
        "The example pairs Yi and Jia, both Wood but of opposite polarity.",
    ),
    "食神": (
        "gods",
        "Eating God",
        "shi shen|shishen",
        "zpzq:37:1",
        "食神",
        "此处谈食神生财，还要看财有没有根。",
        "The passage asks whether Wealth has roots when supported by the Eating God.",
    ),
    "伤官": (
        "gods",
        "Hurting Officer",
        "shang guan|shangguan",
        "zpzq:41:1",
        "伤官",
        "论伤官时，书中同时衡量气候和强弱。",
        "The discussion weighs climate and strength together.",
    ),
    "正财": (
        "gods",
        "Direct Wealth",
        "zheng cai|zhengcai",
        "yhzp:13:1",
        "正财",
        "此处从阴阳配合说起，再问日主能否任财。",
        "The text considers polarity and the Day Master’s capacity to bear Wealth.",
    ),
    "偏财": (
        "gods",
        "Indirect Wealth",
        "pian cai|piancai",
        "smth:05:104",
        "偏財",
        "书中以甲见戊为例，讨论财与同辈的关系。",
        "The Jia and Wu example introduces Wealth and its relation to peers.",
    ),
    "正官": (
        "gods",
        "Direct Officer",
        "zheng guan|zhengguan",
        "yhzp:14:1",
        "正官",
        "书中以甲见辛举例，讨论官星的阴阳关系。",
        "Jia meeting Xin illustrates the polarity of Direct Officer.",
    ),
    "七杀": (
        "gods",
        "Seven Killings",
        "偏官|七煞|qi sha|qisha|indirect officer|seven killers",
        "yhzp:15:1",
        "亦名偏官",
        "此处七杀又称偏官，书中另列制伏等条件。",
        "The text gives Indirect Officer as another name and discusses restraint.",
    ),
    "正印": (
        "gods",
        "Direct Resource",
        "zheng yin|zhengyin",
        "zpzq:16:2",
        "正印",
        "以甲生辰月为例，说明癸透干时如何看正印。",
        "The example considers Gui emerging for a Jia day in the Chen month.",
    ),
    "偏印": (
        "gods",
        "Indirect Resource",
        "pian yin|pianyin",
        "zpzq:08:4",
        "偏印",
        "文中把偏印与食神放在月令格局里辨别。",
        "The text places Indirect Resource and Eating God in the month’s pattern.",
    ),
    "格局": (
        "patterns",
        "Chart pattern",
        "命局格局|geju|ge ju",
        "dts:06:1",
        "格局",
        "此处把财官印绶与食伤放在一起考察。",
        "The passage considers Wealth, Officer, Resource and output together.",
    ),
    "从格": (
        "patterns",
        "Following pattern",
        "真从|从化|从弱|following structure",
        "dts:07:2",
        "真從",
        "此段要求先辨日主是否还有生扶，身弱本身不足以定从。",
        "First check whether the Day Master still receives support. Weakness alone does not establish following.",
    ),
    "官格": (
        "patterns",
        "Officer pattern",
        "正官格",
        "zpzq:09:1",
        "官格",
        "官格的例子同时看财印和刑冲破害。",
        "This example weighs Wealth, Resource and branch interactions.",
    ),
    "财格": (
        "patterns",
        "Wealth pattern",
        "正财格|偏财格",
        "zpzq:33:1",
        "财为我克",
        "论财格可从财与日主、官星的关系读起。",
        "Start with Wealth in relation to the Day Master and Officer.",
    ),
    "驿马": (
        "stars",
        "Traveling Horse",
        "驿马星|travelling horse|travel horse|yi ma",
        "smth:03:40",
        "驛馬",
        "此段从三合推驿马，不能据此断定一定迁居。",
        "The derivation starts with three harmonies. A move is not guaranteed.",
    ),
    "桃花": (
        "stars",
        "Peach Blossom",
        "咸池|桃花煞|tao hua|xian chi",
        "smth:02:234",
        "桃花煞",
        "咸池在这段也称桃花煞。古人的褒贬不能用来评判个人品行。",
        "This passage also calls Xian Chi Peach Blossom. Historical judgments do not establish character.",
    ),
    "天乙贵人": (
        "stars",
        "Heavenly Nobleman",
        "天乙贵神|tian yi gui ren|tianyi nobleman",
        "smth:03:66",
        "天乙",
        "此处借星象解释天乙的来历，无法据此确定某位相助者。",
        "The celestial imagery explains the name without identifying a specific helper.",
    ),
    "羊刃": (
        "stars",
        "Goat Blade",
        "阳刃|yang ren|yang blade",
        "smth:03:174",
        "羊刃",
        "书中从禄与刃的位置关系解释名称。",
        "The text explains the name through the position of the Blade relative to Lu.",
    ),
    "华盖": (
        "stars",
        "Canopy",
        "华盖星|华葢|hua gai",
        "smth:02:231",
        "華葢",
        "此段从三合的末位谈华盖。",
        "The Canopy is discussed through the final position in a triple combination.",
    ),
    "六合": (
        "branches",
        "Six harmonies",
        "地支六合|six combinations",
        "smth:02:226",
        "子合丑",
        "子与丑是文中的一对六合。",
        "Zi and Chou illustrate a paired combination.",
    ),
    "三合": (
        "branches",
        "Three harmonies",
        "三合局|triple combination",
        "smth:02:228",
        "申子辰",
        "书中以申子辰等三支成组说明三合。",
        "Shen, Zi and Chen illustrate a three-branch grouping.",
    ),
    "六冲": (
        "branches",
        "Six clashes",
        "相冲|地支冲|地支相冲|六沖|branch clash",
        "smth:02:258",
        "子午對衝",
        "文中以子午对冲说明地支相对的位置。",
        "Zi and Wu illustrate opposite branch positions.",
    ),
    "三刑": (
        "branches",
        "Three punishments",
        "相刑|地支刑|branch punishment",
        "smth:02:245",
        "三刑",
        "此段将三刑的取法与三合并论。",
        "The passage relates punishments to triple combinations.",
    ),
    "六害": (
        "branches",
        "Six harms",
        "相害|地支害|branch harm",
        "smth:02:236",
        "六害",
        "此段从六合解释六害，以子未为例。",
        "The text relates harm to paired combinations using Zi and Wei.",
    ),
    "大运": (
        "timing",
        "Luck decade",
        "十年运|大运流转|da yun|dayun|decade luck|luck pillar|ten-year luck",
        "dts:09:2",
        "大運",
        "书中把大运比作途经的地方，强调要与原局合看。",
        "The decade is compared to terrain traversed and read alongside the natal chart.",
    ),
    "流年": (
        "timing",
        "Annual luck",
        "太岁|岁运|流年运势|liu nian|liunian|annual pillar|yearly luck",
        "smth:02:135",
        "逐年輪轉",
        "书中分出生之年与逐年轮转的太岁。问流年时应分清两者。",
        "The passage distinguishes the birth year from the year currently passing.",
    ),
    "月令": (
        "principles",
        "Month command",
        "提纲|月支当令|month branch",
        "dts:17:2",
        "令星",
        "此段从月令追问哪一藏干用事。",
        "The text asks which hidden stem is active in the month.",
    ),
    "旺衰": (
        "principles",
        "Seasonal strength",
        "得令|衰旺|身强身弱|day master strength",
        "zpzq:06:2",
        "旺衰",
        "得时和得到其他干支的助力须分别考察。",
        "Seasonal timing and support from other stems and branches are considered separately.",
    ),
    "用神": (
        "principles",
        "Useful god",
        "扶抑|取用|useful element|yong shen",
        "zpzq:08:1",
        "用神",
        "此段以日干配月令分格局，和扶抑取用的口径有别。",
        "This passage classifies patterns from the month and day stem, distinct from balancing strength.",
    ),
    "调候": (
        "principles",
        "Climate adjustment",
        "寒暖|调候用神|tiao hou|tiaohou",
        "zpzq:14:1",
        "气候",
        "此处把月令与气候合看。",
        "The text considers the month alongside climate.",
    ),
}

_DIGESTS = {
    "zpzq:06:2": "f38adc4ed81647c798880f89f210f616f666cccd098d8cdde0c201aa9348ee97",
    "yhzp:20:1": "18e484f0156067e1a321498425c7e25f8b0f6fd808251354e368baf4daacb6da",
    "zpzq:37:1": "aa643ae5a29aee0e20477884da9172c573e4389f92edf4ba4803c1ac3b200dbc",
    "zpzq:41:1": "f1ba1e1d199f78df4451f96333a3bdb1a3a5e0188e87b4d8a31c2fbdb5e3a02e",
    "yhzp:13:1": "3f34515425d2cfe9012008792d3c08d604c4fea343daa155552595ca2e0e7b3a",
    "smth:05:104": "cc01f2b0f6cbac334389fa36b8814a8073c4bbf7658ca281f6c60f275dbf0f6b",
    "yhzp:14:1": "ec304aa459292395a7f76f465bfc8b4013e20caa73bbd00ba0a7d0af67a01505",
    "yhzp:15:1": "100780bd0e4ed5cc6759d0a8f7a16f27834e4dca2863a7a2d674ad6e6f3e16fa",
    "zpzq:16:2": "1be24330f7e741b8b6d39dc617b06481005e135df46bc3aae3cc7d60eb034832",
    "zpzq:08:4": "5ff7faed442aeee159625fbfdff282241e31de4d0e91bf883bea5072c10f379a",
    "dts:06:1": "10b1d961baafd8fdbbfeaaca3015d1adf0ec65a27c150992f1f11c69c96fef8b",
    "dts:07:2": "641046a0620eeb86e01279c3a4201e9e1d9364ac8ba4f0c25d1f79a728840667",
    "zpzq:09:1": "78ff6f5862b403d2d911ad4d9d2515c886737a884e03e699a7eb5148283a5859",
    "zpzq:33:1": "095cc76f3e5843a2ad47390c6bdcc2da49e6618f0ebb0b4010b0f7a4c2398488",
    "smth:03:40": "c637bef789872169cffec30667adebff26209f614090202026b05f280cca5f1e",
    "smth:02:234": "d282e5d08df37232f00e8caac45d3b35caa12427815ac08cddc909c5089776b4",
    "smth:03:66": "18a407eeb6556f88acc2a2de4a076a6ae90b3549c073e245301ca0139de13010",
    "smth:03:174": "4445352bfeb1b6ea23f02eef6114200536c8905d070cf0488b9d86ea178568c4",
    "smth:02:231": "7979d153d7ccc968e54580fcbce84ffa9356c31e2255328d72758599fef6815d",
    "smth:02:226": "c9ddad0aef41b509cd66c8767a552fa27e4b6e906c5acf9dcfe096304e00a3c8",
    "smth:02:228": "cc7147293af05e41a152c1ac09676c8ed453c7d8b785b442c911302b190e8f22",
    "smth:02:258": "17c5cce842342f0ff2a8d6564bc24e9b41809b653f4f4e4601ed4a6ce2deeac3",
    "smth:02:245": "7caa5bc0262e9f2a48dace556e957e628252630403b7ec69c25315b18e248cd5",
    "smth:02:236": "15eac9fb52d6899c1f8be8ca20665aa8b8c42b21100c53687dbab064cab3a70e",
    "dts:09:2": "9e947985c5df7e8206515fb9512a131da82f78425d54e516b03e74ff5856f8e9",
    "smth:02:135": "bb34a49a079e4265a48c3e8cfb9e32c87d9348920b41afce66212c52d8e09ee4",
    "dts:17:2": "cc78c96fb991fd5310e731cc1be3691980b4eb85db3ae4164955b77bd90c449a",
    "zpzq:08:1": "8ef77a7cc82a305d3658400046d2f60d59632f33483c8fb69d410e53bc51e504",
    "zpzq:14:1": "2c44796234f651e8e91eb9c7c3bc55558b5b6c84711e4a86e8e04bb507303aba",
}

# Undirected navigation paths. They do not assert co-occurrence or causality.
_PATHS = {
    "contrast": (
        "比肩 劫财",
        "食神 伤官",
        "正官 七杀",
        "正印 偏印",
        "正财 偏财",
        "大运 流年",
        "六合 三合",
        "六冲 六合",
        "三刑 六害",
    ),
    "read_with": (
        "格局 月令",
        "格局 从格",
        "格局 官格",
        "格局 财格",
        "官格 正官",
        "财格 正财",
        "财格 偏财",
        "月令 旺衰",
        "旺衰 从格",
        "月令 用神",
        "用神 调候",
        "大运 格局",
        "比肩 旺衰",
        "偏印 食神",
        "劫财 正财",
        "食神 正财",
        "伤官 正官",
        "正印 正官",
        "羊刃 七杀",
        "三合 驿马",
        "三合 华盖",
        "三合 三刑",
        "六合 六害",
        "六冲 三刑",
        "桃花 驿马",
        "天乙贵人 华盖",
        "调候 伤官",
        "流年 六冲",
    ),
}
_COMPARE = {
    "食神": "食神生财",
    "伤官": "伤官见官",
    **{k: k for k in ("七杀", "月令", "旺衰", "用神", "调候", "从格")},
}


def _clean(s):
    return _norm(" ".join(s.casefold().split()))


_ALIASES = {
    _clean(t): name
    for name, (_, en, aliases, *_) in _NODES.items()
    for t in [name, en, *aliases.split("|")]
}
_PATTERN = re.compile(
    "|".join(
        (r"(?<![a-z])" + re.escape(t) + r"(?![a-z])" if t.isascii() else re.escape(t))
        for t in sorted(_ALIASES, key=len, reverse=True)
    )
)


def mentioned_terms(text: str) -> list[str]:
    """Only explicitly named terms. Preserve first mention, longest alias first."""
    return list(dict.fromkeys(_ALIASES[m[0]] for m in _PATTERN.finditer(_clean(text))))


def list_bazi_terms() -> list[dict]:
    """List the bilingual labels and categories available to explore_bazi."""
    return [dict(term=k, name_en=v[1], category=v[0]) for k, v in _NODES.items()]


def explore_bazi(term: str) -> dict:
    """Look up one exact BaZi concept, verified passage and adjacent topics. Edges are reading suggestions, not chart deductions."""
    if len(term) > 80:
        raise ValueError("Use a single term of up to 80 characters")
    name = _ALIASES.get(_clean(term))
    if not name:
        raise ValueError("Unknown term. See list_bazi_terms.")
    group, en, aliases, loc, anchor, zh_note, en_note = _NODES[name]
    source = read_passage(loc)
    if (
        anchor not in source["text"]
        or sha256(source["text"].encode()).hexdigest() != _DIGESTS[loc]
    ):
        raise LookupError("Review reading path for " + loc)
    extra = {}
    if group == "stars":
        from .topics import star_note
        note = star_note(name, loc)
        if note:
            extra["star_note"] = note["passages"]
            zh_note, en_note = note["editorial_zh"], note["editorial_en"]
    links = []
    for kind, pairs in _PATHS.items():
        for pair in pairs:
            a, b = pair.split()
            if name in (a, b):
                other = b if name == a else a
                links.append(dict(relation=kind, term=other, name_en=_NODES[other][1]))
    return dict(
        term=name,
        name_en=en,
        category=group,
        aliases=aliases.split("|"),
        editorial_zh=zh_note,
        editorial_en=en_note,
        locator=loc,
        passage=source,
        related=links,
        comparison_topic=_COMPARE.get(name),
        version=GRAPH_VERSION,
        **extra,
    )
