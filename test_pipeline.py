import os
import sys
from src.utils import load_test_data, load_train_data
from src.rag_chain import RAGChain
from src.pivot_chain import PivotChain
from src.judge_chain import JudgeChain

# Mocking heavy imports if they fail (for testing logic before full install)
# But since we are waiting for install, we expect them to work.

def test_pipeline():
    print("Testing pipeline components...")
    
    # 1. Test Data Loading
    train_data = load_train_data("dummy_train.tsv")
    print(f"Loaded {len(train_data)} training pairs.")
    assert len(train_data) == 3
    
    # 2. Test RAG Chain
    print("Initializing RAG Chain...")
    try:
        rag_system = RAGChain(train_data)
        rag_chain = rag_system.get_chain()
        res_a = rag_chain.invoke({"input": "Син начар кеше!"})
        print(f"RAG Output: {res_a}")
    except Exception as e:
        print(f"RAG Chain failed: {e}")

    # 3. Test Pivot Chain
    print("Initializing Pivot Chain...")
    try:
        pivot_system = PivotChain()
        pivot_chain = pivot_system.get_chain()
        # Note: This will try to download NLLB if not cached, might take time or fail if no internet/space
        # For this test, we might want to mock the translation if it's too heavy
        res_b = pivot_chain.invoke({"input": "Син начар кеше!"})
        print(f"Pivot Output: {res_b}")
    except Exception as e:
        print(f"Pivot Chain failed: {e}")

    # 4. Test Judge Chain
    print("Initializing Judge Chain...")
    try:
        judge_system = JudgeChain()
        judge_chain = judge_system.get_chain()
        final_res = judge_chain.invoke({
            "original": "Син начар кеше!",
            "candidate_a": "Simulated RAG output",
            "candidate_b": "Simulated Pivot output"
        })
        print(f"Judge Output: {final_res}")
    except Exception as e:
        print(f"Judge Chain failed: {e}")

if __name__ == "__main__":
    test_pipeline()
