"""
Resource Agent - Searches for articles, documentation, and tutorials.
Uses web search to find high-quality written resources.
"""

from typing import List, Dict, Optional
import os
from dotenv import load_dotenv
import requests
from bs4 import BeautifulSoup

from llm.litellm_wrapper import get_llm
from llm.prompts import VALIDATE_ARTICLE_QUALITY

load_dotenv()


class ResourceAgent:
    """
    Intelligent web resource search agent.
    Finds articles, documentation, and tutorials.
    """
    
    def __init__(self):
        """Initialize resource agent."""
        self.serpapi_key = os.getenv("SERPAPI_KEY")
        self.llm = get_llm()
        self.max_results = int(os.getenv("MAX_ARTICLE_RESULTS", "5"))
        
        # Trusted domains for educational content
        self.trusted_domains = [
            'docs.python.org',
            'developer.mozilla.org',
            'reactjs.org',
            'react.dev',
            'stackoverflow.com',
            'medium.com',
            'dev.to',
            'realpython.com',
            'freecodecamp.org',
            'geeksforgeeks.org',
            'w3schools.com',
            'tutorialspoint.com',
            'digitalocean.com',
            'github.com',
            'aws.amazon.com/documentation',
            'docs.djangoproject.com',
            'flask.palletsprojects.com'
        ]
        
        print("Resource Agent initialized")
    
    def search_web(self, query: str, max_results: int = None) -> List[Dict]:
        """
        Search web for educational resources.
        
        Args:
            query: Search query
            max_results: Maximum results to return
            
        Returns:
            List of resource dictionaries
        """
        max_results = max_results or self.max_results
        
        print(f"Searching web for: '{query}' (max_results={max_results})")
        
        # If SerpAPI key available, use it
        if self.serpapi_key:
            return self._search_with_serpapi(query, max_results)
        else:
            # Fallback to curated resources
            return self._get_curated_resources(query, max_results)
    
    def _search_with_serpapi(self, query: str, max_results: int) -> List[Dict]:
        """Search using SerpAPI."""
        try:
            url = "https://serpapi.com/search"
            params = {
                "q": query,
                "api_key": self.serpapi_key,
                "num": max_results,
                "engine": "google"
            }
            
            response = requests.get(url, params=params, timeout=10)
            response.raise_for_status()
            data = response.json()
            
            resources = []
            for result in data.get('organic_results', [])[:max_results]:
                resources.append({
                    'title': result.get('title', 'Untitled'),
                    'url': result.get('link', ''),
                    'description': result.get('snippet', ''),
                    'source': self._extract_domain(result.get('link', '')),
                    'type': 'article'
                })
            
            print(f"Found {len(resources)} resources via SerpAPI")
            return resources
        
        except Exception as e:
            print(f"SerpAPI search failed: {e}")
            return self._get_curated_resources(query, max_results)
    
    def _extract_domain(self, url: str) -> str:
        """Extract domain from URL."""
        try:
            from urllib.parse import urlparse
            domain = urlparse(url).netloc
            return domain.replace('www.', '')
        except:
            return 'unknown'
    
    def _get_curated_resources(self, query: str, max_results: int) -> List[Dict]:
        """
        Get curated resources based on topic (fallback when no SerpAPI).
        """
        print("Using curated resource database (SerpAPI not available)")
        
        query_lower = query.lower()
        
        # Curated resource database
        curated = {
            'python': [
                {
                    'title': 'Official Python Tutorial',
                    'url': 'https://docs.python.org/3/tutorial/',
                    'description': 'The official Python tutorial - comprehensive guide for beginners',
                    'source': 'docs.python.org',
                    'type': 'documentation'
                },
                {
                    'title': 'Real Python Tutorials',
                    'url': 'https://realpython.com/',
                    'description': 'In-depth Python tutorials and articles',
                    'source': 'realpython.com',
                    'type': 'article'
                },
                {
                    'title': 'Python for Beginners - freeCodeCamp',
                    'url': 'https://www.freecodecamp.org/news/learn-python-for-beginners/',
                    'description': 'Complete guide to learning Python from scratch',
                    'source': 'freecodecamp.org',
                    'type': 'article'
                }
            ],
            'javascript': [
                {
                    'title': 'MDN JavaScript Guide',
                    'url': 'https://developer.mozilla.org/en-US/docs/Web/JavaScript/Guide',
                    'description': 'Comprehensive JavaScript guide by Mozilla',
                    'source': 'developer.mozilla.org',
                    'type': 'documentation'
                },
                {
                    'title': 'JavaScript.info - The Modern JavaScript Tutorial',
                    'url': 'https://javascript.info/',
                    'description': 'Modern JavaScript from basics to advanced',
                    'source': 'javascript.info',
                    'type': 'tutorial'
                }
            ],
            'react': [
                {
                    'title': 'React Official Documentation',
                    'url': 'https://react.dev/learn',
                    'description': 'Official React documentation and tutorial',
                    'source': 'react.dev',
                    'type': 'documentation'
                },
                {
                    'title': 'React Tutorial for Beginners',
                    'url': 'https://www.freecodecamp.org/news/react-beginner-handbook/',
                    'description': 'Complete React handbook for beginners',
                    'source': 'freecodecamp.org',
                    'type': 'article'
                }
            ],
            'machine learning': [
                {
                    'title': 'Machine Learning Crash Course - Google',
                    'url': 'https://developers.google.com/machine-learning/crash-course',
                    'description': 'Google\'s fast-paced ML course with video lectures',
                    'source': 'developers.google.com',
                    'type': 'course'
                }
            ],
            'docker': [
                {
                    'title': 'Docker Official Documentation',
                    'url': 'https://docs.docker.com/get-started/',
                    'description': 'Official Docker getting started guide',
                    'source': 'docs.docker.com',
                    'type': 'documentation'
                }
            ],
            'django': [
                {
                    'title': 'Django Official Tutorial',
                    'url': 'https://docs.djangoproject.com/en/stable/intro/tutorial01/',
                    'description': 'Official Django tutorial - build your first app',
                    'source': 'docs.djangoproject.com',
                    'type': 'documentation'
                }
            ]
        }
        
        # Find matching resources
        results = []
        for topic, resources in curated.items():
            if topic in query_lower:
                results.extend(resources[:max_results])
                break
        
        # If no specific match, return generic programming resources
        if not results:
            results = [
                {
                    'title': 'freeCodeCamp - Learn to Code',
                    'url': 'https://www.freecodecamp.org/',
                    'description': 'Free coding bootcamp with interactive tutorials',
                    'source': 'freecodecamp.org',
                    'type': 'platform'
                },
                {
                    'title': 'GeeksforGeeks',
                    'url': 'https://www.geeksforgeeks.org/',
                    'description': 'Computer science tutorials and articles',
                    'source': 'geeksforgeeks.org',
                    'type': 'platform'
                }
            ]
        
        return results[:max_results]
    
    def validate_resource(self, resource: Dict, query: str) -> Dict:
        """
        Validate resource quality.
        
        Args:
            resource: Resource dictionary
            query: Original search query
            
        Returns:
            Validation result with score
        """
        score = 0
        reasons = []
        
        # Domain trust score (0-40 points)
        domain = resource.get('source', '')
        if any(trusted in domain for trusted in self.trusted_domains):
            score += 40
            reasons.append("Trusted educational source")
        elif 'github.com' in domain:
            score += 30
            reasons.append("GitHub repository")
        elif any(edu in domain for edu in ['.edu', '.org']):
            score += 25
            reasons.append("Educational/non-profit domain")
        else:
            score += 15
        
        # Type bonus (0-20 points)
        resource_type = resource.get('type', 'article')
        type_scores = {
            'documentation': 20,
            'tutorial': 18,
            'course': 18,
            'article': 15,
            'platform': 10
        }
        score += type_scores.get(resource_type, 10)
        reasons.append(f"Type: {resource_type}")
        
        # Title/description relevance (0-40 points)
        query_words = set(query.lower().split())
        title_words = set(resource.get('title', '').lower().split())
        desc_words = set(resource.get('description', '').lower().split())
        
        title_matches = len(query_words & title_words)
        desc_matches = len(query_words & desc_words)
        
        if title_matches >= 2:
            score += 25
            reasons.append("Highly relevant title")
        elif title_matches >= 1:
            score += 15
            reasons.append("Relevant title")
        
        if desc_matches >= 2:
            score += 15
            reasons.append("Relevant description")
        
        return {
            'score': min(score, 100),
            'reason': ' | '.join(reasons),
            'validated': score >= 50
        }
    
    def find_best_resources(self, query: str, top_k: int = 5) -> List[Dict]:
        """
        Search and return best validated resources.
        
        Args:
            query: Search query
            top_k: Number of top resources to return
            
        Returns:
            List of validated resource dictionaries
        """
        # Search for resources
        resources = self.search_web(query, max_results=top_k * 2)
        
        if not resources:
            return []
        
        print(f"Validating {len(resources)} resources...")
        
        # Validate each resource
        validated_resources = []
        for i, resource in enumerate(resources, 1):
            print(f"  [{i}/{len(resources)}] Validating: {resource['title'][:50]}...")
            validation = self.validate_resource(resource, query)
            
            if validation['validated']:
                resource['validation_score'] = validation['score']
                resource['validation_reason'] = validation['reason']
                validated_resources.append(resource)
        
        # Sort by score
        validated_resources.sort(key=lambda x: x['validation_score'], reverse=True)
        
        print(f"✓ {len(validated_resources)} resources passed validation")
        
        return validated_resources[:top_k]
    
    def format_resource_result(self, resource: Dict) -> str:
        """Format resource for display."""
        return f"""
📰 {resource['title']}
   Source: {resource['source']}
   Type: {resource['type'].capitalize()}
   Score: {resource['validation_score']}/100
   🔗 {resource['url']}
   ✓ {resource['validation_reason']}
""".strip()


# Test function
if __name__ == "__main__":
    import sys
    from dotenv import load_dotenv
    
    load_dotenv()
    
    # Initialize agent
    agent = ResourceAgent()
    
    # Test search
    query = "learn Python for beginners"
    print(f"\n🔍 Searching for: '{query}'\n")
    print("=" * 80)
    
    results = agent.find_best_resources(query, top_k=3)
    
    print("\n" + "=" * 80)
    print(f"\n✅ TOP {len(results)} RESOURCES:\n")
    
    for i, resource in enumerate(results, 1):
        print(f"{i}.")
        print(agent.format_resource_result(resource))
        print()
