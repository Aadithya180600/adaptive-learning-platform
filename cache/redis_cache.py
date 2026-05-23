"""
Redis-based semantic cache for learning queries.
Caches query-response pairs with semantic similarity search.
"""

import redis
import hashlib
import json
import os
from typing import Optional, Dict, Any
from datetime import datetime
from dotenv import load_dotenv

from utils.embeddings import get_embedder

load_dotenv()


class SemanticCache:
    """
    Semantic cache using Redis for storing and retrieving learning resources.
    Uses embeddings for semantic similarity matching.
    """
    
    def __init__(self):
        """Initialize Redis connection and embedder."""
        self.redis_host = os.getenv("REDIS_HOST", "localhost")
        self.redis_port = int(os.getenv("REDIS_PORT", "6379"))
        self.redis_db = int(os.getenv("REDIS_DB", "0"))
        self.cache_ttl = int(os.getenv("CACHE_TTL", "3600"))  # 1 hour default
        self.similarity_threshold = float(os.getenv("SEMANTIC_CACHE_THRESHOLD", "0.85"))
        
        # Initialize Redis client
        try:
            self.redis_client = redis.Redis(
                host=self.redis_host,
                port=self.redis_port,
                db=self.redis_db,
                decode_responses=True
            )
            # Test connection
            self.redis_client.ping()
            print(f"✓ Redis cache connected ({self.redis_host}:{self.redis_port})")
        except redis.ConnectionError:
            print(f"⚠️  Redis not available - caching disabled")
            self.redis_client = None
        
        # Initialize embedder for semantic similarity
        self.embedder = get_embedder()
    
    def _generate_query_hash(self, query: str) -> str:
        """Generate hash for exact query matching."""
        return hashlib.sha256(query.lower().strip().encode()).hexdigest()[:16]
    
    def _get_embedding_key(self, query_hash: str) -> str:
        """Get Redis key for query embedding."""
        return f"embedding:{query_hash}"
    
    def _get_cache_key(self, query_hash: str) -> str:
        """Get Redis key for cached response."""
        return f"cache:{query_hash}"
    
    def _get_all_query_hashes(self) -> list:
        """Get all cached query hashes."""
        if not self.redis_client:
            return []
        
        try:
            # Get all cache keys
            cache_keys = self.redis_client.keys("cache:*")
            # Extract hashes
            return [key.replace("cache:", "") for key in cache_keys]
        except Exception as e:
            print(f"Error getting query hashes: {e}")
            return []
    
    def get(self, query: str) -> Optional[Dict[str, Any]]:
        """
        Get cached response for a query using semantic similarity.
        
        Args:
            query: User's learning query
            
        Returns:
            Cached response dict or None if not found
        """
        if not self.redis_client:
            return None
        
        try:
            # First try exact match
            query_hash = self._generate_query_hash(query)
            cache_key = self._get_cache_key(query_hash)
            
            cached_data = self.redis_client.get(cache_key)
            if cached_data:
                print(f"✓ Cache HIT (exact match): {query[:50]}...")
                data = json.loads(cached_data)
                
                # Update access stats
                self.redis_client.hincrby(f"stats:{query_hash}", "access_count", 1)
                self.redis_client.hset(f"stats:{query_hash}", "last_accessed", datetime.now().isoformat())
                
                return data
            
            # If no exact match, try semantic similarity
            query_embedding = self.embedder.embed_query(query)
            
            # Get all cached query hashes
            all_hashes = self._get_all_query_hashes()
            
            if not all_hashes:
                return None
            
            # Find most similar cached query
            best_similarity = 0
            best_hash = None
            
            for cached_hash in all_hashes[:50]:  # Limit to 50 most recent for performance
                embedding_key = self._get_embedding_key(cached_hash)
                cached_embedding_str = self.redis_client.get(embedding_key)
                
                if not cached_embedding_str:
                    continue
                
                # Parse cached embedding
                cached_embedding = json.loads(cached_embedding_str)
                
                # Calculate similarity
                similarity = self.embedder.cosine_similarity(query_embedding, cached_embedding)
                
                if similarity > best_similarity:
                    best_similarity = similarity
                    best_hash = cached_hash
            
            # If similarity above threshold, return cached result
            if best_similarity >= self.similarity_threshold and best_hash:
                cache_key = self._get_cache_key(best_hash)
                cached_data = self.redis_client.get(cache_key)
                
                if cached_data:
                    print(f"✓ Cache HIT (semantic match, similarity={best_similarity:.3f}): {query[:50]}...")
                    data = json.loads(cached_data)
                    
                    # Update access stats
                    self.redis_client.hincrby(f"stats:{best_hash}", "access_count", 1)
                    self.redis_client.hset(f"stats:{best_hash}", "last_accessed", datetime.now().isoformat())
                    
                    return data
            
            print(f"✗ Cache MISS: {query[:50]}...")
            return None
        
        except Exception as e:
            print(f"Cache get error: {e}")
            return None
    
    def set(self, query: str, response_data: Dict[str, Any]) -> bool:
        """
        Cache a query-response pair.
        
        Args:
            query: User's learning query
            response_data: Response data to cache
            
        Returns:
            True if cached successfully, False otherwise
        """
        if not self.redis_client:
            return False
        
        try:
            query_hash = self._generate_query_hash(query)
            
            # Store response
            cache_key = self._get_cache_key(query_hash)
            self.redis_client.setex(
                cache_key,
                self.cache_ttl,
                json.dumps(response_data)
            )
            
            # Store query embedding for semantic search
            query_embedding = self.embedder.embed_query(query)
            embedding_key = self._get_embedding_key(query_hash)
            self.redis_client.setex(
                embedding_key,
                self.cache_ttl,
                json.dumps(query_embedding.tolist())
            )
            
            # Store metadata
            self.redis_client.hset(f"stats:{query_hash}", "query", query)
            self.redis_client.hset(f"stats:{query_hash}", "created_at", datetime.now().isoformat())
            self.redis_client.hset(f"stats:{query_hash}", "access_count", 0)
            self.redis_client.expire(f"stats:{query_hash}", self.cache_ttl)
            
            print(f"✓ Cached: {query[:50]}... (TTL: {self.cache_ttl}s)")
            return True
        
        except Exception as e:
            print(f"Cache set error: {e}")
            return False
    
    def get_stats(self) -> Dict[str, Any]:
        """Get cache statistics."""
        if not self.redis_client:
            return {"status": "disabled"}
        
        try:
            cache_keys = self.redis_client.keys("cache:*")
            total_cached = len(cache_keys)
            
            # Get total access count
            total_accesses = 0
            stats_keys = self.redis_client.keys("stats:*")
            
            for stats_key in stats_keys[:100]:  # Limit for performance
                access_count = self.redis_client.hget(stats_key, "access_count")
                if access_count:
                    total_accesses += int(access_count)
            
            return {
                "status": "enabled",
                "total_cached_queries": total_cached,
                "total_cache_hits": total_accesses,
                "cache_ttl": self.cache_ttl,
                "similarity_threshold": self.similarity_threshold
            }
        except Exception as e:
            return {"status": "error", "error": str(e)}
    
    def clear(self) -> bool:
        """Clear all cached data."""
        if not self.redis_client:
            return False
        
        try:
            # Delete all cache-related keys
            cache_keys = self.redis_client.keys("cache:*")
            embedding_keys = self.redis_client.keys("embedding:*")
            stats_keys = self.redis_client.keys("stats:*")
            
            all_keys = cache_keys + embedding_keys + stats_keys
            
            if all_keys:
                self.redis_client.delete(*all_keys)
                print(f"✓ Cleared {len(all_keys)} cache entries")
            
            return True
        except Exception as e:
            print(f"Cache clear error: {e}")
            return False


# Global instance
_cache = None

def get_cache() -> SemanticCache:
    """Get or create global cache instance."""
    global _cache
    if _cache is None:
        _cache = SemanticCache()
    return _cache


# Test function
if __name__ == "__main__":
    import sys
    
    # Initialize cache
    cache = get_cache()
    
    if not cache.redis_client:
        print("❌ Redis not available. Start Redis first:")
        print("   docker-compose up -d redis")
        sys.exit(1)
    
    # Test caching
    print("\n" + "=" * 80)
    print("TESTING SEMANTIC CACHE")
    print("=" * 80)
    
    # Test data
    test_query = "I want to learn Python for beginners"
    test_response = {
        "intent": {"topic": "Python", "level": "beginner"},
        "videos": ["video1", "video2"],
        "articles": ["article1", "article2"]
    }
    
    # Test set
    print(f"\n1. Caching query: '{test_query}'")
    cache.set(test_query, test_response)
    
    # Test exact match
    print(f"\n2. Testing exact match...")
    result = cache.get(test_query)
    print(f"   Result: {result is not None}")
    
    # Test semantic match
    print(f"\n3. Testing semantic match...")
    similar_query = "teach me Python basics"
    result = cache.get(similar_query)
    print(f"   Result: {result is not None}")
    
    # Test stats
    print(f"\n4. Cache stats:")
    stats = cache.get_stats()
    for key, value in stats.items():
        print(f"   {key}: {value}")
    
    print("\n" + "=" * 80 + "\n")
