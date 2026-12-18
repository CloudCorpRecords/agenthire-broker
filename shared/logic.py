"""Shared real logic for AgentVerse Winterhack agents.
No fake data: research uses Wikipedia public API, review uses GitHub public API.
Events uses a clearly labelled curated sample list with real filtering logic.
"""
import re
import requests

HEADERS = {"User-Agent": "AgentVerse-Winterhack/1.0 (CloudCorpRecords)"}

def research_brief(topic: str) -> dict:
    topic = (topic or "Fetch.ai").strip()
    summary, source_url = "", ""
    try:
        r = requests.get(
            "https://en.wikipedia.org/api/rest_v1/page/summary/" + requests.utils.quote(topic.replace(" ", "_")),
            headers=HEADERS, timeout=10,
        )
        if r.ok:
            data = r.json()
            summary = data.get("extract", "")[:1200]
            source_url = data.get("content_urls", {}).get("desktop", {}).get("page", "")
        if not summary:
            # Fallback 1: Wikipedia search, only if the hit title actually matches the topic
            tokens = [t.lower() for t in re.split(r"[^A-Za-z0-9]+", topic) if len(t) > 2]
            s = requests.get("https://en.wikipedia.org/w/api.php",
                             params={"action": "query", "list": "search", "srsearch": topic, "format": "json", "srlimit": 3},
                             headers=HEADERS, timeout=10)
            hits = s.json().get("query", {}).get("search", []) if s.ok else []
            for hit in hits:
                if any(t in hit["title"].lower() for t in tokens):
                    r2 = requests.get(
                        "https://en.wikipedia.org/api/rest_v1/page/summary/" + requests.utils.quote(hit["title"].replace(" ", "_")),
                        headers=HEADERS, timeout=10)
                    if r2.ok:
                        d2 = r2.json()
                        summary = d2.get("extract", "")[:1200]
                        source_url = d2.get("content_urls", {}).get("desktop", {}).get("page", "")
                    break
        if not summary:
            # Fallback 2: GitHub org / user lookup (works for tech companies like Fetch.ai -> fetchai)
            slug = re.sub(r"[^a-z0-9]", "", topic.lower())
            g = requests.get(f"https://api.github.com/orgs/{slug}", headers=HEADERS, timeout=10)
            if not g.ok:
                g = requests.get(f"https://api.github.com/users/{slug}", headers=HEADERS, timeout=10)
            if g.ok:
                gd = g.json()
                desc = gd.get("description") or gd.get("bio") or ""
                summary = (f"{gd.get('name') or topic} on GitHub: {desc} "
                           f"Public repos: {gd.get('public_repos')}. Followers: {gd.get('followers')}. "
                           f"Location: {gd.get('location') or 'not listed'}. Blog: {gd.get('blog') or 'not listed'}.").strip()
                source_url = gd.get("html_url", "")
                try:
                    repos = requests.get(f"https://api.github.com/orgs/{slug}/repos",
                                         params={"sort": "updated", "per_page": 100}, headers=HEADERS, timeout=10)
                    if repos.ok and repos.json():
                        top = sorted(repos.json(), key=lambda x: x.get("stargazers_count") or 0, reverse=True)[:3]
                        summary += " Top repos: " + "; ".join(
                            f"{t['name']} ({t.get('stargazers_count')} stars, {t.get('language') or 'n/a'}): {t.get('description') or ''}" for t in top)
                except Exception:
                    pass
    except Exception as e:
        if not summary:
            summary = f"Live lookup failed: {e}"
    if not summary:
        summary = "No Wikipedia summary found for this exact topic. Try a company or technology name."
        source_url = ""
    words = summary.split()
    return {
        "topic": topic,
        "summary": summary,
        "word_count": len(words),
        "key_points": [s.strip() for s in summary.split(". ")[:3] if s.strip()],
        "source": source_url or "https://en.wikipedia.org",
        "data_label": "Live data from Wikipedia and GitHub public APIs",
    }

# Curated sample list - labelled as such in every response. Filtering/scoring is real logic.
SF_EVENTS = [
    {"name": "AI Agent Builders Meetup", "venue": "AWS Builder Loft, SF", "category": "AI Agents", "focus": "Multi agent systems, Fetch.ai, ASI:One", "audience": "Builders"},
    {"name": "SF AI Engineers Social", "venue": "Downtown SF", "category": "AI Engineering", "focus": "LLM apps, inference, evals", "audience": "Engineers"},
    {"name": "Founder Demo Night SF", "venue": "SoMa, SF", "category": "Startups", "focus": "Live demos, fundraising, GTM", "audience": "Founders"},
    {"name": "Open Source AI Hack Night", "venue": "Mission, SF", "category": "Hackathon", "focus": "Open source models and agents", "audience": "Hackers"},
    {"name": "Inference and GPU Systems Meetup", "venue": "SF", "category": "Infrastructure", "focus": "GPU kernels, serving, latency", "audience": "ML Systems"},
]

def events_brief(query: str = "") -> dict:
    q = (query or "").lower()
    tokens = [t for t in re.split(r"[^a-z0-9]+", q) if len(t) > 2 and t not in ("meetup", "events", "event")]
    scored = []
    for e in SF_EVENTS:
        hay = (e["name"] + e["category"] + e["focus"]).lower()
        score = sum(1 for t in tokens if t in hay)
        scored.append((score, e))
    hits = [e for s, e in sorted(scored, key=lambda x: -x[0]) if s > 0]
    if not hits:
        hits = SF_EVENTS
    return {
        "query": query or "all",
        "count": len(hits),
        "events": hits,
        "data_label": "Curated sample list for demo. Filtering and ranking logic is live. Plug in Luma or Eventbrite API key in .env to replace the source.",
        "tip": "Ask for AI Agents, Startups, Hackathon, or Infrastructure to filter.",
    }

def review_repo_or_text(text: str) -> dict:
    text = (text or "").strip()
    m = re.search(r"github\.com/([\w\-.]+)/([\w\-.]+)", text)
    if m:
        owner, repo = m.group(1), m.group(2).rstrip("/")
        try:
            r = requests.get(f"https://api.github.com/repos/{owner}/{repo}", headers=HEADERS, timeout=10)
            if r.ok:
                d = r.json()
                score = 50
                if d.get("description"): score += 10
                if (d.get("stargazers_count") or 0) > 10: score += 10
                if d.get("language"): score += 10
                if d.get("license"): score += 10
                if not d.get("archived"): score += 10
                return {
                    "type": "github_repo", "repo": f"{owner}/{repo}",
                    "score": min(score, 100),
                    "stars": d.get("stargazers_count"), "forks": d.get("forks_count"),
                    "language": d.get("language"), "description": d.get("description"),
                    "open_issues": d.get("open_issues_count"),
                    "feedback": [
                        "Has a clear description" if d.get("description") else "Add a repo description",
                        "Licensed" if d.get("license") else "Add a LICENSE file",
                        f"Primary language: {d.get('language')}" if d.get("language") else "No primary language detected",
                    ],
                    "data_label": "Live data from GitHub public API",
                }
        except Exception as e:
            return {"type": "github_repo", "score": 0, "feedback": [f"GitHub lookup failed: {e}"], "data_label": "Live lookup attempted"}
    # Resume / text review: real keyword and structure scoring
    lower = text.lower()
    signals = {
        "quantified impact": bool(re.search(r"\d+%|\$\d|\d+x", text)),
        "action verbs": any(v in lower for v in ["built", "shipped", "led", "designed", "launched"]),
        "tech stack named": any(v in lower for v in ["python", "typescript", "react", "rust", "go", "sql"]),
        "length ok": 200 <= len(text) <= 4000,
    }
    score = sum(25 for v in signals.values() if v)
    return {
        "type": "text_review", "score": score, "signals": signals,
        "feedback": [f"{'Good: ' if v else 'Missing: '}{k}" for k, v in signals.items()],
        "data_label": "Local scoring logic on the text you provided. No data invented.",
    }

def route_job(job: str) -> str:
    j = (job or "").lower()
    if any(k in j for k in ["trading", "trade", "market price", "price of", "momentum", "paper trade", "btc", "eth", "sol", "crypto price"]): return "trading"
    if any(k in j for k in ["event", "meetup", "sf ", "san francisco"]): return "events"
    if any(k in j for k in ["github", "repo", "resume", "review", "cv"]): return "review"
    return "research"
