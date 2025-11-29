from langchain_core.prompts import PromptTemplate
from src.llm_wrapper import Gemma3LLM
from langchain_core.runnables import RunnablePassthrough

class JudgeChain:
    def __init__(self):
        self.llm = Gemma3LLM()

    def get_chain(self):
        template = """You are a judge evaluating two candidate detoxified sentences for a given toxic Tatar sentence.
Select the best neutral version based on:
1. Toxicity removal (must be neutral).
2. Meaning preservation (must keep the original intent).
3. Grammar and fluency in Tatar.

Original Toxic: {original}
Candidate A: {candidate_a}
Candidate B: {candidate_b}

Return ONLY the text of the best candidate. Do not add any explanation.
Best Candidate:"""
        
        prompt = PromptTemplate.from_template(template)
        
        chain = (
            prompt
            | self.llm
        )
        
        return chain
