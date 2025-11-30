import os
import pandas as pd
from src.rule_based_chain import RuleBasedChain
from src.delete_chain import DeleteChain

class FinalChain:
    """
    The final, production-ready chain.
    Now uses the RuleBasedChain (Regex) as the primary engine because it achieves
    significantly better scores (Toxicity: ~0.79, Similarity: ~0.88) compared to the RAG approach.
    """
    def __init__(self, quality_mode: str = "fast"):
        print(f"Initializing FinalChain in '{quality_mode}' mode (using RuleBasedChain)...")
        self.mode = quality_mode
        self.is_initialized = False
        try:
            # Since the rule-based approach is both fast and high-quality, 
            # we use it for both modes.
            self._primary_chain = RuleBasedChain()
            print("✅ Primary chain (RuleBasedChain) loaded.")

            # Initialize the fallback chain
            self._delete_system = DeleteChain()
            self._delete_chain = self._delete_system.get_chain()
            print("✅ Fallback chain (Delete) loaded successfully.")
            
            self.is_initialized = True
            print("FinalChain is ready.")

        except Exception as e:
            print(f"🔥 FATAL ERROR during FinalChain initialization: {e}")

    def detoxify(self, text: str) -> str:
        if not self.is_initialized:
            return "Система детоксикации не инициализирована из-за ошибки."
        try:
            # print(f"  -> Attempting primary model ({self.mode} mode)...")
            result = self._primary_chain.invoke(text)
            return result
        except Exception as e:
            print(f"⚠️ WARNING: Primary chain ({self.mode} mode) failed. Error: {e}")
            print("  -> Switching to fallback model (Delete)...")
            try:
                result = self._delete_chain.invoke(text)
                print("  -> Delete model succeeded.")
                return result
            except Exception as e2:
                print(f"🔥 CRITICAL: Fallback chain also failed. Error: {e2}")
                return "К сожалению, не удалось обработать сообщение."
