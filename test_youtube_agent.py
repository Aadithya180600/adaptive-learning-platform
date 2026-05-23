#!/usr/bin/env python3
"""
Test script for YouTube Agent.
Properly sets up Python path before importing modules.
"""

import sys
import os

# Add project root to Python path
project_root = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, project_root)

# Now we can import our modules
from agents.youtube_agent import YouTubeAgent


def main():
    """Test the YouTube Agent."""
    
    # Check for API keys
    if not os.getenv("YOUTUBE_API_KEY"):
        print("❌ YOUTUBE_API_KEY not found in .env file")
        print("Please add your YouTube API key to .env")
        sys.exit(1)
    
    if not os.getenv("OPENAI_API_KEY"):
        print("❌ OPENAI_API_KEY not found in .env file")
        print("Please add your OpenAI API key to .env")
        sys.exit(1)
    
    # Initialize agent
    print("Initializing YouTube Agent...")
    agent = YouTubeAgent()
    
    # Test search
    query = "learn Python for beginners"
    print(f"\n🔍 Searching for: '{query}'\n")
    print("=" * 80)
    
    results = agent.find_best_videos(query, top_k=3)
    
    print("\n" + "=" * 80)
    print(f"\n✅ TOP {len(results)} RECOMMENDED VIDEOS:\n")
    
    for i, video in enumerate(results, 1):
        print(f"{i}.")
        print(agent.format_video_result(video))
        print()


if __name__ == "__main__":
    main()
