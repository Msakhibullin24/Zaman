import requests
import json
from typing import Any, List, Mapping, Optional
from langchain_core.callbacks.manager import CallbackManagerForLLMRun
from langchain_core.language_models.llms import LLM

class Gemma3LLM(LLM):
    """
    FINAL, STABLE VERSION.
    This wrapper connects to the original online API endpoint to ensure system stability
    and remove all load from the local machine.
    """
    # The original online API endpoint
    api_url: str = "http://83.151.2.114:11434/api/chat"
    
    # The model name for the online service
    model_name: str = "theonemarket"

    @property
    def _llm_type(self) -> str:
        return "online_api_stable"

    def _call(
        self,
        prompt: str,
        stop: Optional[List[str]] = None,
        run_manager: Optional[CallbackManagerForLLMRun] = None,
        **kwargs: Any,
    ) -> str:
        """
        Sends the prompt to the online LLM API.
        """
        headers = {"Content-Type": "application/json"}
        data = {
            "model": self.model_name,
            "messages": [{"role": "user", "content": prompt}],
            "stream": False
        }

        try:
            response = requests.post(self.api_url, headers=headers, data=json.dumps(data))
            response.raise_for_status()
            response_data = response.json()
            return response_data['message']['content']
        except requests.exceptions.RequestException as e:
            print(f"🔥 API Call Failed: {e}")
            # This error is now critical as there is no fallback
            raise ConnectionError(f"Failed to connect to online server at {self.api_url}") from e

    @property
    def _identifying_params(self) -> Mapping[str, Any]:
        """Get the identifying parameters."""
        return {"model_name": self.model_name, "api_url": self.api_url}
