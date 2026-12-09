# mkarjob

**English** | [Bahasa Indonesia](README.id.md)

**mkarjob** is an AI-powered resume ATS analyzer, personalized IT job matcher, and instant `.docx` cover letter generator. Upload a resume (`.pdf`, `.docx`, `.txt`, or pasted text) to get an instant deterministic ATS check + **Gemini AI structured CV evaluation**, dynamically match against active IT job listings in SQLite (`loker.db` populated by `job-bot`), and download tailored cover letters in one click.

> Built with **zero external Python packages** (pure Python stdlib + client-side `pdf.js`).

## Key Features

- **Clean Applicant Workspace:** Full-viewport responsive layout (`Workspace`, `Jobs`, `AI Insights`, `Analytics`) with bilingual **English (default) / Bahasa Indonesia** switcher.
- **Hybrid AI + Deterministic ATS Scoring (0–100):** Evaluates 4 pillars (*Format & Parseability*, *Sections & Contact*, *Impact & Metrics*, *Tech Skills*), seniority level, years of experience, strengths, priority fixes, and an ATS-friendly rewritten summary.
- **AI-Driven Job Matching:** Matches all active jobs in `loker.db` using AI-extracted skills, target titles, seniority alignment, work preferences, and exclude-role filters with infinite-scroll lazy loading.
- **1-Click AI Cover Letter Generator (`.docx`):** Generates a personalized Microsoft Word / Google Docs cover letter per job card with a live circular progress indicator.
- **Market Analytics & Skill Gaps:** 7-day job trend, Remote/Hybrid/Onsite split, top sources, role categories, and top in-demand skills with your matched skills highlighted.

## Quick Start

```bash
# 1. Configure environment (optional — auto-detects ../loker/loker.db & ../loker/ai.key locally)
cp .env.example .env

# 2. Run directly
HOST=127.0.0.1 PORT=8080 python3 server.py

# Or run in the background
sh start.sh start
# Open http://127.0.0.1:8080
```

### Environment Variables

| Variable | Default | Description |
|---|---|---|
| `HOST` | `127.0.0.1` | Bind host (`0.0.0.0` for public deployment) |
| `PORT` | `8080` | HTTP server port |
| `JOBS_DB_PATH` | `./loker.db` or `../loker/loker.db` | Read-only path to the SQLite listings database |
| `GEMINI_API_KEY` | *(optional)* | Google Gemini API key for AI ATS scoring & Cover Letters |
| `GEMINI_MODEL` | `gemini-2.5-flash` | Preferred Gemini model |
