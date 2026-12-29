"""Build an isolated Hugo preview. No publishing or repository mutation."""
import argparse
import json
from pathlib import Path
import shutil
import subprocess
import tempfile
import tomllib
from html.parser import HTMLParser

ROOT = Path(__file__).resolve().parents[1]
PUBLIC = {"index.html", "demo/index.html", "assets/site.css", "registry/index.html"}
CURATED = (
    ("anthro.software", "A", "Modular software infrastructure and applications"),
    ("mytho.software", "M", "Interface and design systems"),
    ("cels", "C", "Education and competency development"),
    ("rose", "R", "Linguistic research and language technology"),
    ("hfil", "H", "Human Functioning and Independent Living research"),
    ("nlhe.poker", "+", "Commercial application development"),
)

def registry():
    with (ROOT / "manifest.toml").open("rb") as handle:
        manifest = tomllib.load(handle)
    projects = []
    for key, symbol, description in CURATED:
        row = manifest["projects"][key]
        repo = row.get("repository") or row.get("source_repository")
        projects.append(dict(name=row["name"], symbol=symbol,
                             description=description,
                             dormant=row.get("active") is False,
                             url="https://github.com/" + repo if repo else ""))
    records = []
    for key, row in sorted(manifest["projects"].items()):
        repo = row.get("repository") or row.get("source_repository")
        records.append(dict(id=key, name=row["name"], area=row["area"],
                            priority=row["priority"], evidence=row["evidence"],
                            branches=row["branches"],
                            dormant=row.get("active") is False,
                            url="https://github.com/" + repo if repo else ""))
    return dict(as_of=str(manifest["as_of"]), approval=manifest["approval"],
                projects=projects, records=records)

class Page(HTMLParser):
    def __init__(self):
        super().__init__()
        self.ids = set()
        self.links = []
    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if "id" in attrs:
            if attrs["id"] in self.ids:
                raise ValueError("Duplicate ID")
            self.ids.add(attrs["id"])
        if tag == "a":
            self.links.append(attrs.get("href", ""))
        if tag == "script":
            raise ValueError("Unexpected script in home")

def verify(output):
    files = {p.relative_to(output).as_posix() for p in output.rglob("*") if p.is_file()}
    if files != PUBLIC or any(p.is_symlink() for p in output.rglob("*")):
        raise ValueError(f"Unexpected preview files: {files ^ PUBLIC}")
    if (output / "demo/index.html").read_bytes() != (ROOT / "demo/index.html").read_bytes():
        raise ValueError("Registry demo changed")
    html = (output / "index.html").read_text()
    parser = Page()
    parser.feed(html)
    for href in parser.links:
        if href.startswith("#") and href[1:] not in parser.ids:
            raise ValueError(f"Broken anchor: {href}")
        if not href.startswith(("#", "https://github.com/", "./")):
            raise ValueError(f"Unexpected link: {href}")
    if "./demo/" not in parser.links or "./registry/" not in parser.links or 'href="./assets/site.css"' not in html:
        raise ValueError("Missing project-prefix-safe links")
    if "Dormant research proposal" not in html:
        raise ValueError("HFIL state missing")
    if "default-src 'none'" not in html:
        raise ValueError("Missing CSP")
    registry_html = (output / "registry/index.html").read_text()
    registry_parser = Page()
    registry_parser.feed(registry_html)
    for record in registry()["records"]:
        if record["id"] not in registry_parser.ids:
            raise ValueError("Missing registry record: " + record["id"])
    if "../" not in registry_parser.links or "../demo/" not in registry_parser.links:
        raise ValueError("Missing registry navigation")
    return {name: (output / name).read_bytes() for name in PUBLIC}

def build(output):
    if output.exists() or output.is_symlink():
        raise ValueError("Choose a fresh output directory")
    with tempfile.TemporaryDirectory(prefix="cw-hugo-") as tmp:
        site = Path(tmp) / "site"
        shutil.copytree(ROOT / "site", site)
        data = site / "data"
        data.mkdir()
        (data / "home.json").write_text(json.dumps(registry()), encoding="utf-8")
        demo = site / "static/demo"
        demo.mkdir()
        shutil.copyfile(ROOT / "demo/index.html", demo / "index.html")
        subprocess.run(["hugo", "--source", str(site), "--destination", str(output),
                        "--environment", "production"], check=True)
    return verify(output)

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    result = build(args.output.resolve())
    with tempfile.TemporaryDirectory(prefix="cw-hugo-repeat-") as tmp:
        if result != build(Path(tmp) / "public"):
            raise ValueError("Non-reproducible site output")
    print("PASS: exact public allowlist, unchanged demo, internal links, HFIL and repeat build")
