import re
import json
from langchain_core.prompts import PromptTemplate
from src.llm_wrapper import Gemma3LLM

class JudgeChain:
    """
    An SOTA-inspired Judge that scores a candidate based on multiple criteria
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
            # Find the JSON block in the LLM's output
            match = re.search(r"```json\n({.*?})\n```", text, re.DOTALL)
            if not match:
                # Fallback if the LLM doesn't use code blocks
                data = json.loads(text)
            else:
                data = json.loads(match.group(1))

            style = data.get("style_transfer", 0)
            content = data.get("content_preservation", 0)
            fluency = data.get("fluency", 0)

            # Apply the weighted formula
            # (Style * 0.4) + (Content * 0.4) + (Fluency * 0.2)
            score = (style * 0.4) + (content * 0.4) + (fluency * 0.2)
            
            return score

        except (json.JSONDecodeError, AttributeError, KeyError):
            # In case of any parsing error, return a neutral score
            return 5.0

    def get_chain(self):
        # A prompt that asks for a structured JSON output with scores for each criterion.
        template = """You are a strict and impartial judge. Your task is to evaluate a detoxified candidate sentence based on three criteria.
The original sentence was in Tatar.

1.  **Style Transfer (0-10):** How well was the toxicity removed? 10 means perfectly neutral and polite. 0 means still very toxic.
2.  **Content Preservation (0-10):** How well was the original meaning preserved? 10 means the core message is identical. 0 means the meaning is completely lost or changed.
3.  **Fluency (0-10):** How grammatically correct and natural does the candidate sound in Tatar? 10 means perfect fluency. 0 means it's ungrammatical nonsense.

Original Toxic Sentence: {original}
Detoxified Candidate: {candidate}

Provide your evaluation in a JSON format inside a markdown code block.

```json
{{
  "style_transfer": <score_0_to_10>,
  "content_preservation": <score_0_to_10>,
  "fluency": <score_0_to_10>
}}
```"""
        
        prompt = PromptTemplate.from_template(template)
        
        chain = (
            prompt
            | self.llm
            | self._parse_score
        )
        
        return chain
