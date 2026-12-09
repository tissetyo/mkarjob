#!/usr/bin/env python3
"""Standalone web server for mkarjob (pure Python stdlib).

Connects read-only to the job listings SQLite database (JOBS_DB_PATH) populated by job-bot,
provides AI + ATS resume analysis, live job matching, market analytics, and AI DOCX cover letters.
"""
import json, os, sqlite3, sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse

import ai_client
import resume_ats

ROOT = os.path.dirname(os.path.abspath(__file__))
WEB = os.path.join(ROOT, "web")
HOST = os.environ.get("HOST", "127.0.0.1")
PORT = int(os.environ.get("PORT", "8080"))


def resolve_db_path():
    env_p = os.environ.get("JOBS_DB_PATH", "").strip()
    if env_p:
        return os.path.abspath(env_p)
    for cand in (
        os.path.join(ROOT, "loker.db"),
        os.path.join(ROOT, "jobs.db"),
        os.path.abspath(os.path.join(ROOT, "..", "loker", "loker.db")),
    ):
        if os.path.exists(cand):
            return cand
    return os.path.join(ROOT, "loker.db")


def open_db_ro():
    path = resolve_db_path()
    if not os.path.exists(path):
        # Return an in-memory empty schema so the UI still loads cleanly before DB is synced
        conn = sqlite3.connect(":memory:")
        conn.row_factory = sqlite3.Row
        conn.execute(
            "CREATE TABLE listings(key TEXT PRIMARY KEY, source TEXT, title TEXT, company TEXT, "
            "location TEXT, arrangement TEXT, salary TEXT, url TEXT, direct_url TEXT, "
            "score INTEGER, posted_ts INTEGER, first_seen INTEGER, shared_ts INTEGER)"
        )
        return conn
    conn = sqlite3.connect(f"file:{path}?mode=ro", uri=True, timeout=10)
    conn.row_factory = sqlite3.Row
    return conn


class Handler(BaseHTTPRequestHandler):
    server_version = "Mkarjob/1.0"

    def log_message(self, fmt, *args):
        if os.environ.get("QUIET_LOG") == "1":
            return
        sys.stderr.write(f"[mkarjob] {self.address_string()} - {fmt % args}\n")

    def _send(self, body, ctype="application/json; charset=utf-8", status=200):
        raw = body if isinstance(body, bytes) else json.dumps(body, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(raw)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.end_headers()
        self.wfile.write(raw)

    def do_GET(self):
        u = urlparse(self.path)
        try:
            if u.path in ("/", "/index.html"):
                return self._send(open(os.path.join(WEB, "index.html"), "rb").read(), "text/html; charset=utf-8")
            if u.path in ("/hero-bg.jpg", "/hero-bg.png"):
                p = os.path.join(WEB, u.path.lstrip("/"))
                if not os.path.exists(p):
                    return self._send({"error": "not found"}, status=404)
                ctype = "image/jpeg" if p.endswith(".jpg") else "image/png"
                return self._send(open(p, "rb").read(), ctype)
            if u.path == "/api/health":
                p = resolve_db_path()
                return self._send({
                    "ok": True,
                    "dbConnected": os.path.exists(p),
                    "aiConfigured": bool(ai_client.load_api_key()),
                })
            if u.path == "/api/analytics":
                conn = open_db_ro()
                try:
                    return self._send(resume_ats.market_analytics(conn, ai_client))
                finally:
                    conn.close()
        except Exception as ex:
            return self._send({"error": f"{type(ex).__name__}: {ex}"}, status=500)
        return self._send({"error": "not found"}, status=404)

    def do_POST(self):
        u = urlparse(self.path)
        n = min(5_242_880, max(0, int(self.headers.get("Content-Length") or 0)))
        try:
            body = json.loads(self.rfile.read(n) or b"{}")
        except Exception:
            body = {}
        try:
            if u.path == "/api/resume/parse_docx":
                txt = resume_ats.extract_docx_text(body.get("data") or "")
                return self._send({"ok": True, "text": txt})
            if u.path == "/api/resume/analyze":
                conn = open_db_ro()
                try:
                    return self._send(resume_ats.analyze_resume(
                        conn, ai_client, body.get("text") or "",
                        filename=str(body.get("filename") or ""),
                        pages=int(body.get("pages") or 1),
                        jd_text=str(body.get("jd") or ""),
                        use_ai=bool(body.get("useAi")),
                        lang=str(body.get("lang") or "en"),
                        ai_profile=body.get("aiProfile") if isinstance(body.get("aiProfile"), dict) else None,
                    ))
                finally:
                    conn.close()
            if u.path == "/api/resume/cover_letter":
                conn = open_db_ro()
                try:
                    return self._send(resume_ats.ai_cover_letter(
                        conn, ai_client, body.get("text") or "",
                        body.get("job") if isinstance(body.get("job"), dict) else {},
                        lang=str(body.get("lang") or "en"),
                    ))
                finally:
                    conn.close()
        except Exception as ex:
            return self._send({"error": f"{type(ex).__name__}: {ex}"}, status=500)
        return self._send({"error": "not found"}, status=404)


def main():
    srv = ThreadingHTTPServer((HOST, PORT), Handler)
    db_p = resolve_db_path()
    print(f"mkarjob running at http://{HOST}:{PORT} (DB: {db_p}, AI: {'on' if ai_client.load_api_key() else 'off'})", flush=True)
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        srv.server_close()


if __name__ == "__main__":
    main()
