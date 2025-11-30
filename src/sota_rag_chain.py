import re
from typing import List
import pandas as pd
from langchain_community.vectorstores import FAISS
from langchain_core.prompts import PromptTemplate
from langchain_core.runnables import RunnablePassthrough
from langchain_huggingface import HuggingFaceEmbeddings
from src.llm_wrapper import Gemma3LLM

class SotaRAGChain:
    """
    "Fast & Dirty" SOTA RAG. It uses the large, scored dataset for elite example
    selection but makes only ONE LLM call for maximum speed, skipping internal ranking.
    """
    def __init__(self, scored_training_data: pd.DataFrame):
        self.llm = Gemma3LLM()
        
        self.embeddings = HuggingFaceEmbeddings(model_name="sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2")
        
        if not scored_training_data.empty:
            metadatas = scored_training_data.apply(
                lambda row: {"neutral": row['neutral'], "score": row['score']}, axis=1
            ).tolist()
            self.vectorstore = FAISS.from_texts(
                texts=scored_training_data['toxic'].tolist(),
                embedding=self.embeddings,
                metadatas=metadatas
            )
            self.retriever = self.vectorstore.as_retriever(search_kwargs={"k": 10})
        else:
            self.retriever = None

    def _rerank_and_select_top_3(self, docs: List) -> List:
        if not docs: return []
        sorted_docs = sorted(docs, key=lambda d: d.metadata.get('score', 0), reverse=True)
        return sorted_docs[:3]

    def _format_docs(self, docs: List) -> str:
        if not docs: return "No examples provided."
        return "Here are some examples of detoxification:\n" + "\n".join([f"Toxic: {d.page_content}\nNeutral: {d.metadata['neutral']}" for d in docs])

    def get_chain(self):
        """
        Returns the fastest possible SOTA chain that generates a single, direct response.
        """
        # A direct prompt asking for one single, high-quality output.
        template = """You are an expert in Tatar text detoxification.
Your task is to rewrite the toxic sentence into a neutral version, preserving the original meaning.
Use the provided high-quality examples as a reference for style and tone.
Respond ONLY with the final neutral sentence.

{context}

Toxic sentence: {input}
Neutral sentence:"""
        
        prompt = PromptTemplate.from_template(template)
        
        # The chain is now as simple as it gets: Retrieve -> Rerank -> Format -> Prompt -> LLM
        if self.retriever:
            chain = (
                {
                    "context": self.retriever | self._rerank_and_select_top_3 | self._format_docs,
                    "input": RunnablePassthrough()
                }
                | prompt
                | self.llm
            )
        else:
            chain = (
                {
                    "context": lambda x: "No examples provided.",
                    "input": RunnablePassthrough()
                }
                | prompt
                | self.llm
            )
            
        return chain
