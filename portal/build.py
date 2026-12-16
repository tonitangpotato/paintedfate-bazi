"""Build an offline, single-file classics reader with the Python standard library."""
import argparse
import hashlib
import json
from pathlib import Path
from urllib.request import urlopen

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
DATA = ROOT / "paintedfate_bazi"
EDITION_HASHES = {
    "index": "6424157e844b13f23d1fc63d73938edcdc8248a75198b037ccc9f2fef54b9934",
    "ly0": "75b3b3c398d4c6b8eed46c0798701cb4e17ce9d6266af8d0597430c238130765",
    "ly1": "9f320b4bd170cb71567343c0eef3d1866b297637ef56058345abd9f599d9648e",
    "ly2": "b5a37a2bae37d67db28df5005c4cf0b57d2eb7f35984aae9417abc1fd09894d2",
    "ly3": "bc59c0920428949cb870d4863392ebe44eb38858a8dd968a19acf2f22ce0d3fc",
    "ly4": "ca89be87c73797100bd7c926c00fe754e1148c2b90c9890692847a81b886ed80",
    "zw1": "3eedd1e423a8cac30b9de14d3654c68ae2bebdb600f75c72e8cf6c22b4a89784",
    "zw2": "99486d5c753e45b992b10c604007ab3e91cb1c944bfd5a488d3bc196f74d21e0",
    "zw3": "1a4b233e83b5ff04d673c296593d730b574dcc1491712e15a30453e58b00f257",
}


def checked(raw, expected, name):
    if hashlib.sha256(raw).hexdigest() != expected:
        raise ValueError(f"Unexpected edition for {name}. Check its source before updating hashes.")
    return json.loads(raw)


def load_editions(directory):
    result = {}
    for name, digest in EDITION_HASHES.items():
        if directory:
            raw = (directory / f"{name}.json").read_bytes()
        else:
            with urlopen(f"https://paintedfate.com/static/editions/{name}.json", timeout=45) as response:
                raw = response.read()
        result[name] = checked(raw, digest, name)
    return result


def render(editions):
    def read(path):
        return path.read_text(encoding="utf-8")

    books = {}
    for key, book in json.loads(read(DATA / "catalog.json")).items():
        books[key] = []
        for unit in book["files"]:
            path = DATA / unit["file"]
            books[key].extend(checked(path.read_bytes(), unit["sha256"], path.name))
    index = json.loads(read(HERE / "index.json"))
    notes = [read(ROOT / f) for f in ("NOTICE", "SOURCES.md", "LICENSE")]
    notes.extend(["OpenCC Python 0.1.7 · Yichen Huang · character mapping", index.pop("license")])
    if editions:
        notes.append("紫微斗数全书 · Chinese Wikisource contributors, CC BY-SA 4.0. "
                     "增删卜易 · 殆知阁. Local navigation numbers added by Painted Fate.")
        notes.extend(meta["source"] for meta in editions["index"].values())
    payload = dict(books=books, editions=editions, index=index, notice="\n\n".join(notes))
    data = json.dumps(payload, ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c")
    return read(HERE / "template.html").replace("__LIBRARY__", data)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--seven", action="store_true", help="download two additional public editions")
    mode.add_argument("--editions", type=Path, help="read the nine additional JSON files locally")
    parser.add_argument("-o", "--output", type=Path, default=Path("classics.html"))
    args = parser.parse_args()
    editions = load_editions(args.editions) if args.seven or args.editions else {}
    page = render(editions)
    with args.output.open("x", encoding="utf-8") as stream:
        stream.write(page)
    print(args.output.resolve().as_uri())
