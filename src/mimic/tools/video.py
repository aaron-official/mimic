"""Video Analysis Tool

Downloads and analyzes YouTube videos using Gemini.
"""

import concurrent.futures
import os
import time
from typing import Optional

import yt_dlp
from google import genai
from google.genai import types
from langchain_core.tools import tool


def download_youtube_video(url: str, output_path: str = "/tmp/video.mp4") -> str:
    """Download a YouTube video to local storage.
    
    Args:
        url: YouTube video URL
        output_path: Path to save the downloaded video
        
    Returns:
        Path to the downloaded video file
        
    Raises:
        ValueError: If download fails or file is empty
    """
    import tempfile
    import platform
    
    # Use proper temp directory for Windows
    if platform.system() == "Windows":
        temp_dir = tempfile.gettempdir()
        output_path = os.path.join(temp_dir, "phoenix_video.mp4")
    
    # Remove existing file to avoid confusion
    if os.path.exists(output_path):
        os.remove(output_path)
    
    # Use Android client to bypass SABR streaming issues
    # See: https://github.com/yt-dlp/yt-dlp/issues/12482
    ydl_opts = {
        'format': 'bestvideo[ext=mp4]+bestaudio[ext=m4a]/best[ext=mp4]/best',
        'outtmpl': output_path,
        'quiet': False,
        'no_warnings': False,
        'ignoreerrors': False,
        'overwrites': True,
        'socket_timeout': 30,
        'retries': 5,
        'fragment_retries': 10,
        # Force Android client to avoid SABR streaming
        'extractor_args': {
            'youtube': {
                'player_client': ['android', 'web'],
                'player_skip': ['webpage', 'configs'],
            }
        },
        # Merge to mp4
        'merge_output_format': 'mp4',
        # Skip live streams
        'match_filter': yt_dlp.utils.match_filter_func('!is_live'),
    }
    
    # Fix Windows encoding issues with yt-dlp output
    # Windows uses cp1252 by default which can't handle UTF-8 from yt-dlp
    if platform.system() == "Windows":
        os.environ['PYTHONIOENCODING'] = 'utf-8'
    
    print(f"📥 Downloading video from {url}...")
    print(f"📁 Output path: {output_path}")
    
    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=True)
            if info is None:
                raise ValueError("Could not extract video info - video may be private or unavailable")
            
            # yt-dlp might add extension, find the actual file
            actual_path = output_path
            if not os.path.exists(output_path):
                # Check common variations
                for ext in ['.mp4', '.webm', '.mkv']:
                    test_path = output_path.replace('.mp4', ext)
                    if os.path.exists(test_path):
                        actual_path = test_path
                        break
                        
    except Exception as e:
        raise ValueError(f"Download failed: {e}")
    
    # Validate the download
    if not os.path.exists(actual_path):
        raise ValueError(f"Download completed but file not found at {actual_path}")
    
    file_size = os.path.getsize(actual_path)
    if file_size == 0:
        os.remove(actual_path)
        raise ValueError("Downloaded file is empty - video may be age-restricted or region-locked")
    
    print(f"✅ Downloaded {file_size / (1024*1024):.1f} MB to {actual_path}")
    return actual_path


def _generate_with_timeout(client, model: str, contents, timeout: int = 300):
    """Generate content with timeout protection.
    
    Args:
        client: Gemini client instance
        model: Model name to use
        contents: Content to send to the model
        timeout: Maximum time to wait in seconds (default: 5 minutes)
    
    Returns:
        Generation response from Gemini
        
    Raises:
        ValueError: If the API call times out
    """
    with concurrent.futures.ThreadPoolExecutor() as executor:
        future = executor.submit(
            client.models.generate_content,
            model=model,
            contents=contents
        )
        try:
            return future.result(timeout=timeout)
        except concurrent.futures.TimeoutError:
            raise ValueError(f"Gemini API timed out after {timeout}s - video may be too long")


def upload_to_gemini(filepath: str, api_key: str) -> str:
    """Upload a video file to Gemini for processing.
    
    Args:
        filepath: Path to the video file
        api_key: Google API key
        
    Returns:
        Gemini file URI for the uploaded video
    """
    client = genai.Client(api_key=api_key)
    print(f"📤 Uploading {filepath} to Gemini...")
    
    video_file = client.files.upload(file=filepath)
    
    # Wait for processing
    while video_file.state.name == "PROCESSING":
        time.sleep(2)
        video_file = client.files.get(name=video_file.name)
    
    if video_file.state.name == "FAILED":
        raise ValueError("Video processing failed.")
    
    return video_file.uri


@tool
def analyze_youtube_video(
    video_url: str,
    specific_focus: str = "technical architecture"
) -> str:
    """Downloads YouTube video, uploads to Gemini, and returns analysis.
    
    Args:
        video_url: The YouTube video URL to analyze
        specific_focus: What aspect to focus on (e.g., "technical architecture", 
                       "data models", "API endpoints", "frontend components")
    
    Returns:
        Detailed markdown analysis of the video content
    """
    api_key = os.environ.get("GOOGLE_API_KEY")
    if not api_key:
        return "❌ Error: GOOGLE_API_KEY missing."
    
    local_path = None
    
    try:
        # Download - returns the actual path used
        local_path = download_youtube_video(video_url)
        
        # Upload to Gemini
        gemini_uri = upload_to_gemini(local_path, api_key)
        
        # Analyze
        client = genai.Client(api_key=api_key)
        prompt = f"""Analyze this video for: {specific_focus}. 
        
Output detailed markdown with the following sections:
- # Core Functionality
- # Tech Stack (with versions if visible)
- # Data Model
- # API Endpoints
- # Environment Variables mentioned
- # Security Concerns (tag as [SECURITY_RISK] if any)
- # Timestamps Reference (cite key moments)
- # Frontend Requirements (if UI is shown)
"""
        
        response = _generate_with_timeout(
            client,
            'gemini-3-pro-preview',
            [types.Content(role="user", parts=[
                types.Part.from_uri(file_uri=gemini_uri, mime_type="video/mp4"),
                types.Part.from_text(text=prompt)
            ])],
            timeout=300  # 5 minute timeout for video analysis
        )
        
        # Cleanup
        if local_path and os.path.exists(local_path):
            os.remove(local_path)
        
        return response.text
        
    except Exception as e:
        return f"❌ Error analyzing video: {e}"
