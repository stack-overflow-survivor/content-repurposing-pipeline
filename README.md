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

# 🎬 Content Repurposing Pipeline

Turn **one piece of content** into a complete multi-platform content package — Twitter thread, LinkedIn post, email newsletter, and short-form hooks — in seconds, powered by GPT-4o-mini.

> 🔗 **[n8n Workflow](https://aravind5.app.n8n.cloud/workflow/z6RWIuVE9hPPq8OX)**

---

## n8n Workflow Architecture

```mermaid
flowchart TD
    A[Webhook\nPOST /repurpose] --> B[Fetch Page Content\nHTTP Request node]
    B --> C[Extract Text\nSet node — strip HTML, trim 4k chars]
    C --> D[GPT-4o-mini Agent\nOpenAI node — generate all formats as JSON]
    D --> E{Split Outputs\nSwitch node}
    E --> F[Twitter Thread\nHTTP Request → Buffer API]
    E --> G[LinkedIn Post\nHTTP Request → Buffer API]
    E --> H[Email Newsletter\nGmail node]
    E --> I[Short-Form Hooks\nSet node → store / return]
```

---

## Input Types Supported

| Input Type     | How It's Handled                                          |
|----------------|-----------------------------------------------------------|
| YouTube URL    | Fetches page HTML, extracts title and description text    |
| Blog URL       | Fetches article HTML, extracts and cleans main body text  |
| Raw Text       | Used directly as source content, no fetching required     |

---

## Output Types

| Output Format       | Target Platform     | Specs                                              |
|---------------------|---------------------|----------------------------------------------------|
| Twitter / X Thread  | Twitter / X         | 10 tweets, numbered, each ≤ 280 characters         |
| LinkedIn Post       | LinkedIn            | 150–200 words, ends with engagement question       |
| Email Newsletter    | Email (via Gmail)   | Subject line + full body with 3 key points + CTA  |
| Short-Form Hooks    | Reels / TikTok      | 3 punchy openers, each under 100 characters        |

---

## Setup Instructions

### HuggingFace Spaces (Recommended)

1. Fork this Space from the HuggingFace Hub
2. Navigate to **Settings → Repository secrets**
3. Create a new secret:
   - **Name:** `OPENAI_API_KEY`
   - **Value:** your OpenAI API key (starts with `sk-`)
4. The app reads this secret automatically at startup via `os.environ.get("OPENAI_API_KEY", "")`

### Local Development

```bash
# Clone the repository
git clone https://huggingface.co/spaces/<your-username>/content-repurposing-pipeline
cd content-repurposing-pipeline

# Install dependencies
pip install -r requirements.txt

# Set your API key
export OPENAI_API_KEY=sk-your-key-here

# Run the app
python app.py
```

The app will be available at `http://localhost:7860`.

---

## n8n Self-Hosted Setup

### Step 1: Import the workflow

1. Open your n8n instance
2. Go to **Workflows → Import from JSON**
3. Paste the workflow JSON (export from this repo)

### Step 2: Fill in placeholder credentials

Before activating, configure these placeholders in your n8n credential store:

| Placeholder           | Where to Set It                            | What It Does                                |
|-----------------------|--------------------------------------------|---------------------------------------------|
| `OPENAI_CREDENTIAL`   | n8n → Credentials → OpenAI API             | Authenticates calls to GPT-4o-mini          |
| `BUFFER_API_KEY`      | n8n → Credentials → Header Auth            | Posts Twitter threads and LinkedIn content  |
| `GMAIL_CREDENTIAL`    | n8n → Credentials → Gmail OAuth2           | Sends email newsletters via Gmail           |
| `WEBHOOK_URL`         | Auto-generated on workflow activation       | Your POST endpoint for triggering the pipeline |

### Step 3: Activate and test

1. Click **Activate** on the workflow
2. Copy the generated webhook URL
3. Send a test POST request:

```bash
curl -X POST https://your-n8n-instance.com/webhook/repurpose \
  -H "Content-Type: application/json" \
  -d '{
    "url": "https://example.com/my-blog-post",
    "tone": "Professional",
    "audience": "startup founders"
  }'
```

### Step 4: Connect Buffer for social publishing

1. Create a [Buffer](https://buffer.com) account and generate an API key
2. In n8n, open the **Twitter Thread** HTTP node and set the Authorization header to your Buffer API key
3. Repeat for the **LinkedIn Post** HTTP node
4. Buffer will schedule and publish posts to connected social profiles

---

## Project Structure

```
content-repurposing-pipeline/
├── app.py              # Main Gradio application
├── requirements.txt    # Python dependencies
└── README.md           # This file
```

---

## Technology Stack

- **UI:** Gradio 5.9.1 with dark-mode-friendly HTML cards
- **LLM:** OpenAI GPT-4o-mini (structured JSON output)
- **Web scraping:** requests + BeautifulSoup4 for URL content extraction
- **Automation:** n8n for end-to-end workflow orchestration
- **Publishing:** Buffer API for Twitter/LinkedIn scheduling
- **Email:** Gmail via n8n OAuth2 credential

---

## Demo Mode

The **Live Demo** tab contains 4 fully pre-computed scenarios that require no API key:

1. **The Future of AI** — tech blog post on AI trends
2. **$1M Business in 12 Months** — entrepreneurship founder story
3. **10 Python Tips** — developer-focused technical tutorial
4. **Sleep is the Ultimate Productivity Hack** — health and wellness content

Each demo shows the complete output: a 10-tweet thread, LinkedIn post, email newsletter with subject line, and 3 short-form video hooks.

---

## License

MIT License — free to use, modify, and distribute.
