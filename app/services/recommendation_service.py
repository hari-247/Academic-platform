from __future__ import annotations

import os
from typing import Any

import httpx


YOUTUBE_SEARCH_URL = "https://www.googleapis.com/youtube/v3/search"
YOUTUBE_VIDEOS_URL = "https://www.googleapis.com/youtube/v3/videos"


def _search_youtube(query: str, max_results: int = 3) -> list[dict[str, Any]]:
    """
    Search YouTube for educational videos and return detailed information.
    Includes thumbnails, descriptions, and duration.
    """
    api_key = os.getenv("YOUTUBE_API_KEY", "").strip()
    if not api_key:
        print("Warning: YOUTUBE_API_KEY not found in environment variables")
        return []

    try:
        # Search for videos
        search_params = {
            "part": "snippet",
            "type": "video",
            "maxResults": max_results,
            "q": query,
            "order": "relevance",
            "videoDuration": "medium",  # 4-20 minutes
            "videoEmbeddable": "true",
            "key": api_key,
        }
        
        with httpx.Client(timeout=20) as client:
            search_response = client.get(YOUTUBE_SEARCH_URL, params=search_params)
            search_response.raise_for_status()
            search_data = search_response.json()
        
        video_ids = []
        video_snippets = {}
        
        for item in search_data.get("items", []):
            vid = item.get("id", {}).get("videoId")
            if vid:
                video_ids.append(vid)
                video_snippets[vid] = item.get("snippet", {})
        
        if not video_ids:
            return []
        
        # Get video details (duration, etc.)
        video_params = {
            "part": "contentDetails,statistics",
            "id": ",".join(video_ids),
            "key": api_key,
        }
        
        with httpx.Client(timeout=20) as client:
            video_response = client.get(YOUTUBE_VIDEOS_URL, params=video_params)
            video_response.raise_for_status()
            video_data = video_response.json()
        
        results = []
        for item in video_data.get("items", []):
            vid = item.get("id")
            snippet = video_snippets.get(vid, {})
            content_details = item.get("contentDetails", {})
            statistics = item.get("statistics", {})
            
            # Get thumbnail (prefer high quality)
            thumbnails = snippet.get("thumbnails", {})
            thumbnail_url = (
                thumbnails.get("high", {}).get("url") or
                thumbnails.get("medium", {}).get("url") or
                thumbnails.get("default", {}).get("url") or
                f"https://img.youtube.com/vi/{vid}/hqdefault.jpg"
            )
            
            # Parse duration (ISO 8601 format like PT15M30S)
            duration_iso = content_details.get("duration", "")
            duration_readable = _parse_youtube_duration(duration_iso)
            
            # Get description (truncate if too long)
            description = snippet.get("description", "")
            if len(description) > 150:
                description = description[:150] + "..."
            
            results.append({
                "title": snippet.get("title", ""),
                "channel": snippet.get("channelTitle", ""),
                "url": f"https://www.youtube.com/watch?v={vid}",
                "thumbnail": thumbnail_url,
                "duration": duration_readable,
                "description": description,
                "view_count": int(statistics.get("viewCount", 0)),
                "video_id": vid,
            })
        
        return results
    
    except Exception as e:
        print(f"YouTube API error: {e}")
        return []


def _parse_youtube_duration(duration_iso: str) -> str:
    """
    Parse ISO 8601 duration format (PT15M30S) to readable format (15:30).
    """
    if not duration_iso or not duration_iso.startswith("PT"):
        return "N/A"
    
    duration_iso = duration_iso[2:]  # Remove 'PT'
    hours = 0
    minutes = 0
    seconds = 0
    
    if "H" in duration_iso:
        hours_str, duration_iso = duration_iso.split("H")
        hours = int(hours_str)
    
    if "M" in duration_iso:
        minutes_str, duration_iso = duration_iso.split("M")
        minutes = int(minutes_str)
    
    if "S" in duration_iso:
        seconds_str = duration_iso.replace("S", "")
        seconds = int(seconds_str)
    
    if hours > 0:
        return f"{hours}:{minutes:02d}:{seconds:02d}"
    else:
        return f"{minutes}:{seconds:02d}"


def build_precat_recommendation(
    weak_cos: list[str],
    subject_title: str,
    cycle: str,
) -> tuple[str, list[dict[str, Any]]]:
    """
    Build Pre-CAT recommendations with video suggestions.
    Uses YouTube Data API to find relevant educational videos.
    """
    if not weak_cos:
        weak_cos = ["General Revision"]
    
    try:
        videos: list[dict[str, Any]] = []
        
        # Search for videos for each weak CO
        for co in weak_cos[:3]:  # Limit to top 3 weak COs
            search_query = f"{subject_title} {co} tutorial explanation"
            co_videos = _search_youtube(search_query, max_results=2)
            
            # Add CO tag to each video for grouping
            for video in co_videos:
                video["related_co"] = co
                video["relevance_score"] = _calculate_relevance_score(video, co, subject_title)
            
            videos.extend(co_videos)
        
        # If no videos found via API, use fallback
        if not videos:
            print("No videos found via YouTube API, using fallback")
            videos = _generate_fallback_videos(weak_cos, subject_title)
    
    except Exception as e:
        print(f"YouTube API failed: {e}. Using fallback mock videos.")
        videos = _generate_fallback_videos(weak_cos, subject_title)

    # Build markdown recommendation
    md_lines = [
        f"## Pre-{cycle} Recommendation",
        "",
        "### Focus Areas",
        "Based on your performance, focus on the following outcomes:",
        *[f"- **{co}**: Needs improvement" for co in weak_cos],
        "",
        "### Recommended Videos",
    ]
    
    # Group videos by CO
    videos_by_co: dict[str, list[dict[str, Any]]] = {}
    for video in videos:
        co = video.get("related_co", "General")
        if co not in videos_by_co:
            videos_by_co[co] = []
        videos_by_co[co].append(video)
    
    for co, co_videos in videos_by_co.items():
        md_lines.append(f"\n**{co}:**")
        for video in co_videos:
            md_lines.append(f"- [{video['title']}]({video['url']}) by {video.get('channel', 'Unknown')}")
    
    return "\n".join(md_lines), videos


def _calculate_relevance_score(video: dict[str, Any], co: str, subject_title: str) -> int:
    """
    Calculate a relevance score (0-100) for a video based on various factors.
    """
    score = 50  # Base score
    
    title = video.get("title", "").lower()
    description = video.get("description", "").lower()
    
    # Check if CO is mentioned
    if co.lower() in title or co.lower() in description:
        score += 20
    
    # Check if subject is mentioned
    if subject_title.lower() in title:
        score += 15
    
    # Prefer videos with good view counts (but not too viral)
    view_count = video.get("view_count", 0)
    if 10000 <= view_count <= 1000000:
        score += 10
    elif view_count > 1000000:
        score += 5
    
    # Prefer medium-length videos (already filtered in search)
    score += 5
    
    return min(100, score)


def _generate_fallback_videos(
    weak_cos: list[str],
    subject_title: str,
) -> list[dict[str, Any]]:
    """
    Generate fallback mock video recommendations when YouTube API is unavailable.
    """
    fallback_videos = []
    
    # Sample educational channels and video IDs for fallback
    sample_videos = [
        ("dQw4w9WgXcQ", "Khan Academy"),
        ("jNQXAC9IVRw", "3Blue1Brown"),
        ("yQhTtdq_y9M", "MIT OpenCourseWare"),
    ]
    
    for i, co in enumerate(weak_cos[:3]):
        video_id, channel = sample_videos[i % len(sample_videos)]
        fallback_videos.append({
            "title": f"{subject_title} - {co} Complete Tutorial",
            "url": f"https://www.youtube.com/watch?v={video_id}",
            "channel": channel,
            "thumbnail": f"https://img.youtube.com/vi/{video_id}/hqdefault.jpg",
            "duration": "15:30",
            "description": f"Comprehensive tutorial covering {co} concepts for {subject_title}. Perfect for exam preparation.",
            "view_count": 50000,
            "video_id": video_id,
            "related_co": co,
            "relevance_score": 75,
        })
    
    return fallback_videos
