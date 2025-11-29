import re
from operator import itemgetter
from typing import List, Tuple, Dict
from langchain_community.vectorstores import FAISS
from langchain_core.prompts import PromptTemplate
from langchain_core.runnables import RunnablePassthrough, RunnableLambda
from langchain_huggingface import HuggingFaceEmbeddings
from src.judge_chain import JudgeChain
from src.llm_wrapper import Gemma3LLM

class RAGChain:
    """
    SOTA RAGChain using CoT for generation and a scoring-based judge for ranking.
    Includes special instructions for Tatar language nuances.
    """
    def __init__(self, training_data: List[Tuple[str, str]]):
        self.llm = Gemma3LLM()
        self.judge_system = JudgeChain()
        self.judge_chain = self.judge_system.get_chain()
        
        self.embeddings = HuggingFaceEmbeddings(model_name="sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2")
        if training_data and isinstance(training_data[0], tuple):
            texts = [t[0] for t in training_data]
            metadatas = [{"neutral": t[1]} for t in training_data]
            self.vectorstore = FAISS.from_texts(texts, self.embeddings, metadatas=metadatas)
            self.retriever = self.vectorstore.as_retriever(search_kwargs={"k": 3})
        else:
            self.vectorstore = None
            self.retriever = None

    def _format_docs(self, docs: List) -> str:
        if not docs: return "No examples provided."
        return "Here are some examples of detoxification:\n" + "\n".join([f"Toxic: {d.page_content}\nNeutral: {d.metadata['neutral']}" for d in docs])

    def _parse_candidates(self, text: str) -> List[str]:
        candidates = re.findall(r"Detoxify:\s*(.*)", text, re.IGNORECASE)
        if candidates:
            return [c.strip().rstrip('\\').strip() for c in candidates]
        return [line.strip() for line in text.strip().split('\n') if line.strip()]

    def _rank_candidates(self, payload: Dict) -> str:
        original_input = payload.get('original', '')
        candidates = payload.get('candidates', [])

        if not candidates: return "Error: No candidates were generated."
        if len(candidates) == 1: return candidates[0]

        scored_candidates = []
        for cand_text in candidates:
            score = self.judge_chain.invoke({"original": original_input, "candidate": cand_text})
            scored_candidates.append((cand_text, score))
        
        best_candidate = max(scored_candidates, key=itemgetter(1))
        return best_candidate[0]

    def get_chain(self):
        # Added a special note about Tatar particles to the CoT prompt
        generation_template = """You are an expert in Tatar text detoxification. Your task is to generate 3 diverse, neutral alternatives for a toxic sentence.
For each alternative, follow these steps and write down your thinking process:
1. Identify: What are the toxic parts of the sentence?
2. Reason: Why is this sentence toxic?
3. Detoxify: Rewrite the sentence in a neutral or constructive way.

**IMPORTANT NOTE ON TATAR GRAMMAR:** Words like 'әле', 'инде', 'бит' are often particles, not names. Do not treat them as proper nouns or addresses.

{context}

Use this format for each of the 3 alternatives:
Alternative 1:
Identify: [Analysis for Alt 1]
Reason: [Reasoning for Alt 1]
Detoxify: [The first neutral Tatar sentence]

Alternative 2:
Identify: [Analysis for Alt 2]
Reason: [Reasoning for Alt 2]
Detoxify: [The second neutral Tatar sentence]

Alternative 3:
Identify: [Analysis for Alt 3]
Reason: [Reasoning for Alt 3]
Detoxify: [The third neutral Tatar sentence]

Toxic sentence: {input}
"""
        
        generation_prompt = PromptTemplate.from_template(generation_template)
        
        if self.retriever:
            generation_chain = ({"context": self.retriever | self._format_docs, "input": RunnablePassthrough()} | generation_prompt | self.llm)
        else:
            generation_chain = ({"context": lambda x: "", "input": RunnablePassthrough()} | generation_prompt | self.llm)

        full_chain = (
            {"original": RunnablePassthrough()}
            | RunnablePassthrough.assign(candidates_text=itemgetter("original") | generation_chain)
            | RunnablePassthrough.assign(candidates=(lambda x: self._parse_candidates(x["candidates_text"])))
            | RunnableLambda(self._rank_candidates)
        )
        
        return full_chain
