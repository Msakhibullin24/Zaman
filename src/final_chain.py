import os
import pandas as pd
from src.rag_chain import RAGChain          # Fast version
from src.sota_rag_chain import SotaRAGChain # Best quality version
from src.delete_chain import DeleteChain

class FinalChain:
    """
    The final, production-ready chain with a quality mode selector.
    - 'fast' mode (default): Uses a streamlined RAG for high speed.
    - 'best' mode: Uses the full SOTA RAG with a large, scored dataset for maximum quality.
    """
    def __init__(self, quality_mode: str = "fast"):
        print(f"Initializing FinalChain in '{quality_mode}' mode...")
        self.mode = quality_mode
        self.is_initialized = False
        try:
            project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
            
            if self.mode == "best":
                # Load the large, pre-scored dataset for the best mode
                scored_training_file = os.path.join(project_root, "rag_training_data_large_scored.tsv")
                print(f"Loading scored dataset from: {scored_training_file}")
                scored_data = pd.read_csv(scored_training_file, sep='\t')
                print(f"✅ Loaded {len(scored_data)} scored examples.")
                primary_system = SotaRAGChain(scored_training_data=scored_data)
                print("✅ Primary chain (SOTA RAG) loaded.")
            else:
                # Load the small, initial dataset for the fast mode
                initial_training_file = os.path.join(project_root, "rag_training_data.tsv")
                print(f"Loading initial dataset from: {initial_training_file}")
                initial_data = pd.read_csv(initial_training_file, sep='\t')
                primary_system = RAGChain(training_data=list(initial_data.itertuples(index=False, name=None)))
                print("✅ Primary chain (Fast RAG) loaded.")
            
            self._primary_chain = primary_system.get_chain()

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
            print(f"  -> Attempting primary model ({self.mode} mode)...")
            result = self._primary_chain.invoke(text)
            print(f"  -> {self.mode.upper()} model succeeded.")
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
