import os
from datetime import UTC, datetime, timedelta

import markdown
from flask import Flask, render_template, request

from feeder import fetch_posts, generate_news_report
from following import ACCOUNTS

app = Flask(__name__)

CACHE_DIR = os.path.join(os.path.dirname(__file__), "cache")

def get_report(date: str) -> str:
    """Return the markdown report for the given date, using cache if available."""
    os.makedirs(CACHE_DIR, exist_ok=True)
    cache_path = os.path.join(CACHE_DIR, f"{date}.md")

    if os.path.exists(cache_path):
        with open(cache_path) as f:
            return f.read()

    posts = fetch_posts(ACCOUNTS, date)
    total = sum(len(v) for v in posts.values())
    if total == 0:
        md = "# No Posts Found\n\nNo posts were found for this date."
    else:
        md = generate_news_report(posts)

    with open(cache_path, "w") as f:
        f.write(md)
    return md


@app.route("/")
def index():
    yesterday = (datetime.now(UTC) - timedelta(days=1)).strftime("%Y-%m-%d")
    date = request.args.get("date", yesterday)
    md_text = get_report(date)
    html_content = markdown.markdown(md_text, extensions=["extra"])
    return render_template("index.html", content=html_content, date=date)


if __name__ == "__main__":
    app.run(debug=True)
