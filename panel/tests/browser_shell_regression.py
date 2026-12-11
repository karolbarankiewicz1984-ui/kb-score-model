"""Browser regression using the real generated shell and a local authenticated-asset mock.
No network to Cloudflare, real credentials, provider calls or private data."""
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
from pathlib import Path
import re
import shutil
import threading
import time
from playwright.sync_api import sync_playwright, Error

DIST = Path(__file__).resolve().parents[1] / "dist"
CURRENT = (DIST / "sw.js").read_text()
CACHE = json.loads(re.search(r"const CACHE=(\"[^\"]+\")", CURRENT).group(1))
FILES = sorted(str(p.relative_to(DIST)) for p in DIST.rglob("*") if p.is_file() and p.name != "sw.js")
# Reproduce the original generated worker, with the current build's file list.
LEGACY = "const CACHE='multimodel-shell-legacy', PREFIX='multimodel-shell-', FILES=" + json.dumps(FILES) + ";\n" + """
const urls=FILES.map(p=>new URL(p,self.registration.scope).href);
self.addEventListener('install', e=>e.waitUntil(caches.open(CACHE).then(c=>c.addAll(urls))));
self.addEventListener('activate',e=>e.waitUntil(caches.keys().then(keys=>Promise.all(keys.filter(k=>k.startsWith(PREFIX)&&k!==CACHE).map(k=>caches.delete(k)))).then(()=>self.clients.claim())));
self.addEventListener('fetch',e=>{if(e.request.method!=='GET')return;const u=new URL(e.request.url);if(u.origin!==self.location.origin||!u.href.startsWith(self.registration.scope))return;if(u.pathname.startsWith('/api/')||u.pathname==='/api'||u.pathname.startsWith('/cdn-cgi/'))return;if(e.request.mode==='navigate'){e.respondWith(caches.open(CACHE).then(c=>c.match(new URL('index.html',self.registration.scope).href)).then(r=>r||fetch(e.request)));return;}if(urls.includes(u.href))e.respondWith(caches.open(CACHE).then(c=>c.match(u.href)).then(r=>r||fetch(e.request)));});
"""
state = {"legacy": True, "status": 200}
MIMES = {".html":"text/html", ".js":"application/javascript", ".css":"text/css", ".png":"image/png",
         ".svg":"image/svg+xml", ".webmanifest":"application/manifest+json"}

class Handler(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def do_GET(self):
        path = self.path.split("?", 1)[0]
        if path == "/index.html":
            self.send_response(308)
            self.send_header("Location", "/")
            self.end_headers()
            return
        marker = False
        if path == "/api/panel/session":
            body, status, mime = b"session active", 200, "text/plain"
        elif path == "/sw.js":
            body, status, mime = (LEGACY if state["legacy"] else CURRENT).encode(), 200, "application/javascript"
        elif path == "/" and state["status"] != 200:
            status = state["status"]
            body, mime = str(status).encode(), "text/plain"
        else:
            name = "index.html" if path == "/" else path.lstrip("/")
            if name in FILES:
                file = DIST / name
                body, status, mime = file.read_bytes(), 200, MIMES[file.suffix]
                marker = True
            else:
                body, status, mime = b"not found", 404, "text/plain"
        self.send_response(status)
        self.send_header("Content-Type", mime)
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Length", str(len(body)))
        if marker:
            self.send_header("X-MultiModel-Shell", "v2")
        self.end_headers()
        self.wfile.write(body)


def wait_until(page, expression, arg=None, timeout=20):
    # Playwright wait_for_function uses eval in the page, blocked by production CSP.
    # Direct DevTools evaluation avoids weakening the app's CSP.
    end = time.monotonic() + timeout
    while time.monotonic() < end:
        if page.evaluate(expression, arg):
            return
        time.sleep(0.1)
    raise AssertionError("Browser condition did not become true: " + expression)


def main():
    executable = shutil.which("google-chrome") or shutil.which("chromium") or shutil.which("chromium-browser")
    if not executable:
        raise RuntimeError("Preinstalled Chromium/Chrome is required on the test runner")
    server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    origin = f"http://127.0.0.1:{server.server_port}"
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(executable_path=executable, headless=True, args=["--no-sandbox"])
            context = browser.new_context(viewport={"width":412,"height":839})
            page = context.new_page()
            page.goto(origin+"/", timeout=15000)
            wait_until(page, "()=>!!navigator.serviceWorker.controller")
            redirected = page.evaluate("async()=>{const r=await (await caches.open('multimodel-shell-legacy')).match('/index.html');return r.redirected}")
            assert redirected, "legacy install must store a redirected response"
            page.evaluate("""async()=>{await new Promise((ok,no)=>{const r=indexedDB.open('mm-test',1);r.onupgradeneeded=()=>r.result.createObjectStore('data');r.onsuccess=()=>{const t=r.result.transaction('data','readwrite');t.objectStore('data').put('preserved','audit');t.oncomplete=()=>{r.result.close();ok()};t.onerror=no};r.onerror=no});await caches.open('unrelated-cache')}""")
            try:
                page.goto(origin+"/?legacy=1",timeout=15000)
            except Error as e:
                assert "ERR_FAILED" in str(e), str(e)
                print("LEGACY_REDIRECT_ERR_FAILED=REPRODUCED")
            else:
                raise AssertionError("Expected the old redirected cache navigation failure")
            # Chromium may still be committing its internal error document.
            # Keep the same profile/storage but use a fresh tab for recovery.
            page.close()
            page = context.new_page()
            page.goto(origin+"/api/panel/session")
            assert "session active" in page.locator("body").inner_text()
            state["legacy"] = False
            page.evaluate("async()=>{const r=await navigator.serviceWorker.getRegistration('/');await r.update()}")
            wait_until(page, "async name=>{const k=await caches.keys();return k.includes(name)&&!k.includes('multimodel-shell-legacy')}", CACHE)
            page.goto(origin+"/",timeout=15000)
            page.get_by_role("heading",name="MultiModel",exact=True).wait_for(timeout=15000)
            audit = page.evaluate("""()=>new Promise((ok,no)=>{const r=indexedDB.open('mm-test',1);r.onsuccess=()=>{const q=r.result.transaction('data').objectStore('data').get('audit');q.onsuccess=()=>{r.result.close();ok(q.result)};q.onerror=no};r.onerror=no})""")
            assert audit=="preserved"
            assert page.evaluate("async()=> (await caches.keys()).includes('unrelated-cache')")
            print("MIGRATION_AND_INDEXEDDB=PASS")
            response = page.goto(origin+"/index.html")
            assert response.status==200 and page.url==origin+"/"
            for status in (401,403,503):
                state["status"]=status
                assert page.goto(origin+"/").status==status
            state["status"]=200
            print("REDIRECT_AND_HTTP_ERRORS=PASS")
            context.set_offline(True)
            page.goto(origin+"/",timeout=15000)
            page.get_by_role("heading",name="MultiModel",exact=True).wait_for(timeout=15000)
            print("OFFLINE_SHELL=PASS")
            context.set_offline(False)
            browser.close()
    finally:
        server.shutdown()


if __name__ == "__main__":
    main()
