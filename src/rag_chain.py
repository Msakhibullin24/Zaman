from langchain_community.vectorstores import FAISS
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_core.prompts import PromptTemplate
from langchain_core.runnables import RunnablePassthrough, RunnableLambda
from src.llm_wrapper import Gemma3LLM
from typing import List, Tuple

class RAGChain:
    def __init__(self, training_data: List[Tuple[str, str]]):
        self.embeddings = HuggingFaceEmbeddings(model_name="sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2")
        self.llm = Gemma3LLM()
        
        if training_data:
            texts = [t[0] for t in training_data]
            metadatas = [{"neutral": t[1]} for t in training_data]
            self.vectorstore = FAISS.from_texts(texts, self.embeddings, metadatas=metadatas)
            self.retriever = self.vectorstore.as_retriever(search_kwargs={"k": 3})
        else:
            self.vectorstore = None
            self.retriever = None

    def format_docs(self, docs):
        return "\n\n".join([f"Toxic: {d.page_content}\nNeutral: {d.metadata['neutral']}" for d in docs])

    def get_chain(self):
        template = """You are an expert in Tatar text detoxification. 
Rewrite the following toxic Tatar sentence into a neutral version while preserving the original meaning.

{context}

Toxic: {input}
Neutral:"""
        
        prompt = PromptTemplate.from_template(template)
        
        if self.retriever:
            rag_chain = (
                {"context": self.retriever | self.format_docs, "input": RunnablePassthrough()}
                | prompt
                | self.llm
            )
        else:
            # Zero-shot fallback
            zero_shot_template = """You are an expert in Tatar text detoxification. 
Rewrite the following toxic Tatar sentence into a neutral version while preserving the original meaning.

Toxic: {input}
Neutral:"""
            prompt = PromptTemplate.from_template(zero_shot_template)
            rag_chain = (
                {"input": RunnablePassthrough()}
                | prompt
                | self.llm
            )
            
        return rag_chain
