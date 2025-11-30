import re
from operator import itemgetter
from typing import List, Tuple, Dict
from langchain_community.vectorstores import FAISS
from langchain_core.prompts import PromptTemplate
from langchain_core.runnables import RunnablePassthrough, RunnableLambda
from langchain_huggingface import HuggingFaceEmbeddings
from src.judge_chain import JudgeChain
from src.llm_wrapper import Gemma3LLM
import pandas as pd

class SotaRAGChain:
    """
    The final, most advanced RAGChain. It uses a large, pre-scored dataset
    and a "retrieve-then-rerank" strategy to select the highest-quality examples.
    """
    def __init__(self, scored_training_data: pd.DataFrame):
        self.llm = Gemma3LLM()
        self.judge_system = JudgeChain()
        self.judge_chain = self.judge_system.get_chain()
        
        self.embeddings = HuggingFaceEmbeddings(model_name="sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2")
        
        if not scored_training_data.empty:
            # Create metadata that includes the score
            metadatas = scored_training_data.apply(
                lambda row: {"neutral": row['neutral'], "score": row['score']}, axis=1
            ).tolist()
            
            self.vectorstore = FAISS.from_texts(
                texts=scored_training_data['toxic'].tolist(),
                embedding=self.embeddings,
                metadatas=metadatas
            )
            # Retrieve more documents initially (e.g., 10) to have a good pool for reranking
            self.retriever = self.vectorstore.as_retriever(search_kwargs={"k": 10})
        else:
            self.retriever = None

    def _rerank_and_select_top_3(self, docs: List) -> List:
        """Sorts retrieved documents by their pre-calculated score and returns the top 3."""
        if not docs:
            return []
        # Sort docs by the 'score' in their metadata, descending
        sorted_docs = sorted(docs, key=lambda d: d.metadata.get('score', 0), reverse=True)
        return sorted_docs[:3]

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
        scored_candidates = [(c, self.judge_chain.invoke({"original": original_input, "candidate": c})) for c in candidates]
        return max(scored_candidates, key=itemgetter(1))[0]

    def get_chain(self):
        generation_template = """You are an expert in Tatar text detoxification. Your task is to generate 3 diverse, neutral alternatives for a toxic sentence.
For each alternative, follow these steps and write down your thinking process:
1. Identify: What are the toxic parts of the sentence?
2. Reason: Why is this sentence toxic?
3. Detoxify: Rewrite the sentence in a neutral or constructive way.
**IMPORTANT NOTE ON TATAR GRAMMAR:** Words like 'әле', 'инде', 'бит' are often particles, not names.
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
        
        core_generation_logic = (
            {
                "input": RunnablePassthrough(),
                "context": self.retriever | self._rerank_and_select_top_3 | self._format_docs if self.retriever else lambda x: "No examples provided."
            }
            | generation_prompt
            | self.llm
        )

        full_chain = (
            {"original": RunnablePassthrough()}
            | RunnablePassthrough.assign(candidates_text=itemgetter("original") | core_generation_logic)
            | RunnablePassthrough.assign(candidates=(lambda x: self._parse_candidates(x["candidates_text"])))
            | RunnableLambda(self._rank_candidates)
        )
        return full_chain
