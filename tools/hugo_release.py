"""Validate and package the exact Hugo candidate; never publish it."""
import argparse
import hashlib
from html.parser import HTMLParser
import io
import json
from pathlib import Path
import re
import runpy
import subprocess
import tarfile
import tempfile

ROOT = Path(__file__).resolve().parents[1]
preview = runpy.run_path(str(ROOT / "tools/hugo_preview.py"))
legacy = runpy.run_path(str(ROOT / "tools/pages.py"))
PUBLIC = frozenset(preview["PUBLIC"])
POLICY = "default-src 'none'; base-uri 'none'; form-action 'none'; connect-src 'none'; style-src 'self'; img-src data:;"
MAX_SITE = 512 * 1024
MAX_PAGE = 128 * 1024
MAX_CSS = 32 * 1024

class Semantics(HTMLParser):
    def __init__(self):
        super().__init__()
        self.lang = None
        self.counts = {}
        self.policies = []
        self.navs = []
        self.title = ""
        self.in_title = False
        self.link = None
        self.empty_links = 0
    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        self.counts[tag] = self.counts.get(tag, 0) + 1
        if tag == "html":
            self.lang = attrs.get("lang")
        elif tag == "title":
            self.in_title = True
        elif tag == "nav":
            self.navs.append(attrs.get("aria-label"))
        elif tag == "meta" and attrs.get("http-equiv") == "Content-Security-Policy":
            self.policies.append(attrs.get("content"))
        elif tag == "a":
            if self.link is not None:
                raise ValueError("Nested link")
            self.link = attrs.get("aria-label", "")
    def handle_data(self, data):
        if self.in_title:
            self.title += data
        if self.link is not None:
            self.link += data
    def handle_endtag(self, tag):
        if tag == "title":
            self.in_title = False
        if tag == "a":
            if self.link is None or not self.link.strip():
                self.empty_links += 1
            self.link = None

def validate_public(data):
    if set(data) != PUBLIC:
        raise ValueError("Public inventory mismatch")
    total = sum(map(len, data.values()))
    if total > MAX_SITE:
        raise ValueError("Site byte budget exceeded")
    for name, body in data.items():
        if len(body) > (MAX_CSS if name.endswith(".css") else MAX_PAGE):
            raise ValueError("File byte budget exceeded: " + name)
        if name == "demo/index.html":
            legacy["verify_html"](body)
            if body != subprocess.check_output(["git", "show", "HEAD:demo/index.html"], cwd=ROOT):
                raise ValueError("Legacy demo changed")
            continue
        if name.endswith(".html"):
            page = Semantics()
            page.feed(body.decode("utf-8"))
            if (page.lang != "en-GB" or not page.title.strip() or page.counts.get("h1") != 1
                    or page.counts.get("main") != 1 or not page.navs or not all(page.navs)
                    or page.empty_links or page.policies != [POLICY]):
                raise ValueError("Semantic or CSP validation failed: " + name)
            if re.search(rb"(?i)(?:src|href)\s*=\s*[\"'](?:javascript:|//)", body):
                raise ValueError("Unexpected active or protocol-relative URL: " + name)
    return total

def directory_names(data):
    return {"."} | {"./" + str(parent) for name in data
                    for parent in Path(name).parents if str(parent) != "."}


def add_directories(tar, directories):
    for name in sorted(directories):
        entry = tarfile.TarInfo(name)
        entry.type = tarfile.DIRTYPE
        entry.mode = 0o755
        tar.addfile(entry)


def inspect(archive, data):
    seen = set()
    directories = set()
    expected_dirs = directory_names(data)
    with tarfile.open(archive, "r:") as tar:
        for item in tar:
            raw = item.name
            if item.isdir():
                if (raw not in expected_dirs or raw in directories or item.size != 0
                        or item.mode != 0o755 or item.uid != 0 or item.gid != 0 or item.mtime != 0):
                    raise ValueError("Unexpected archive directory: " + raw)
                directories.add(raw)
                continue
            if not raw.startswith("./"):
                raise ValueError("Noncanonical archive path: " + raw)
            name = raw[2:]
            if name not in PUBLIC or name in seen or not item.isfile():
                raise ValueError("Unexpected archive member: " + name)
            if item.mode != 0o644 or item.uid != 0 or item.gid != 0 or item.mtime != 0:
                raise ValueError("Noncanonical archive metadata")
            if item.size != len(data[name]) or tar.extractfile(item).read() != data[name]:
                raise ValueError("Archive bytes differ: " + name)
            seen.add(name)
    if seen != PUBLIC or directories != expected_dirs:
        raise ValueError("Incomplete archive")

def write_archive(target, data):
    with tarfile.open(target, "x", format=tarfile.USTAR_FORMAT) as tar:
        add_directories(tar, directory_names(data))
        for name in sorted(data):
            entry = tarfile.TarInfo("./" + name)
            entry.size = len(data[name])
            entry.mode = 0o644
            tar.addfile(entry, io.BytesIO(data[name]))
    inspect(target, data)

def negative_tests(data):
    with tempfile.TemporaryDirectory() as tmp:
        target = Path(tmp) / "bad.tar"
        for case in ("extra", "missing", "duplicate", "changed", "symlink", "hardlink", "traversal", "metadata", "missing-directory", "extra-directory", "directory-metadata", "duplicate-directory", "bare-path"):
            with tarfile.open(target, "w", format=tarfile.USTAR_FORMAT) as tar:
                dirs = directory_names(data)
                add_directories(tar, dirs - {"."} if case == "missing-directory" else
                                    dirs - {"."} if case == "directory-metadata" else dirs)
                if case == "extra-directory":
                    add_directories(tar, {"./unexpected"})
                if case == "duplicate-directory":
                    add_directories(tar, {"."})
                if case == "directory-metadata":
                    entry = tarfile.TarInfo(".")
                    entry.type = tarfile.DIRTYPE
                    entry.mode = 0o777
                    tar.addfile(entry)
                for name, value in sorted(data.items()):
                    if case == "missing" and name == "index.html":
                        continue
                    info = tarfile.TarInfo(name if case == "bare-path" else "./" + name)
                    info.mode = 0o644
                    if case == "changed" and name == "index.html":
                        value = b"!" + value[1:]
                    if case == "metadata":
                        info.mode = 0o755
                    if case in ("symlink", "hardlink") and name == "index.html":
                        info.type = tarfile.SYMTYPE if case == "symlink" else tarfile.LNKTYPE
                        info.linkname = "private"
                        value = b""
                    info.size = len(value)
                    tar.addfile(info, io.BytesIO(value))
                if case in ("extra", "duplicate", "traversal"):
                    tar.addfile(tarfile.TarInfo({"extra":"./.env", "duplicate":"./index.html", "traversal":"./../private"}[case]))
            try:
                inspect(target, data)
            except ValueError:
                continue
            raise AssertionError("Accepted invalid archive: " + case)
        print("Thirteen invalid archive cases rejected")

def run(public, output):
    if subprocess.check_output(["git", "status", "--porcelain", "--untracked-files=all"], cwd=ROOT):
        raise ValueError("Release rehearsal requires a clean checkout")
    data = preview["verify"](public)
    total = validate_public(data)
    # Independent rebuild from the same checked-out commit, not a PR artifact.
    with tempfile.TemporaryDirectory(prefix="release-rebuild-") as tmp:
        if data != preview["build"](Path(tmp) / "public"):
            raise ValueError("Release rebuild differs from browser candidate")
        output.mkdir(parents=True, exist_ok=False)
        archive = output / "artifact.tar"
        write_archive(archive, data)
        repeat = Path(tmp) / "repeat.tar"
        write_archive(repeat, data)
        if archive.read_bytes() != repeat.read_bytes():
            raise ValueError("Archive is not reproducible")
    negative_tests(data)
    report = {
        "revision":subprocess.check_output(["git","rev-parse","HEAD"], cwd=ROOT,text=True).strip(),
        "release_authorised":False,
        "archive_sha256":hashlib.sha256(archive.read_bytes()).hexdigest(),
        "total_public_bytes":total,
        "budget_bytes":MAX_SITE,
        "files":[{"path":name,"bytes":len(body),"sha256":hashlib.sha256(body).hexdigest()} for name,body in sorted(data.items())],
    }
    (output / "review.json").write_text(json.dumps(report, indent=2)+"\n", encoding="utf-8")
    print(json.dumps(report, indent=2))
    print("PASS: candidate archive and rebuild, strict CSP and semantic checks, byte budgets; publication disabled")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("public", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    run(args.public.resolve(), args.output.resolve())
