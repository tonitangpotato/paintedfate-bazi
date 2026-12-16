# Painted Fate BaZi · 浮生命书 · 排盘与问典

<!-- mcp-name: io.github.tonitangpotato/paintedfate-bazi -->

Calculate a **BaZi chart (Four Pillars of Destiny)** locally or search classical Chinese texts and cite a specific paragraph. The Python package and [15 MCP tools on Glama](https://glama.ai/mcp/servers/tonitangpotato/paintedfate-bazi) work with five bundled books. The [offline browser reader](portal/) can also include Zi Wei Dou Shu and Liu Yao for a seven-book collection.

**Try it in your browser** · [Free BaZi calculator](https://paintedfate.com/?lang=en&utm_source=github&utm_medium=referral&utm_campaign=engine_readme#birthDetails) · [Library](https://paintedfate.com/learn?lang=en&utm_source=github&utm_medium=referral&utm_campaign=engine_readme) · [藏经阁](https://paintedfate.com/learn?lang=zh&utm_source=github&utm_medium=referral&utm_campaign=engine_readme)

| What you want to do | Local MCP tool | Worked example |
| --- | --- | --- |
| Calculate a chart with no birth time | `calculate_bazi` with the time omitted | [Three pillars and date boundaries](https://paintedfate.com/learn/bazi-calculator-without-birth-time?lang=en&utm_source=github&utm_medium=referral&utm_campaign=engine_readme) |
| Find a Chinese phrase across books | `search_classics` | [搜「用神」 · Search seven books](https://paintedfate.com/static/classics.html?lang=zh&utm_source=github&utm_medium=referral&utm_campaign=classics_readme#search=%E7%94%A8%E7%A5%9E) |
| Check a citation | `read_passage` with `zpzq:08:1` | [《子平真诠》论用神 · 第 1 段](https://paintedfate.com/classics/zpzq/08#p1) |
| Compare interpretations of one idea | `compare_topics` | [Useful God in two texts](https://paintedfate.com/learn/compare/useful-god?lang=en&utm_source=github&utm_medium=referral&utm_campaign=classics_readme) |

在本地排盘，或从五部八字典籍中找原文。网页版[问典](https://paintedfate.com/static/classics.html?lang=zh&utm_source=github&utm_medium=referral&utm_campaign=classics_readme#reader)可跨七书检索。查看[七书目录](https://paintedfate.com/classics)，或[自行构建离线版](portal/)。

Search results and passage reads include `reader_url` for the paragraph on Painted Fate. The original edition URL, revision and attribution remain available. The server builds these links offline using only the book, chapter and paragraph numbers. Opening a link is optional.

[Explore all 60 day pillars](https://paintedfate.com/day-pillar) · [Check seven boundary cases](https://paintedfate.com/bazi-calculator-test-cases)

[Why one birth time yields three hour pillars · 乌鲁木齐时区复算](docs/urumqi-clock-check.md)

## Quick start

With [uv](https://docs.astral.sh/uv/) and Git installed, add this entry to your MCP client. It runs the tested 0.7.0 source revision directly from GitHub. The first launch downloads dependencies. Use Python 3.11 or newer.

```json
{
  "mcpServers": {
    "paintedfate-bazi": {
      "command": "uvx",
      "args": ["--from", "git+https://github.com/tonitangpotato/paintedfate-bazi.git@ef3e4420be73ab1d8ff731cf34c83a549091ee7d", "paintedfate-bazi"]
    }
  }
}
```

For a Python installation, clone this repository and run the following in a clean virtual environment.

```sh
python -m pip install .
python -m unittest discover -s tests
```

```python
from datetime import date, time
from paintedfate_bazi import compute_chart, search_classics, read_chapter

chart = compute_chart(date(1996, 2, 10), time(12), lon=116.4, tz_offset_hours=8)
print([pillar.ganzhi for pillar in chart.pillars])
# ['丙子', '庚寅', '丁丑', '丙午']
print(search_classics("月令论")[0]["chapter"])  # 17
print(read_chapter(17)["source"])
```

In this example the solar year has turned at Lichun while the lunar new year is still ahead. See [the calendar comparison](https://paintedfate.com/zodiac-lichun-chinese-new-year) and [the Ding Chou landscape](https://paintedfate.com/day-pillar/ding-chou).

## Alternative MCP setup for an installed copy

Set the command to the installed executable in your virtual environment. No server account or API key is required. On Windows, point to the executable under Scripts.

```json
{
  "mcpServers": {
    "paintedfate-bazi": {
      "command": "/absolute/path/to/venv/bin/paintedfate-bazi",
      "args": []
    }
  }
}
```

| Tool | Example input | Result |
| --- | --- | --- |
| calculate_bazi | {"birth_date":"1996-02-10","birth_time":"12:00","timezone":"Asia/Shanghai","longitude":116.4} | Pillars, elements, hidden stems, Ten Gods, zodiac, Na Yin and the day pillar reference |
| analyze_pillars | {"pillars":["丙子","庚寅","丁丑","丙午"]} | Structural facts without inferring a birth date |
| search_classics | {"query":"月令","limit":3} | Matching excerpts and source links |
| read_chapter | {"chapter":17} | Read the legacy Di Tian Sui chapter or supply a book ID. Follow next_start for long texts. |
| list_classics | {} | Editions, coverage, license and omissions |
| read_passage | {"locator":"zpzq:08:1"} | Resolve a hit to the paragraph in this dataset |
| compare_classics | {"query":"月令","per_book":1} | Evidence grouped by book, including empty matches |
| find_chart_references | {"day_stem":"乙","month_branch":"申"} | Seasonal reading guide for 三秋乙木 in 穷通宝鉴 |
| explain_bazi_term | {"term":"偏官","day_stem":"乙"} | Bilingual Ten Gods explanation, computed example and a related passage from 子平真诠 |
| lookup_tiaohou | {"day_stem":"癸","month_branch":"辰"} | Original monthly passage with solar-term conditions, edition, locator and scope |
| search_topics | {"query":"Seven Killings"} | Retrieve Chinese passages for recognized concepts and aliases |
| compare_topics | {"query":"伤官见官"} | Compare a general warning with a climate exception using bilingual notes and original passages |
| list_bazi_terms | {} | Browse bilingual term names and categories |
| explore_bazi | {"term":"Traveling Horse"} | Read the original text and follow related terms |
| find_question_references | {"question":"今年适合跳槽吗？","pillars":["庚午","戊寅","壬子"],"solar_year":2026} | Up to three passages with explicit, chart or timing matches |

## From everyday questions to the sources

```python
from paintedfate_bazi import find_question_references

hits = find_question_references(
    "Should I change jobs this year?",
    ["庚午", "戊寅", "壬子"],  # Year, month, day. Omit unknown hours.
    solar_year=2026, current_decade="甲戌",
)
for hit in hits:
    print(hit["locator"], hit["match"], hit.get("reason_en", hit["name_en"]))
```

The reader can inspect the chart feature that led to each suggested passage. This local phrase matcher covers common questions about career changes, income, study, moving, relationships and family. It does not predict an outcome. Explicit mentions may be negated. Contextual suggestions can miss nuanced wording. Supply the current Li Chun year and luck pillar only when known. A year comparison does not select one side of the comparison.

## Explore the reading graph

[Browse the 30 terms](https://paintedfate.com/static/classics.html?lang=en#graph). The 37 links suggest comparisons and further reading. They do not infer a feature of any particular chart.

```python
from paintedfate_bazi import explore_bazi
from paintedfate_bazi.graph import mentioned_terms

for term in mentioned_terms("How are Seven Killings and the Luck Decade related?"):
    node = explore_bazi(term)
    print(node["name_en"], node["editorial_en"])
    print(node["locator"], node["passage"]["source"])
    print([edge["name_en"] for edge in node["related"]])
```

Each node has a bilingual reading note and a checked source paragraph. A mention may be a question or a negation. The matcher recognizes explicit names and aliases only. Historical character judgments in the transcriptions reflect their sources.

## Compare the classics

[Read the eight comparisons](https://paintedfate.com/static/classics.html?lang=en#topics) or query them locally.

```python
from paintedfate_bazi import compare_topics, search_topics

for hit in search_topics("How does seasonal strength work?"):
    print(hit["locator"], hit["excerpt"])
comparison = compare_topics("偏官")
if comparison["status"] == "matched":
    print(comparison["editorial_en"])
    for passage in comparison["passages"]:
        print(passage["book"], passage["locator"], passage["text"])
```

The local concept index covers month command, strength, Seven Killings, useful god, climate, Hurting Officer meeting Officer, Eating God generating Wealth, and following patterns. These are curated topic notes, independent of personal charts. Multiple or unknown topics yield no commentary. Use `search_classics` for literal search. No embedding service or API key is required.

## Read a seasonal passage

Use the day stem and **solar month branch** from the chart. The text distinguishes the periods after Qingming and Guyu for 癸 in 辰.

```python
from paintedfate_bazi import lookup_tiaohou

hit = lookup_tiaohou("癸", "辰")
print(hit["scope"], hit["note_en"])
if hit["locator"]:
    print(hit["locator"], hit["excerpt"])
    print(hit["passage"]["source"])
```

Of 120 pairs, 104 have a single-month excerpt, four share two-month discussions, two cover a specific condition, and nine return seasonal context only. For 乙 in 丑, the transcription lacks an explicit twelfth-month passage. The result has `scope="missing"` and no excerpt. These are source selections, without inferred rankings or personal recommendations.

## Search the corpus

See the [design](docs/classics-design.md) and [edition notes](SOURCES.md). The first search builds local character postings in memory. We check literal substrings in normalized Chinese, then rank exact titles, other title matches and body text. At the same rank we show different books first. The original script is preserved for reading. No semantic model is involved.

```python
from paintedfate_bazi import search_classics, read_passage, read_chapter

hit = search_classics("月令", book="渊海子平")[0]
print(hit["locator"], hit["source"])
print(read_passage(hit["locator"])["text"])
print(read_chapter(1, book="smth", start=4, paragraphs=2)["text"])
```

Book IDs are dts, qtbj, yhzp, smth and zpzq. You can also supply the Chinese title. A numeric query defaults to dts for compatibility. Paragraphs start at 1. Cite the version and source URL alongside each locator. The seasonal guide covers ten day stems and twelve month branches using 40 seasonal sections. It does not prescribe a ranked remedy.

## Conventions and privacy

- Supported years are 1900 through 2050. Civil time is read to the minute. The MCP adapter uses IANA time zones, rejects nonexistent times and asks for fold 0 or 1 for repeated times. Direct Python callers supply the actual offset at birth, including daylight saving.
- Year and month use the instant of the solar term. Longitude, east positive, enables true solar time for the local day and hour. The default day boundary is 23:00. Set late_zi_advances_day to false for midnight.
- Without a birth time the engine uses local noon for date-level terms and omits the hour pillar. Near a term the result may depend on the unknown hour. MCP includes directional luck cycles only when both birth time and the traditional male/female parameter are provided. The low-level Python function defaults to male.
- The server runs over stdio. It makes no network requests and keeps no journal. The client or model you use may process or retain inputs. Avoid sending personal identifiers. MCP results omit the original birth fields. The optional website link contains only the pillar slug. Python Chart.to_dict() includes inputs.
- These are historical calendar conventions and textual sources. Treat interpretations as cultural material.

## 中文说明

本地计算四柱、日主、藏干、十神、五行、纳音和大运，可独立使用 Python，也可通过 MCP 查询。出生地用 IANA 时区，东经为正。提供经度后按真太阳时取日、时柱，年、月柱按节气交接瞬间计算。默认子初换日，可切换到午夜换日。时辰不详时只排三柱，临近交节请留意不确定性。

[按日干、月支查《穷通宝鉴》](https://paintedfate.com/static/classics.html?lang=zh#qtbj)，也可以离线调用 `lookup_tiaohou("癸", "辰")`。以节气月为准。原文在清明后和谷雨后分别论述，查询保留两种说法。遇到合论、特定条件、仅有季节总论或缺文时，结果会标明范围。

[问津亭](https://paintedfate.com/ask?lang=zh)与本地工具 `find_question_references` 共用选文规则。输入「今年适合跳槽吗」及三柱或四柱，可查相关古籍、选文理由与具体段号。当前立春年和大运干支可选。最多返回三条，区分提问明示、盘中线索和岁运资料。命理资料供文化阅读，不代替实际决策。

[命理词条](https://paintedfate.com/static/classics.html?lang=zh#graph)收录十神、格局、神煞、地支关系、岁运和取法六类。查 `explore_bazi("驿马")` 可读《三命通会》原段，并沿“延伸阅读”查看三合。图谱中的连接仅供查阅。

[跨书对读](https://paintedfate.com/static/classics.html?lang=zh#topics)收录月令、旺衰、七杀、用神、调候、伤官见官、食神生财、从格八个主题。用 `search_topics` 按概念和异名检索，用 `compare_topics` 查看编者按与各书原文。未识别或同时识别出多个主题时，对读接口不附编者按。

首批索引包含《滴天髓》42 篇、《穷通宝鉴》45 节、《渊海子平》73 节、《三命通会》四库本 12 卷与《子平真诠》47 章原文选段，共 10,101 个可定位段落。各书未逐字校勘，收录范围详见[底本清单](SOURCES.md)。古籍检索支持简繁体，返回原文、篇号与出处。可在[浮生命书](https://paintedfate.com/)查看水墨命盘，也可浏览[六十日柱图鉴](https://paintedfate.com/day-pillar?lang=zh)。

## Licensing

Python code under [Apache-2.0](LICENSE). See [data credits](SOURCES.md) for CC BY-SA 4.0 transcriptions and public-domain selections. See [source notes](SOURCES.md) for editorial changes and credits.
