# 问典 · Search the Chinese classics

[直接查七书](https://paintedfate.com/static/classics.html?utm_source=github&utm_medium=referral&utm_campaign=classics_portal&lang=zh) · [English interface](https://paintedfate.com/static/classics.html?utm_source=github&utm_medium=referral&utm_campaign=classics_portal&lang=en) · [对读月令](https://paintedfate.com/static/classics.html?lang=zh#topics)

试搜「月令」，打开《滴天髓》的《月令论》，再读《子平真诠》中同一词的上下文。跨书检索按篇目计数，一篇命中多次仍只列一条。简繁匹配保留底本原字。英文界面提供导航与编者说明，古文保留中文。

[在藏经阁浏览七部古籍](https://paintedfate.com/learn?lang=zh&utm_source=github&utm_medium=referral&utm_campaign=classics_portal#classics) · [查「月令」](https://paintedfate.com/static/classics.html?lang=zh&utm_source=github&utm_medium=referral&utm_campaign=classics_portal#search=%E6%9C%88%E4%BB%A4) · [《滴天髓》月令论第 1 段](https://paintedfate.com/classics/dts/17#p1)

## 下载后离线查阅 / Build a local reader

Run from a checkout of this repository with Python 3.11 or later. No pip dependencies, login, server or API key. Open the generated file in a browser. Choose a new output name if the file exists.

在仓库根目录任选一条命令，生成后双击 HTML 文件即可使用。五书版构建全程离线。七书版首次生成时从浮生命书下载九个公开数据文件并核对 SHA-256，生成后同样可离线检索。若网站更新导致校验失败，请先检查新版来源，勿跳过校验。

~~~sh
python3 portal/build.py -o five.html
python3 portal/build.py --seven -o seven.html
~~~

The first command uses the five collections in [the package catalog](../paintedfate_bazi/catalog.json). The second adds 紫微斗数全书 and 增删卜易 from the public website. If you have the nine matching files (index.json, zw1–3.json and ly0–4.json), use the following command without network access.

~~~sh
python3 portal/build.py --editions ./editions -o seven.html
~~~

## How it works

- [build.py](build.py) checks the edition files, then embeds the texts, index and notices into [template.html](template.html). The output is one portable file. No server-side code runs when reading it.
- [index.json](index.json) contains 30 linked terms, cross-book comparisons, seasonal passage offsets and the character map. The reader normalizes titles and passages on first use, then matches literal substrings. It does not use embeddings. English and Chinese controls share the same passages.
- Select a spine to browse a book. Enable cross-book search for all collections. Try 命宫 and 命宮, then 世应 and 世應. In 穷通宝鉴, select a day stem and a solar month to inspect the passage and its scope.
- Queries stay in the browser. Chart, atlas and original-edition links open external sites only when selected. Links to Painted Fate can carry a fixed campaign label, language and passage identifier. They do not contain the query or birth data.
- This standalone reader adapts the online interface. It omits the site's accounts, payments and artwork. The seven-book option augments this reader only. The Python and MCP search API still covers five books.

## Editions, credits and limitations

See [SOURCES.md](../SOURCES.md), [NOTICE](../NOTICE) and [Apache-2.0](../LICENSE). Code is Apache-2.0. OpenCC Python 0.1.7 by Yichen Huang supplies character conversions. Its license is embedded in the output. The original transcriptions and editorial contributions retain their separate terms. Preserve source credits and indicate changes.

- 紫微斗数全书 comes from Chinese Wikisource contributors ([卷一](https://zh.wikisource.org/w/index.php?oldid=13706661), [卷二](https://zh.wikisource.org/w/index.php?oldid=1963110), [卷三](https://zh.wikisource.org/w/index.php?oldid=2268626)). Local section headings and offsets were added. [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).
- 增删卜易 uses the [殆知阁 transcription](https://github.com/garychowcmu/daizhigev20/blob/4a6d6f2088825f132521d848c2ea86cf9c9a7620/易藏/术数/增删卜易.txt). Volume 2, paragraph 454 has a gap. Consult the source before redistributing this additional edition.
- 电子转录未逐字校勘，编号仅用于查找。引文请按底本复核。项目代码许可不涵盖品牌和画作。
