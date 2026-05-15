# wechat-exporter

Hermes Agent skill for searching, downloading, cleaning, and exporting WeChat public account articles to Markdown / Obsidian.

## Files

- `SKILL.md` — Hermes skill instructions and API workflow.
- `scripts/export_to_obsidian.py` — helper functions for cleaning downloaded Markdown and writing Obsidian notes.
- `templates/obsidian-frontmatter.md` — Obsidian frontmatter template.

## Usage

Install or copy this repository as a Hermes skill, then load `wechat-exporter` when exporting WeChat articles.

The API key is expected in the environment variable `WECHAT_API_KEY`; do not commit API keys to this repository.
