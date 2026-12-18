---
title: Content Repurposing Pipeline
emoji: 🎬
colorFrom: purple
colorTo: blue
sdk: gradio
sdk_version: 5.9.1
app_file: app.py
pinned: false
license: mit
short_description: AI content repurposing for Twitter LinkedIn email
python_version: "3.10"
---

# Content Repurposing Pipeline

Turns one source into Twitter threads, LinkedIn posts, email newsletters, and short form hooks.

**Status:** Working prototype | **Stack:** Python, Gradio, n8n | **Run:** `python app.py`

[What It Does](#what-it-does) · [Quickstart](#quickstart) · [Project Structure](#project-structure)

## What It Does

* **Inputs:** Accepts a YouTube URL, a blog URL, or raw text as the source, fetching and cleaning page text where a URL is given.
* **Generation:** Sends the source to GPT 4o mini and asks for all four output formats as one structured JSON response.
* **Outputs:** Produces a numbered Twitter thread, a LinkedIn post, an email newsletter with a subject line, and short form hooks for reels and TikTok.
* **Workflow routing:** Describes an n8n workflow that splits the outputs toward Buffer for social publishing and Gmail for the newsletter.

The Gradio app includes a demo mode with sample output. Live generation needs an OpenAI API key set in the environment, and the n8n path needs its own Buffer and Gmail credentials configured in n8n.

## Quickstart

```bash
pip install -r requirements.txt
python app.py
```

Open the local address printed at startup, paste a source, and review each format before publishing.

## Project Structure

```text
app.py            Gradio interface, fetching, and generation logic
requirements.txt  Python dependencies
README.md         Setup and workflow notes
```

Built by Aravind Kumar. More systems at github.com/stack-overflow-survivor

Part of a public AI engineering portfolio covering serving, agents, retrieval, and evaluation.
