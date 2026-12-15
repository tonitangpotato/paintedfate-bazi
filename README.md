# Painted Fate BaZi · 浮生命书排盘引擎

<!-- mcp-name: io.github.tonitangpotato/paintedfate-bazi -->

An offline Chinese Four Pillars calculator, a searchable edition of 42 chapters of *Di Tian Sui*, and a local MCP server for both. Python 3.11+.

[Try the ink landscape chart](https://paintedfate.com/) · [Explore all 60 day pillars](https://paintedfate.com/day-pillar) · [Check seven boundary cases](https://paintedfate.com/bazi-calculator-test-cases)

## Quick start

With [uv](https://docs.astral.sh/uv/) and Git installed, add this entry to your MCP client. It runs the tested 0.1.0 source revision directly from GitHub. The first launch downloads dependencies.

```json
{
  "mcpServers": {
    "paintedfate-bazi": {
      "command": "uvx",
      "args": ["--from", "git+https://github.com/tonitangpotato/paintedfate-bazi.git@07b70f30b613234209682bad37bc1ad9676cc2af", "paintedfate-bazi"]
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
| read_chapter | {"chapter":17} | Full text of one selection and attribution |

Try asking your assistant to compare the pillars at 16:20 and 16:30 in Shanghai on 4 February 2024, longitude 121.47° E. Then ask it to look up 月令論 and distinguish the historical passage from the calculation.

## Conventions and privacy

- Supported years are 1900 through 2050. Civil time is read to the minute. The MCP adapter uses IANA time zones, rejects nonexistent times and asks for fold 0 or 1 for repeated times. Direct Python callers supply the actual offset at birth, including daylight saving.
- Year and month use the instant of the solar term. Longitude, east positive, enables true solar time for the local day and hour. The default day boundary is 23:00. Set late_zi_advances_day to false for midnight.
- Without a birth time the engine uses local noon for date-level terms and omits the hour pillar. Near a term the result may depend on the unknown hour. MCP includes directional luck cycles only when both birth time and the traditional male/female parameter are provided. The low-level Python function defaults to male.
- The server runs over stdio. It makes no network requests and keeps no journal. The client or model you use may process or retain inputs. Avoid sending personal identifiers. MCP results omit the original birth fields. The optional website link contains only the pillar slug. Python Chart.to_dict() includes inputs.
- These are historical calendar conventions and textual sources. Treat interpretations as cultural material.

## 中文说明

本地计算四柱、日主、藏干、十神、五行、纳音和大运，可独立使用 Python，也可通过 MCP 查询。出生地用 IANA 时区，东经为正。提供经度后按真太阳时取日、时柱，年、月柱按节气交接瞬间计算。默认子初换日，可切换到午夜换日。时辰不详时只排三柱，临近交节请留意不确定性。

古籍检索支持简繁体，返回原文、篇号与出处。可在[浮生命书](https://paintedfate.com/)查看水墨命盘，也可浏览[六十日柱图鉴](https://paintedfate.com/day-pillar?lang=zh)。

## Licensing

Python code under [Apache-2.0](LICENSE). Text dataset separately attributed under [CC BY-SA 4.0](SOURCES.md). See [source notes](SOURCES.md) for editorial changes and credits.
