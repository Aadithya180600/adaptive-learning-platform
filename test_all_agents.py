#!/usr/bin/env python3
"""
Test all agents together.
"""

import sys
import os

# Add project root to Python path
project_root = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, project_root)

from agents.orchestrator import LearningOrchestrator


def main():
    """Test the full orchestrator with all agents."""
    
    # Check for API keys
    if not os.getenv("OPENAI_API_KEY"):
        print("❌ OPENAI_API_KEY not found")
        sys.exit(1)
    
    if not os.getenv("YOUTUBE_API_KEY"):
        print("❌ YOUTUBE_API_KEY not found")
        sys.exit(1)
    
    # Initialize orchestrator (with all agents now)
    print("\n" + "="  * 80)
    print("TESTING FULL LEARNING PLATFORM")
    print("=" * 80 + "\n")
    
    orchestrator = LearningOrchestrator()
    
    # Test query
    query = "I want to learn Python, I have 2 weeks"
    
    print(f"\n{'#' * 80}")
    print(f"QUERY: {query}")
    print('#' * 80)
    
    response = orchestrator.process_query(query)
    
    print("\n" + "=" * 80)
    print("FINAL RESPONSE:")
    print("=" * 80)
    print(response)


if __name__ == "__main__":
    main()
