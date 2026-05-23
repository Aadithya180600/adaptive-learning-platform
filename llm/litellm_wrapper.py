"""
LLM wrapper using LiteLLM for unified interface across providers.
Supports OpenAI, local models (Ollama), Claude, and more.
"""

import os
from typing import List, Dict, Optional, Any
import litellm
from dotenv import load_dotenv
import json

load_dotenv()


class LLMWrapper:
    """
    Unified LLM interface using LiteLLM.
    """
    
    def __init__(self, model: str = None, temperature: float = None, max_tokens: int = None):
        """
        Initialize LLM wrapper.
        
        Args:
            model: Model name (e.g., "gpt-3.5-turbo", "ollama/llama3", "claude-3-sonnet")
            temperature: Sampling temperature (0-1)
            max_tokens: Maximum tokens in response
        """
        self.model = model or os.getenv("DEFAULT_LLM_MODEL", "gpt-3.5-turbo")
        self.temperature = temperature or float(os.getenv("LLM_TEMPERATURE", "0.7"))
        self.max_tokens = max_tokens or int(os.getenv("LLM_MAX_TOKENS", "1000"))
        
        # Set API keys from environment
        self.api_key = os.getenv("OPENAI_API_KEY")
        
        print(f"LLM initialized: {self.model} (temp={self.temperature}, max_tokens={self.max_tokens})")
    
    def complete(
        self, 
        prompt: str, 
        system_prompt: Optional[str] = None,
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None,
        json_mode: bool = False
    ) -> str:
        """
        Generate completion from prompt.
        
        Args:
            prompt: User prompt
            system_prompt: Optional system message
            temperature: Override default temperature
            max_tokens: Override default max tokens
            json_mode: Force JSON output (if supported by model)
            
        Returns:
            Generated text response
        """
        messages = []
        
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        
        messages.append({"role": "user", "content": prompt})
        
        try:
            response = litellm.completion(
                model=self.model,
                messages=messages,
                temperature=temperature or self.temperature,
                max_tokens=max_tokens or self.max_tokens,
                api_key=self.api_key
            )
            
            return response.choices[0].message.content.strip()
        
        except Exception as e:
            print(f"LLM Error: {e}")
            raise
    
    def complete_json(self, prompt: str, system_prompt: Optional[str] = None) -> Dict[str, Any]:
        """
        Generate JSON response from prompt.
        
        Args:
            prompt: User prompt
            system_prompt: Optional system message
            
        Returns:
            Parsed JSON dictionary
        """
        # Add JSON instruction to prompt
        json_instruction = "\n\nRespond ONLY with valid JSON. No markdown formatting, no explanation."
        full_prompt = prompt + json_instruction
        
        response_text = self.complete(full_prompt, system_prompt)
        
        # Clean up response (remove markdown fences if present)
        cleaned = response_text.strip()
        if cleaned.startswith("```json"):
            cleaned = cleaned[7:]
        if cleaned.startswith("```"):
            cleaned = cleaned[3:]
        if cleaned.endswith("```"):
            cleaned = cleaned[:-3]
        cleaned = cleaned.strip()
        
        try:
            return json.loads(cleaned)
        except json.JSONDecodeError as e:
            print(f"Failed to parse JSON response: {response_text}")
            raise ValueError(f"Invalid JSON from LLM: {e}")
    
    def chat(self, messages: List[Dict[str, str]], temperature: Optional[float] = None) -> str:
        """
        Multi-turn conversation.
        
        Args:
            messages: List of message dicts with 'role' and 'content'
            temperature: Override default temperature
            
        Returns:
            Generated response
        """
        try:
            response = litellm.completion(
                model=self.model,
                messages=messages,
                temperature=temperature or self.temperature,
                max_tokens=self.max_tokens,
                api_key=self.api_key
            )
            
            return response.choices[0].message.content.strip()
        
        except Exception as e:
            print(f"LLM Chat Error: {e}")
            raise
    
    def validate_content(self, prompt_template: str, **kwargs) -> Dict[str, Any]:
        """
        Use LLM to validate content quality.
        
        Args:
            prompt_template: Template string with placeholders
            **kwargs: Values to fill in template
            
        Returns:
            Dictionary with score, reason, and other validation data
        """
        filled_prompt = prompt_template.format(**kwargs)
        response = self.complete(filled_prompt)
        
        # Parse structured response
        result = {}
        for line in response.split('\n'):
            line = line.strip()
            if ':' in line:
                key, value = line.split(':', 1)
                key = key.strip().lower()
                value = value.strip()
                
                if key == 'score':
                    try:
                        result['score'] = int(value)
                    except ValueError:
                        result['score'] = 0
                else:
                    result[key] = value
        
        return result


# Global instance (lazy loaded)
_llm = None

def get_llm(model: str = None) -> LLMWrapper:
    """Get or create global LLM instance."""
    global _llm
    if _llm is None or (model and model != _llm.model):
        _llm = LLMWrapper(model=model)
    return _llm


if __name__ == "__main__":
    # Test the LLM wrapper
    llm = get_llm()
    
    # Test simple completion
    print("Testing simple completion:")
    response = llm.complete("What is Python? Answer in one sentence.")
    print(f"Response: {response}\n")
    
    # Test JSON mode
    print("Testing JSON mode:")
    json_prompt = """
    Extract information about Python:
    - name
    - type (programming language, framework, etc.)
    - primary_use
    """
    json_response = llm.complete_json(json_prompt)
    print(f"JSON Response: {json.dumps(json_response, indent=2)}\n")
    
    # Test validation
    print("Testing content validation:")
    from llm.prompts import VALIDATE_VIDEO_RELEVANCE
    validation = llm.validate_content(
        VALIDATE_VIDEO_RELEVANCE,
        query="learn Python",
        title="Python Tutorial for Beginners",
        description="Complete Python course",
        channel="Programming with Mosh",
        transcript_preview="In this video, we'll learn Python from scratch..."
    )
    print(f"Validation: {validation}")
