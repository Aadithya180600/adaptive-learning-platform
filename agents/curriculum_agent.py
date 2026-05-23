"""
Curriculum Agent - Generates structured learning paths.
Creates personalized curricula based on user's time, level, and goals.
"""

from typing import Dict, List
import json
from llm.litellm_wrapper import get_llm
from llm.prompts import GENERATE_CURRICULUM


class CurriculumAgent:
    """
    Generates personalized learning curricula.
    """
    
    def __init__(self):
        """Initialize curriculum agent."""
        self.llm = get_llm()
        print("Curriculum Agent initialized")
    
    def generate_curriculum(
        self,
        topic: str,
        user_level: str = "beginner",
        time_available: str = "ample",
        learning_style: str = "mixed"
    ) -> Dict:
        """
        Generate a structured learning curriculum.
        
        Args:
            topic: Topic to learn
            user_level: beginner, intermediate, or advanced
            time_available: quick, limited, or ample
            learning_style: video, reading, structured, interactive, or mixed
            
        Returns:
            Curriculum dictionary with milestones and subtopics
        """
        print(f"Generating curriculum for: {topic} ({user_level}, {time_available})")
        
        try:
            # Generate curriculum using LLM
            prompt = GENERATE_CURRICULUM.format(
                topic=topic,
                user_level=user_level,
                time_available=time_available,
                learning_style=learning_style
            )
            
            curriculum = self.llm.complete_json(prompt)
            
            # Validate structure
            if not curriculum.get('milestones'):
                curriculum = self._get_fallback_curriculum(topic, user_level)
            
            print(f"✓ Generated curriculum with {len(curriculum.get('milestones', []))} milestones")
            
            return curriculum
        
        except Exception as e:
            print(f"Curriculum generation failed: {e}")
            return self._get_fallback_curriculum(topic, user_level)
    
    def _get_fallback_curriculum(self, topic: str, user_level: str) -> Dict:
        """
        Get a basic fallback curriculum.
        
        Args:
            topic: Topic to learn
            user_level: User's skill level
            
        Returns:
            Basic curriculum dictionary
        """
        print("Using fallback curriculum template")
        
        # Basic templates for common topics
        templates = {
            'python': {
                'title': f'Python Learning Path for {user_level.capitalize()}s',
                'total_estimated_hours': 40 if user_level == 'beginner' else 30,
                'milestones': [
                    {
                        'milestone_number': 1,
                        'title': 'Python Fundamentals',
                        'description': 'Master the basics of Python programming',
                        'estimated_hours': 10,
                        'subtopics': [
                            {
                                'name': 'Setup and Syntax',
                                'estimated_hours': 2,
                                'key_concepts': ['Installation', 'Variables', 'Data types', 'Basic operators']
                            },
                            {
                                'name': 'Control Flow',
                                'estimated_hours': 3,
                                'key_concepts': ['If statements', 'Loops', 'Functions', 'Exception handling']
                            },
                            {
                                'name': 'Data Structures',
                                'estimated_hours': 5,
                                'key_concepts': ['Lists', 'Dictionaries', 'Sets', 'Tuples']
                            }
                        ]
                    },
                    {
                        'milestone_number': 2,
                        'title': 'Object-Oriented Programming',
                        'description': 'Learn OOP principles in Python',
                        'estimated_hours': 12,
                        'subtopics': [
                            {
                                'name': 'Classes and Objects',
                                'estimated_hours': 4,
                                'key_concepts': ['Classes', 'Objects', 'Attributes', 'Methods']
                            },
                            {
                                'name': 'OOP Principles',
                                'estimated_hours': 8,
                                'key_concepts': ['Inheritance', 'Polymorphism', 'Encapsulation']
                            }
                        ]
                    },
                    {
                        'milestone_number': 3,
                        'title': 'Practical Applications',
                        'description': 'Build real projects',
                        'estimated_hours': 18,
                        'subtopics': [
                            {
                                'name': 'File I/O and Libraries',
                                'estimated_hours': 6,
                                'key_concepts': ['Reading files', 'Writing files', 'Popular libraries']
                            },
                            {
                                'name': 'Final Project',
                                'estimated_hours': 12,
                                'key_concepts': ['Project planning', 'Implementation', 'Testing']
                            }
                        ]
                    }
                ]
            },
            'javascript': {
                'title': f'JavaScript Learning Path for {user_level.capitalize()}s',
                'total_estimated_hours': 35,
                'milestones': [
                    {
                        'milestone_number': 1,
                        'title': 'JavaScript Basics',
                        'description': 'Learn core JavaScript concepts',
                        'estimated_hours': 12,
                        'subtopics': [
                            {
                                'name': 'Syntax and Variables',
                                'estimated_hours': 4,
                                'key_concepts': ['Variables', 'Data types', 'Operators', 'Functions']
                            },
                            {
                                'name': 'DOM Manipulation',
                                'estimated_hours': 8,
                                'key_concepts': ['Selecting elements', 'Events', 'DOM updates']
                            }
                        ]
                    },
                    {
                        'milestone_number': 2,
                        'title': 'Modern JavaScript',
                        'description': 'ES6+ features and async programming',
                        'estimated_hours': 15,
                        'subtopics': [
                            {
                                'name': 'ES6 Features',
                                'estimated_hours': 7,
                                'key_concepts': ['Arrow functions', 'Promises', 'Async/await', 'Modules']
                            },
                            {
                                'name': 'APIs and Fetch',
                                'estimated_hours': 8,
                                'key_concepts': ['REST APIs', 'Fetch API', 'JSON', 'Error handling']
                            }
                        ]
                    },
                    {
                        'milestone_number': 3,
                        'title': 'Build Projects',
                        'description': 'Apply your knowledge',
                        'estimated_hours': 8,
                        'subtopics': [
                            {
                                'name': 'Capstone Project',
                                'estimated_hours': 8,
                                'key_concepts': ['Planning', 'Building', 'Deployment']
                            }
                        ]
                    }
                ]
            },
            'react': {
                'title': f'React Learning Path for {user_level.capitalize()}s',
                'total_estimated_hours': 30,
                'milestones': [
                    {
                        'milestone_number': 1,
                        'title': 'React Fundamentals',
                        'description': 'Core React concepts',
                        'estimated_hours': 10,
                        'subtopics': [
                            {
                                'name': 'Components and JSX',
                                'estimated_hours': 5,
                                'key_concepts': ['Components', 'JSX', 'Props', 'State']
                            },
                            {
                                'name': 'Hooks',
                                'estimated_hours': 5,
                                'key_concepts': ['useState', 'useEffect', 'Custom hooks']
                            }
                        ]
                    },
                    {
                        'milestone_number': 2,
                        'title': 'Advanced React',
                        'description': 'State management and routing',
                        'estimated_hours': 12,
                        'subtopics': [
                            {
                                'name': 'State Management',
                                'estimated_hours': 6,
                                'key_concepts': ['Context API', 'Redux basics']
                            },
                            {
                                'name': 'React Router',
                                'estimated_hours': 6,
                                'key_concepts': ['Routes', 'Navigation', 'Nested routes']
                            }
                        ]
                    },
                    {
                        'milestone_number': 3,
                        'title': 'Build a React App',
                        'description': 'Full project from scratch',
                        'estimated_hours': 8,
                        'subtopics': [
                            {
                                'name': 'Project Development',
                                'estimated_hours': 8,
                                'key_concepts': ['Setup', 'Development', 'Deployment']
                            }
                        ]
                    }
                ]
            }
        }
        
        # Find matching template
        topic_lower = topic.lower()
        for key, template in templates.items():
            if key in topic_lower:
                return template
        
        # Generic template
        return {
            'title': f'{topic} Learning Path',
            'total_estimated_hours': 30,
            'milestones': [
                {
                    'milestone_number': 1,
                    'title': 'Fundamentals',
                    'description': f'Learn {topic} basics',
                    'estimated_hours': 10,
                    'subtopics': [
                        {
                            'name': 'Getting Started',
                            'estimated_hours': 10,
                            'key_concepts': ['Basics', 'Core concepts', 'Best practices']
                        }
                    ]
                },
                {
                    'milestone_number': 2,
                    'title': 'Intermediate Concepts',
                    'description': f'Deepen your {topic} knowledge',
                    'estimated_hours': 12,
                    'subtopics': [
                        {
                            'name': 'Advanced Topics',
                            'estimated_hours': 12,
                            'key_concepts': ['Advanced patterns', 'Real-world applications']
                        }
                    ]
                },
                {
                    'milestone_number': 3,
                    'title': 'Projects',
                    'description': 'Build practical projects',
                    'estimated_hours': 8,
                    'subtopics': [
                        {
                            'name': 'Hands-on Project',
                            'estimated_hours': 8,
                            'key_concepts': ['Planning', 'Implementation', 'Testing']
                        }
                    ]
                }
            ]
        }
    
    def format_curriculum(self, curriculum: Dict) -> str:
        """
        Format curriculum for display.
        
        Args:
            curriculum: Curriculum dictionary
            
        Returns:
            Formatted string
        """
        lines = [f"\n📚 {curriculum['title']}"]
        lines.append(f"⏱️  Total Time: ~{curriculum['total_estimated_hours']} hours\n")
        
        for milestone in curriculum.get('milestones', []):
            lines.append(f"\n{'=' * 80}")
            lines.append(f"Milestone {milestone['milestone_number']}: {milestone['title']}")
            lines.append(f"{'=' * 80}")
            lines.append(f"{milestone['description']}")
            lines.append(f"Estimated: {milestone['estimated_hours']} hours\n")
            
            for subtopic in milestone.get('subtopics', []):
                lines.append(f"  📖 {subtopic['name']} ({subtopic['estimated_hours']}h)")
                concepts = ', '.join(subtopic.get('key_concepts', []))
                lines.append(f"     Key Concepts: {concepts}")
                lines.append("")
        
        return '\n'.join(lines)


# Test function
if __name__ == "__main__":
    import os
    from dotenv import load_dotenv
    import sys
    
    load_dotenv()
    
    if not os.getenv("OPENAI_API_KEY"):
        print("❌ OPENAI_API_KEY not found")
        sys.exit(1)
    
    # Initialize agent
    agent = CurriculumAgent()
    
    # Test curriculum generation
    test_cases = [
        ("Python", "beginner", "ample"),
        ("React", "intermediate", "limited"),
        ("Machine Learning", "beginner", "ample")
    ]
    
    for topic, level, time in test_cases:
        print(f"\n{'#' * 80}")
        print(f"Generating curriculum: {topic} ({level}, {time})")
        print('#' * 80)
        
        curriculum = agent.generate_curriculum(topic, level, time)
        formatted = agent.format_curriculum(curriculum)
        print(formatted)
