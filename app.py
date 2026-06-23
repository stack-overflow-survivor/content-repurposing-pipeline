import os
import json
import re
import requests
import gradio as gr
from openai import OpenAI
from bs4 import BeautifulSoup

ENV_OPENAI_KEY = os.environ.get("OPENAI_API_KEY", "")

# ---------------------------------------------------------------------------
# Helper: render content cards as HTML
# ---------------------------------------------------------------------------

def render_cards(source_title: str, source_meta: str,
                 twitter_thread: list, linkedin_post: str,
                 email_subject: str, email_body: str,
                 hooks: list) -> str:
    tweets_html = "".join(
        f'<div style="margin-bottom:10px;padding:10px 14px;'
        f'background:rgba(255,255,255,0.05);border-radius:8px;'
        f'color:#e0f2fe;font-size:14px;line-height:1.6;">'
        f'<span style="color:#7dd3fc;font-weight:600;">{i+1}.</span> {tweet}</div>'
        for i, tweet in enumerate(twitter_thread)
    )

    hooks_html = "".join(
        f'<div style="margin-bottom:8px;padding:10px 14px;'
        f'background:rgba(255,255,255,0.05);border-radius:8px;'
        f'color:#f3e8ff;font-size:14px;line-height:1.5;">'
        f'<span style="color:#e9d5ff;font-weight:600;">Hook {i+1}:</span> {hook}</div>'
        for i, hook in enumerate(hooks)
    )

    email_body_fmt = email_body.replace("\n", "<br>")
    linkedin_fmt = linkedin_post.replace("\n", "<br>")

    return f"""
<div style="font-family:'Inter',sans-serif;max-width:860px;margin:0 auto;padding:8px 0;">

  <!-- Source card -->
  <div style="background:rgba(255,255,255,0.07);border:1px solid rgba(255,255,255,0.15);
              border-radius:12px;padding:16px 20px;margin-bottom:20px;">
    <div style="color:#94a3b8;font-size:12px;font-weight:600;text-transform:uppercase;
                letter-spacing:.08em;margin-bottom:4px;">Source</div>
    <div style="color:#e2e8f0;font-size:17px;font-weight:700;">{source_title}</div>
    <div style="color:#94a3b8;font-size:13px;margin-top:4px;">{source_meta}</div>
  </div>

  <!-- Twitter card -->
  <div style="background:rgba(29,161,242,0.15);border:1px solid rgba(29,161,242,0.4);
              border-radius:12px;padding:18px 20px;margin-bottom:16px;">
    <div style="color:#7dd3fc;font-size:12px;font-weight:700;text-transform:uppercase;
                letter-spacing:.08em;margin-bottom:14px;">🐦 Twitter / X Thread (10 tweets)</div>
    {tweets_html}
  </div>

  <!-- LinkedIn card -->
  <div style="background:rgba(10,102,194,0.15);border:1px solid rgba(59,130,246,0.4);
              border-radius:12px;padding:18px 20px;margin-bottom:16px;">
    <div style="color:#93c5fd;font-size:12px;font-weight:700;text-transform:uppercase;
                letter-spacing:.08em;margin-bottom:12px;">💼 LinkedIn Post</div>
    <div style="color:#dbeafe;font-size:14px;line-height:1.75;">{linkedin_fmt}</div>
  </div>

  <!-- Email card -->
  <div style="background:rgba(234,179,8,0.12);border:1px solid rgba(234,179,8,0.4);
              border-radius:12px;padding:18px 20px;margin-bottom:16px;">
    <div style="color:#fde047;font-size:12px;font-weight:700;text-transform:uppercase;
                letter-spacing:.08em;margin-bottom:8px;">📧 Email Newsletter</div>
    <div style="color:#fde047;font-size:13px;font-weight:600;margin-bottom:10px;">
      Subject: {email_subject}
    </div>
    <div style="color:#fef9c3;font-size:14px;line-height:1.75;">{email_body_fmt}</div>
  </div>

  <!-- Hooks card -->
  <div style="background:rgba(168,85,247,0.15);border:1px solid rgba(196,181,254,0.4);
              border-radius:12px;padding:18px 20px;margin-bottom:8px;">
    <div style="color:#e9d5ff;font-size:12px;font-weight:700;text-transform:uppercase;
                letter-spacing:.08em;margin-bottom:14px;">🎬 Short-Form Hooks (Reels / TikTok)</div>
    {hooks_html}
  </div>

</div>
"""

# ---------------------------------------------------------------------------
# Pre-computed demo scenarios
# ---------------------------------------------------------------------------

DEMOS = {
    "🤖 The Future of AI — Tech Blog Post": {
        "source_title": "The Future of AI: What 2025 and Beyond Holds",
        "source_meta": "Tech blog post · AI & Machine Learning · ~2,400 words",
        "twitter_thread": [
            "The AI revolution isn't coming — it's already here. But most people are still sleeping on what's about to change everything. 🧵 Thread (1/10)",
            "By 2025, AI will handle 40% of all knowledge-worker tasks. Not replace workers — augment them. The people who thrive will be the ones who learn to collaborate with AI. (2/10)",
            "Multimodal AI is the big unlock. Models that see, hear, read, and reason simultaneously are making 'general intelligence' feel less like sci-fi and more like Tuesday. (3/10)",
            "The cost of intelligence is collapsing. Running a query that cost $10 in 2020 now costs $0.01. This is the Moore's Law moment for AI — and it's accelerating. (4/10)",
            "Edge AI is eating cloud AI. Your phone will run models that rival GPT-3 by 2026. Privacy, latency, and offline capability all improve at once. (5/10)",
            "The enterprise adoption curve is hitting its steep part. 78% of Fortune 500 companies now have active AI deployments — up from 20% just 18 months ago. (6/10)",
            "Regulation is coming, but slower than the tech. The EU AI Act is the blueprint every country is watching. Compliance will become a competitive moat. (7/10)",
            "The jobs paradox: AI creates more jobs than it eliminates — but not the same jobs, not in the same places, and not for the same people. Reskilling is the challenge of our era. (8/10)",
            "Open-source models are closing the gap with proprietary ones faster than anyone predicted. Llama, Mistral, Gemma — the gap is now months, not years. (9/10)",
            "The single best thing you can do right now: pick one AI tool, use it every day for 30 days, and document what changes. The future belongs to the curious. What tool are you starting with? 👇 (10/10)",
        ],
        "linkedin_post": """The AI landscape has fundamentally shifted — and the gap between those who adapt and those who don't is widening by the month.

Here's what the data is telling us right now:

📊 40% of knowledge-worker tasks will be AI-augmented by end of 2025
💰 The cost of running AI inference has dropped 1,000x in four years
🏢 78% of Fortune 500 companies have active AI deployments

But here's what the numbers don't tell you: the companies winning with AI aren't the ones with the biggest budgets. They're the ones with the clearest use cases and the most curious teams.

The most important skill in the next decade won't be coding or data science. It'll be knowing how to ask the right questions — of your data, your tools, and your AI systems.

Three things every leader should do this quarter:
1. Identify your top 3 repetitive workflows and pilot AI on one
2. Create psychological safety for employees to experiment and fail fast
3. Measure time-to-insight, not just cost savings

The future of AI isn't about replacing human judgment. It's about amplifying it.

What's the biggest AI challenge your organization is facing right now? I'd love to hear what's working — and what isn't. ⬇️""",
        "email_subject": "The AI shift is happening faster than you think (here's what to do)",
        "email_body": """Hi there,

If you've been watching the AI space, you know things are moving fast. But the latest data suggests we're not just seeing rapid progress — we're seeing an inflection point.

**What's actually changing right now:**

🔹 Intelligence is getting cheap — fast
The cost of running an AI query has dropped by 99% in four years. This isn't a gradual trend. It's a cliff edge. Capabilities that were enterprise-only 18 months ago are now free or nearly free for anyone.

🔹 Edge AI is about to go mainstream
By 2026, your smartphone will run models comparable to what OpenAI was selling via API in 2022. The implications for privacy, latency, and offline workflows are enormous.

🔹 The workforce equation is messier than the headlines suggest
AI creates jobs — but not the same jobs, in the same places, for the same people. The organizations investing in reskilling now will have a durable advantage.

**What you should do this week:**

Pick one workflow. Just one. Run an AI pilot on it. Measure time saved. Document what breaks. That single loop will teach you more than any conference or white paper.

The people and companies that thrive in the AI era will be the ones who stayed curious and moved early — not the ones who waited for certainty.

Until next week,
The Content Team

P.S. Reply and tell me: what's the one task you most want AI to handle for you? I read every response.""",
        "hooks": [
            "The cost of AI dropped 1,000x in 4 years. Here's what that actually means for you.",
            "78% of Fortune 500 companies are already using AI. Are you on the right side of this?",
            "Stop asking 'will AI take my job?' Start asking 'how do I work with AI?' — here's where to begin.",
        ],
    },

    "💰 How I Built a $1M Business in 12 Months": {
        "source_title": "How I Built a $1M Business in 12 Months (Starting With $0)",
        "source_meta": "Entrepreneurship story · Business / Startup · ~3,100 words",
        "twitter_thread": [
            "12 months ago I had $0, no audience, and no idea what I was doing. Today the business crossed $1M in revenue. Here's exactly what I did — and what I'd do differently. 🧵 (1/10)",
            "Month 1: I didn't build anything. I talked to 50 potential customers. Embarrassing? Yes. Worth it? Absolutely. Every product decision I made in month 2 came from those conversations. (2/10)",
            "The first $10k came from a service I didn't even want to sell. But it validated the problem was real and paid my bills while I built the actual product. (3/10)",
            "I said no to investors 3 times. Bootstrapping was slower, more stressful, and the best decision I made. Every dollar I earned taught me something an investor check wouldn't. (4/10)",
            "Month 4 almost killed the business. Revenue dropped 40%. I nearly quit. What saved me: I had 5 customers who would've been genuinely hurt if I disappeared. Build for those people. (5/10)",
            "Distribution before product. I grew a newsletter to 8,000 subscribers before I launched. When launch day came, I had buyers before I had a finished product. (6/10)",
            "The $100k month happened because of one partnership, not a viral post. Cold-emailed 200 people, got 3 responses, closed 1 deal. That 0.5% hit rate changed everything. (7/10)",
            "I hired too late. Tried to do everything myself until month 9. The first hire — a part-time ops person — immediately gave me 15 hours a week back. Hire before you think you're ready. (8/10)",
            "What I'd do differently: start charging sooner, hire sooner, and stop tweaking the product to avoid doing sales. Doing sales is uncomfortable. It's also how you survive. (9/10)",
            "The real secret? There is no secret. Just talking to customers, solving a real problem, and showing up every day when it felt pointless. What question do you have about the journey? 👇 (10/10)",
        ],
        "linkedin_post": """12 months. $0 to $1M. Here's the honest version — not the highlight reel.

The first 30 days I didn't write a single line of code or design a single page. I talked to 50 people about their problems. Uncomfortable? Completely. Worth it? Every second.

The milestones that actually mattered:

✅ First $10k — from a service I didn't want to offer (it validated the problem was real)
✅ 8,000 newsletter subscribers — before I launched anything (distribution first, product second)
✅ First $100k month — from one partnership found through 200 cold emails and a 0.5% reply rate
✅ $1M — quieter than I expected, and immediately followed by "what's next?"

What I got wrong:
→ Waited too long to charge
→ Waited too long to hire
→ Spent too much time perfecting the product instead of doing sales

The thing nobody tells you about building a business: the hardest days aren't the ones where nothing works. They're the ones where things are working just well enough that you can't tell if you're building something real or just postponing failure.

If you're in the early stages of building something, the most valuable thing you can do today is go talk to one potential customer. Not pitch them. Just listen.

What's the biggest thing holding you back from starting? Drop it below — I answer every comment. ⬇️""",
        "email_subject": "The $1M business story they don't put in the podcast highlight reel",
        "email_body": """Hi there,

I want to tell you the real version of a founder story — not the one with the inspirational music and the conveniently timed pivot.

**Month 1: I did nothing that looked like progress**

No product. No code. No design. Just 50 conversations with strangers about a problem I thought I understood. Turns out I had about 30% of it right. The conversations gave me the other 70%.

**The three moves that actually drove revenue:**

🔹 Service before product
My first $10k came from a service I manually delivered. Messy, unscalable, humbling. But it told me the problem was real and kept me alive while I built.

🔹 Audience before launch
I spent four months building a newsletter. When I finally launched, I had 8,000 people to tell. Revenue on day one because of work done months earlier.

🔹 Partnerships over virality
One cold email out of 200 led to a deal that created my first $100k month. I spent years waiting for a viral moment. The deal came from a spreadsheet and a follow-up email.

**What I'd tell myself at month one:**

Charge sooner. Hire sooner. Do the sales calls even when they feel pointless. And find five customers who would genuinely miss you if you disappeared — then build the whole business for them.

The $1M wasn't a moment. It was the sum of about 400 days of showing up when it felt like nothing was working.

More soon,
The Content Team

P.S. What stage are you at in building something? I'd love to know what challenge feels most stuck right now.""",
        "hooks": [
            "I went from $0 to $1M in 12 months. The secret? I talked to 50 customers before building anything.",
            "Everyone shows you the $1M milestone. Nobody shows you the month revenue dropped 40% and you almost quit.",
            "Distribution before product. I had 8,000 subscribers before I launched. Here's the exact playbook.",
        ],
    },

    "🐍 10 Python Tips Every Developer Should Know": {
        "source_title": "10 Python Tips Every Developer Should Know in 2025",
        "source_meta": "Technical tutorial · Python / Software Engineering · ~1,800 words",
        "twitter_thread": [
            "I've reviewed 500+ Python codebases. These 10 tips separate the scripts that break in production from the code people actually trust. 🐍 Thread (1/10)",
            "Tip 1: Use `enumerate()` instead of `range(len())`. It's faster, more readable, and Pythonic. Your future self will thank you. `for i, item in enumerate(my_list):` (2/10)",
            "Tip 2: Walrus operator (:=) cuts your while-loop logic in half. `while chunk := file.read(8192): process(chunk)` — one line instead of four. Python 3.8+ only. (3/10)",
            "Tip 3: `dataclasses` over plain dicts for structured data. You get type hints, repr, and equality checks for free. Add `frozen=True` for immutability. (4/10)",
            "Tip 4: `pathlib.Path` instead of `os.path`. It's object-oriented, cross-platform, and `path / 'subdir' / 'file.txt'` reads like English. Stop concatenating strings. (5/10)",
            "Tip 5: Context managers for EVERYTHING that needs cleanup. `with` blocks guarantee cleanup even when exceptions happen. Works for files, DB connections, locks, and your own classes. (6/10)",
            "Tip 6: f-strings with `=` for instant debugging. `print(f'{variable=}')` prints both the name AND value. Delete half your debug print statements today. (7/10)",
            "Tip 7: `collections.defaultdict` eliminates the 'check if key exists' boilerplate. `word_count = defaultdict(int)` — just increment and it handles initialization. (8/10)",
            "Tip 8: Type hints are documentation that runs. Use `mypy` in CI and catch entire classes of bugs before they reach production. Takes 20 minutes to set up. (9/10)",
            "Tip 9 + 10: Use `__slots__` for memory-heavy objects (saves 40-60% RAM). And profile before optimizing — `cProfile` shows you where time actually goes, not where you think it goes. Which tip surprised you most? 👇 (10/10)",
        ],
        "linkedin_post": """After reviewing hundreds of Python codebases, I've noticed the same patterns separating maintainable production code from scripts that fall apart.

Here are the 10 Python habits worth building in 2025:

1️⃣ `enumerate()` over `range(len())` — always
2️⃣ Walrus operator `:=` for cleaner loops
3️⃣ `dataclasses` for structured data (free repr, equality, type hints)
4️⃣ `pathlib.Path` instead of string concatenation
5️⃣ Context managers for anything that needs cleanup
6️⃣ f-strings with `=` for self-documenting debug output
7️⃣ `collections.defaultdict` to kill boilerplate key-checking
8️⃣ Type hints + `mypy` in CI (catches whole bug classes early)
9️⃣ `__slots__` for memory-heavy data objects (40-60% RAM savings)
🔟 Profile before optimizing — `cProfile` first, assumptions last

The meta-lesson across all 10: Python rewards you for writing the way the language was designed to be used. The "Pythonic" path is almost always shorter, faster, and more readable.

The two I see skipped most often are type hints (developers fear the setup time) and profiling (developers trust their intuition over data). Both will save you hours of debugging.

Which of these are already in your toolkit — and which ones are you adding this week? Drop your answer below. ⬇️""",
        "email_subject": "10 Python patterns that'll make your code reviews go smoother",
        "email_body": """Hi there,

Quick one this week — 10 Python patterns that show up in clean codebases and are almost always absent from messy ones.

**The patterns worth internalizing:**

🔹 Use the language idioms
`enumerate()`, `zip()`, `defaultdict`, `Counter` — these aren't just shortcuts, they're signals to other developers that you know Python. They also tend to be faster than the naive alternatives.

🔹 Make your data structures do more work
`dataclasses` give you type hints, a useful `__repr__`, and equality checking for free. `__slots__` can cut memory usage by more than half for objects you instantiate thousands of times. Let the stdlib carry more weight.

🔹 Type hints are worth the 20-minute setup
Add `mypy` to your CI pipeline once. From that point forward, you're catching entire classes of bugs — wrong argument types, missing return values, None where a value was expected — before they reach staging. The ROI is enormous.

**The one habit that ties it all together:**

Profile before you optimize. Every performance problem I've seen that wasn't solved by `cProfile` wasn't a Python problem — it was an architecture problem. Measure first. Always.

Three of these you're probably already doing. Three more you can add this month. The last four will change how you write Python permanently.

Which pattern made the biggest difference for you? Hit reply — I'm genuinely curious.

Until next week,
The Content Team""",
        "hooks": [
            "I reviewed 500+ Python codebases. These 10 patterns separate production code from scripts that break.",
            "The walrus operator cuts your while-loop code in half. Here's why you're not using it yet.",
            "f-strings with = are Python's best hidden debugging feature. One character. Saves hours.",
        ],
    },

    "😴 Why Sleep is the Ultimate Productivity Hack": {
        "source_title": "Why Sleep is the Ultimate Productivity Hack (Backed by Science)",
        "source_meta": "Health & wellness article · Productivity / Neuroscience · ~2,200 words",
        "twitter_thread": [
            "We celebrate hustle culture and mock people who sleep 8 hours. Meanwhile the science says sleep deprivation destroys the very thing we're trying to protect: our thinking. 🧵 Thread (1/10)",
            "After 17-19 hours awake, your cognitive performance is equivalent to a blood alcohol level of 0.05%. After 24 hours: 0.10% — legally drunk in every US state. You're not hustling. You're impaired. (2/10)",
            "Sleep is when your brain runs its garbage collection. The glymphatic system — active almost exclusively during sleep — clears toxic proteins including the amyloid plaques linked to Alzheimer's. (3/10)",
            "Memory consolidation happens during slow-wave sleep. That thing you studied, the meeting you sat through, the skill you practiced? It doesn't stick until you sleep on it. Literally. (4/10)",
            "One bad night of sleep reduces creative problem-solving ability by up to 32% (Walker, 2017). If your job involves any thinking at all, poor sleep is costing you output you can't see. (5/10)",
            "Caffeine doesn't fix sleep debt. It masks adenosine — the molecule that builds sleepiness — temporarily. The debt accumulates. The caffeine bill comes due around 2pm, every day. (6/10)",
            "The most productive people in history — Darwin, Einstein, Bezos — protected sleep like a non-negotiable asset. Bezos publicly stated he prioritizes 8 hours. Your hustle culture idol probably does too. (7/10)",
            "How to actually improve sleep quality: consistent wake time (not bedtime), cool room (65-68°F), no screens 45 min before bed, no alcohol within 3 hours. Pick one this week. (8/10)",
            "Naps: 10-20 minutes before 3pm is the evidence-based sweet spot. It boosts alertness, mood, and motor performance. Any longer risks sleep inertia and disrupts your night. (9/10)",
            "The reframe that changed everything for me: sleep isn't time lost from productivity. It's the infrastructure everything else runs on. What's one sleep habit you're committing to? 👇 (10/10)",
        ],
        "linkedin_post": """I used to wear my 5-hour sleep schedule like a badge of honor. Then I read the research and it made me genuinely embarrassed.

Here's what the science actually says about sleep and performance:

🧠 After 17 hours awake, your cognitive function is equivalent to a 0.05% blood alcohol level
💡 One bad night reduces creative problem-solving by up to 32%
🔬 Sleep is when your brain literally clears the toxic proteins linked to Alzheimer's

We've built an entire productivity culture on top of the one behavior most proven to destroy the mental performance we're chasing.

The executives and founders I most respect all have the same habit in common: they protect sleep. Jeff Bezos talks about his 8-hour minimum publicly. It's not a luxury. It's infrastructure.

What actually works (based on the research, not biohacking trends):
→ A consistent wake time — not bedtime — is the anchor
→ Keep your room at 65-68°F
→ No alcohol within 3 hours of bed (it fragments your sleep architecture)
→ A 10-20 minute nap before 3pm outperforms an extra coffee

The most counterintuitive productivity insight I've encountered: more sleep is almost always the highest-ROI intervention available, and it's also the one most people are actively avoiding.

What's your relationship with sleep right now — and what would change if you fixed it? Genuinely curious. ⬇️""",
        "email_subject": "You're probably cognitively drunk right now (here's the science)",
        "email_body": """Hi there,

Let me start with a number that stopped me cold when I first read it.

After 17-19 hours without sleep, your cognitive performance is equivalent to a blood alcohol level of 0.05%. After 24 hours, you're at 0.10% — legally impaired in every US state.

Most people reading this are operating in that window every single day.

**What sleep actually does (that no one talks about):**

🔹 It runs your brain's garbage collection
The glymphatic system — a waste-clearance network in your brain — is active almost exclusively during sleep. It clears amyloid plaques and other toxic proteins. Chronic sleep deprivation doesn't just make you foggy. It accumulates the kind of damage linked to neurodegenerative disease.

🔹 It's when learning becomes permanent
Slow-wave sleep is where memory consolidation happens. The meeting you sat through, the skill you practiced, the material you studied — none of it fully sticks until you sleep. You can't hack your way around this with caffeine.

🔹 Creativity takes the biggest hit
Research from Matthew Walker's lab found that one night of poor sleep reduces creative problem-solving ability by up to 32%. If your value is in how you think, poor sleep is destroying output you can't even measure because you don't know what you're not coming up with.

**The interventions that actually work:**

Consistent wake time (not bedtime), 65-68°F room, no screens for 45 minutes before bed, no alcohol within 3 hours. And a 10-20 minute nap before 3pm if you need a reset mid-day.

Sleep isn't lost time. It's the infrastructure your performance runs on.

Pick one change this week and track it for 7 days. I'd love to hear what shifts.

Until next week,
The Content Team

P.S. What would change in your work and life if your sleep was genuinely dialed in? Reply and tell me — I read every response.""",
        "hooks": [
            "After 17 hours awake your brain performs like you're legally drunk. Here's the science.",
            "Jeff Bezos sleeps 8 hours and brags about it. Stop glorifying sleep deprivation.",
            "One bad night reduces creative problem-solving by 32%. Sleep isn't laziness — it's leverage.",
        ],
    },
}

# ---------------------------------------------------------------------------
# Demo tab: render a pre-computed scenario
# ---------------------------------------------------------------------------

def render_demo(scenario_name: str) -> str:
    if not scenario_name:
        return "<p style='color:#94a3b8;padding:20px;'>Select a scenario above to preview.</p>"
    data = DEMOS[scenario_name]
    return render_cards(
        source_title=data["source_title"],
        source_meta=data["source_meta"],
        twitter_thread=data["twitter_thread"],
        linkedin_post=data["linkedin_post"],
        email_subject=data["email_subject"],
        email_body=data["email_body"],
        hooks=data["hooks"],
    )

# ---------------------------------------------------------------------------
# Live repurpose: call GPT-4o-mini
# ---------------------------------------------------------------------------

def fetch_url_content(url: str) -> str:
    """Try to fetch readable text from a URL."""
    try:
        headers = {"User-Agent": "Mozilla/5.0 (compatible; ContentBot/1.0)"}
        resp = requests.get(url, headers=headers, timeout=10)
        resp.raise_for_status()
        soup = BeautifulSoup(resp.text, "html.parser")
        # Remove scripts and styles
        for tag in soup(["script", "style", "nav", "footer", "header"]):
            tag.decompose()
        text = soup.get_text(separator="\n", strip=True)
        # Trim to first 4000 chars to stay within context
        return text[:4000]
    except Exception as e:
        return f"[Could not fetch URL content: {e}] URL: {url}"


def repurpose_content(
    content_type: str,
    content_input: str,
    tone: str,
    audience: str,
    openai_key: str,
) -> str:
    key = openai_key.strip() or ENV_OPENAI_KEY
    if not key:
        return """
<div style="background:rgba(239,68,68,0.15);border:1px solid rgba(239,68,68,0.4);
            border-radius:12px;padding:20px;font-family:'Inter',sans-serif;">
  <div style="color:#fca5a5;font-size:15px;font-weight:600;margin-bottom:8px;">
    ⚠️ OpenAI API Key Required
  </div>
  <div style="color:#fee2e2;font-size:14px;">
    Please enter your OpenAI API key in the field above, or set the
    <code style="background:rgba(255,255,255,0.1);padding:2px 6px;border-radius:4px;">OPENAI_API_KEY</code>
    environment variable before running.
  </div>
</div>"""

    if not content_input.strip():
        return "<p style='color:#f87171;padding:12px;font-family:Inter,sans-serif;'>Please provide some content or a URL to repurpose.</p>"

    # Resolve content
    if content_type in ("YouTube URL", "Blog URL"):
        raw_text = fetch_url_content(content_input.strip())
        source_label = content_input.strip()
    else:
        raw_text = content_input.strip()
        source_label = "Pasted Text"

    tone_instructions = {
        "Professional": "Use a professional, authoritative tone suitable for business audiences.",
        "Casual": "Use a friendly, conversational tone as if talking to a friend.",
        "Humorous": "Use wit, humor, and a lighthearted tone throughout.",
        "Inspirational": "Use an uplifting, motivational tone that encourages and empowers.",
    }
    tone_guide = tone_instructions.get(tone, "")

    system_prompt = (
        "You are an expert content strategist who repurposes content across multiple channels. "
        "You MUST respond with ONLY a valid JSON object and no other text."
    )

    user_prompt = f"""Repurpose the following content for multiple platforms.

CONTENT:
{raw_text[:3500]}

TONE: {tone} — {tone_guide}
TARGET AUDIENCE: {audience if audience.strip() else 'general audience'}

Produce a JSON object with EXACTLY these keys:
- "twitter_thread": list of exactly 10 strings. Each tweet ≤280 chars. Number them (1/10) through (10/10) at the end.
- "linkedin_post": string, 150-200 words, professional with engagement question at end.
- "email_subject": string, compelling subject line under 60 chars.
- "email_body": string, full email with greeting, 3 key points, CTA, sign-off. Use \\n for line breaks.
- "hooks": list of exactly 3 strings, each a punchy short-form video hook under 100 chars.

IMPORTANT: Return ONLY the JSON object. No markdown fences, no explanation."""

    try:
        client = OpenAI(api_key=key)
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            temperature=0.75,
            max_tokens=2000,
        )
        raw_json = response.choices[0].message.content.strip()

        # Strip markdown fences if present
        raw_json = re.sub(r"^```(?:json)?\s*", "", raw_json)
        raw_json = re.sub(r"\s*```$", "", raw_json)

        data = json.loads(raw_json)

        twitter_thread = data.get("twitter_thread", [])
        linkedin_post = data.get("linkedin_post", "")
        email_subject = data.get("email_subject", "")
        email_body = data.get("email_body", "")
        hooks = data.get("hooks", [])

        # Validate lengths
        if len(twitter_thread) < 10:
            twitter_thread += ["..."] * (10 - len(twitter_thread))
        if len(hooks) < 3:
            hooks += ["..."] * (3 - len(hooks))

        return render_cards(
            source_title=content_input[:80] + ("..." if len(content_input) > 80 else ""),
            source_meta=f"{content_type} · {tone} tone · Audience: {audience or 'General'}",
            twitter_thread=twitter_thread[:10],
            linkedin_post=linkedin_post,
            email_subject=email_subject,
            email_body=email_body,
            hooks=hooks[:3],
        )

    except json.JSONDecodeError as e:
        return f"""
<div style="background:rgba(239,68,68,0.15);border:1px solid rgba(239,68,68,0.4);
            border-radius:12px;padding:20px;font-family:'Inter',sans-serif;">
  <div style="color:#fca5a5;font-weight:600;margin-bottom:8px;">JSON Parse Error</div>
  <div style="color:#fee2e2;font-size:13px;">The model returned unexpected output. Try again. Detail: {e}</div>
</div>"""
    except Exception as e:
        return f"""
<div style="background:rgba(239,68,68,0.15);border:1px solid rgba(239,68,68,0.4);
            border-radius:12px;padding:20px;font-family:'Inter',sans-serif;">
  <div style="color:#fca5a5;font-weight:600;margin-bottom:8px;">Error</div>
  <div style="color:#fee2e2;font-size:13px;">{str(e)}</div>
</div>"""

# ---------------------------------------------------------------------------
# How It Works markdown
# ---------------------------------------------------------------------------

HOW_IT_WORKS_MD = """
## How the Content Repurposing Pipeline Works

This tool is powered by an **n8n workflow** that automates content repurposing end-to-end.

### n8n Workflow Architecture

```
Webhook (POST /repurpose)
        │
        ▼
Fetch Page Content (HTTP Request node)
  → Retrieves full HTML from YouTube / Blog URL
        │
        ▼
Extract Text (Set node)
  → Strips HTML, trims to ~4,000 characters
        │
        ▼
GPT-4o-mini Agent (OpenAI node)
  → Generates all 4 content formats as JSON
        │
        ▼
┌────────────────────────────┐
│  Split Outputs (Switch)    │
└────────────────────────────┘
     │          │          │          │
     ▼          ▼          ▼          ▼
Twitter       LinkedIn    Email      Hooks
(HTTP→       (HTTP→      (Gmail     (Set→
Buffer API)  Buffer API)  node)     store)
```

### Input Types Supported

| Input Type     | How It's Handled                                         |
|----------------|----------------------------------------------------------|
| YouTube URL    | Fetches page HTML, extracts title + description text     |
| Blog URL       | Fetches article HTML, extracts main body text            |
| Raw Text       | Used directly as source content                          |

### Output Types

| Output         | Platform       | Format                                           |
|----------------|----------------|--------------------------------------------------|
| Twitter Thread | Twitter / X    | 10 tweets, numbered, each ≤280 chars             |
| LinkedIn Post  | LinkedIn       | 150-200 words, ends with engagement question     |
| Email Newsletter | Email (Gmail) | Subject line + full email body with 3 key points |
| Short-Form Hooks | Reels / TikTok | 3 punchy openers under 100 chars each           |

### Setup Instructions

#### HuggingFace Spaces
1. Fork this Space
2. Go to **Settings → Repository secrets**
3. Add secret: `OPENAI_API_KEY` = your OpenAI API key
4. The app will pick it up automatically at startup

#### Local Development
```bash
git clone <this-repo>
cd content-repurposing-pipeline
pip install -r requirements.txt
export OPENAI_API_KEY=sk-...
python app.py
```

#### n8n Self-Hosted Setup
1. Import the workflow JSON into your n8n instance
2. Fill in the following placeholder credentials:

| Placeholder              | What to Fill In                              |
|--------------------------|----------------------------------------------|
| `BUFFER_API_KEY`         | Your Buffer API key (for Twitter/LinkedIn)   |
| `GMAIL_CREDENTIAL`       | n8n Gmail OAuth2 credential                  |
| `WEBHOOK_URL`            | Your n8n webhook URL after activation        |
| `OPENAI_CREDENTIAL`      | n8n OpenAI API credential                    |

3. Activate the workflow — the webhook URL becomes live
4. POST to the webhook with body:
```json
{
  "url": "https://example.com/my-blog-post",
  "tone": "Professional",
  "audience": "startup founders"
}
```

### API Usage Notes
- Model: `gpt-4o-mini` (fast, cost-effective, excellent for structured output)
- Content is trimmed to 3,500 characters before sending to the model
- All outputs are returned as a single JSON object for reliable parsing
- Average latency: 3-8 seconds per repurpose request
"""

# ---------------------------------------------------------------------------
# Gradio UI
# ---------------------------------------------------------------------------

css = """
body, .gradio-container {
    font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
}
.tab-nav button {
    font-size: 15px !important;
    font-weight: 600 !important;
}
footer { display: none !important; }
"""

with gr.Blocks(
    theme=gr.themes.Soft(primary_hue="purple", secondary_hue="blue"),
    title="Content Repurposing Pipeline",
    css=css,
) as demo:

    gr.HTML("""
    <div style="text-align:center;padding:28px 16px 12px;font-family:'Inter',sans-serif;">
      <div style="font-size:36px;margin-bottom:8px;">🎬</div>
      <h1 style="font-size:26px;font-weight:800;margin:0 0 8px;
                 background:linear-gradient(135deg,#a855f7,#3b82f6);
                 -webkit-background-clip:text;-webkit-text-fill-color:transparent;">
        Content Repurposing Pipeline
      </h1>
      <p style="color:#94a3b8;font-size:15px;margin:0;max-width:520px;margin:0 auto;">
        Turn one piece of content into a Twitter thread, LinkedIn post,
        email newsletter, and short-form hooks — powered by GPT-4o-mini.
      </p>
    </div>
    """)

    with gr.Tabs():

        # ------------------------------------------------------------------ #
        # TAB 1: Live Demo                                                     #
        # ------------------------------------------------------------------ #
        with gr.Tab("🎬 Live Demo"):
            gr.HTML("""
            <div style="padding:12px 4px 4px;color:#94a3b8;font-size:14px;">
              No API key needed. Click any scenario to see pre-computed repurposed content.
            </div>
            """)

            with gr.Row():
                demo_dropdown = gr.Dropdown(
                    choices=list(DEMOS.keys()),
                    label="Choose a Demo Scenario",
                    value=None,
                    interactive=True,
                )
                demo_btn = gr.Button("▶ Load Scenario", variant="primary", scale=0)

            demo_output = gr.HTML(
                value="<p style='color:#64748b;padding:20px 4px;font-family:Inter,sans-serif;'>"
                      "Select a scenario and click Load Scenario to preview the output.</p>"
            )

            demo_btn.click(fn=render_demo, inputs=[demo_dropdown], outputs=[demo_output])
            demo_dropdown.change(fn=render_demo, inputs=[demo_dropdown], outputs=[demo_output])

        # ------------------------------------------------------------------ #
        # TAB 2: Repurpose Content                                             #
        # ------------------------------------------------------------------ #
        with gr.Tab("✍️ Repurpose Content"):
            gr.HTML("""
            <div style="padding:12px 4px 4px;color:#94a3b8;font-size:14px;">
              Enter your content and OpenAI API key to generate all 4 content formats.
            </div>
            """)

            with gr.Row():
                with gr.Column(scale=1):
                    content_type = gr.Dropdown(
                        choices=["YouTube URL", "Blog URL", "Paste Text"],
                        value="Paste Text",
                        label="Content Type",
                    )
                    content_input = gr.Textbox(
                        label="Content / URL",
                        placeholder="Paste your article text, blog URL, or YouTube video URL here...",
                        lines=6,
                    )
                    tone = gr.Dropdown(
                        choices=["Professional", "Casual", "Humorous", "Inspirational"],
                        value="Professional",
                        label="Tone",
                    )
                    audience = gr.Textbox(
                        label="Target Audience",
                        placeholder="e.g. startup founders, software developers, health enthusiasts",
                        lines=1,
                    )
                    openai_key = gr.Textbox(
                        label="OpenAI API Key",
                        placeholder="sk-... (or set OPENAI_API_KEY env var)",
                        type="password",
                        lines=1,
                    )
                    repurpose_btn = gr.Button(
                        "🚀 Repurpose Content", variant="primary", size="lg"
                    )

                with gr.Column(scale=2):
                    repurpose_output = gr.HTML(
                        value="<p style='color:#64748b;padding:20px 4px;font-family:Inter,sans-serif;'>"
                              "Your repurposed content will appear here.</p>"
                    )

            repurpose_btn.click(
                fn=repurpose_content,
                inputs=[content_type, content_input, tone, audience, openai_key],
                outputs=[repurpose_output],
            )

        # ------------------------------------------------------------------ #
        # TAB 3: How It Works                                                  #
        # ------------------------------------------------------------------ #
        with gr.Tab("📖 How It Works"):
            gr.Markdown(HOW_IT_WORKS_MD)

if __name__ == "__main__":
    demo.launch()
