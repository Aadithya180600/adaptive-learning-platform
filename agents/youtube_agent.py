"""
YouTube Agent - Searches, validates, and returns high-quality educational videos.
"""

from typing import List, Dict, Optional
from googleapiclient.discovery import build
from youtube_transcript_api import YouTubeTranscriptApi
import os
from dotenv import load_dotenv

from llm.litellm_wrapper import get_llm
from llm.prompts import VALIDATE_VIDEO_RELEVANCE

load_dotenv()


class YouTubeAgent:
    """
    Intelligent YouTube search agent with quality validation.
    """
    
    def __init__(self):
        """Initialize YouTube agent with API credentials."""
        self.api_key = os.getenv("YOUTUBE_API_KEY")
        if not self.api_key:
            raise ValueError("YOUTUBE_API_KEY not found in environment variables")
        
        self.youtube = build('youtube', 'v3', developerKey=self.api_key)
        self.llm = get_llm()
        self.max_results = int(os.getenv("MAX_YOUTUBE_RESULTS", "10"))
        self.validation_min_score = int(os.getenv("VALIDATION_MIN_SCORE", "40"))  # Lowered for videos without transcripts
        
        print(f"YouTube Agent initialized (max_results={self.max_results})")
    
    def search_videos(self, query: str, max_results: int = None) -> List[Dict]:
        """
        Search YouTube for relevant videos.
        
        Args:
            query: Search query
            max_results: Maximum number of results
            
        Returns:
            List of video metadata dictionaries
        """
        max_results = max_results or self.max_results
        
        print(f"Searching YouTube for: '{query}' (max_results={max_results})")
        
        try:
            request = self.youtube.search().list(
                q=query,
                part='snippet',
                type='video',
                maxResults=max_results,
                order='relevance',
                videoDuration='medium',  # 4-20 minutes (good for learning)
                relevanceLanguage='en'
            )
            response = request.execute()
            
            videos = []
            for item in response.get('items', []):
                video_id = item['id']['videoId']
                videos.append({
                    'video_id': video_id,
                    'title': item['snippet']['title'],
                    'description': item['snippet']['description'],
                    'channel': item['snippet']['channelTitle'],
                    'published_at': item['snippet']['publishedAt'],
                    'thumbnail': item['snippet']['thumbnails']['high']['url'],
                    'url': f"https://www.youtube.com/watch?v={video_id}"
                })
            
            print(f"Found {len(videos)} videos")
            return videos
        
        except Exception as e:
            print(f"YouTube search error: {e}")
            return []
    
    def get_video_stats(self, video_id: str) -> Optional[Dict]:
        """
        Get video statistics for quality validation.
        
        Args:
            video_id: YouTube video ID
            
        Returns:
            Dictionary with view count, likes, duration, etc.
        """
        try:
            request = self.youtube.videos().list(
                part='statistics,contentDetails',
                id=video_id
            )
            response = request.execute()
            
            if not response['items']:
                return None
            
            stats = response['items'][0]['statistics']
            duration = response['items'][0]['contentDetails']['duration']
            
            return {
                'views': int(stats.get('viewCount', 0)),
                'likes': int(stats.get('likeCount', 0)),
                'comments': int(stats.get('commentCount', 0)),
                'duration': duration,
                'engagement_ratio': int(stats.get('likeCount', 0)) / max(int(stats.get('viewCount', 1)), 1)
            }
        
        except Exception as e:
            print(f"Error fetching stats for {video_id}: {e}")
            return None
    
    def get_transcript_preview(self, video_id: str, max_chars: int = 1000) -> str:
        """
        Get transcript preview for content validation.
        
        Args:
            video_id: YouTube video ID
            max_chars: Maximum characters to return
            
        Returns:
            Transcript text preview
        """
        try:
            transcript = YouTubeTranscriptApi.get_transcript(video_id, languages=['en'])
            text = ' '.join([entry['text'] for entry in transcript])
            return text[:max_chars]
        except Exception:
            # Silently fail - many videos don't have transcripts
            return ""
    
    def validate_video_with_metadata(self, video: Dict, query: str) -> Dict:
        """
        Validate video using title, description, and channel (no transcript needed).
        
        Args:
            video: Video metadata dictionary
            query: Original search query
            
        Returns:
            Dictionary with validation score and reasoning
        """
        score = 0
        reasons = []
        
        # Title relevance (0-25 points)
        query_words = set(query.lower().split())
        title_words = set(video['title'].lower().split())
        
        common_words = query_words & title_words
        if len(common_words) >= 2:
            score += 25
            reasons.append("Title highly relevant")
        elif len(common_words) >= 1:
            score += 15
            reasons.append("Title somewhat relevant")
        
        # Description relevance (0-15 points)
        desc_lower = video['description'].lower()
        if any(word in desc_lower for word in query_words):
            score += 15
            reasons.append("Description matches query")
        
        # Channel credibility check (0-10 points)
        credible_channels = [
            'programming with mosh', 'freecodecamp', 'corey schafer', 
            'traversy media', 'tech with tim', 'cs dojo',
            'sentdex', 'real python', 'python engineer'
        ]
        if any(cred in video['channel'].lower() for cred in credible_channels):
            score += 10
            reasons.append("Reputable educational channel")
        
        return {
            'score': score,
            'reason': ' | '.join(reasons) if reasons else 'Metadata-based validation',
            'has_transcript': False
        }
    
    def validate_video(self, video: Dict, query: str) -> Dict:
        """
        Validate video quality and relevance using multiple signals.
        
        Args:
            video: Video metadata dictionary
            query: Original search query
            
        Returns:
            Dictionary with validation score and reasoning
        """
        video_id = video['video_id']
        
        # Get statistics
        stats = self.get_video_stats(video_id)
        if not stats:
            return {
                'score': 0,
                'reason': 'Could not fetch video statistics',
                'validated': False
            }
        
        # Engagement-based scoring (0-40 points)
        score = 0
        
        # Engagement ratio (likes/views)
        if stats['engagement_ratio'] > 0.03:  # 3%+ is excellent
            score += 30
        elif stats['engagement_ratio'] > 0.02:  # 2%+ is good
            score += 20
        elif stats['engagement_ratio'] > 0.01:  # 1%+ is okay
            score += 10
        
        # Popularity (0-20 points)
        if stats['views'] > 100000:
            score += 20
        elif stats['views'] > 10000:
            score += 15
        elif stats['views'] > 1000:
            score += 10
        
        # Has engagement (0-10 points)
        if stats['comments'] > 50:
            score += 10
        elif stats['comments'] > 10:
            score += 5
        
        # Metadata validation (0-30 points)
        metadata_validation = self.validate_video_with_metadata(video, query)
        score += metadata_validation['score']
        reason = metadata_validation['reason']
        
        # Try transcript validation (bonus points if available)
        transcript_preview = self.get_transcript_preview(video_id)
        
        if transcript_preview:
            # Bonus: Simple keyword check (0-10 bonus points)
            query_words = query.lower().split()
            if any(word in transcript_preview.lower() for word in query_words):
                score += 10
                reason += " | Transcript confirms relevance"
        
        return {
            'score': min(score, 100),  # Cap at 100
            'reason': reason,
            'stats': stats,
            'validated': score >= self.validation_min_score
        }
    
    def find_best_videos(self, query: str, top_k: int = 5) -> List[Dict]:
        """
        Search and return best validated videos.
        
        Args:
            query: Search query
            top_k: Number of top videos to return
            
        Returns:
            List of validated video dictionaries, sorted by score
        """
        # Search for more videos than needed (to filter)
        search_count = max(top_k * 2, 10)
        videos = self.search_videos(query, max_results=search_count)
        
        if not videos:
            return []
        
        print(f"Validating {len(videos)} videos...")
        
        # Validate each video
        validated_videos = []
        for i, video in enumerate(videos, 1):
            title_short = video['title'][:50] + '...' if len(video['title']) > 50 else video['title']
            print(f"  [{i}/{len(videos)}] Validating: {title_short}")
            validation = self.validate_video(video, query)
            
            if validation['validated']:
                video['validation_score'] = validation['score']
                video['validation_reason'] = validation['reason']
                video['stats'] = validation['stats']
                validated_videos.append(video)
        
        # Sort by validation score
        validated_videos.sort(key=lambda x: x['validation_score'], reverse=True)
        
        print(f"✓ {len(validated_videos)} videos passed validation (score >= {self.validation_min_score})")
        
        return validated_videos[:top_k]
    
    def format_video_result(self, video: Dict) -> str:
        """
        Format video for display.
        
        Args:
            video: Video dictionary
            
        Returns:
            Formatted string
        """
        return f"""
📺 {video['title']}
   Channel: {video['channel']}
   Score: {video['validation_score']}/100
   Views: {video['stats']['views']:,}
   👍 Engagement: {video['stats']['engagement_ratio']:.2%}
   🔗 {video['url']}
   ✓ {video['validation_reason']}
""".strip()


# Test function
if __name__ == "__main__":
    import sys
    
    # Check for API key
    if not os.getenv("YOUTUBE_API_KEY"):
        print("❌ YOUTUBE_API_KEY not found in .env file")
        print("Please add your YouTube API key to .env")
        sys.exit(1)
    
    if not os.getenv("OPENAI_API_KEY"):
        print("❌ OPENAI_API_KEY not found in .env file")
        print("Please add your OpenAI API key to .env")
        sys.exit(1)
    
    # Initialize agent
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
