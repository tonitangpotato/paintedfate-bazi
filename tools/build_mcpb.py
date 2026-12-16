"""Build an unsigned UV-based desktop extension from the installed project."""
import asyncio
import json
from pathlib import Path
import tomllib
from zipfile import ZipFile, ZIP_DEFLATED

ROOT = Path(__file__).resolve().parents[1]


def build():
    import sys
    sys.path.insert(0, str(ROOT))
    from paintedfate_bazi.server import WEBSITE, mcp

    config = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))
    project = config["project"]
    assert WEBSITE == project["urls"]["Homepage"]
    manifest = {
        "manifest_version": "0.4",
        "name": project["name"],
        "display_name": "Painted Fate BaZi",
        "version": project["version"],
        "description": project["description"],
        "author": {"name": "Painted Fate", "url": WEBSITE},
        "homepage": WEBSITE,
        "documentation": project["urls"]["Repository"],
        "repository": {"type": "git", "url": project["urls"]["Repository"]},
        "license": project["license"],
        "server": {
            "type": "uv",
            "entry_point": "run.py",
            "mcp_config": {
                "command": "uv",
                "args": ["run", "--directory", "${__dirname}", "run.py"],
            },
        },
        "tools": [{"name": t.name, "description": t.description}
                  for t in asyncio.run(mcp.list_tools())],
    }
    output = ROOT / "dist" / f"{project['name']}-{project['version']}.mcpb"
    output.parent.mkdir(exist_ok=True)
    # Explicit allowlist keeps local settings, build caches and credentials out.
    files = [ROOT / name for name in ("README.md", "README.zh-CN.md", "LICENSE",
                                     "NOTICE", "SOURCES.md", "pyproject.toml")]
    patterns = config["tool"]["setuptools"]["package-data"]["paintedfate_bazi"]
    for pattern in ("*.py", *patterns):
        files.extend((ROOT / "paintedfate_bazi").glob(pattern))
    with ZipFile(output, "w", compression=ZIP_DEFLATED) as archive:
        archive.writestr("manifest.json", json.dumps(manifest, ensure_ascii=False, indent=2))
        archive.writestr("run.py", "from paintedfate_bazi.server import main\nmain()\n")
        for path in sorted(files):
            archive.write(path, path.relative_to(ROOT))
    print(output)


if __name__ == "__main__":
    build()
