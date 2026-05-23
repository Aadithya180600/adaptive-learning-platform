"""
Intent Classifier Agent - Analyzes user queries to extract learning context.
Determines: topic, time available, learning style, and user level.
"""

from typing import Dict, Optional
import json
from llm.litellm_wrapper import get_llm
from llm.prompts import CLASSIFY_INTENT


class IntentClassifier:
    """
    Analyzes user queries to understand learning intent and context.
    """
    
    def __init__(self):
        """Initialize the intent classifier."""
        self.llm = get_llm()
        print("Intent Classifier initialized")
    
    def classify(self, query: str) -> Dict[str, str]:
        """
        Classify user query and extract learning context.
        
        Args:
            query: User's learning query
            
        Returns:
            Dictionary with topic, time_available, learning_style, user_level
        """
        print(f"Classifying intent for: '{query}'")
        
        try:
            # Use LLM to extract intent
            prompt = CLASSIFY_INTENT.format(query=query)
            result = self.llm.complete_json(prompt)
            
            # Validate and fill defaults
            intent = {
                'topic': result.get('topic', 'programming'),
                'time_available': result.get('time_available', 'ample'),
                'learning_style': result.get('learning_style', 'mixed'),
                'user_level': result.get('user_level', 'beginner')
            }
            
            # Validate values
            valid_times = ['quick', 'limited', 'ample']
            valid_styles = ['video', 'reading', 'structured', 'interactive', 'mixed']
            valid_levels = ['beginner', 'intermediate', 'advanced']
            
            if intent['time_available'] not in valid_times:
                intent['time_available'] = 'ample'
            
            if intent['learning_style'] not in valid_styles:
                intent['learning_style'] = 'mixed'
            
            if intent['user_level'] not in valid_levels:
                intent['user_level'] = 'beginner'
            
            print(f"✓ Classified: {intent}")
            return intent
        
        except Exception as e:
            print(f"Classification error: {e}")
            # Return safe defaults
            return {
                'topic': self._extract_topic_fallback(query),
                'time_available': 'ample',
                'learning_style': 'mixed',
                'user_level': 'beginner'
            }
    
    def _extract_topic_fallback(self, query: str) -> str:
        """
        Simple keyword-based topic extraction as fallback.
        
        Args:
            query: User query
            
        Returns:
            Extracted topic string
        """
        # Common programming topics
        topics = [
            'python', 'javascript', 'java', 'c++', 'c#', 'ruby', 'go', 'rust',
            'react', 'vue', 'angular', 'node', 'django', 'flask', 'spring',
            'machine learning', 'ai', 'data science', 'deep learning',
            'web development', 'frontend', 'backend', 'fullstack',
            'docker', 'kubernetes', 'aws', 'azure', 'gcp',
            'sql', 'mongodb', 'postgresql', 'redis',
            'git', 'linux', 'bash', 'powershell'
        ]
        
        query_lower = query.lower()
        
        for topic in topics:
            if topic in query_lower:
                return topic.title()
        
        # If no match, return first meaningful word
        words = query.split()
        for word in words:
            if len(word) > 3 and word.lower() not in ['learn', 'teach', 'show', 'help', 'want', 'need']:
                return word.capitalize()
        
        return "Programming"
    
    def determine_agents(self, intent: Dict[str, str]) -> Dict[str, bool]:
        """
        Determine which agents should be activated based on intent.
        
        Args:
            intent: Classified intent dictionary
            
        Returns:
            Dictionary of agent names to activation boolean
        """
        agents = {
            'youtube_agent': False,
            'resource_agent': False,
            'curriculum_agent': False,
            'tutor_agent': False,
            'practice_agent': False
        }
        
        learning_style = intent['learning_style']
        time_available = intent['time_available']
        
        # Quick learners get videos
        if time_available == 'quick':
            agents['youtube_agent'] = True
        
        # Video preference
        if learning_style == 'video':
            agents['youtube_agent'] = True
        
        # Reading preference
        if learning_style == 'reading':
            agents['resource_agent'] = True
        
        # Structured preference
        if learning_style == 'structured':
            agents['curriculum_agent'] = True
            agents['resource_agent'] = True
        
        # Interactive preference
        if learning_style == 'interactive':
            agents['tutor_agent'] = True
            agents['practice_agent'] = True
        
        # Mixed or ample time - activate multiple
        if learning_style == 'mixed' or time_available == 'ample':
            agents['youtube_agent'] = True
            agents['resource_agent'] = True
            agents['curriculum_agent'] = True
        
        print(f"Agents to activate: {[k for k, v in agents.items() if v]}")
        return agents
    
    def get_recommendation_strategy(self, intent: Dict[str, str]) -> str:
        """
        Get recommendation strategy based on intent.
        
        Args:
            intent: Classified intent dictionary
            
        Returns:
            Strategy description
        """
        time = intent['time_available']
        style = intent['learning_style']
        level = intent['user_level']
        
        strategies = {
            ('quick', 'video'): "Quick video tutorial (10-20 mins)",
            ('quick', 'reading'): "Concise article or cheat sheet",
            ('quick', 'mixed'): "Short video + quick reference doc",
            
            ('limited', 'video'): "Curated video course series",
            ('limited', 'reading'): "Structured tutorial with examples",
            ('limited', 'structured'): "Step-by-step learning path (1-2 weeks)",
            ('limited', 'mixed'): "Balanced mix: videos + articles + practice",
            
            ('ample', 'structured'): "Comprehensive curriculum with milestones",
            ('ample', 'interactive'): "Project-based learning with exercises",
            ('ample', 'mixed'): "Full learning journey: theory + practice + projects"
        }
        
        key = (time, style)
        if key in strategies:
            return strategies[key]
        
        # Fallback based on time
        if time == 'quick':
            return "Fast overview resources"
        elif time == 'limited':
            return "Time-boxed learning plan"
        else:
            return "Comprehensive learning path"
    
    def format_intent_summary(self, intent: Dict[str, str]) -> str:
        """
        Format intent as a readable summary.
        
        Args:
            intent: Intent dictionary
            
        Returns:
            Formatted string
        """
        agents = self.determine_agents(intent)
        strategy = self.get_recommendation_strategy(intent)
        
        return f"""
📊 Learning Profile Detected:
   📚 Topic: {intent['topic']}
   ⏰ Time Available: {intent['time_available'].capitalize()}
   🎯 Learning Style: {intent['learning_style'].capitalize()}
   📈 Skill Level: {intent['user_level'].capitalize()}

💡 Recommendation Strategy: {strategy}

🤖 Activating Agents: {', '.join([k.replace('_agent', '').title() for k, v in agents.items() if v])}
""".strip()


# Test function
if __name__ == "__main__":
    import os
    from dotenv import load_dotenv
    
    load_dotenv()
    
    if not os.getenv("OPENAI_API_KEY"):
        print("❌ OPENAI_API_KEY not found in .env file")
        exit(1)
    
    # Initialize classifier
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
    
    for query in test_queries:
        print(f"Query: '{query}'")
        print("-" * 80)
        
        intent = classifier.classify(query)
        summary = classifier.format_intent_summary(intent)
        
        print(summary)
        print("\n" + "=" * 80 + "\n")
