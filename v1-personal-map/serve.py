#!/usr/bin/env python3
"""Run the dorm map locally. Ratings save to ratings.json; status, notes, weights and money settings save to state.json.

Usage:  python3 serve.py      then open http://localhost:8000
"""
import json, os, re, subprocess, http.server, socketserver, webbrowser, urllib.request, urllib.parse

HERE = os.path.dirname(os.path.abspath(__file__))
RATINGS = os.path.join(HERE, "ratings.json")
PHOTOS = os.path.join(HERE, "photos-cache.json")
STATE = os.path.join(HERE, "state.json")
PORT = 8000


def fetch(url):
    """Download a listing page (urllib first, curl as a fallback for missing SSL certs)."""
    parts = urllib.parse.urlsplit(url)
    safe = urllib.parse.urlunsplit((parts.scheme, parts.netloc, urllib.parse.quote(urllib.parse.unquote(parts.path)), parts.query, ""))
    try:
        req = urllib.request.Request(safe, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=20) as r:
            return r.read().decode("utf-8", "replace")
    except Exception:
        out = subprocess.run(["curl", "-sL", "-m", "20", "-A", "Mozilla/5.0", safe], capture_output=True, timeout=30)
        if out.returncode != 0 or not out.stdout:
            raise RuntimeError("download failed")
        return out.stdout.decode("utf-8", "replace")


class Handler(http.server.SimpleHTTPRequestHandler):
    timeout = 60  # drop idle connections instead of hanging
    def __init__(self, *a, **k):
        super().__init__(*a, directory=HERE, **k)

    def end_headers(self):
        # never let the browser keep an old copy of the page or data
        if "Cache-Control" not in "".join(h.decode("latin-1") for h in getattr(self, "_headers_buffer", [])):
            self.send_header("Cache-Control", "no-store")
        super().end_headers()

    def do_GET(self):
        if self.path.startswith("/photos?"):
            return self._photos()
        if self.path.split("?")[0] == "/ratings.json" and not os.path.exists(RATINGS):
            return self._json({})
        if self.path.split("?")[0] == "/state.json" and not os.path.exists(STATE):
            return self._json({})
        return super().do_GET()

    def do_POST(self):
        if self.path == "/save-state":
            return self._save_state()
        if self.path != "/save-rating":
            self.send_error(404); return
        try:
            body = json.loads(self.rfile.read(int(self.headers.get("Content-Length", 0))) or b"{}")
            did, val = str(body["id"]), body.get("rating")
            if val is not None and not (isinstance(val, (int, float)) and 1 <= val <= 5):
                raise ValueError("rating must be 1-5 or null")
            data = {}
            if os.path.exists(RATINGS):
                with open(RATINGS, encoding="utf-8") as f:
                    data = json.load(f)
            data[did] = {"rating": val, "name": str(body.get("name", ""))}
            tmp = RATINGS + ".tmp"
            with open(tmp, "w", encoding="utf-8") as f:
                json.dump(data, f, ensure_ascii=False, indent=1)
            os.replace(tmp, RATINGS)
            self._json({"ok": True})
        except Exception as e:
            self.send_error(400, str(e))

    def _save_state(self):
        """Save weights, money settings, viewing status/notes and the compare list to state.json."""
        try:
            n = int(self.headers.get("Content-Length", 0))
            if n > 1_000_000:
                raise ValueError("too large")
            body = json.loads(self.rfile.read(n) or b"{}")
            if not isinstance(body, dict):
                raise ValueError("expected an object")
            tmp = STATE + ".tmp"
            with open(tmp, "w", encoding="utf-8") as f:
                json.dump(body, f, ensure_ascii=False, indent=1)
            os.replace(tmp, STATE)
            self._json({"ok": True})
        except Exception as e:
            self.send_error(400, str(e))

    def _photos(self):
        q = urllib.parse.parse_qs(urllib.parse.urlparse(self.path).query)
        url = (q.get("u") or [""])[0]
        if not url.startswith("https://www.renthub.in.th/"):
            return self.send_error(400, "only renthub listings")
        cache = {}
        if os.path.exists(PHOTOS):
            try:
                with open(PHOTOS, encoding="utf-8") as f:
                    cache = json.load(f)
            except Exception:
                cache = {}
        if url in cache:
            return self._json({"photos": cache[url]})
        try:
            html = fetch(url)
        except Exception as e:
            return self._json({"photos": [], "error": str(e)})
        m = re.search(r'"pictures":\[(.*?)\]', html)
        pics = ["https://bcdn.renthub.in.th" + p for p in re.findall(r'"pictureUrl":"([^"]+)"', m.group(1))] if m else []
        if pics:
            cache[url] = pics
            with open(PHOTOS, "w", encoding="utf-8") as f:
                json.dump(cache, f, ensure_ascii=False, indent=1)
        self._json({"photos": pics})

    def _json(self, obj):
        b = json.dumps(obj, ensure_ascii=False).encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Length", str(len(b)))
        self.end_headers()
        self.wfile.write(b)


if __name__ == "__main__":
    class Server(socketserver.ThreadingTCPServer):
        # threaded: a slow photo download or a stuck browser connection no longer freezes the whole page
        allow_reuse_address = True
        daemon_threads = True
    with Server(("127.0.0.1", PORT), Handler) as s:
        print(f"แผนที่หอพัก: http://localhost:{PORT}  (กด Ctrl+C เพื่อปิด)")
        try:
            webbrowser.open(f"http://localhost:{PORT}")
        except Exception:
            pass
        s.serve_forever()
