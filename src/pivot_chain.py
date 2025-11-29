from langchain_core.runnables import RunnableLambda, RunnablePassthrough
from src.llm_wrapper import Gemma3LLM
from langchain_core.prompts import PromptTemplate

class PivotChain:
    def __init__(self):
        self.llm = Gemma3LLM()

    def translate(self, text, src_lang, tgt_lang):
        # Using Gemma 3 for translation
        template = """Translate the following text from {src_lang} to {tgt_lang}.
Text: {text}
Translation:"""
        prompt = PromptTemplate.from_template(template)
        chain = prompt | self.llm
        return chain.invoke({"src_lang": src_lang, "tgt_lang": tgt_lang, "text": text})

    def get_chain(self):
        
        def to_russian(text):
            return self.translate(text, "Tatar", "Russian")
            
        def to_tatar(text):
            return self.translate(text, "Russian", "Tatar")
            
        detox_template = """You are an expert in Russian text detoxification.
Rewrite the following toxic Russian sentence into a neutral version.

Toxic: {input}
Neutral:"""
        
        detox_prompt = PromptTemplate.from_template(detox_template)
        
        # Chain: Tat -> Rus -> Detox (LLM) -> Tat
        chain = (
            RunnableLambda(to_russian)
            | {"input": RunnablePassthrough()} 
            | detox_prompt 
            | self.llm 
            | RunnableLambda(to_tatar)
        )
        
        return chain
