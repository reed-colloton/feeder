import argparse
import os
from datetime import UTC, datetime, timedelta

import requests
from dotenv import load_dotenv
from xdk import Client

from following import ACCOUNTS
from prompts import SYSTEM_PROMPT

load_dotenv()


def fetch_posts(usernames: list[str], date: str) -> dict[str, list[str]]:
    """Fetch posts from the given X accounts for a specific date.

    Args:
        usernames: List of X handles (without @).
        date: Date string in YYYY-MM-DD format.
    """
    bearer_token = os.environ["X_BEARER_TOKEN"]
    client = Client(bearer_token=bearer_token)

    start_time = f"{date}T00:00:00Z"
    end_time = f"{date}T23:59:59Z"

    # Resolve usernames to user IDs
    response = client.users.get_by_usernames(
        usernames=usernames,
        user_fields=["id", "username"],
    )

    resp_data = response.data if hasattr(response, "data") else (response.get("data") if isinstance(response, dict) else None)
    if not resp_data:
        return {}
    # Reassign for iteration below
    response.data = resp_data

    results: dict[str, list[str]] = {}

    for user in response.data:
        uid = user["id"] if isinstance(user, dict) else user.id
        uname = user["username"] if isinstance(user, dict) else user.username
        posts: list[str] = []
        for page in client.users.get_posts(
            id=uid,
            start_time=start_time,
            end_time=end_time,
            max_results=100,
            tweet_fields=["created_at"],
        ):
            page_data = page.data if hasattr(page, "data") else (page.get("data") if isinstance(page, dict) else None)
            if page_data:
                for post in page_data:
                    text = post["text"] if isinstance(post, dict) else post.text
                    posts.append(text)
        results[uname] = posts

    return results


def generate_news_report(posts: dict[str, list[str]]) -> str:
    """Send collected posts to Claude via OpenRouter and return a news report."""
    api_key = os.environ["OPENROUTER_API_KEY"]

    # Build the prompt from posts
    lines: list[str] = []
    for username, texts in posts.items():
        lines.append(f"@{username} ({len(texts)} posts):")
        for text in texts:
            lines.append(f"  - {text}")
        lines.append("")
    formatted_posts = "\n".join(lines)

    response = requests.post(
        "https://openrouter.ai/api/v1/chat/completions",
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
        },
        json={
            "model": "anthropic/claude-opus-4-6",
            "messages": [
                {
                    "role": "system",
                    "content": SYSTEM_PROMPT,
                },
                {
                    "role": "user",
                    "content": f"Here are today's posts:\n\n{formatted_posts}",
                },
            ],
        },
    )
    response.raise_for_status()
    return response.json()["choices"][0]["message"]["content"]


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Fetch X posts and generate a news report."
    )
    parser.add_argument(
        "--usernames",
        type=str,
        default=None,
        help="Comma-separated X handles (without @). Defaults to following.py list.",
    )
    parser.add_argument(
        "--date",
        type=str,
        default=(datetime.now(UTC) - timedelta(days=1)).strftime("%Y-%m-%d"),
        help="Date in YYYY-MM-DD format (default: yesterday).",
    )
    args = parser.parse_args()

    usernames = (
        [u.strip() for u in args.usernames.split(",")]
        if args.usernames
        else ACCOUNTS
    )

    print(f"Fetching posts for {len(usernames)} accounts on {args.date}...")
    posts = fetch_posts(usernames, args.date)

    total = sum(len(v) for v in posts.values())
    print(f"Fetched {total} posts from {len(posts)} accounts.")

    if total == 0:
        print("No posts found for the given date.")
        return

    print("Generating news report...\n")
    report = generate_news_report(posts)
    print(report)


if __name__ == "__main__":
    main()
