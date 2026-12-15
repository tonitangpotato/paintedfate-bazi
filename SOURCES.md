# Sources and attribution · 古籍来源

## Di Tian Sui · 滴天髓

The dataset in `paintedfate_bazi/ditiansui.json` is a selection of 42 chapters from [《滴天髓》 on Chinese Wikisource](https://zh.wikisource.org/wiki/滴天髓), traditionally attributed to 劉基. Attribution is historical, not a conclusion about authorship. Credit to [Chinese Wikisource contributors and editors](https://zh.wikisource.org/w/index.php?title=滴天髓&action=history).

Painted Fate selected and numbered the text, separated headings from paragraphs and converted the transcription to JSON for retrieval. Numbers refer to this edition only. Search normalizes the query and index to simplified Chinese. Returned passages preserve the stored traditional Chinese. Chapters may contain commentary. The dataset does not separate commentators or constitute a critical edition.

The historical text is public domain. For any copyrightable contributions to this transcription, selection and adaptation, we distribute the dataset under [Creative Commons Attribution-ShareAlike 4.0 International](https://creativecommons.org/licenses/by-sa/4.0/). Retain attribution and the license link, mark changes and share adaptations under the same license. No exclusive rights are claimed over public-domain material. The dataset is separate from the Apache-2.0 software.

本版选收维基文库《滴天髓》四十二篇，保留繁体原文，重新分篇、编号并整理为 JSON。检索支持简繁体。篇号仅对应本版，古籍原文和后人注文可能并存。整理、转录与选编中受著作权保护的部分依 CC BY-SA 4.0 分发。请保留来源与许可链接，标明修改，并以相同许可共享改编内容。

## Computation

The calendar is provided by [lunar-python](https://github.com/6tail/lunar-python). The project computes its own clock corrections and applies the conventions described in the README. Classical texts are searchable references. They do not enter the numerical calculations. Dependencies are installed separately under their respective licenses.
