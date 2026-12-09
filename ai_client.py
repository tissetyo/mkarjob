#!/usr/bin/env python3
"""Standalone Gemini AI client & job-listing helpers for mkarjob (pure Python stdlib)."""
import datetime as dt, json, os, re, time, urllib.error, urllib.request

ROOT = os.path.dirname(os.path.abspath(__file__))

SRC_LABEL = {
    "company": "Company Careers",
    "himalayas": "Himalayas",
    "wwr": "WeWorkRemotely",
    "linkedin": "LinkedIn",
    "linkedin_sea": "LinkedIn Asia",
    "jobstreet": "JobStreet",
    "jobstreet_sea": "JobStreet SG/MY",
    "jobicy": "Jobicy",
    "arbeitnow": "Arbeitnow",
    "remoteok": "RemoteOK",
    "remotive": "Remotive",
    "workingnomads": "Working Nomads",
    "hn": "Hacker News",
    "pythonjobs": "Python Jobs",
    "indeed": "Indeed",
    "kalibrr": "Kalibrr",
    "kalibrr_sea": "Kalibrr SEA",
    "cake": "Cake",
    "ycombinator": "Y Combinator",
    "wellfound": "Wellfound",
    "glassdoor": "Glassdoor",
    "nodeflair": "NodeFlair",
    "techinasia": "Tech in Asia",
    "glints": "Glints",
    "hiringcafe": "HiringCafe",
}

DEFAULT_MODELS = [
    "gemini-2.5-flash",
    "gemini-2.5-flash-lite",
    "gemini-2.0-flash",
    "gemini-2.0-flash-lite",
]


def load_api_key():
    k = os.environ.get("GEMINI_API_KEY", "").strip()
    if k:
        return k
    for cand in (
        os.path.join(ROOT, "ai.key"),
        os.path.abspath(os.path.join(ROOT, "..", "loker", "ai.key")),
    ):
        try:
            if os.path.exists(cand):
                val = open(cand, encoding="utf-8").read().strip()
                if val:
                    return val
        except OSError:
            pass
    return ""


def hours(row):
    pts = row.get("posted_ts") or row.get("first_seen") or 0
    if not pts:
        return "recent"
    diff = max(0, int(time.time()) - int(pts))
    if diff < 3600:
        return f"{max(1, diff // 60)}m ago"
    if diff < 86400 * 2:
        return f"{diff // 3600}h ago"
    return f"{diff // 86400}d ago"


def json_slice(txt):
    s = str(txt or "").strip()
    if not s:
        return None
    s = re.sub(r"^```(?:json)?\s*|\s*```$", "", s, flags=re.I | re.S).strip()
    try:
        return json.loads(s)
    except Exception:
        pass
    i = s.find("{")
    j = s.rfind("}")
    if i != -1 and j > i:
        try:
            return json.loads(s[i : j + 1])
        except Exception:
            pass
    return None


def ai_text(conn, prompt, want_json=False, max_out=1200, budget_sec=22.0, max_tries=2, per_call_sec=13):
    """Call Gemini GenerateContent API via stdlib urllib with clean fallback across Flash models."""
    key = load_api_key()
    if not key:
        return "", "GEMINI_API_KEY not configured"

    env_model = os.environ.get("GEMINI_MODEL", "").strip()
    models = ([env_model] if env_model else []) + [m for m in DEFAULT_MODELS if m != env_model]
    gc = {
        "temperature": 0.2 if want_json else 0.7,
        "maxOutputTokens": int(max_out),
    }
    if want_json:
        gc["responseMimeType"] = "application/json"

    body_bytes = json.dumps({
        "contents": [{"role": "user", "parts": [{"text": str(prompt)}]}],
        "generationConfig": gc,
    }).encode("utf-8")

    deadline = time.time() + float(budget_sec)
    last_err = "no model tried"
    for model in models[: max(1, int(max_tries))]:
        rem = deadline - time.time()
        if rem < 2.0:
            last_err = f"timeout ({last_err})"
            break
        timeout = min(max(4, int(per_call_sec)), max(3, int(rem)))
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={key}"
        req = urllib.request.Request(
            url,
            data=body_bytes,
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        try:
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                j = json.loads(resp.read().decode("utf-8"))
        except urllib.error.HTTPError as e:
            why = ""
            try:
                why = str((json.loads(e.read().decode()).get("error") or {}).get("message", ""))[:120]
            except Exception:
                pass
            last_err = f"http {e.code} {why} ({model})"
            if e.code in (404, 429, 500, 502, 503):
                continue
            return "", last_err
        except Exception as ex:
            last_err = f"{type(ex).__name__} ({model})"
            continue

        cand = (j.get("candidates") or [{}])[0]
        parts = (cand.get("content") or {}).get("parts") or []
        txt = " ".join(str(p.get("text", "")) for p in parts).strip()
        if txt:
            return txt, ""
        last_err = f"empty response ({model})"

    return "", last_err
