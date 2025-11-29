import os
from src.utils import load_train_data
from src.rag_chain import RAGChain
from src.delete_chain import DeleteChain

class FinalChain:
    """
    The final, production-ready chain using a Cascade Fallback strategy.
    It tries the best model (RAG) first, and falls back to the most reliable one (Delete) on error.
    """
    def __init__(self):
        print("Initializing FinalChain with Cascade Fallback...")
        self.is_initialized = False
        try:
            # 1. Initialize the primary (best) chain
            project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
            rag_training_file = os.path.join(project_root, "rag_training_data.tsv")
            rag_data = load_train_data(rag_training_file)
            self._rag_system = RAGChain(training_data=rag_data)
            self._rag_chain = self._rag_system.get_chain()
            print("✅ Primary chain (RAG) loaded successfully.")

            # 2. Initialize the fallback (most reliable) chain
            self._delete_system = DeleteChain()
            self._delete_chain = self._delete_system.get_chain()
            print("✅ Fallback chain (Delete) loaded successfully.")
            
            self.is_initialized = True
            print("FinalChain is ready.")

        except Exception as e:
            print(f"🔥 FATAL ERROR during FinalChain initialization: {e}")

    def detoxify(self, text: str) -> str:
        """
        Detoxifies the input text using the Cascade Fallback strategy.
        """
        if not self.is_initialized:
            return "Система детоксикации не инициализирована из-за ошибки."

        try:
            # 1. Attempt to use the best model first
            print("  -> Attempting primary model (RAG)...")
            result = self._rag_chain.invoke(text)
            print("  -> RAG model succeeded.")
            return result
        except Exception as e:
            # 2. If RAG fails, log the error and use the fallback model
            print(f"⚠️ WARNING: RAG chain failed. Error: {e}")
            print("  -> Switching to fallback model (Delete)...")
            try:
                result = self._delete_chain.invoke(text)
                print("  -> Delete model succeeded.")
                return result
            except Exception as e2:
                # 3. If even the fallback fails, return a generic error message
                print(f"🔥 CRITICAL: Fallback chain (Delete) also failed. Error: {e2}")
                return "К сожалению, не удалось обработать сообщение."
