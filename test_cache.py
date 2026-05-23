#!/usr/bin/env python3
"""
Test script for Redis semantic cache.
"""

import sys
import os

# Add project root to Python path
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, project_root)

from cache.redis_cache import get_cache


def main():
    """Test the semantic cache."""
    
    # Initialize cache
    print("\n" + "=" * 80)
    print("TESTING SEMANTIC CACHE")
    print("=" * 80)
    
    cache = get_cache()
    
    if not cache.redis_client:
        print("\n❌ Redis not available. Start Redis first:")
        print("   docker-compose up -d redis")
        print("\nOr check if Redis is running:")
        print("   docker ps | grep redis")
        sys.exit(1)
    
    # Test data
    test_query = "I want to learn Python for beginners"
    test_response = {
        "intent": {"topic": "Python", "level": "beginner"},
        "videos": ["video1", "video2"],
        "articles": ["article1", "article2"]
    }
    
    # Test set
    print(f"\n1. Caching query: '{test_query}'")
    success = cache.set(test_query, test_response)
    print(f"   Cached: {success}")
    
    # Test exact match
    print(f"\n2. Testing exact match...")
    result = cache.get(test_query)
    if result:
        print(f"   ✓ Found cached result!")
        print(f"   Topic: {result.get('intent', {}).get('topic')}")
    else:
        print(f"   ✗ Not found")
    
    # Test semantic match
    print(f"\n3. Testing semantic match...")
    similar_query = "teach me Python basics"
    result = cache.get(similar_query)
    if result:
        print(f"   ✓ Found semantically similar result!")
        print(f"   Original query: '{test_query}'")
        print(f"   Similar query: '{similar_query}'")
    else:
        print(f"   ✗ No semantic match found (similarity below threshold)")
    
    # Test different query (should NOT match)
    print(f"\n4. Testing different query...")
    different_query = "learn JavaScript frameworks"
    result = cache.get(different_query)
    if result:
        print(f"   ✗ False positive!")
    else:
        print(f"   ✓ Correctly identified as different")
    
    # Test stats
    print(f"\n5. Cache statistics:")
    stats = cache.get_stats()
    for key, value in stats.items():
        print(f"   {key}: {value}")
    
    print("\n" + "=" * 80)
    print("✅ Cache test complete!")
    print("=" * 80 + "\n")


if __name__ == "__main__":
    main()
