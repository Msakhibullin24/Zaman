import re
from typing import List, Tuple
from langchain_community.vectorstores import FAISS
from langchain_core.prompts import PromptTemplate
from langchain_core.runnables import RunnablePassthrough
from langchain_huggingface import HuggingFaceEmbeddings
from src.llm_wrapper import Gemma3LLM

class RAGChain:
    """
    The FAST, streamlined RAGChain that makes a single LLM call.
    This is used for the default 'fast' mode.
    """
    def __init__(self, training_data: List[Tuple[str, str]]):
        self.llm = Gemma3LLM()
        
        self.embeddings = HuggingFaceEmbeddings(model_name="sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2")
        if training_data and isinstance(training_data[0], tuple):
            self.vectorstore = FAISS.from_texts([t[0] for t in training_data], self.embeddings, metadatas=[{"neutral": t[1]} for t in training_data])
            self.retriever = self.vectorstore.as_retriever(search_kwargs={"k": 3})
        else:
            self.retriever = None

    def _format_docs(self, docs: List) -> str:
        if not docs:
            return "No examples provided."
        return "Here are some examples of detoxification:\n" + "\n".join([f"Toxic: {d.page_content}\nNeutral: {d.metadata['neutral']}" for d in docs])

    def get_chain(self):
        """
        Returns a simple and fast RAG chain that generates a single response.
        """
        template = """You are an expert in Tatar text detoxification.
Your task is to rewrite the toxic sentence into a neutral version, preserving the original meaning.
Use the provided examples as a reference for style and tone.
Respond ONLY with the final neutral sentence.

{context}

Toxic sentence: {input}
Neutral sentence:"""
        
        prompt = PromptTemplate.from_template(template)
        
        if self.retriever:
            chain = (
                {
                    "context": self.retriever | self._format_docs,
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
