[中文](https://github.com/tonitangpotato/paintedfate-bazi/blob/main/README.zh-CN.md) | **[English](https://github.com/tonitangpotato/paintedfate-bazi/blob/main/README.md)**

# Painted Fate BaZi

[PyPI · 0.8.0](https://pypi.org/project/paintedfate-bazi/0.8.0/) · [MCP Registry](https://registry.modelcontextprotocol.io/?q=paintedfate-bazi)

<!-- mcp-name: io.github.tonitangpotato/paintedfate-bazi -->

Calculate a Four Pillars chart from a birth date, time and place. Or start with a phrase such as 用神 (Useful God), find the original paragraph and compare how different authors use it.

**[Free BaZi calculator](https://paintedfate.com/?lang=en&utm_source=github&utm_medium=referral&utm_campaign=engine_readme#birthDetails)** · [Library](https://paintedfate.com/learn?lang=en&utm_source=github&utm_medium=referral&utm_campaign=engine_readme) · [Search seven books for 用神](https://paintedfate.com/static/classics.html?lang=en&utm_source=github&utm_medium=referral&utm_campaign=classics_readme#search=%E7%94%A8%E7%A5%9E) · [Offline reader](portal/README.md)

The Python package and [15 MCP tools](https://glama.ai/mcp/servers/tonitangpotato/paintedfate-bazi) include 10,101 paragraphs across 219 chapters and volumes in five BaZi classics. The web reader and optional seven-book build also cover Zi Wei Dou Shu and Liu Yao.

## Hosted MCP

Choose Streamable HTTP and enter `https://mcp.paintedfate.com/mcp`. This sends tool arguments to Painted Fate. To keep birth data on your device, use the local setup below.

## Quick start

For a first look, open [the first paragraph of On the Useful God](https://paintedfate.com/classics/zpzq/08#p1), then read [the comparison of two texts](https://paintedfate.com/learn/compare/useful-god?lang=en&utm_source=github&utm_medium=referral&utm_campaign=classics_readme). For local use, choose either setup below.

### Connect an MCP client

Install Python 3.11+ and [uv](https://docs.astral.sh/uv/). Add this entry to your client. The first launch downloads version 0.8.0 from PyPI and its dependencies. The local server requires no account or API key.

```json
{
  "mcpServers": {
    "paintedfate-bazi": {
      "command": "uvx",
      "args": ["--from", "paintedfate-bazi==0.8.0", "paintedfate-bazi"]
    }
  }
}
```

### Choose a local client

These examples launch a local stdio process. [paintedfate.com](https://paintedfate.com/) is the project homepage. The local process handles calculations and searches on your device.

**Claude Code**

```sh
claude mcp add --transport stdio paintedfate-bazi -- uvx --from paintedfate-bazi==0.8.0 paintedfate-bazi
claude mcp get paintedfate-bazi
```

**OpenAI Codex CLI**

```sh
codex mcp add paintedfate-bazi -- uvx --from paintedfate-bazi==0.8.0 paintedfate-bazi
codex mcp list
```

**Gemini CLI and GitHub Copilot in VS Code**

Merge the `paintedfate-bazi` entry above into the existing `mcpServers` object. Keep any other entries. [Gemini CLI](https://geminicli.com/docs/tools/mcp-server/) uses `settings.json`. For [Copilot](https://code.visualstudio.com/docs/agents/reference/mcp-configuration), use the workspace root `.mcp.json` and add `"type": "stdio"` to the server entry.

**Claude Desktop extension**

From a source checkout, run `python tools/build_mcpb.py` to create an unsigned MCPB file in `dist/`. Use a desktop client with UV support. The first run downloads dependencies. This local test bundle has not been reviewed for directory inclusion.

Try asking “Use read_passage to show zpzq:08:1 with its source and reader link.” The server advertises its homepage during initialization. Each tool includes the official website and a related page in `_meta`. Clients decide whether to display these fields. Look for `source` for the original edition and `reader_url` for the paragraph in context.

### Use Python

Install the release in a Python 3.11+ virtual environment.

```sh
python -m pip install paintedfate-bazi==0.8.0
```

To work on the source and run its tests, use a separate virtual environment.

```sh
git clone https://github.com/tonitangpotato/paintedfate-bazi.git
cd paintedfate-bazi
python -m pip install .
python -m unittest discover -s tests
```

This example calculates a chart for noon on February 10, 1996 at 116.4° E (UTC+8), then finds the chapter on the month command in Di Tian Sui.

```python
from datetime import date, time
from paintedfate_bazi import compute_chart, search_classics, read_chapter

chart = compute_chart(date(1996, 2, 10), time(12), lon=116.4, tz_offset_hours=8)
print([pillar.ganzhi for pillar in chart.pillars])
# ['丙子', '庚寅', '丁丑', '丙午']
print(search_classics("月令论")[0]["chapter"])  # 17
print(read_chapter(17)["source"])
```

This date falls after Lichun and before Lunar New Year. See [the two year boundaries](https://paintedfate.com/zodiac-lichun-chinese-new-year?lang=en&utm_source=github&utm_medium=referral&utm_campaign=engine_readme) and [the Ding Chou landscape](https://paintedfate.com/day-pillar/ding-chou?lang=en&utm_source=github&utm_medium=referral&utm_campaign=engine_readme).

<details>
<summary>Use the installed copy with your MCP client</summary>

Replace the path with the absolute path to the executable in your virtual environment. On Windows, look under `Scripts`.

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

</details>

## MCP tool reference

Use `search_classics` for exact wording, `search_topics` for a concept and `read_passage` for a citation.

| Tool | Example input | Result |
| --- | --- | --- |
| `calculate_bazi` | `{"birth_date":"1996-02-10","birth_time":"12:00","timezone":"Asia/Shanghai","longitude":116.4}` | Calculate pillars, elements, hidden stems, Ten Gods, zodiac and Na Yin |
| `analyze_pillars` | `{"pillars":["丙子","庚寅","丁丑","丙午"]}` | Analyze supplied pillars without inferring a birthday |
| `search_classics` | `{"query":"月令","limit":3}` | Find a literal phrase and its sources |
| `read_chapter` | `{"chapter":17}` | Read a chapter or range. Continue at `next_start` |
| `list_classics` | `{}` | List editions, coverage, licenses and omissions |
| `read_passage` | `{"locator":"zpzq:08:1"}` | Resolve one locator to its text and reader link |
| `compare_classics` | `{"query":"月令","per_book":1}` | Group literal matches by book, including books with no hits |
| `find_chart_references` | `{"day_stem":"乙","month_branch":"申"}` | Find the seasonal chapter for a day stem and month branch |
| `explain_bazi_term` | `{"term":"偏官","day_stem":"乙"}` | Explain a Ten God with a calculated example and source |
| `lookup_tiaohou` | `{"day_stem":"癸","month_branch":"辰"}` | Read the solar month passage, scope and caveats |
| `search_topics` | `{"query":"Seven Killings"}` | Find passages by concept or alias |
| `compare_topics` | `{"query":"伤官见官"}` | Compare sources and bilingual notes for one topic |
| `list_bazi_terms` | `{}` | List bilingual terms by category |
| `explore_bazi` | `{"term":"Traveling Horse"}` | Explore a term, its source and related entries |
| `find_question_references` | `{"question":"Should I change jobs this year?","pillars":["庚午","戊寅","壬子"],"solar_year":2026}` | Find up to three passages relevant to a question and chart |

## Search and cite a passage

Book IDs are `dts` (Di Tian Sui), `qtbj` (Qiong Tong Bao Jian), `yhzp` (Yuan Hai Zi Ping), `smth` (San Ming Tong Hui) and `zpzq` (Zi Ping Zhen Quan). Chinese titles also work. A numeric query defaults to a chapter in Di Tian Sui.

```python
from paintedfate_bazi import search_classics, read_passage, read_chapter

hit = search_classics("月令", book="渊海子平")[0]
print(hit["locator"], hit["source"], hit["reader_url"])
print(read_passage(hit["locator"])["text"])
print(read_chapter(1, book="smth", start=4, paragraphs=2)["text"])
```

The locator `zpzq:08:1` means book zpzq, chapter 8, paragraph 1. Numbering starts at 1. Cite the edition, source URL and locator. The optional `reader_url` opens the paragraph in context. It is built offline from those three coordinates.

See the [design](docs/classics-design.md) and [edition notes](SOURCES.md). The first search builds local character postings in memory. We check literal substrings in normalized Chinese, then rank exact titles, other title matches and body text. At the same rank we show different books first. The original script is preserved for reading. No semantic model is involved.

## From a question to a source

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

## Explore related terms

[Browse 30 terms](https://paintedfate.com/static/classics.html?lang=en&utm_source=github&utm_medium=referral&utm_campaign=classics_readme#graph). The 37 connections suggest further reading. They do not establish traits of a chart.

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

[Read eight comparisons](https://paintedfate.com/static/classics.html?lang=en&utm_source=github&utm_medium=referral&utm_campaign=classics_readme#topics)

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

## Look up a seasonal passage

Use the day stem and the branch of the solar month. For Gui Water in the Chen month, Qiong Tong Bao Jian distinguishes the periods after Qingming and Guyu.

```python
from paintedfate_bazi import lookup_tiaohou

hit = lookup_tiaohou("癸", "辰")
print(hit["scope"], hit["note_en"])
if hit["locator"]:
    print(hit["locator"], hit["excerpt"])
    print(hit["passage"]["source"])
```

Of 120 pairs, 104 have a single-month excerpt, four share two-month discussions, two cover a specific condition, and nine return seasonal context only. For 乙 in 丑, the transcription lacks an explicit twelfth-month passage. The result has `scope="missing"` and no excerpt. These are source selections, without inferred rankings or personal recommendations.

## Calendar rules and privacy

- Supported years are 1900 through 2050. Civil time is read to the minute. The MCP adapter uses IANA time zones, rejects nonexistent times and asks for fold 0 or 1 for repeated times. Direct Python callers supply the actual offset at birth, including daylight saving.
- Year and month use the instant of the solar term. Longitude, east positive, enables true solar time for the local day and hour. The default day boundary is 23:00. Set late_zi_advances_day to false for midnight.
- Without a birth time the engine uses local noon for date-level terms and omits the hour pillar. Near a term the result may depend on the unknown hour. MCP includes directional luck cycles only when both birth time and the traditional male/female parameter are provided. The low-level Python function defaults to male.
- The server runs over stdio. It makes no network requests and keeps no journal. The client or model you use may process or retain inputs. Avoid sending personal identifiers. MCP results omit the original birth fields. The chart link contains only the day pillar slug. Python `Chart.to_dict()` includes inputs.
- These are historical calendar conventions and textual sources. Treat interpretations as cultural material.

[Unknown birth time](https://paintedfate.com/learn/bazi-calculator-without-birth-time?lang=en&utm_source=github&utm_medium=referral&utm_campaign=engine_readme) · [Seven boundary cases](https://paintedfate.com/bazi-calculator-test-cases?lang=en&utm_source=github&utm_medium=referral&utm_campaign=engine_readme) · [Three clocks in Ürümqi](docs/urumqi-clock-check.md) · [All 60 day pillars](https://paintedfate.com/day-pillar?lang=en&utm_source=github&utm_medium=referral&utm_campaign=engine_readme)

## Licensing

Code is licensed under [Apache-2.0](LICENSE). See [edition notes and attribution](SOURCES.md) and [NOTICE](NOTICE) for CC BY-SA 4.0 transcriptions, editorial work and public-domain selections.

### Symbolic stars · 星曜依据

`calculate_bazi` and `analyze_pillars` include `symbolic_stars`. Each star lists year/day branch rules, natal positions and annual matches. Optionally pass `solar_year` (1900–2050) for a Li Chun year. Empty `years` without a selected year means no year was tested. For example, call `analyze_pillars` with `{"pillars":["己巳","丙子","己巳"],"solar_year":2009}`. The Canopy matches the annual branch only. No birth time or life event is inferred.

用 `explore_bazi` 查桃花、驿马和华盖。核验过的摘录见 `star_note`，完整原文可用 `read_passage` 按段号查看。桃花须同时保留咸池篇首的纳音按语，程序只作地支查表。三个单书专题与原有八组跨书对读分列。

Use `search_topics` for candidates, `explore_bazi` for checked excerpts and `compare_topics` for the bilingual note and full passages. These three entries use San Ming Tong Hui alone. A branch match does not establish the extra Na Yin condition for Peach Blossom.
