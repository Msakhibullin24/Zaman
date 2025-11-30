import re
import json
from langchain_core.prompts import PromptTemplate
from src.llm_wrapper import Gemma3LLM

class JudgeChain:
    """
    The SOTA-inspired Judge that scores a candidate based on multiple criteria
    and calculates a final weighted score.
    """
    def __init__(self):
        self.llm = Gemma3LLM()

    def _parse_score(self, text: str) -> float:
        """
        Parses the JSON output from the LLM, calculates the weighted score,
        and returns it as a float.
        """
        try:
            match = re.search(r"```json\n({.*?})\n```", text, re.DOTALL)
            if not match:
                data = json.loads(text)
            else:
                data = json.loads(match.group(1))

            style = data.get("style", 0)
            content = data.get("content", 0)
            fluency = data.get("fluency", 0)

            # Weighted formula: (Style * 0.4) + (Content * 0.4) + (Fluency * 0.2)
            score = (style * 0.4) + (content * 0.4) + (fluency * 0.2)
            
            return score

        except (json.JSONDecodeError, AttributeError, KeyError):
            return 5.0 # Return a neutral score on parsing error

    def get_chain(self):
        # The full scoring prompt
        template = """You are a judge. Evaluate the detoxified candidate sentence based on 3 criteria.
Respond with a JSON object containing your scores.

1.  **Style (0-10):** Is it polite? (10 = very polite)
2.  **Content (0-10):** Is the meaning preserved? (10 = identical meaning)
3.  **Fluency (0-10):** Is it natural Tatar? (10 = perfect fluency)

Original: {original}
Candidate: {candidate}

```json
{{
  "style": <score>,
  "content": <score>,
  "fluency": <score>
}}
```"""
        
        prompt = PromptTemplate.from_template(template)
        
        chain = (
            prompt
            | self.llm
            | self._parse_score
        )
        
        return chain
