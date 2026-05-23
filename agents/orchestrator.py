"""
Orchestrator - Main LangGraph workflow that coordinates all agents.
"""

from typing import TypedDict, List, Dict
from langgraph.graph import StateGraph, END
from agents.intent_classifier import IntentClassifier
from agents.youtube_agent import YouTubeAgent
from agents.resource_agent import ResourceAgent
from agents.curriculum_agent import CurriculumAgent


class LearningState(TypedDict):
    """State that flows through the agent graph."""
    # Input
    query: str
    
    # Intent classification
    intent: Dict[str, str]
    activated_agents: Dict[str, bool]
    
    # Agent results (removed Annotated to fix duplication)
    youtube_results: List[Dict]
    resource_results: List[Dict]
    curriculum_data: Dict
    
    # Final output
    final_response: str
    error: str


class LearningOrchestrator:
    """
    Main orchestrator that coordinates all learning agents using LangGraph.
    """
    
    def __init__(self):
        """Initialize orchestrator and all agents."""
        print("Initializing Learning Orchestrator...")
        
        # Initialize agents
        self.intent_classifier = IntentClassifier()
        self.youtube_agent = YouTubeAgent()
        self.resource_agent = ResourceAgent()
        self.curriculum_agent = CurriculumAgent()
        
        # Build the graph
        self.graph = self._build_graph()
        print("✓ Orchestrator ready with all agents!")
    
    def _build_graph(self) -> StateGraph:
        """Build the LangGraph workflow."""
        workflow = StateGraph(LearningState)
        
        # Add nodes
        workflow.add_node("classify_intent", self._classify_intent)
        workflow.add_node("route_to_agents", self._route_to_agents)
        workflow.add_node("youtube_search", self._youtube_search)
        workflow.add_node("resource_search", self._resource_search)
        workflow.add_node("generate_curriculum", self._generate_curriculum)
        workflow.add_node("format_response", self._format_response)
        
        # Define flow
        workflow.set_entry_point("classify_intent")
        workflow.add_edge("classify_intent", "route_to_agents")
        workflow.add_edge("route_to_agents", "youtube_search")
        workflow.add_edge("youtube_search", "resource_search")
        workflow.add_edge("resource_search", "generate_curriculum")
        workflow.add_edge("generate_curriculum", "format_response")
        workflow.add_edge("format_response", END)
        
        return workflow.compile()
    
    def _classify_intent(self, state: LearningState) -> LearningState:
        """Classify user intent."""
        print("\n[Step 1] Classifying intent...")
        
        try:
            intent = self.intent_classifier.classify(state['query'])
            activated_agents = self.intent_classifier.determine_agents(intent)
            
            state['intent'] = intent
            state['activated_agents'] = activated_agents
            
            print(f"✓ Intent classified: {intent['topic']} ({intent['learning_style']})")
        except Exception as e:
            state['error'] = f"Intent classification failed: {e}"
            print(f"✗ {state['error']}")
        
        return state
    
    def _route_to_agents(self, state: LearningState) -> LearningState:
        """Determine which agents to activate."""
        print("\n[Step 2] Routing to agents...")
        
        activated = [name for name, active in state['activated_agents'].items() if active]
        print(f"✓ Will activate: {', '.join(activated)}")
        
        return state
    
    def _youtube_search(self, state: LearningState) -> LearningState:
        """Search YouTube if activated."""
        if not state['activated_agents'].get('youtube_agent'):
            print("\n[YouTube] Skipped (not activated)")
            state['youtube_results'] = []
            return state
        
        print("\n[Step 3] Searching YouTube...")
        
        try:
            query = f"learn {state['intent']['topic']}"
            if state['intent']['user_level'] == 'beginner':
                query += " for beginners"
            
            results = self.youtube_agent.find_best_videos(query, top_k=3)
            state['youtube_results'] = results
            
            print(f"✓ Found {len(results)} validated videos")
        except Exception as e:
            state['error'] = f"YouTube search failed: {e}"
            state['youtube_results'] = []
            print(f"✗ {state['error']}")
        
        return state
    
    def _resource_search(self, state: LearningState) -> LearningState:
        """Search for web resources if activated."""
        if not state['activated_agents'].get('resource_agent'):
            print("\n[Resources] Skipped (not activated)")
            state['resource_results'] = []
            return state
        
        print("\n[Step 4] Searching for resources...")
        
        try:
            query = f"{state['intent']['topic']} tutorial"
            if state['intent']['user_level'] == 'beginner':
                query += " for beginners"
            
            results = self.resource_agent.find_best_resources(query, top_k=3)
            state['resource_results'] = results
            
            print(f"✓ Found {len(results)} validated resources")
        except Exception as e:
            state['resource_results'] = []
            print(f"✗ Resource search failed: {e}")
        
        return state
    
    def _generate_curriculum(self, state: LearningState) -> LearningState:
        """Generate curriculum if activated."""
        if not state['activated_agents'].get('curriculum_agent'):
            print("\n[Curriculum] Skipped (not activated)")
            state['curriculum_data'] = {}
            return state
        
        print("\n[Step 5] Generating curriculum...")
        
        try:
            curriculum = self.curriculum_agent.generate_curriculum(
                topic=state['intent']['topic'],
                user_level=state['intent']['user_level'],
                time_available=state['intent']['time_available'],
                learning_style=state['intent']['learning_style']
            )
            state['curriculum_data'] = curriculum
            
            print(f"✓ Generated curriculum with {len(curriculum.get('milestones', []))} milestones")
        except Exception as e:
            state['curriculum_data'] = {}
            print(f"✗ Curriculum generation failed: {e}")
        
        return state
    
    def _format_response(self, state: LearningState) -> LearningState:
        """Format final response."""
        print("\n[Step 6] Formatting response...")
        
        intent = state['intent']
        
        # Build response
        response_parts = []
        
        # Header
        response_parts.append(f"""
🎓 Learning Resources for: {intent['topic']}
{'=' * 80}

📊 Your Learning Profile:
   • Topic: {intent['topic']}
   • Time Available: {intent['time_available'].capitalize()}
   • Learning Style: {intent['learning_style'].capitalize()}
   • Skill Level: {intent['user_level'].capitalize()}

💡 Recommended Strategy: {self.intent_classifier.get_recommendation_strategy(intent)}
""")
        
        # YouTube results
        if state['youtube_results']:
            response_parts.append(f"\n{'=' * 80}\n📺 TOP VIDEO TUTORIALS:\n")
            for i, video in enumerate(state['youtube_results'], 1):
                response_parts.append(f"""
{i}. {video['title']}
   Channel: {video['channel']}
   Quality Score: {video['validation_score']}/100
   Views: {video['stats']['views']:,} | Engagement: {video['stats']['engagement_ratio']:.2%}
   🔗 {video['url']}
""")
        
        # Resource results
        if state['resource_results']:
            response_parts.append(f"\n{'=' * 80}\n📰 ARTICLES & DOCUMENTATION:\n")
            for i, resource in enumerate(state['resource_results'], 1):
                response_parts.append(f"""
{i}. {resource['title']}
   Source: {resource['source']}
   Type: {resource['type'].capitalize()}
   Quality Score: {resource['validation_score']}/100
   🔗 {resource['url']}
""")
        
        # Curriculum
        if state['curriculum_data'] and state['curriculum_data'].get('milestones'):
            curriculum = state['curriculum_data']
            response_parts.append(f"\n{'=' * 80}\n📚 STRUCTURED LEARNING PATH:\n")
            response_parts.append(f"\n{curriculum['title']}")
            response_parts.append(f"Total Time: ~{curriculum['total_estimated_hours']} hours\n")
            
            for milestone in curriculum.get('milestones', [])[:3]:  # Show first 3 milestones
                response_parts.append(f"\nMilestone {milestone['milestone_number']}: {milestone['title']}")
                response_parts.append(f"  {milestone['description']} ({milestone['estimated_hours']}h)")
                
                for subtopic in milestone.get('subtopics', []):
                    concepts = ', '.join(subtopic.get('key_concepts', [])[:3])
                    response_parts.append(f"    • {subtopic['name']}: {concepts}")
        
        # Footer
        response_parts.append(f"\n{'=' * 80}\n✅ Ready to start learning {intent['topic']}!\n")
        
        state['final_response'] = ''.join(response_parts)
        print("✓ Response formatted")
        
        return state
    
    def process_query(self, query: str) -> str:
        """
        Process a learning query through the orchestrator.
        
        Args:
            query: User's learning query
            
        Returns:
            Formatted response with learning resources
        """
        print(f"\n{'=' * 80}")
        print(f"PROCESSING QUERY: '{query}'")
        print('=' * 80)
        
        # Initialize state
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
        
        # Run the graph
        final_state = self.graph.invoke(initial_state)
        
        if final_state.get('error'):
            return f"❌ Error: {final_state['error']}"
        
        return final_state['final_response']


# Test function
if __name__ == "__main__":
    import os
    from dotenv import load_dotenv
    import sys
    
    load_dotenv()
    
    # Check API keys
    if not os.getenv("OPENAI_API_KEY"):
        print("❌ OPENAI_API_KEY not found")
        sys.exit(1)
    
    if not os.getenv("YOUTUBE_API_KEY"):
        print("❌ YOUTUBE_API_KEY not found")
        sys.exit(1)
    
    # Initialize orchestrator
    orchestrator = LearningOrchestrator()
    
    # Test query
    query = "I want to learn Python, I have 2 weeks"
    response = orchestrator.process_query(query)
    print("\n" + response)
