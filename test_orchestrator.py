#!/usr/bin/env python3
"""
Test script for the Learning Orchestrator.
"""

import sys
import os

# Add project root to Python path
project_root = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, project_root)

from agents.orchestrator import LearningOrchestrator


def main():
    """Test the orchestrator."""
    
    # Check for API keys
    if not os.getenv("OPENAI_API_KEY"):
        print("❌ OPENAI_API_KEY not found")
        sys.exit(1)
    
    if not os.getenv("YOUTUBE_API_KEY"):
        print("❌ YOUTUBE_API_KEY not found")
        sys.exit(1)
    
    # Initialize orchestrator
    orchestrator = LearningOrchestrator()
    
    # Test queries
    print("\n" + "🎓" * 40)
    print("TESTING LEARNING ORCHESTRATOR")
    print("🎓" * 40 + "\n")
    
    test_queries = [
        "I want to learn Python quickly",
        "Teach me React, I have 2 weeks"
    ]
    
    for i, query in enumerate(test_queries, 1):
        print(f"\n{'#' * 80}")
        print(f"TEST {i}/{len(test_queries)}")
        print('#' * 80)
        
        response = orchestrator.process_query(query)
        print("\n" + "=" * 80)
        print("FINAL RESPONSE:")
        print("=" * 80)
        print(response)


if __name__ == "__main__":
    main()
