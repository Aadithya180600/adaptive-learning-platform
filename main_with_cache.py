"""
FastAPI backend with Redis caching enabled.
"""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from typing import Dict, Optional
import os
from dotenv import load_dotenv

from agents.orchestrator import LearningOrchestrator
from cache.redis_cache import get_cache

load_dotenv()

app = FastAPI(
    title="Adaptive Learning Platform API (Cached)",
    description="AI-powered learning assistant with semantic caching",
    version="0.3.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

orchestrator = None


def get_orchestrator() -> LearningOrchestrator:
    """Get or create orchestrator instance."""
    global orchestrator
    if orchestrator is None:
        orchestrator = LearningOrchestrator()
    return orchestrator


@app.get("/")
async def root():
    """Root endpoint."""
    return {
        "message": "Adaptive Learning Platform API (with caching!)",
        "version": "0.3.0",
        "docs": "/docs",
        "cache_stats": "/api/cache/stats"
    }


@app.get("/health")
async def health():
    """Health check."""
    cache = get_cache()
    return {
        "status": "healthy",
        "cache_enabled": cache.redis_client is not None
    }


@app.post("/api/learn")
async def learn(request: Dict):
    """
    Process learning query with caching.
    
    Request body:
    {
        "query": "I want to learn Python"
    }
    """
    try:
        query = request.get("query")
        if not query:
            raise HTTPException(status_code=400, detail="Query is required")
        
        # Try cache first
        cache = get_cache()
        cached_response = cache.get(query)
        
        if cached_response:
            print(f"[API] ⚡ Cache HIT - returning cached response")
            return cached_response
        
        # Cache miss - process with orchestrator
        print(f"[API] ❌ Cache MISS - processing query: {query}")
        orch = get_orchestrator()
        
        initial_state = {
            'query': query,
            'intent': {},
            'activated_agents': {},
            'youtube_results': [],
            'resource_results': [],
            'curriculum_data': {},
            'final_response': '',
            'error': ''
        }
        
        final_state = orch.graph.invoke(initial_state)
        
        if final_state.get('error'):
            raise HTTPException(status_code=500, detail=final_state['error'])
        
        # Build response
        intent = final_state['intent']
        
        response = {
            "success": True,
            "intent": intent,
            "youtube_videos": final_state.get('youtube_results', []),
            "articles": final_state.get('resource_results', []),
            "curriculum": final_state.get('curriculum_data'),
            "recommendation_strategy": orch.intent_classifier.get_recommendation_strategy(intent),
            "message": f"Found resources for learning {intent['topic']}"
        }
        
        # Cache the response
        cache.set(query, response)
        print(f"[API] 💾 Cached response for future requests")
        
        return response
        
    except HTTPException:
        raise
    except Exception as e:
        print(f"[API] Error: {e}")
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/cache/stats")
async def cache_stats():
    """Get cache statistics."""
    cache = get_cache()
    stats = cache.get_stats()
    return stats


@app.post("/api/cache/clear")
async def clear_cache():
    """Clear all cached data."""
    cache = get_cache()
    success = cache.clear()
    return {
        "success": success,
        "message": "Cache cleared successfully" if success else "Failed to clear cache"
    }


if __name__ == "__main__":
    import uvicorn
    
    port = int(os.getenv("API_PORT", "8000"))
    host = os.getenv("API_HOST", "0.0.0.0")
    
    print("\n" + "=" * 80)
    print("🚀 Starting Cached API Server")
    print("=" * 80)
    print(f"📍 Server: http://{host}:{port}")
    print(f"📚 Docs: http://localhost:{port}/docs")
    print(f"📊 Cache Stats: http://localhost:{port}/api/cache/stats")
    print("=" * 80 + "\n")
    
    uvicorn.run(
        "main_with_cache:app",
        host=host,
        port=port,
        reload=True,
        log_level="info"
    )
