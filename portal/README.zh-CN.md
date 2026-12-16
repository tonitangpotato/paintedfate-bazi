**[中文](https://github.com/tonitangpotato/paintedfate-bazi/blob/main/portal/README.zh-CN.md)** | [English](https://github.com/tonitangpotato/paintedfate-bazi/blob/main/portal/README.md)

# 问典 · 古籍检索与离线阅读

[返回项目首页](../README.zh-CN.md) · [藏经阁](https://paintedfate.com/learn?lang=zh&utm_source=github&utm_medium=referral&utm_campaign=classics_portal#classics) · [跨七书查「月令」](https://paintedfate.com/static/classics.html?lang=zh&utm_source=github&utm_medium=referral&utm_campaign=classics_portal#search=%E6%9C%88%E4%BB%A4) · [跨书对读](https://paintedfate.com/static/classics.html?lang=zh&utm_source=github&utm_medium=referral&utm_campaign=classics_portal#topics)

从[《滴天髓》月令论第 1 段](https://paintedfate.com/classics/dts/17#p1)读起，再查《子平真诠》如何使用「月令」。跨书检索按篇目计数，一篇命中多次仍只列一条。检索兼容简繁体，阅读时保留底本原字。

## 生成离线阅读器

在仓库根目录用 Python 3.11 或更高版本运行下列命令。任选一种，生成后双击 HTML 文件即可阅读。无需安装第三方依赖，也无需账号、服务器或 API 密钥。若输出文件已存在，请换一个文件名。

**五书版**使用[本地书目](../paintedfate_bazi/catalog.json)中的五部八字典籍，可全程离线生成。

```sh
python3 portal/build.py -o five.html
```

**七书版**另收《紫微斗数全书》和《增删卜易》。构建时从浮生命书下载九个公开数据文件并核对 SHA-256。校验失败时，请先核对底本版本，勿跳过校验。

```sh
python3 portal/build.py --seven -o seven.html
```

如果已有匹配的 `index.json`、`zw1.json` 至 `zw3.json`、`ly0.json` 至 `ly4.json`，可将这九个文件放在 `editions` 目录，离线构建七书版。

```sh
python3 portal/build.py --editions ./editions -o seven.html
```

## 检索与数据处理

- [构建脚本](build.py)校验底本，并将原文、索引和许可声明嵌入[模板](template.html)，生成单个 HTML 文件。
- [索引](index.json)包含 30 个关联词条、跨书对读、调候段落位置和简繁映射。首次使用时统一篇名和正文的检索用字，按字面匹配。
- 点书脊可浏览一部书，勾选跨书检索可同时查多部。可试搜「命宫」「命宮」或「世应」「世應」。在《穷通宝鉴》中选择日干和节气月，可查看原文和适用范围。
- 离线版的查询留在浏览器内。点开排盘、图鉴或底本链接才会访问外部网站。指向浮生命书的链接可包含固定的来源标记、语言和段落编号，不含检索词或出生资料。
- 离线版不含网站的账号、支付和画作。七书版只扩展浏览器阅读器，Python 和 MCP 接口仍检索五部书。

## 底本、署名与限制

代码采用 [Apache-2.0](../LICENSE) 许可。简繁转换数据来自 Yichen Huang 的 OpenCC Python 0.1.7，许可随生成文件附带。古籍转录与编者整理另有使用条件。请保留署名、标明改动，并查阅[底本说明](../SOURCES.md)和[版权声明](../NOTICE)。

- 《紫微斗数全书》来自维基文库贡献者（[卷一](https://zh.wikisource.org/w/index.php?oldid=13706661)、[卷二](https://zh.wikisource.org/w/index.php?oldid=1963110)、[卷三](https://zh.wikisource.org/w/index.php?oldid=2268626)），本项目补充分节标题与位置索引，适用 [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)。
- 《增删卜易》使用[殆知阁转录本](https://github.com/garychowcmu/daizhigev20/blob/4a6d6f2088825f132521d848c2ea86cf9c9a7620/易藏/术数/增删卜易.txt)，卷二第 454 段有缺文。再分发前请核对来源。
- 电子转录未经逐字校勘，编号仅供查找。引文请按底本复核。项目代码许可不涵盖品牌和画作。
