#!/usr/bin/env python3
"""
Test client for the FastAPI backend.
"""

import requests
import json
import sys


API_BASE_URL = "http://localhost:8000"


def test_health():
    """Test health endpoint."""
    print("\n" + "=" * 80)
    print("Testing Health Endpoint")
    print("=" * 80)
    
    response = requests.get(f"{API_BASE_URL}/health")
    print(f"Status Code: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}")
    
    return response.status_code == 200


def test_learn_endpoint(query: str):
    """Test learn endpoint."""
    print("\n" + "=" * 80)
    print(f"Testing Learn Endpoint: '{query}'")
    print("=" * 80)
    
    payload = {"query": query}
    
    response = requests.post(
        f"{API_BASE_URL}/api/learn",
        json=payload
    )
    
    print(f"Status Code: {response.status_code}")
    
    if response.status_code == 200:
        data = response.json()
        
        print("\n✅ SUCCESS!")
        print(f"\n📊 Intent:")
        print(f"   Topic: {data['intent']['topic']}")
        print(f"   Time: {data['intent']['time_available']}")
        print(f"   Style: {data['intent']['learning_style']}")
        print(f"   Level: {data['intent']['user_level']}")
        
        print(f"\n💡 Strategy: {data['recommendation_strategy']}")
        
        print(f"\n📺 YouTube Videos ({len(data['youtube_videos'])}):")
        for i, video in enumerate(data['youtube_videos'], 1):
            print(f"\n   {i}. {video['title']}")
            print(f"      Channel: {video['channel']}")
            print(f"      Score: {video['quality_score']}/100")
            print(f"      Views: {video['views']:,}")
            print(f"      🔗 {video['url']}")
        
        print(f"\n{data['message']}")
        
        return True
    else:
        print(f"\n❌ ERROR:")
        print(json.dumps(response.json(), indent=2))
        return False


def test_topics_endpoint():
    """Test topics endpoint."""
    print("\n" + "=" * 80)
    print("Testing Topics Endpoint")
    print("=" * 80)
    
    response = requests.get(f"{API_BASE_URL}/api/topics")
    print(f"Status Code: {response.status_code}")
    
    if response.status_code == 200:
        data = response.json()
        print(f"\n📚 Available Topics ({len(data['topics'])}):")
        
        categories = {}
        for topic in data['topics']:
            cat = topic['category']
            if cat not in categories:
                categories[cat] = []
            categories[cat].append(topic['name'])
        
        for category, topics in categories.items():
            print(f"\n   {category}:")
            for topic in topics:
                print(f"      • {topic}")
        
        return True
    else:
        print(f"❌ ERROR: {response.status_code}")
        return False


def main():
    """Run all tests."""
    print("\n" + "🧪" * 40)
    print("TESTING ADAPTIVE LEARNING PLATFORM API")
    print("🧪" * 40)
    
    # Check if server is running
    try:
        requests.get(API_BASE_URL, timeout=2)
    except requests.exceptions.RequestException:
        print(f"\n❌ ERROR: API server not running at {API_BASE_URL}")
        print("\nStart the server first with:")
        print("   python main.py")
        print("\nor:")
        print("   uvicorn main:app --reload")
        sys.exit(1)
    
    # Run tests
    tests = [
        ("Health Check", test_health),
        ("Topics List", test_topics_endpoint),
        ("Learn Query 1", lambda: test_learn_endpoint("I want to learn Python quickly")),
        ("Learn Query 2", lambda: test_learn_endpoint("Teach me React, I have 2 weeks")),
    ]
    
    results = []
    for test_name, test_func in tests:
        try:
            success = test_func()
            results.append((test_name, success))
        except Exception as e:
            print(f"\n❌ Test '{test_name}' failed with exception: {e}")
            results.append((test_name, False))
    
    # Summary
    print("\n" + "=" * 80)
    print("TEST SUMMARY")
    print("=" * 80)
    
    for test_name, success in results:
        status = "✅ PASS" if success else "❌ FAIL"
        print(f"{status} - {test_name}")
    
    passed = sum(1 for _, success in results if success)
    total = len(results)
    print(f"\nTotal: {passed}/{total} tests passed")
    print("=" * 80 + "\n")


if __name__ == "__main__":
    main()
