#!/usr/bin/env python3
"""
Test script for Intent Classifier.
"""

import sys
import os

# Add project root to Python path
project_root = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, project_root)

from agents.intent_classifier import IntentClassifier


def main():
    """Test the Intent Classifier."""
    
    # Check for API key
    if not os.getenv("OPENAI_API_KEY"):
        print("❌ OPENAI_API_KEY not found in .env file")
        print("Please add your OpenAI API key to .env")
        sys.exit(1)
    
    # Initialize classifier
    print("Initializing Intent Classifier...")
    classifier = IntentClassifier()
    
    # Test queries
    test_queries = [
        "I want to learn Python, I have 2 weeks",
        "Teach me React quickly",
        "I'm a beginner, need a structured course on machine learning",
        "Show me some videos about Docker",
        "I want to master Django, I have lots of time",
        "Quick overview of SQL",
        "Interactive Python exercises for practice"
    ]
    
    print("\n" + "=" * 80)
    print("TESTING INTENT CLASSIFIER")
    print("=" * 80 + "\n")
    
    for i, query in enumerate(test_queries, 1):
        print(f"\n[Test {i}/{len(test_queries)}]")
        print(f"Query: '{query}'")
        print("-" * 80)
        
        intent = classifier.classify(query)
        summary = classifier.format_intent_summary(intent)
        
        print(summary)
        print("\n" + "=" * 80)


if __name__ == "__main__":
    main()
