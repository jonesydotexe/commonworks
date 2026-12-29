"""Build an isolated Hugo preview. No publishing or repository mutation."""
import argparse
import json
import hashlib
import re
from urllib.parse import urlsplit, unquote
import posixpath
from pathlib import Path
import shutil
import subprocess
import tempfile
import tomllib
from html.parser import HTMLParser

ROOT = Path(__file__).resolve().parents[1]
PUBLIC = {"index.html", "demo/index.html", "assets/site.css", "registry/index.html"}
DOCUMENTS = (
    ("overview", "readme.md"),
    ("rulebook", "rulebook.md"),
    ("glossary", "glossary.md"),
    ("roadmap", "roadmap.md"),
    ("decisions", "decisions.md"),
    ("changelog", "changelog.md"),
    ("business-model", "business-model.md"),
    ("legal-structure", "legal-structure.md"),
    ("constitution", "constitution.md"),
    ("economic-constitution", "economic-constitution.md"),
)
PUBLIC |= {"docs/index.html", "research/index.html", "projects/index.html", "applications/index.html"} | {f"docs/{slug}/index.html" for slug, _ in DOCUMENTS}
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
        projects.append(dict(id=key, name=row["name"], symbol=symbol,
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

def application_data():
    raw = (ROOT / "site/sources/anthro-taxonomy.json").read_bytes()
    evidence = json.loads((ROOT / "site/sources/anthro-lock.json").read_text())
    blob = hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest()
    if blob != evidence["blob"]:
        raise ValueError("Taxonomy snapshot does not match audited Git blob")
    taxonomy = json.loads(raw)
    domains = taxonomy["domains"]
    if taxonomy["categories_version"] != 1 or len(domains) != 5:
        raise ValueError("Unexpected taxonomy schema or domain count")
    labels = []
    names = set()
    origin = "https://github.com/" + evidence["repository"] + "/blob/" + evidence["commit"] + "/"
    for domain in domains:
        labels.append(domain["name"])
        if len(domain["categories"]) != 5:
            raise ValueError("Unexpected application count")
        for app in domain["categories"]:
            names.add(app["name"])
            labels.extend([app["name"], *app["operations"]])
            if len(app["operations"]) != 5:
                raise ValueError("Unexpected operation count")
            app["doc"] = origin + evidence["application_docs"].get(app["name"], "docs/commands.md")
            app["demo"] = evidence["demo_base"] + "#" + app["name"]
    if len(labels) != 155 or len(set(labels)) != 155 or any(not re.fullmatch("[a-z][a-z0-9_]*", x) for x in labels):
        raise ValueError("Canonical taxonomy labels are not globally unique")
    if any(not set(app["dependencies"]) <= names for d in domains for app in d["categories"]):
        raise ValueError("Unknown taxonomy dependency")
    project_docs = {}
    for key, row in evidence["project_docs"].items():
        project_docs[{"mythosoftware":"mytho.software", "nlhe-poker":"nlhe.poker"}.get(key,key)] = dict(
            url="https://github.com/jonesydotexe/" + row["repo"] + "/blob/" + row["commit"] + "/" + row["path"])
    for extra in evidence["extras"]:
        extra["source_url"] = origin + extra["path"]
    return dict(**evidence, domains=domains, status=taxonomy["status"], application_count=len(names),
                operation_count=len(labels)-5-len(names), source_url=origin+evidence["source"],
                architecture_url=origin+"docs/architecture.md", commands_url=origin+"docs/commands.md",
                projected_docs=project_docs) | {"project_docs":project_docs}

def stage_documents(site, data):
    routes = {path: slug for slug, path in DOCUMENTS}
    records = []
    commit = subprocess.check_output(["git", "-C", str(ROOT), "rev-parse", "HEAD"], text=True).strip()
    source_root = "https://github.com/jonesydotexe/commonworks/blob/" + commit + "/"
    for slug, source in DOCUMENTS:
        path = ROOT / source
        if path.is_symlink() or not path.is_file():
            raise ValueError("Invalid document source: " + source)
        raw = path.read_bytes()
        title, sep, body = raw.decode("utf-8").partition("\n")
        if not sep or not title.startswith("# "):
            raise ValueError("Expected source title: " + source)
        def link(match):
            text, destination = match.groups()
            u = urlsplit(destination)
            if u.scheme or u.netloc or destination.startswith("#"):
                return match.group(0)
            target = posixpath.normpath(posixpath.join(posixpath.dirname(source), u.path))
            fragment = "#" + u.fragment if u.fragment else ""
            if target in routes:
                href = "../" + routes[target] + "/" + fragment
            elif target == "manifest.toml":
                href = "../../registry/" + fragment
            elif target == "LICENSE":
                href = source_root + "LICENSE" + fragment
            elif target.startswith("context/"):
                return text + " (context material excluded from this preview)"
            else:
                raise ValueError("Unreviewed relative document link: " + destination)
            return "[" + text + "](" + href + ")"
        lines = []
        fenced = False
        for line in body.splitlines(keepends=True):
            if line.lstrip().startswith(chr(96)*3):
                fenced = not fenced
            elif not fenced:
                line = re.sub(r"\[([^\]\n]+)\]\(([^)\n]+)\)", link, line)
            lines.append(line)
        metadata = dict(title=title[2:], layout="document", url=f"/docs/{slug}/",
                        home="../../", css="../../assets/site.css", source=source,
                        source_url=source_root + source, digest=hashlib.sha256(raw).hexdigest())
        front = "\n".join(f"{key} = {json.dumps(value, ensure_ascii=False)}" for key, value in metadata.items())
        (site / "content" / f"doc-{slug}.md").write_text("+++\n" + front + "\n+++\n" + "".join(lines), encoding="utf-8")
        records.append(dict(slug=slug, title=title[2:], source=source))
    (data / "documents.json").write_text(json.dumps({"records":records}), encoding="utf-8")

class Page(HTMLParser):
    def __init__(self):
        super().__init__()
        self.ids = set()
        self.links = []
        self.apps = []
        self.operations = []
    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if "data-app" in attrs:
            self.apps.append(attrs["data-app"])
        if "data-operation" in attrs:
            self.operations.append(attrs["data-operation"])
        if "id" in attrs:
            if attrs["id"] in self.ids:
                raise ValueError("Duplicate ID")
            self.ids.add(attrs["id"])
        if tag == "a":
            self.links.append(attrs.get("href", ""))
        if "style" in attrs or tag == "style" or any(k.startswith("on") for k in attrs):
            raise ValueError("Unexpected inline styling or handler")
        if tag == "script":
            raise ValueError("Unexpected script in home")

def verify(output):
    files = {p.relative_to(output).as_posix() for p in output.rglob("*") if p.is_file()}
    if files != PUBLIC or any(p.is_symlink() for p in output.rglob("*")):
        raise ValueError(f"Unexpected preview files: {files ^ PUBLIC}")
    if (output / "demo/index.html").read_bytes() != (ROOT / "demo/index.html").read_bytes():
        raise ValueError("Registry demo changed")
    pages = {}
    for name in PUBLIC:
        if name.endswith(".html") and name != "demo/index.html":
            parser = Page()
            html = (output / name).read_text()
            parser.feed(html)
            if "default-src 'none'" not in html:
                raise ValueError("Missing CSP: " + name)
            pages[name] = parser
    for name, parser in pages.items():
        for href in parser.links:
            parsed = urlsplit(href)
            if parsed.scheme == "https":
                continue
            if parsed.scheme or parsed.netloc or parsed.path.startswith("/"):
                raise ValueError("Unexpected link: " + href)
            target = name if not parsed.path else posixpath.normpath(posixpath.join(posixpath.dirname(name), parsed.path))
            if parsed.path.endswith("/"):
                target = posixpath.normpath(posixpath.join(target, "index.html"))
            if target not in PUBLIC:
                raise ValueError(f"Broken route: {name}: {href} -> {target}")
            if parsed.fragment and target in pages and unquote(parsed.fragment) not in pages[target].ids:
                raise ValueError(f"Broken anchor: {name}: {href}")
    canonical = application_data()
    parsed_apps = pages["applications/index.html"]
    apps = [a for d in canonical["domains"] for a in d["categories"]]
    if parsed_apps.apps != [a["name"] for a in apps] or parsed_apps.operations != [op for a in apps for op in a["operations"]]:
        raise ValueError("Rendered taxonomy differs from audited source")
    if not all(a["demo"] in parsed_apps.links and a["doc"] in parsed_apps.links for a in apps):
        raise ValueError("Missing source-verified app entry point")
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
        stage_documents(site, data)
        (data / "anthro.json").write_text(json.dumps(application_data()), encoding="utf-8")
        demo = site / "static/demo"
        demo.mkdir()
        shutil.copyfile(ROOT / "demo/index.html", demo / "index.html")
        subprocess.run(["hugo", "--source", str(site), "--destination", str(output),
                        "--environment", "production"], check=True)
    # Goldmark emits inline table alignment. Translate only known generated
    # alignment attributes into external CSS classes; preserve strict CSP.
    for slug, _ in DOCUMENTS:
        page = output / "docs" / slug / "index.html"
        html = page.read_text()
        html = re.sub(r'(<(?:th|td)) style="text-align:\s*(left|right|center);?"',
                      lambda m: m[1] + ' class="align-' + m[2] + '"', html)
        page.write_text(html, encoding="utf-8")
    return verify(output)

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    result = build(args.output.resolve())
    with tempfile.TemporaryDirectory(prefix="cw-hugo-repeat-") as tmp:
        if result != build(Path(tmp) / "public"):
            raise ValueError("Non-reproducible site output")
    print("PASS: exact public allowlist, canonical documents, unchanged demo, internal links, HFIL and repeat build")
