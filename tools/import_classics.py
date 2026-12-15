"""Offline importer. See SOURCES.md for filenames and attribution."""

from pathlib import Path
import hashlib, json, re, sys
from bs4 import BeautifulSoup

OUT = Path(__file__).resolve().parents[1] / "paintedfate_bazi"
WIKI = "https://zh.wikisource.org/"
ZP = "2fbacc878c3fda44749442867b76737f7d480165"
CC = "https://creativecommons.org/licenses/by-sa/4.0/"


def digest(data):
    return hashlib.sha256(data).hexdigest()


def wiki(folder, page):
    raw = (folder / page.replace("/", "_")).read_bytes()
    text = raw.decode()
    rev = re.search(r'"wgRevisionId":(\d+)', text)
    expected = {"窮通寶鑑": "穷通宝鉴"}.get(page, page)
    if f'"wgPageName":"{expected}"' not in text:
        raise ValueError("Unexpected title: " + page)
    if not rev or "Wikimedia Error" in text:
        raise ValueError(page)
    body = BeautifulSoup(text, "html.parser").select_one(".mw-parser-output")
    for el in body.select(
        "style,script,.mw-editsection,sup.reference,.licenseContainer"
    ):
        el.decompose()
    for br in body.select("br"):
        br.replace_with("\n")
    for img in body.select("img"):
        img.replace_with("〔圖〕")
    return body, dict(
        page=page,
        revision=rev[1],
        source=WIKI + "w/index.php?oldid=" + rev[1],
        input_sha256=digest(raw),
    )


def record(n, title, text):
    lines = [s.strip() for s in text.splitlines() if s.strip()]
    if not lines or not title:
        raise ValueError((n, title))
    return dict(id=f"{n:02}", title=title, text="\n".join(lines))


def sections(body):
    rows = []
    title = None
    parts = []
    for node in body.find_all(recursive=False):
        head = node.select_one("h1,h2,h3,h4,h5")
        if head:
            if title and any(s.strip() for s in parts):
                rows.append(record(len(rows) + 1, title, "\n".join(parts)))
            title = head.text.strip()
            parts = []
        elif title and node.name == "p":
            parts.append(node.text)
    if title and parts:
        rows.append(record(len(rows) + 1, title, "\n".join(parts)))
    if len(rows) < 40:
        raise ValueError("Review section count")
    return rows


def ziping(folder):
    raw = (folder / "zpzq").read_bytes()
    pieces = re.split(r"第(\d\d)章\s*([^：\n]+?)(?=原文：|徐注：)", raw.decode())
    if len(pieces) != 145:
        raise ValueError("Chapter markers changed")
    rows = []
    for i in range(1, len(pieces), 3):
        n, title, body = pieces[i : i + 3]
        parts = re.findall("原文：((?:(?!原文：).)+?)徐注：", body, re.S)
        if len(parts) != body.count("原文："):
            raise ValueError(n)
        if n == "48" and not parts:
            continue
        rows.append(record(int(n), title, "\n".join("".join(p.split()) for p in parts)))
    rows.sort(key=lambda row: row["id"])
    if len(rows) != 47 or sum(len(r["text"].splitlines()) for r in rows) != 289:
        raise ValueError("Check selection")
    return rows, dict(
        revision=ZP,
        input_sha256=digest(raw),
        source=f"https://github.com/liangqis/Chinese-minglixue/blob/{ZP}/子平真诠/full-text.md",
    )


def encode(obj):
    return (json.dumps(obj, ensure_ascii=False, indent=2) + "\n").encode()


def build(folder):
    catalog = {}
    output = {}

    def book(key, title, edition, note):
        catalog[key] = dict(
            title=title,
            edition=edition,
            note=note,
            status="transcription-unverified",
            attribution="Chinese Wikisource contributors · selected and segmented by Painted Fate",
            license=CC,
            files=[],
        )

    def add(key, rows, metadata, name=None):
        name = name or key + ".json"
        if not rows or len({r["id"] for r in rows}) != len(rows):
            raise ValueError(name)
        data = output[name] = encode(rows)
        catalog[key]["files"].append(
            dict(file=name, sha256=digest(data), count=len(rows), **metadata)
        )

    book("dts", "滴天髓", "问典选本", "保留旧版篇号，正文和注文未拆分。")
    old = (OUT / "ditiansui.json").read_bytes()
    catalog["dts"]["files"].append(
        dict(
            file="ditiansui.json",
            source=WIKI + "wiki/滴天髓",
            revision="legacy-0.1.0",
            sha256=digest(old),
            count=42,
        )
    )
    for key, name, page, note in [
        ("qtbj", "穷通宝鉴", "窮通寶鑑", "仅录标题下正文，命例表格未录。"),
        ("yhzp", "渊海子平", "淵海子平", "来源页标注未完且底本待考，仅录标题下正文。"),
    ]:
        body, meta = wiki(folder, page)
        book(key, name, "维基文库转录", note)
        rows = sections(body)
        if key == "qtbj":
            rows = [
                r
                for r in rows
                if r["title"] not in ["十干分论", "论甲木"] or len(r["text"]) > 30
            ]
            for n, row in enumerate(rows, 1):
                row["id"] = f"{n:02}"
        add(key, rows, meta)
    book(
        "smth",
        "三命通会",
        "四库全书本",
        "十二卷按卷编排，〔圖〕处请对照原页，未转录图形和图字。",
    )
    for n, num in enumerate("一 二 三 四 五 六 七 八 九 十 十一 十二".split(), 1):
        body, meta = wiki(folder, f"三命通會_(四庫全書本)/卷{n:02}")
        poem = body.select_one(".poem")
        if not poem or len(poem.text) < 15000:
            raise ValueError(n)
        add("smth", [record(n, "卷" + num, poem.text)], meta, f"smth-{n:02}.json")
    book(
        "zpzq",
        "子平真诠",
        "沈氏原文选段",
        "仅取评注本明确标为原文的段落。未收徐注、序言及只有评注的第48章。",
    )
    catalog["zpzq"].update(
        attribution="沈孝瞻 · transcription from liangqis/Chinese-minglixue, original passages selected by Painted Fate",
        license="Public domain historical text (upstream declaration)",
    )
    add("zpzq", *ziping(folder))
    output["catalog.json"] = encode(catalog)
    return output


if __name__ == "__main__":
    for name, data in build(Path(sys.argv[1])).items():
        if "--check" in sys.argv:
            if data != (OUT / name).read_bytes():
                raise SystemExit("Snapshot drift: " + name)
        else:
            (OUT / name).write_bytes(data)
