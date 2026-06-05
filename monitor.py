"""
Competitor Keyword Monitor
--------------------------
Tracks keyword rankings and new content for competitor brands/products.
Sends a weekly email digest with changes and alerts.

Requirements:
    pip install requests python-dotenv schedule

Setup:
    1. Copy .env.example to .env and fill in your values
    2. Run: python monitor.py
    3. For scheduled weekly runs, keep it running or use cron
"""

import os
import json
import smtplib
import hashlib
import schedule
import time
from datetime import datetime
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from pathlib import Path

import requests
from dotenv import load_dotenv

load_dotenv()

# ── Configuration ──────────────────────────────────────────────────────────────

SERPAPI_KEY = os.getenv("SERPAPI_KEY")          # Free tier: 100 searches/month
EMAIL_SENDER = os.getenv("EMAIL_SENDER")         # your Gmail address
EMAIL_PASSWORD = os.getenv("EMAIL_PASSWORD")     # Gmail App Password (not your login password)
EMAIL_RECIPIENT = os.getenv("EMAIL_RECIPIENT")   # where to send the report

# Keywords to track — edit this list
KEYWORDS = [
    "best wireless earbuds under 100",
    "long battery earbuds 2024",
    "noise cancelling earbuds budget",
    "anker earbuds review",               # competitor brand
    "soundcore earbuds",                   # competitor brand
    "earbuds 48 hour battery",
]

# Competitor brand names to watch for new content
COMPETITOR_BRANDS = [
    "Anker Soundcore",
    "Jabra",
    "EarFun",
    "TOZO",
]

DATA_FILE = Path(__file__).parent / "data" / "keyword_history.json"


# ── Data Storage ───────────────────────────────────────────────────────────────

def load_history() -> dict:
    DATA_FILE.parent.mkdir(exist_ok=True)
    if DATA_FILE.exists():
        with open(DATA_FILE) as f:
            return json.load(f)
    return {}


def save_history(data: dict):
    with open(DATA_FILE, "w") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)


# ── Search Functions ───────────────────────────────────────────────────────────

def search_keyword(keyword: str) -> list[dict]:
    """Fetch top 10 Google results for a keyword via SerpAPI."""
    if not SERPAPI_KEY:
        print("⚠️  No SERPAPI_KEY set — using mock data")
        return _mock_results(keyword)

    params = {
        "engine": "google",
        "q": keyword,
        "api_key": SERPAPI_KEY,
        "num": 10,
        "gl": "us",
        "hl": "en",
    }
    response = requests.get("https://serpapi.com/search", params=params, timeout=10)
    response.raise_for_status()
    data = response.json()

    results = []
    for i, item in enumerate(data.get("organic_results", [])[:10], 1):
        results.append({
            "position": i,
            "title": item.get("title", ""),
            "link": item.get("link", ""),
            "snippet": item.get("snippet", ""),
        })
    return results


def _mock_results(keyword: str) -> list[dict]:
    """Mock results for local testing without API key."""
    return [
        {"position": 1, "title": f"Mock result 1 for '{keyword}'", "link": "https://example.com/1", "snippet": "..."},
        {"position": 2, "title": f"Mock result 2 for '{keyword}'", "link": "https://example.com/2", "snippet": "..."},
    ]


# ── Change Detection ───────────────────────────────────────────────────────────

def detect_changes(keyword: str, new_results: list[dict], history: dict) -> list[dict]:
    """Compare new results to stored history and return notable changes."""
    changes = []
    old_results = history.get(keyword, {}).get("results", [])
    old_urls = {r["link"]: r["position"] for r in old_results}

    for result in new_results:
        url = result["link"]
        new_pos = result["position"]
        is_competitor = any(brand.lower() in result["title"].lower() for brand in COMPETITOR_BRANDS)

        if url not in old_urls:
            changes.append({
                "type": "new_entry",
                "keyword": keyword,
                "position": new_pos,
                "title": result["title"],
                "link": url,
                "is_competitor": is_competitor,
            })
        elif old_urls[url] != new_pos:
            direction = "↑" if new_pos < old_urls[url] else "↓"
            changes.append({
                "type": "position_change",
                "keyword": keyword,
                "position": new_pos,
                "old_position": old_urls[url],
                "direction": direction,
                "title": result["title"],
                "link": url,
                "is_competitor": is_competitor,
            })

    return changes


# ── Report Generation ──────────────────────────────────────────────────────────

def build_email_report(all_changes: list[dict], scan_time: str) -> str:
    """Build plain-text email body from all detected changes."""
    if not all_changes:
        return f"Keyword Monitor Report — {scan_time}\n\nNo significant changes detected this week.\n"

    competitor_changes = [c for c in all_changes if c["is_competitor"]]
    other_changes = [c for c in all_changes if not c["is_competitor"]]

    lines = [
        f"Keyword Monitor Report — {scan_time}",
        f"Total changes detected: {len(all_changes)}",
        "",
    ]

    if competitor_changes:
        lines.append("🔴 COMPETITOR ACTIVITY")
        lines.append("─" * 40)
        for c in competitor_changes:
            if c["type"] == "new_entry":
                lines.append(f"NEW  [#{c['position']}] {c['title']}")
            else:
                lines.append(f"{c['direction']}    [#{c['old_position']} → #{c['position']}] {c['title']}")
            lines.append(f"     Keyword: {c['keyword']}")
            lines.append(f"     {c['link']}")
            lines.append("")

    if other_changes:
        lines.append("📊 OTHER RANKING CHANGES")
        lines.append("─" * 40)
        for c in other_changes:
            if c["type"] == "new_entry":
                lines.append(f"NEW  [#{c['position']}] {c['title']}")
            else:
                lines.append(f"{c['direction']}    [#{c['old_position']} → #{c['position']}] {c['title']}")
            lines.append(f"     Keyword: {c['keyword']}")
            lines.append("")

    return "\n".join(lines)


# ── Email Sending ──────────────────────────────────────────────────────────────

def send_email(subject: str, body: str):
    if not EMAIL_SENDER or not EMAIL_PASSWORD or not EMAIL_RECIPIENT:
        print("Email config missing — printing report to console:\n")
        print(body)
        return

    msg = MIMEMultipart()
    msg["From"] = EMAIL_SENDER
    msg["To"] = EMAIL_RECIPIENT
    msg["Subject"] = subject
    msg.attach(MIMEText(body, "plain"))

    with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
        server.login(EMAIL_SENDER, EMAIL_PASSWORD)
        server.send_message(msg)

    print(f"✅ Report sent to {EMAIL_RECIPIENT}")


# ── Main Scan Loop ─────────────────────────────────────────────────────────────

def run_scan():
    print(f"\n[{datetime.now().strftime('%Y-%m-%d %H:%M')}] Starting keyword scan...")
    history = load_history()
    all_changes = []
    scan_time = datetime.now().strftime("%Y-%m-%d %H:%M")

    for keyword in KEYWORDS:
        print(f"  Scanning: {keyword}")
        try:
            results = search_keyword(keyword)
            changes = detect_changes(keyword, results, history)
            all_changes.extend(changes)
            history[keyword] = {
                "last_scanned": scan_time,
                "results": results,
            }
        except Exception as e:
            print(f"  ⚠️  Error scanning '{keyword}': {e}")

    save_history(history)

    report = build_email_report(all_changes, scan_time)
    subject = f"Keyword Monitor: {len(all_changes)} changes detected — {scan_time}"
    send_email(subject, report)
    print(f"Scan complete. {len(all_changes)} changes found.")


# ── Entry Point ────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    print("Keyword Monitor started.")
    print(f"Tracking {len(KEYWORDS)} keywords, {len(COMPETITOR_BRANDS)} competitor brands.")

    # Run once immediately, then every Monday at 9am
    run_scan()
    schedule.every().monday.at("09:00").do(run_scan)

    print("\nScheduled for every Monday 09:00. Press Ctrl+C to stop.\n")
    while True:
        schedule.run_pending()
        time.sleep(60)
