from typing import Any, List, Optional, Dict
from langchain_core.language_models.llms import LLM
from langchain_core.callbacks.manager import CallbackManagerForLLMRun
import requests
import os

class Gemma3LLM(LLM):
    """Custom LangChain wrapper for Gemma 3 API."""
    
    api_key: str = os.environ.get("GEMMA_API_KEY", "dummy_key") # Not strictly needed for this local/IP endpoint based on curl, but keeping for compat
    api_url: str = "http://83.151.2.114:11434/api/chat"
    model_name: str = "theonemarket"
    
    @property
    def _llm_type(self) -> str:
        return "gemma-3-custom"

    def _call(
        self,
        prompt: str,
        stop: Optional[List[str]] = None,
        run_manager: Optional[CallbackManagerForLLMRun] = None,
        **kwargs: Any,
    ) -> str:
        """Call the custom API."""
        
        payload = {
            "model": self.model_name,
            "messages": [
                {"role": "user", "content": prompt}
            ],
            "stream": False,
            **kwargs
        }
        
        # Headers - Content-Type is required as per curl
        headers = {
            "Content-Type": "application/json"
        }
        
        try:
            response = requests.post(self.api_url, json=payload, headers=headers)
            response.raise_for_status()
            
            # Parse response: {"model":..., "created_at":..., "message": {"role": "assistant", "content": "..."}}
            data = response.json()
            if "message" in data and "content" in data["message"]:
                return data["message"]["content"]
            else:
                return f"Error: Unexpected response format: {data}"
                
        except Exception as e:
            return f"Error calling API: {e}"

    @property
    def _identifying_params(self) -> Dict[str, Any]:
        return {"model_name": self.model_name, "api_url": self.api_url}
