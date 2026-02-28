# Feeder

A daily AI news briefing generated from X (Twitter). Feeder pulls posts from a curated list of accounts in the AI/tech space, sends them to Claude via OpenRouter, and serves the resulting news report as a newspaper-styled web page.

## How It Works

1. **Fetch** -- The X API collects the day's posts from accounts like @AnthropicAI, @OpenAI, @karpathy, @GoogleDeepMind, and others
2. **Summarize** -- Claude synthesizes the posts into a structured news report with attributed sources
3. **Cache** -- Reports are saved as markdown files (`cache/YYYY-MM-DD.md`) so the LLM is only called once per day
4. **Serve** -- Flask renders the markdown as a newspaper-styled HTML page

## Stack

- **Python / Flask** -- web server and routing
- **X API** via [xdk](https://github.com/xdevplatform/xdk-py) -- post retrieval
- **Claude (Opus)** via OpenRouter -- report generation
- **Python-Markdown** -- markdown to HTML conversion

## Usage

```bash
# Install dependencies
pip install flask markdown requests python-dotenv xdk

# Set environment variables (or use a .env file)
export X_BEARER_TOKEN=...
export OPENROUTER_API_KEY=...

# Run the web app
python app.py
# Open http://localhost:5000

# Or run the CLI directly
python feeder.py --date 2026-02-27
```

Browse to `/?date=YYYY-MM-DD` to view a specific day's report.

## Project Structure

```
feeder.py      # Core logic: fetch posts from X, generate report via Claude
app.py         # Flask web app with daily file cache
prompts.py     # LLM system prompt
following.py   # Curated list of X accounts to follow
templates/     # Jinja2 HTML templates
cache/         # Auto-generated daily report cache
```
