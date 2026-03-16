#!/usr/bin/env python3
"""Extract YouTube video transcripts"""
import sys

try:
    from youtube_transcript_api import YouTubeTranscriptApi
except ImportError:
    print("Installing youtube-transcript-api...", file=sys.stderr)
    import subprocess
    # Try to install in user space
    subprocess.check_call([sys.executable, "-m", "pip", "install", "--user", "youtube-transcript-api"])
    from youtube_transcript_api import YouTubeTranscriptApi

def get_video_id(url):
    """Extract video ID from YouTube URL"""
    if 'watch?v=' in url:
        return url.split('watch?v=')[1].split('&')[0]
    elif 'youtu.be/' in url:
        return url.split('youtu.be/')[1].split('?')[0]
    return None

def get_transcript(video_id):
    """Get transcript for a video"""
    try:
        api = YouTubeTranscriptApi()
        # Try to get English transcript first
        transcript = api.fetch(video_id, languages=['en'])
        # The transcript is a FetchedTranscript object with a 'text' property or items
        full_text = ' '.join([item.text for item in transcript])
        return full_text
    except Exception:
        try:
            # If English fails, try any available language
            api = YouTubeTranscriptApi()
            transcript = api.fetch(video_id)
            full_text = ' '.join([item.text for item in transcript])
            return full_text
        except Exception as e2:
            return f"Error: {str(e2)}"

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python3 get_youtube_transcript.py <youtube_url>")
        sys.exit(1)

    url = sys.argv[1]
    video_id = get_video_id(url)

    if not video_id:
        print(f"Error: Could not extract video ID from {url}")
        sys.exit(1)

    transcript = get_transcript(video_id)
    print(transcript)
