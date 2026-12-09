# mkarjob

[English](README.md) | **Bahasa Indonesia**

**mkarjob** adalah aplikasi web analisa CV ATS berbasis AI, pencocokan loker IT otomatis, dan pembuat Cover Letter `.docx` instan untuk pelamar kerja. Cukup upload CV (`.pdf`, `.docx`, `.txt`, atau tempel teks) untuk langsung mendapatkan skor ATS deterministik + **analisa CV terstruktur dari Gemini AI**, pencocokan otomatis ke seluruh loker aktif di SQLite (`loker.db` hasil tarikan `job-bot`), serta download **Cover Letter AI (`.docx`)** 1 klik di setiap kartu loker.

> Tanpa ketergantungan paket Python eksternal (100% Python stdlib + `pdf.js` di browser).

## Fitur Utama

- **Tampilan Fokus Pelamar:** Layout layar penuh yang responsif (`Workspace`, `Jobs`, `AI Insights`, `Analytics`) dengan pilihan bahasa **English (default) / Bahasa Indonesia**.
- **Penilaian ATS Hibrida (AI + Aturan, 0–100):** Menilai 4 pilar (*Format & Baca ATS*, *Bagian & Kontak*, *Dampak & Angka*, *Skill Teknis*), level senioritas, estimasi pengalaman, kelebihan, perbaikan prioritas, dan ringkasan ATS siap pakai.
- **Pencocokan Loker Berbasis AI:** Meranking seluruh loker aktif di database berdasarkan skill, target posisi, kecocokan level senioritas, preferensi kerja, dan filter eksklusi hasil AI dengan *infinite-scroll lazy load*.
- **Download Cover Letter AI (`.docx`) 1 Klik:** Membuatkan cover letter profesional khusus per posisi & perusahaan langsung dalam format Word/Google Docs lengkap dengan *circular progress bar*.
- **Analitik Pasar & Celah Skill:** Tren loker 7 hari, perbandingan Remote/Hybrid/Onsite, sumber loker teratas, dan skill yang paling dicari pasar.

## Mulai Cepat

```bash
# 1. Opsional: salin konfigurasi env (secara lokal otomatis mendeteksi ../loker/loker.db)
cp .env.example .env

# 2. Jalankan langsung
HOST=127.0.0.1 PORT=8080 python3 server.py

# Atau jalankan di background
sh start.sh start
# Buka http://127.0.0.1:8080
```
