import yaml
import asyncio
import json
import re
from typing import Any
from strands.agent import Agent
from strands.models.ollama import OllamaModel
from dotenv import load_dotenv
from youtube_server import search_youtube_videos

def load_prompts():
    """Load the agent prompts from YAML."""
    with open("yt_prompts.yaml", "r") as f:
        return yaml.safe_load(f)

def load_subject_details():
    """Load course module details from text file."""
    with open("subject_details.txt", "r") as f:
        return f.read()

def _response_text(response: Any) -> str:
    if hasattr(response, "content"):
        return str(response.content)
    return str(response)

def _extract_json_array(text: str) -> list[str]:
    # Handle model output that includes extra prose around JSON.
    match = re.search(r"\[[\s\S]*\]", text)
    if not match:
        return []
    try:
        data = json.loads(match.group(0))
    except json.JSONDecodeError:
        return []
    if not isinstance(data, list):
        return []
    cleaned = [str(item).strip() for item in data if str(item).strip()]
    return cleaned[:4]

async def _extract_learning_gaps(model: OllamaModel, feedback: str, subject_details: str) -> list[str]:
    agent = Agent(
        name="LearningGapExtractor",
        model=model,
        system_prompt=(
            "You extract learning gaps from student feedback. "
            "Return only a JSON array of 2 to 4 short topic names, no extra text."
        ),
    )
    prompt = (
        "Student feedback:\n"
        f"{feedback}\n\n"
        "Course modules:\n"
        f"{subject_details}\n\n"
        "Return only JSON array."
    )
    response = agent(prompt)
    if asyncio.iscoroutine(response):
        response = await response
    topics = _extract_json_array(_response_text(response))
    if topics:
        return topics

    # Fallback if model output is not parseable.
    fallback = re.split(r"[,;/\n]| and ", feedback)
    fallback_topics = [part.strip().lower() for part in fallback if len(part.strip()) > 4]
    return fallback_topics[:3] or ["fundamentals"]

def _valid_video_url(url: str) -> bool:
    return bool(re.match(r"^https://www\.youtube\.com/watch\?v=[A-Za-z0-9_-]{11}$", url))

def _build_markdown_recommendations(topics: list[str]) -> str:
    sections: list[str] = []
    for topic in topics:
        videos = search_youtube_videos(topic, num_videos=3)
        if not videos or (isinstance(videos, list) and videos and "error" in videos[0]):
            sections.append(f"## {topic}\nNo videos found for this topic.\n")
            continue

        lines = [f"## {topic}", ""]
        count = 0
        for video in videos:
            video_url = str(video.get("video_url", "")).strip()
            if not _valid_video_url(video_url):
                continue
            count += 1
            title = str(video.get("title", "Untitled")).strip()
            channel = str(video.get("channel", "Unknown channel")).strip()
            lines.append(f"{count}. **{title}**")
            lines.append(f"   {video_url}")
            lines.append(f"   Channel: {channel}")
            lines.append(f"   Why: Helps strengthen {topic} through focused explanation and examples.")
            lines.append("")
            if count >= 3:
                break

        if count == 0:
            lines.append("No valid YouTube links found for this topic.")
            lines.append("")

        sections.append("\n".join(lines))
    return "\n---\n\n".join(sections).strip()

async def agent_logic(*, prompts, subject_details, feedback: str):
    """Extract gaps with Strands, fetch videos deterministically from YouTube API."""
    load_dotenv()
    model = OllamaModel(
        host="http://localhost:11434",
        model_id="llama3.2:3b"
    )

    try:
        print("--- Strands YouTube Educational Agent ---")
        print("\nAnalyzing feedback and finding verified YouTube links...\n")

        topics = await _extract_learning_gaps(model, feedback, subject_details)
        result_text = _build_markdown_recommendations(topics)
        print(result_text)
        return result_text

    except Exception as e:
        error_msg = f"Execution Error: {e}"
        print(f"\n{error_msg}")
        return error_msg

def main():
    """The synchronous entry point."""
    try:
        prompts = load_prompts()
        subject_details = load_subject_details()

        print("--- Strands YouTube Educational Agent ---")
        feedback = input("Enter student feedback: ")

        asyncio.run(agent_logic(prompts=prompts, subject_details=subject_details, feedback=feedback))
    except KeyboardInterrupt:
        print("\nOperation cancelled by user.")

if __name__ == "__main__":
    main()
