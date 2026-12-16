[中文](https://github.com/tonitangpotato/paintedfate-bazi/blob/main/portal/README.zh-CN.md) | **[English](https://github.com/tonitangpotato/paintedfate-bazi/blob/main/portal/README.md)**

# Search the Chinese classics offline

[Project overview](../README.md) · [Library](https://paintedfate.com/learn?lang=en&utm_source=github&utm_medium=referral&utm_campaign=classics_portal#classics) · [Search seven books for 月令](https://paintedfate.com/static/classics.html?lang=en&utm_source=github&utm_medium=referral&utm_campaign=classics_portal#search=%E6%9C%88%E4%BB%A4) · [Compare topics](https://paintedfate.com/static/classics.html?lang=en&utm_source=github&utm_medium=referral&utm_campaign=classics_portal#topics)

Start with [the opening of Di Tian Sui’s chapter on 月令](https://paintedfate.com/classics/dts/17#p1), then compare the same term in Zi Ping Zhen Quan. Results count chapters, so a chapter with several matches appears once. The reader matches both simplified and traditional characters and preserves the original text. English navigation and notes accompany the Chinese passages.

## Build a local reader

From the repository root, run one command below with Python 3.11 or newer. Open the resulting HTML file in your browser. No pip dependencies, account, server or API key are required. Choose a new filename if the output already exists.

**Five books** use the [bundled BaZi collection](../paintedfate_bazi/catalog.json). This build works entirely offline.

```sh
python3 portal/build.py -o five.html
```

**Seven books** add Zi Wei Dou Shu Quan Shu and Zeng Shan Bu Yi. The build downloads nine public files from Painted Fate and checks their SHA-256 digests. If a check fails, verify the edition before rebuilding.

```sh
python3 portal/build.py --seven -o seven.html
```

To build all seven books offline, put matching copies of `index.json`, `zw1.json` through `zw3.json` and `ly0.json` through `ly4.json` in `editions`.

```sh
python3 portal/build.py --editions ./editions -o seven.html
```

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
- Verify quotations against the source editions. Paragraph numbers are navigation aids. The code license does not cover the brand or artwork.
