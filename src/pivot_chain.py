from langchain_core.runnables import RunnableLambda, RunnablePassthrough
from src.llm_wrapper import Gemma3LLM
from langchain_core.prompts import PromptTemplate
from src.delete_chain import DeleteChain
import re

class PivotChain:
    """
    An SOTA-inspired PivotChain using both Lexicon-Guided Generation and Chain-of-Thought.
    """
    def __init__(self):
        self.llm = Gemma3LLM()
        self._lexicon = DeleteChain()

    def _find_toxic_words(self, text: str) -> list:
        """Finds all toxic words from our lexicon in the given text."""
        found_words = self._lexicon.pattern.findall(text)
        return found_words if found_words else ["(none identified)"]

    def _extract_final_answer(self, text: str) -> str:
        """Extracts only the final detoxified sentence from a CoT output."""
        # Find the text that comes after "Detoxified:"
        match = re.search(r"Detoxified:\s*(.*)", text, re.DOTALL | re.IGNORECASE)
        if match:
            return match.group(1).strip()
        return text # Fallback to returning the whole text if pattern fails

    def translate(self, text: str, src_lang: str, tgt_lang: str) -> str:
        template = """Translate the text from {src_lang} to {tgt_lang}. Respond only with the translated text."""
        prompt = PromptTemplate.from_template(template)
        chain = prompt | self.llm
        return chain.invoke({ "src_lang": src_lang, "tgt_lang": tgt_lang, "text": text })

    def get_chain(self):
        
        def to_russian(text: str) -> dict:
            return {
                "russian_text": self.translate(text, "Tatar", "Russian"),
                "original_text": text
            }
            
        def to_tatar(text: str) -> str:
            return self.translate(text, "Russian", "Tatar")
            
        # Chain-of-Thought + Lexicon-Guided Prompt
        detox_template = """You are an expert in Russian text detoxification. Your task is to rewrite a toxic Russian sentence into a neutral version.
Follow these steps and write down your thinking process:
1. Identify: What are the toxic parts of the sentence? The original Tatar sentence contained these potentially toxic words: {toxic_words_list}.
2. Reason: Why is this sentence toxic? (e.g., insult, threat, profanity).
3. Detoxify: Rewrite the sentence in a neutral or constructive way, preserving the core message.

Use the following format for your response:
Identify: [Your analysis of toxic parts]
Reason: [Your reasoning]
Detoxify: [The final neutral Russian sentence]

Toxic Russian sentence: {russian_text}
"""
        
        detox_prompt = PromptTemplate.from_template(detox_template)
        
        chain = (
            RunnableLambda(to_russian)
            | RunnablePassthrough.assign(
                toxic_words_list=lambda x: self._find_toxic_words(x["original_text"])
            )
            | detox_prompt 
            | self.llm
            | RunnableLambda(self._extract_final_answer) # Extract only the final sentence
            | RunnableLambda(to_tatar)
        )
        
        return chain
