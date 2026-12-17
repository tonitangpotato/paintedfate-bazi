**[中文](https://github.com/tonitangpotato/paintedfate-bazi/blob/main/README.zh-CN.md)** | [English](https://github.com/tonitangpotato/paintedfate-bazi/blob/main/README.md)

# 浮生命书 · 八字排盘与古籍检索

[PyPI · 0.8.0](https://pypi.org/project/paintedfate-bazi/0.8.0/) · [官方 MCP Registry](https://registry.modelcontextprotocol.io/?q=paintedfate-bazi)

<!-- mcp-name: io.github.tonitangpotato/paintedfate-bazi -->

输入出生日期、时间和地点，排出四柱。也可以从一句「八字用神，专求月令」出发，找到《子平真诠》的原段，看看其他古籍如何论述用神。

**[免费排盘](https://paintedfate.com/?lang=zh&utm_source=github&utm_medium=referral&utm_campaign=engine_readme#birthDetails)** · [藏经阁](https://paintedfate.com/learn?lang=zh&utm_source=github&utm_medium=referral&utm_campaign=engine_readme) · [问典 · 搜「用神」](https://paintedfate.com/static/classics.html?lang=zh&utm_source=github&utm_medium=referral&utm_campaign=classics_readme#search=%E7%94%A8%E7%A5%9E) · [离线阅读器](portal/README.zh-CN.md)

Python 包和 [15 个 MCP 工具](https://glama.ai/mcp/servers/tonitangpotato/paintedfate-bazi)内置五部八字古籍，共 219 篇、10,101 段。网页版和可选的七书离线版还收录《紫微斗数全书》和《增删卜易》。

## 托管 MCP

在客户端选择 Streamable HTTP，填写 `https://mcp.paintedfate.com/mcp`。远程调用会将参数发送至浮生命书。希望出生资料留在本机时，请使用下方本地配置。

桃花（咸池）、驿马和华盖可分别查看原局、大运与流年命中。排盘时可传入 `solar_year` 查询指定年份，问典可查原文与按语。

## 快速开始

只想读原文？打开[《子平真诠》论用神第 1 段](https://paintedfate.com/classics/zpzq/08#p1)，再看[两部古籍的对读](https://paintedfate.com/learn/compare/useful-god?lang=zh&utm_source=github&utm_medium=referral&utm_campaign=classics_readme)。以下两种本地用法任选其一。

### 接入 MCP 客户端

安装 Python 3.11 或更高版本和 [uv](https://docs.astral.sh/uv/)，将以下配置加入客户端。首次启动会从 PyPI 下载 0.8.0 及其依赖。本地服务无需账号或 API 密钥。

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

### 在不同客户端接入

以下是本地 stdio 接入方式。选择你正在用的客户端即可。官网 [paintedfate.com](https://paintedfate.com/) 是项目主页。这里的计算和检索在本机执行。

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

**Gemini CLI 和 VS Code 中的 GitHub Copilot**

将上方 JSON 的 `paintedfate-bazi` 条目合并到现有 `mcpServers` 中，保留其他配置。[Gemini CLI](https://geminicli.com/docs/tools/mcp-server/) 使用 `settings.json`。[Copilot](https://code.visualstudio.com/docs/agents/reference/mcp-configuration) 可使用工作区根目录的 `.mcp.json`，在该条目中加上 `"type": "stdio"`。

**Claude Desktop 本地扩展**

在下方源码安装完成后，进入仓库根目录，运行 `python tools/build_mcpb.py`，在 `dist/` 获得未签名的 MCPB 文件。需支持 UV 的桌面客户端，首次运行会下载依赖。此文件供本地测试，尚未通过目录审核。

连接后可试问「请用 read_passage 查 zpzq:08:1，给我原文和链接」。服务在初始化时声明官网，每项工具的 `_meta` 都包含官网和相关页面。客户端自行决定是否显示这些字段。原始底本与官网段落链接分别见 `source` 和 `reader_url`。

### 使用 Python

在 Python 3.11 或更高版本的虚拟环境中安装。

```sh
python -m pip install paintedfate-bazi==0.8.0
```

如需修改源码或运行测试，在另一个虚拟环境中执行：

```sh
git clone https://github.com/tonitangpotato/paintedfate-bazi.git
cd paintedfate-bazi
python -m pip install .
python -m unittest discover -s tests
```

以东经 116.4°、当地时间 1996 年 2 月 10 日中午为例，先排盘，再查《滴天髓》中的「月令论」。

```python
from datetime import date, time
from paintedfate_bazi import compute_chart, search_classics, read_chapter

chart = compute_chart(date(1996, 2, 10), time(12), lon=116.4, tz_offset_hours=8)
print([pillar.ganzhi for pillar in chart.pillars])
# ['丙子', '庚寅', '丁丑', '丙午']
print(search_classics("月令论")[0]["chapter"])  # 17
print(read_chapter(17)["source"])
```

这一天已经过了立春，农历新年还没到。参见[立春与春节的区别](https://paintedfate.com/zodiac-lichun-chinese-new-year?lang=zh&utm_source=github&utm_medium=referral&utm_campaign=engine_readme)和[丁丑日柱图鉴](https://paintedfate.com/day-pillar/ding-chou?lang=zh&utm_source=github&utm_medium=referral&utm_campaign=engine_readme)。

<details>
<summary>让 MCP 客户端使用已安装的版本</summary>

将示例路径替换为虚拟环境中可执行文件的绝对路径。Windows 下在 `Scripts` 目录查找。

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

## 15 个 MCP 工具

查字面原文用 `search_classics`，查概念用 `search_topics`，核对具体一段用 `read_passage`。

| 工具 | 输入示例 | 用途 |
| --- | --- | --- |
| `calculate_bazi` | `{"birth_date":"1996-02-10","birth_time":"12:00","timezone":"Asia/Shanghai","longitude":116.4}` | 按出生日期、当地时间、时区和经度排盘 |
| `analyze_pillars` | `{"pillars":["丙子","庚寅","丁丑","丙午"]}` | 从已有三柱或四柱分析结构，不反推出生日期 |
| `search_classics` | `{"query":"月令","limit":3}` | 在原文中查找字词，返回节选与出处 |
| `read_chapter` | `{"chapter":17}` | 按篇号读原文，长篇用 `next_start` 续读 |
| `list_classics` | `{}` | 列出底本、收录范围、许可与缺文 |
| `read_passage` | `{"locator":"zpzq:08:1"}` | 按定位码读取一个段落和原文链接 |
| `compare_classics` | `{"query":"月令","per_book":1}` | 按书列出原文命中情况，保留未命中的书 |
| `find_chart_references` | `{"day_stem":"乙","month_branch":"申"}` | 按日干和月支找到季节总论，如「三秋乙木」 |
| `explain_bazi_term` | `{"term":"偏官","day_stem":"乙"}` | 结合日主说明十神，附算例与引文 |
| `lookup_tiaohou` | `{"day_stem":"癸","month_branch":"辰"}` | 查节气月对应的调候段落、适用范围与缺文 |
| `search_topics` | `{"query":"七杀"}` | 按主题及异名查找相关原文 |
| `compare_topics` | `{"query":"伤官见官"}` | 对读一个主题的各书原文与双语编者按 |
| `list_bazi_terms` | `{}` | 列出中英文词条与分类 |
| `explore_bazi` | `{"term":"驿马"}` | 查看词条、引文与延伸阅读 |
| `find_question_references` | `{"question":"今年适合跳槽吗？","pillars":["庚午","戊寅","壬子"],"solar_year":2026}` | 结合问题、命盘与可选的岁运信息，返回至多三条引文 |

## 检索与引用

五部书的编号为《滴天髓》`dts`、《穷通宝鉴》`qtbj`、《渊海子平》`yhzp`、《三命通会》`smth` 和《子平真诠》`zpzq`。可用书名或编号限缩范围。只输入数字时默认查《滴天髓》的篇号。

```python
from paintedfate_bazi import search_classics, read_passage, read_chapter

hit = search_classics("月令", book="渊海子平")[0]
print(hit["locator"], hit["source"], hit["reader_url"])
print(read_passage(hit["locator"])["text"])
print(read_chapter(1, book="smth", start=4, paragraphs=2)["text"])
```

定位码 `zpzq:08:1` 指《子平真诠》第 8 篇第 1 段。段号从 1 开始。引用时请保留底本链接、版本和定位码。`reader_url` 用书号、篇号和段号在本地生成，方便打开官网核对上下文。

首次搜索会在内存中建立字符索引。检索时统一简繁，阅读时保留底本原字。结果依次按篇名完全匹配、篇名部分匹配和正文命中排列，同级优先展示不同书目。参见[检索设计](docs/classics-design.md)与[底本说明](SOURCES.md)。

## 从问题读到原文

```python
from paintedfate_bazi import find_question_references

hits = find_question_references(
    "今年适合跳槽吗？",
    ["庚午", "戊寅", "壬子"],  # 依次填写年、月、日柱，时辰未知时省略时柱。
    solar_year=2026, current_decade="甲戌",
)
for hit in hits:
    print(hit["locator"], hit["match"], hit.get("reason_zh", hit["term"]))
```

工具根据提问、命盘和岁运线索，最多选出三段原文，并说明选文理由。可查工作、收入、学业、搬迁、关系和家庭等主题。只有明确知道当前立春年和大运干支时才填写这两项。提问中出现的词也可能被否定，涉及多个年份时程序不会替你选定一年。结果仅供查阅。

## 顺着词条延伸阅读

[浏览 30 个词条](https://paintedfate.com/static/classics.html?lang=zh&utm_source=github&utm_medium=referral&utm_campaign=classics_readme#graph)。37 条关联用于引导对读，不能据此推定某一命盘具有这些特征。

```python
from paintedfate_bazi import explore_bazi
from paintedfate_bazi.graph import mentioned_terms

for term in mentioned_terms("七杀和大运有什么关系？"):
    node = explore_bazi(term)
    print(node["term"], node["editorial_zh"])
    print(node["locator"], node["passage"]["source"])
    print([edge["term"] for edge in node["related"]])
```

每个词条都附双语编者按和核对过的原文。匹配只识别明确出现的词和别名，不能判断提问者是否认同原文中的说法。

## 跨书对读

[查看八个对读主题](https://paintedfate.com/static/classics.html?lang=zh&utm_source=github&utm_medium=referral&utm_campaign=classics_readme#topics)

```python
from paintedfate_bazi import compare_topics, search_topics

for hit in search_topics("怎样判断旺衰？"):
    print(hit["locator"], hit["excerpt"])
comparison = compare_topics("偏官")
if comparison["status"] == "matched":
    print(comparison["editorial_zh"])
    for passage in comparison["passages"]:
        print(passage["book"], passage["locator"], passage["text"])
```

主题包括月令、旺衰、七杀、用神、调候、伤官见官、食神生财和从格。一次只查一个主题。无法识别或同时识别出多个主题时，接口不附编者按。

## 按日干与节气月查调候

用日干和节气月的月支查询。以癸水生于辰月为例，《穷通宝鉴》分别讨论清明后和谷雨后的情形。

```python
from paintedfate_bazi import lookup_tiaohou

hit = lookup_tiaohou("癸", "辰")
print(hit["scope"], hit["note_zh"])
if hit["locator"]:
    print(hit["locator"], hit["excerpt"])
    print(hit["passage"]["source"])
```

120 种组合中，104 种有单月原文，4 种为两月合论，2 种有特定条件，9 种只有季节总论。乙木丑月在本底本缺少明确的十二月段落，因此返回 `scope="missing"`，不补写原文。

## 排盘规则与隐私

- 支持 1900 至 2050 年，时间精确到分钟。MCP 使用 IANA 时区。夏令时跳过的时间会被拒绝，重复的时间须用 `fold=0` 或 `fold=1` 区分。直接调用 Python 时，请传入出生当时含夏令时的实际 UTC 偏移量。
- 年柱、月柱按节气交接瞬间计算。提供经度后，日柱、时柱采用真太阳时，东经为正。默认 23 点换日，设 `late_zi_advances_day=False` 可改为午夜。
- 出生时间未知时只排三柱，借当地中午定位节气。交节或换日前后的结果可能变化。MCP 只有在提供出生时间和传统排运所需的性别参数后才返回大运，底层 Python 函数的性别默认值为 `male`。
- 本地 MCP 服务通过 stdio 通信，不联网、不保存查询记录。客户端或模型可能处理和保留输入。MCP 响应省略原始出生字段，Python 的 `Chart.to_dict()` 会包含输入。
- 古籍转录未逐字校勘，历史观点仅供文化阅读。

[出生时间不详](https://paintedfate.com/learn/bazi-calculator-without-birth-time?lang=zh&utm_source=github&utm_medium=referral&utm_campaign=engine_readme) · [七个排盘测试案例](https://paintedfate.com/bazi-calculator-test-cases?lang=zh&utm_source=github&utm_medium=referral&utm_campaign=engine_readme) · [乌鲁木齐时区复算](docs/urumqi-clock-check.md) · [六十日柱图鉴](https://paintedfate.com/day-pillar?lang=zh&utm_source=github&utm_medium=referral&utm_campaign=engine_readme)

## 许可与署名

代码采用 [Apache-2.0](LICENSE) 许可。古籍转录和编者整理分别适用各自的许可，详见[底本与署名](SOURCES.md)和[版权声明](NOTICE)。
