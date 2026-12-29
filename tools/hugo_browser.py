"""Cross-engine preview checks against the real repository-prefixed HTTP routes."""
import argparse
from time import perf_counter
from statistics import median
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Thread
from urllib.parse import urlparse

from playwright.sync_api import sync_playwright

WIDTHS = (320, 390, 768, 1440)
ENGINES = ("chromium", "firefox", "webkit")
MODES = ("light", "dark")

LAYOUT = """() => {
  const root = document.documentElement;
  const outside = [...document.querySelectorAll('main h1, main h2, main a, .top nav a, .project, .architecture')]
    .filter(e => { const r=e.getBoundingClientRect(); return r.width && (r.left < -1 || r.right > innerWidth+1); })
    .map(e => e.textContent.trim().slice(0,80));
  return {width:root.scrollWidth, viewport:innerWidth, outside};
}"""

COLORS = """() => {
  const parse = c => c.match(/[0-9.]+/g).slice(0,3).map(Number);
  const luminance = c => parse(c).map(v=>v/255).map(v=>v<=0.04045?v/12.92:((v+0.055)/1.055)**2.4)
    .reduce((s,v,i)=>s+v*[0.2126,0.7152,0.0722][i],0);
  const bg = luminance(getComputedStyle(document.body).backgroundColor);
  return [...document.querySelectorAll('main h1,main h2,main h3,main p,main dd,main dt,main li,main a,main th,main td,main code,main .label,main .architecture span,main .architecture b,main #principles span,.top nav a')]
    .filter(e=>e.getBoundingClientRect().width)
    .map(e=>{ const fg=luminance(getComputedStyle(e).color); return {text:e.textContent.trim().slice(0,60), ratio:(Math.max(fg,bg)+0.05)/(Math.min(fg,bg)+0.05)}; })
    .filter(e=>e.ratio<4.5);
}"""

def check_layout(page):
    layout = page.evaluate(LAYOUT)
    assert layout["width"] <= layout["viewport"] + 1 and not layout["outside"], layout
    failures = page.evaluate(COLORS)
    assert not failures, failures

def run(public_dir, evidence):
    assert public_dir.name == "commonworks", "Use a commonworks/ subdirectory to verify Pages prefix"
    assert (public_dir / "index.html").is_file()
    evidence.mkdir(parents=True, exist_ok=False)
    server = ThreadingHTTPServer(("127.0.0.1", 0), partial(SimpleHTTPRequestHandler, directory=str(public_dir.parent)))
    Thread(target=server.serve_forever, daemon=True).start()
    root = f"http://127.0.0.1:{server.server_port}/commonworks/"
    times = []
    try:
        with sync_playwright() as p:
            for engine in ENGINES:
                browser = getattr(p, engine).launch()
                try:
                    for mode in MODES:
                        for width in WIDTHS:
                            context = browser.new_context(viewport={"width":width, "height":900}, color_scheme=mode, java_script_enabled=False)
                            page = context.new_page()
                            errors = []
                            failed = []
                            page.on("pageerror", lambda error: errors.append(str(error)))
                            page.on("console", lambda msg: errors.append(msg.text) if msg.type == "error" else None)
                            page.on("requestfailed", lambda req: failed.append(req.url))
                            page.route("**/*", lambda route: route.continue_() if urlparse(route.request.url).netloc == urlparse(root).netloc else route.abort())
                            started = perf_counter()
                            assert page.goto(root).ok
                            times.append((perf_counter()-started)*1000)
                            assert page.get_by_role("heading", name="Knowledge for the common good.").is_visible()
                            assert page.locator("main .projects li").count() == 6
                            assert page.evaluate("getComputedStyle(document.body).backgroundColor") == ("rgb(245, 245, 245)" if mode == "light" else "rgb(16, 16, 16)")
                            check_layout(page)
                            if width in (390,1440) and engine == "chromium":
                                page.screenshot(path=evidence / f"home-{mode}-{width}.png", full_page=True)
                            page.keyboard.press("Tab")
                            assert page.evaluate("document.activeElement.textContent").strip() == "Skip to content"
                            page.keyboard.press("Enter")
                            page.wait_for_url(root + "#overview", timeout=5000)
                            page.get_by_role("link", name="Read full registry", exact=True).click()
                            assert page.url == root + "registry/"
                            assert page.locator("#registry section").count() == 15
                            assert page.get_by_text("Dormant research proposal (not authorised to launch)",exact=True).is_visible()
                            check_layout(page)
                            if width in (390,1440) and engine == "chromium":
                                page.screenshot(path=evidence / f"registry-{mode}-{width}.png")
                            page.get_by_role("link", name="Return home").click()
                            assert page.url == root
                            page.get_by_role("link", name="Documentation", exact=True).first.click()
                            assert page.url == root + "docs/"
                            assert page.locator(".document-list li").count() == 10
                            check_layout(page)
                            links = page.locator(".document-list a").evaluate_all("links => links.map(a=>a.href)")
                            for href in links:
                                assert page.goto(href).ok
                                assert page.locator("main h1").is_visible()
                                assert page.locator("article").is_visible()
                                check_layout(page)
                            assert page.goto(root+"research/").ok
                            assert page.get_by_role("heading",name="Research and publications").is_visible()
                            check_layout(page)
                            assert page.goto(root+"projects/").ok
                            assert page.locator("main .projects li").count() == 6
                            check_layout(page)
                            page.get_by_role("link",name="Application directory (5×5×5)").click()
                            page.wait_for_url(root+"applications/", timeout=5000)
                            assert page.locator(".app-domain").count() == 5
                            assert page.locator("[data-app]").count() == 25
                            assert page.locator("[data-operation]").count() == 125
                            check_layout(page)
                            if engine == "chromium" and width in (390,1440):
                                page.screenshot(path=evidence / f"applications-{mode}-{width}.png")
                            assert not errors and not failed, (errors,failed)
                            context.close()
                            print(f"PASS {engine} {mode} {width}: home/registry/docs/research, keyboard, focus, contrast, layout, disabled JS")
                    # Keyboard traversal on every static route, plus the actual
                    # Hugo-to-legacy demo round trip (not the old home fixture).
                    page = browser.new_page(viewport={"width":390, "height":900},
                                            java_script_enabled=False, color_scheme="light")
                    for index in sorted(public_dir.rglob("index.html")):
                        if index.relative_to(public_dir).as_posix() == "demo/index.html":
                            continue
                        relative = index.parent.relative_to(public_dir).as_posix()
                        url = root if relative == "." else root + relative + "/"
                        assert page.goto(url).ok
                        assert page.locator("a[href]").count() >= 2
                        assert page.locator("a[href]").evaluate_all(
                            "links => links.every(a => a.tabIndex >= 0)"), url
                        for _ in range(2):
                            page.keyboard.press("Tab")
                            assert page.evaluate("""() => {
                              const a = document.activeElement;
                              const r = a.getBoundingClientRect();
                              return a.tagName === 'A' && a.textContent.trim() &&
                                r.width > 0 && r.height > 0 &&
                                r.right > 0 && r.left < innerWidth &&
                                getComputedStyle(a).outlineStyle !== 'none';
                            }"""), url
                        page.keyboard.press("Shift+Tab")
                        assert page.evaluate("document.activeElement.tagName === 'A'"), url
                    page.close()
                    print(f"PASS {engine}: keyboard focus all static routes")
                    page = browser.new_page(viewport={"width":390, "height":900}, has_touch=True)
                    errors = []
                    page.on("pageerror", lambda error: errors.append(str(error)))
                    page.on("console", lambda msg: errors.append(msg.text) if msg.type == "error" else None)
                    assert page.goto(root).ok
                    page.get_by_role("link", name="Interactive demo (requires JavaScript)", exact=True).click()
                    assert page.url == root + "demo/"
                    assert page.locator("details").count() == 15
                    page.locator("#query").fill("hfil")
                    assert page.locator("details").count() == 1
                    page.locator("summary").click()
                    assert "dormant proposal" in page.locator("details").inner_text()
                    page.locator("#clear").click()
                    assert page.locator("details").count() == 15
                    page.locator("header a").click()
                    assert page.url == root
                    assert page.get_by_role("heading", name="Knowledge for the common good.").is_visible()
                    # Firefox requests an implicit browser-chrome favicon for the
                    # unchanged legacy page. Its restrictive CSP intentionally denies it.
                    # Preserve CSP and do not suppress any other console/page errors.
                    expected_favicon = [e for e in errors if engine == "firefox"
                                        and "Content-Security-Policy" in e
                                        and "/favicon.ico" in e
                                        and "resource:///modules/FaviconLoader.sys.mjs" in e
                                        and "default-src 'none'" in e]
                    unexpected = [e for e in errors if e not in expected_favicon]
                    assert not unexpected, unexpected
                    if expected_favicon:
                        print("Expected Firefox browser-chrome favicon denial on unchanged legacy demo")
                    page.close()
                    print(f"PASS {engine}: Hugo home / legacy demo round trip")
                    # Independent no-CSS fallback: essential content remains exposed.
                    page = browser.new_page(java_script_enabled=False)
                    page.route("**/assets/site.css", lambda route: route.abort())
                    assert page.goto(root).ok
                    page.get_by_role("link", name="Read full registry", exact=True).click()
                    assert page.locator("#registry section").count() == 15
                    assert page.get_by_role("heading",name="Human Functioning and Independent Living").is_visible()
                    assert page.goto(root+"applications/").ok
                    assert page.locator("[data-operation]").count() == 125
                    page.close()
                    print(f"PASS {engine}: stylesheet unavailable")
                finally:
                    browser.close()
    finally:
        if times:
            ordered = sorted(times)
            print(f"Local homepage navigation: {len(times)} samples, median {median(times):.1f} ms, p95 {ordered[max(0, (95*len(times)+99)//100-1)]:.1f} ms (hosted runner, not production)")
        server.shutdown()
        server.server_close()

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("public", type=Path)
    parser.add_argument("evidence", type=Path)
    args = parser.parse_args()
    run(args.public.resolve(), args.evidence.resolve())
