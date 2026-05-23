"""
FastAPI backend for the Adaptive Learning Platform.
"""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from typing import List, Dict, Optional
import os
from dotenv import load_dotenv

from agents.orchestrator import LearningOrchestrator

load_dotenv()

# Initialize FastAPI app
app = FastAPI(
    title="Adaptive Learning Platform API",
    description="AI-powered personalized learning assistant that recommends educational resources",
    version="0.2.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify exact origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize orchestrator (singleton)
orchestrator = None


def get_orchestrator() -> LearningOrchestrator:
    """Get or create orchestrator instance."""
    global orchestrator
    if orchestrator is None:
        orchestrator = LearningOrchestrator()
    return orchestrator


# ============================================================================
# REQUEST/RESPONSE MODELS
# ============================================================================

class LearnRequest(BaseModel):
    """Request model for learning query."""
    query: str = Field(..., description="Learning query from user", example="I want to learn Python quickly")
    user_id: Optional[str] = Field(None, description="Optional user ID for tracking")


class IntentInfo(BaseModel):
    """Intent classification information."""
    topic: str
    time_available: str
    learning_style: str
    user_level: str


class VideoResource(BaseModel):
    """YouTube video resource."""
    title: str
    channel: str
    url: str
    quality_score: int
    views: int
    engagement_ratio: float


class ArticleResource(BaseModel):
    """Web article/documentation resource."""
    title: str
    url: str
    source: str
    type: str
    quality_score: int
    description: Optional[str] = None


class CurriculumMilestone(BaseModel):
    """Learning curriculum milestone."""
    milestone_number: int
    title: str
    description: str
    estimated_hours: int
    subtopics: List[Dict]


class Curriculum(BaseModel):
    """Complete learning curriculum."""
    title: str
    total_estimated_hours: int
    milestones: List[CurriculumMilestone]


class LearnResponse(BaseModel):
    """Response model for learning query."""
    success: bool
    intent: IntentInfo
    youtube_videos: List[VideoResource]
    articles: List[ArticleResource]
    curriculum: Optional[Curriculum] = None
    recommendation_strategy: str
    message: str


class HealthResponse(BaseModel):
    """Health check response."""
    status: str
    version: str
    agents_loaded: List[str]


class ErrorResponse(BaseModel):
    """Error response model."""
    error: str
    detail: Optional[str] = None


# ============================================================================
# API ENDPOINTS
# ============================================================================

@app.get("/", tags=["Root"])
async def root():
    """Root endpoint with API information."""
    return {
        "message": "Adaptive Learning Platform API",
        "version": "0.2.0",
        "docs": "/docs",
        "health": "/health",
        "features": [
            "Intent Classification",
            "YouTube Video Recommendations",
            "Article & Documentation Recommendations",
            "Structured Curriculum Generation",
            "Multi-agent Orchestration"
        ]
    }


@app.get("/health", response_model=HealthResponse, tags=["Health"])
async def health_check():
    """
    Health check endpoint.
    
    Returns system status and loaded agents.
    """
    try:
        orch = get_orchestrator()
        
        agents_loaded = []
        if orch.intent_classifier:
            agents_loaded.append("intent_classifier")
        if orch.youtube_agent:
            agents_loaded.append("youtube_agent")
        if orch.resource_agent:
            agents_loaded.append("resource_agent")
        if orch.curriculum_agent:
            agents_loaded.append("curriculum_agent")
        
        return {
            "status": "healthy",
            "version": "0.2.0",
            "agents_loaded": agents_loaded
        }
    except Exception as e:
        raise HTTPException(status_code=503, detail=f"Service unhealthy: {str(e)}")


@app.post("/api/learn", response_model=LearnResponse, tags=["Learning"])
async def learn(request: LearnRequest):
    """
    Process a learning query and return personalized resources.
    
    This endpoint:
    1. Classifies the user's intent (topic, time, style, level)
    2. Routes to appropriate agents (YouTube, resources, curriculum)
    3. Returns curated learning materials
    
    Example queries:
    - "I want to learn Python quickly"
    - "Teach me React, I have 2 weeks"
    - "Structured course on machine learning for beginners"
    """
    try:
        # Get orchestrator
        orch = get_orchestrator()
        
        # Process query through orchestrator
        print(f"\n[API] Processing query: {request.query}")
        
        # Run the full workflow
        initial_state = {
            'query': request.query,
            'intent': {},
            'activated_agents': {},
            'youtube_results': [],
            'resource_results': [],
            'curriculum_data': {},
            'final_response': '',
            'error': ''
        }
        
        final_state = orch.graph.invoke(initial_state)
        
        # Check for errors
        if final_state.get('error'):
            raise HTTPException(status_code=500, detail=final_state['error'])
        
        # Extract intent
        intent = final_state['intent']
        intent_info = IntentInfo(
            topic=intent['topic'],
            time_available=intent['time_available'],
            learning_style=intent['learning_style'],
            user_level=intent['user_level']
        )
        
        # Extract YouTube videos
        youtube_videos = []
        for video in final_state.get('youtube_results', []):
            youtube_videos.append(VideoResource(
                title=video['title'],
                channel=video['channel'],
                url=video['url'],
                quality_score=video['validation_score'],
                views=video['stats']['views'],
                engagement_ratio=video['stats']['engagement_ratio']
            ))
        
        # Extract articles/resources
        articles = []
        for resource in final_state.get('resource_results', []):
            articles.append(ArticleResource(
                title=resource['title'],
                url=resource['url'],
                source=resource['source'],
                type=resource['type'],
                quality_score=resource['validation_score'],
                description=resource.get('description', '')
            ))
        
        # Extract curriculum
        curriculum = None
        curriculum_data = final_state.get('curriculum_data', {})
        if curriculum_data and curriculum_data.get('milestones'):
            milestones = []
            for m in curriculum_data['milestones']:
                milestones.append(CurriculumMilestone(
                    milestone_number=m['milestone_number'],
                    title=m['title'],
                    description=m['description'],
                    estimated_hours=m['estimated_hours'],
                    subtopics=m.get('subtopics', [])
                ))
            
            curriculum = Curriculum(
                title=curriculum_data['title'],
                total_estimated_hours=curriculum_data['total_estimated_hours'],
                milestones=milestones
            )
        
        # Get recommendation strategy
        recommendation_strategy = orch.intent_classifier.get_recommendation_strategy(intent)
        
        # Build response
        total_resources = len(youtube_videos) + len(articles)
        message = f"Found {total_resources} curated resources for learning {intent['topic']}"
        
        if curriculum:
            message += f" with a {curriculum.total_estimated_hours}-hour learning path"
        
        return LearnResponse(
            success=True,
            intent=intent_info,
            youtube_videos=youtube_videos,
            articles=articles,
            curriculum=curriculum,
            recommendation_strategy=recommendation_strategy,
            message=message
        )
    
    except HTTPException:
        raise
    except Exception as e:
        print(f"[API] Error: {e}")
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/topics", tags=["Learning"])
async def get_popular_topics():
    """
    Get list of popular learning topics.
    
    Returns commonly requested topics for quick access.
    """
    topics = [
        {"name": "Python", "category": "Programming Languages"},
        {"name": "JavaScript", "category": "Programming Languages"},
        {"name": "React", "category": "Frontend Frameworks"},
        {"name": "Machine Learning", "category": "AI/ML"},
        {"name": "Docker", "category": "DevOps"},
        {"name": "SQL", "category": "Databases"},
        {"name": "Django", "category": "Backend Frameworks"},
        {"name": "Data Science", "category": "AI/ML"},
        {"name": "AWS", "category": "Cloud"},
        {"name": "Git", "category": "Tools"}
    ]
    
    return {"topics": topics}


@app.get("/api/stats", tags=["Admin"])
async def get_stats():
    """
    Get platform statistics.
    
    Returns usage stats (placeholder for now).
    """
    return {
        "total_queries": 0,
        "total_videos_served": 0,
        "total_articles_served": 0,
        "active_users": 0,
        "note": "Stats tracking coming soon - requires database setup"
    }


# ============================================================================
# STARTUP/SHUTDOWN
# ============================================================================

@app.on_event("startup")
async def startup_event():
    """Initialize services on startup."""
    print("\n" + "=" * 80)
    print("🚀 Starting Adaptive Learning Platform API v0.2.0")
    print("=" * 80)
    
    # Check for required API keys
    required_keys = ["OPENAI_API_KEY", "YOUTUBE_API_KEY"]
    missing_keys = [key for key in required_keys if not os.getenv(key)]
    
    if missing_keys:
        print(f"⚠️  Warning: Missing API keys: {', '.join(missing_keys)}")
        print("   Some features may not work correctly.")
    else:
        print("✅ All required API keys found")
    
    # Initialize orchestrator
    try:
        get_orchestrator()
        print("✅ Orchestrator initialized with all agents")
    except Exception as e:
        print(f"❌ Failed to initialize orchestrator: {e}")
    
    print("=" * 80)
    print("📚 API Documentation: http://localhost:8000/docs")
    print("🏥 Health check: http://localhost:8000/health")
    print("=" * 80 + "\n")


@app.on_event("shutdown")
async def shutdown_event():
    """Cleanup on shutdown."""
    print("\n👋 Shutting down Adaptive Learning Platform API")


# ============================================================================
# ERROR HANDLERS
# ============================================================================

@app.exception_handler(404)
async def not_found_handler(request, exc):
    """Handle 404 errors."""
    return {
        "error": "Not Found",
        "detail": f"The endpoint {request.url.path} does not exist",
        "docs": "/docs"
    }


@app.exception_handler(500)
async def internal_error_handler(request, exc):
    """Handle 500 errors."""
    return {
        "error": "Internal Server Error",
        "detail": "An unexpected error occurred. Please try again later."
    }


# ============================================================================
# MAIN (for direct execution)
# ============================================================================

if __name__ == "__main__":
    import uvicorn
    
    port = int(os.getenv("API_PORT", "8000"))
    host = os.getenv("API_HOST", "0.0.0.0")
    
    uvicorn.run(
        "main:app",
        host=host,
        port=port,
        reload=True,  # Auto-reload on code changes
        log_level="info"
    )
