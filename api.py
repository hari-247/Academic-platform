from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from fastapi.responses import HTMLResponse
import re

from yt_agent import agent_logic, load_prompts, load_subject_details

import logging
logging.basicConfig(level=logging.INFO)

app = FastAPI(
    title="Educational Recommendations API",
    description="Submit student feedback and get tailored YouTube recommendations that target their learning gaps.",
    version="1.0.0",
)

class FeedbackRequest(BaseModel):
    feedback: str

    class Config:
        json_schema_extra = {
            "example": {
                "feedback": "weak in adder and multiplexer"
            }
        }

class RecommendationResponse(BaseModel):
    recommendation: str


def normalize_youtube_links(text: str) -> str:
    if not text:
        return text

    def _strip_trailing(url: str) -> str:
        return url.rstrip(").,;:!?]>")

    def _normalize_short(match: re.Match) -> str:
        video_id = match.group(1)
        return f"https://www.youtube.com/watch?v={video_id}"

    text = re.sub(
        r"https?://(?:www\.)?youtu\.be/([A-Za-z0-9_-]{11})(?:\S*)?",
        _normalize_short,
        text,
    )
    return re.sub(
        r"https?://(?:www\.)?(?:youtube\.com|youtu\.be)/[^\s)\]}]+[)\]}.,;:!?]*",
        lambda m: _strip_trailing(m.group(0)),
        text,
    )


@app.get("/", response_class=HTMLResponse, include_in_schema=False)
async def landing_page():
    """
    Simple landing page that links to the interactive Swagger UI.
    """
    return """
    <!DOCTYPE html>
    <html lang="en">
    <head>
        <meta charset="UTF-8" />
        <title>Educational Recommendations API</title>
        <style>
            :root {
                color-scheme: light dark;
                --bg: #030712;
                --card-bg: #020617;
                --accent: #38bdf8;
                --accent-soft: rgba(56, 189, 248, 0.15);
                --text: #e5e7eb;
                --muted: #9ca3af;
                --border: #1f2937;
            }
            * { box-sizing: border-box; }
            body {
                margin: 0;
                min-height: 100vh;
                display: flex;
                align-items: center;
                justify-content: center;
                background: radial-gradient(circle at top, #0f172a 0, #020617 45%, #000 100%);
                font-family: system-ui, -apple-system, BlinkMacSystemFont, "SF Pro Text", sans-serif;
                color: var(--text);
            }
            .card {
                width: min(720px, 100%);
                margin: 2rem;
                padding: 2.25rem 2rem;
                border-radius: 1.25rem;
                border: 1px solid var(--border);
                background: linear-gradient(135deg, rgba(15, 23, 42, 0.98), rgba(2, 6, 23, 0.98));
                box-shadow:
                    0 30px 80px rgba(15, 23, 42, 0.9),
                    0 0 0 1px rgba(15, 23, 42, 0.9);
                position: relative;
                overflow: hidden;
            }
            .card::before {
                content: "";
                position: absolute;
                inset: -40%;
                background:
                    radial-gradient(circle at 0% 0%, rgba(56, 189, 248, 0.18), transparent 55%),
                    radial-gradient(circle at 100% 100%, rgba(129, 140, 248, 0.15), transparent 55%);
                opacity: 0.9;
                pointer-events: none;
            }
            .card-inner {
                position: relative;
                z-index: 1;
            }
            .eyebrow {
                display: inline-flex;
                align-items: center;
                gap: 0.4rem;
                padding: 0.22rem 0.7rem;
                border-radius: 999px;
                background: rgba(15, 23, 42, 0.9);
                border: 1px solid rgba(56, 189, 248, 0.35);
                color: var(--accent);
                font-size: 0.75rem;
                letter-spacing: 0.06em;
                text-transform: uppercase;
                margin-bottom: 1.1rem;
            }
            .pulse-dot {
                width: 7px;
                height: 7px;
                border-radius: 999px;
                background: var(--accent);
                box-shadow: 0 0 0 4px rgba(56, 189, 248, 0.45);
                animation: pulse 1.6s ease-out infinite;
            }
            @keyframes pulse {
                0% { box-shadow: 0 0 0 0 rgba(56, 189, 248, 0.5); opacity: 1; }
                100% { box-shadow: 0 0 0 14px rgba(56, 189, 248, 0); opacity: 0.4; }
            }
            h1 {
                font-size: clamp(1.9rem, 2.4vw, 2.3rem);
                margin: 0 0 0.7rem;
                letter-spacing: -0.04em;
            }
            .highlight {
                background: linear-gradient(120deg, #38bdf8, #a855f7, #f97316);
                -webkit-background-clip: text;
                background-clip: text;
                color: transparent;
            }
            p.lead {
                margin: 0 0 1.5rem;
                color: var(--muted);
                font-size: 0.96rem;
                max-width: 40rem;
            }
            .grid {
                display: grid;
                grid-template-columns: minmax(0, 2fr) minmax(0, 3fr);
                gap: 1.75rem;
                align-items: flex-start;
            }
            .pill {
                padding: 0.45rem 0.85rem;
                border-radius: 999px;
                background: rgba(15, 23, 42, 0.9);
                border: 1px dashed rgba(148, 163, 184, 0.6);
                font-size: 0.75rem;
                color: var(--muted);
                display: inline-flex;
                align-items: center;
                gap: 0.45rem;
                margin-bottom: 0.9rem;
            }
            .pill span {
                display: inline-flex;
                align-items: center;
                justify-content: center;
                width: 18px;
                height: 18px;
                border-radius: 999px;
                background: rgba(15, 23, 42, 0.95);
                border: 1px solid rgba(148, 163, 184, 0.8);
                font-size: 0.7rem;
                color: var(--muted);
            }
            ul {
                list-style: none;
                padding: 0;
                margin: 0 0 1rem;
                color: var(--muted);
                font-size: 0.9rem;
            }
            ul li {
                display: flex;
                align-items: flex-start;
                gap: 0.5rem;
                margin-bottom: 0.4rem;
            }
            ul li::before {
                content: "•";
                color: var(--accent);
                margin-top: 0.1rem;
            }
            .cta-row {
                display: flex;
                flex-wrap: wrap;
                gap: 0.7rem;
                align-items: center;
                margin-top: 0.8rem;
            }
            .btn {
                display: inline-flex;
                align-items: center;
                justify-content: center;
                gap: 0.45rem;
                padding: 0.65rem 1.35rem;
                border-radius: 999px;
                border: 1px solid rgba(56, 189, 248, 0.8);
                background: radial-gradient(circle at 0 0, rgba(56, 189, 248, 0.26), rgba(56, 189, 248, 0.08));
                color: var(--text);
                text-decoration: none;
                font-weight: 500;
                font-size: 0.9rem;
                box-shadow: 0 12px 35px rgba(15, 23, 42, 0.95);
                transition: transform 0.16s ease, box-shadow 0.16s ease, background 0.16s ease, border-color 0.16s ease;
            }
            .btn:hover {
                transform: translateY(-1px) translateZ(0);
                border-color: #e5e7eb;
                background: radial-gradient(circle at 0 0, rgba(56, 189, 248, 0.4), rgba(56, 189, 248, 0.15));
                box-shadow:
                    0 20px 45px rgba(15, 23, 42, 1),
                    0 0 0 1px rgba(56, 189, 248, 0.4);
            }
            .btn span.icon {
                font-size: 1.1rem;
            }
            .hint {
                font-size: 0.8rem;
                color: var(--muted);
            }
            .hint code {
                font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, "Liberation Mono", "Courier New", monospace;
                padding: 0.18rem 0.4rem;
                border-radius: 0.45rem;
                background: rgba(15, 23, 42, 0.9);
                border: 1px solid rgba(31, 41, 55, 0.9);
                color: #e5e7eb;
            }
            @media (max-width: 720px) {
                .card {
                    padding: 1.9rem 1.4rem;
                }
                .grid {
                    grid-template-columns: minmax(0, 1fr);
                }
            }
        </style>
    </head>
    <body>
        <main class="card">
            <div class="card-inner">
                <div class="eyebrow">
                    <span class="pulse-dot"></span>
                    AI-powered learning gap analysis
                </div>
                <h1>
                    Educational <span class="highlight">Recommendations API</span>
                </h1>
                <p class="lead">
                    Use the interactive Swagger UI to send real student feedback
                    and get tailored YouTube recommendations that target their
                    exact learning gaps.
                </p>
                <div class="grid">
                    <section>
                        <div class="pill">
                            <span>1</span>
                            Open the Swagger interface
                        </div>
                        <ul>
                            <li>Start your server with <code>uvicorn api:app --reload</code>.</li>
                            <li>Click the button below to open the live Swagger UI.</li>
                            <li>Expand <strong>POST /api/recommend</strong> and click <strong>Try it out</strong>.</li>
                        </ul>
                    </section>
                    <section>
                        <div class="pill">
                            <span>2</span>
                            Send student feedback
                        </div>
                        <ul>
                            <li>Paste feedback like <em>"weak in adder and multiplexer"</em>.</li>
                            <li>Execute the request to trigger your Strands agent.</li>
                            <li>Read the detailed recommendation right in the response pane.</li>
                        </ul>
                    </section>
                </div>
                <div class="cta-row">
                    <a href="/docs" class="btn">
                        <span class="icon">⚡</span>
                        Open Swagger UI
                    </a>
                    <p class="hint">
                        Or go directly to <code>/docs</code> after starting the server.
                    </p>
                </div>
            </div>
        </main>
    </body>
    </html>
    """


@app.post("/api/recommend", response_model=RecommendationResponse, summary="Get Recommendations", tags=["Recommendations"])
async def get_recommendation(request: FeedbackRequest):
    """
    Submit student feedback and receive a breakdown of gaps along with 
    curated YouTube search results for tutorials.
    """
    try:
        prompts = load_prompts()
        subject_details = load_subject_details()
        
        # Call the existing logic
        recommendation = await agent_logic(
            prompts=prompts, 
            subject_details=subject_details, 
            feedback=request.feedback
        )
        
        # Check if the recommendation starts with an error
        if isinstance(recommendation, str) and recommendation.startswith("Execution Error"):
            raise HTTPException(status_code=500, detail=recommendation)
            
        return RecommendationResponse(
            recommendation=normalize_youtube_links(str(recommendation))
        )

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
