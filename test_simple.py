import os
from src.llm_wrapper import Gemma3LLM
from src.pivot_chain import PivotChain
from src.judge_chain import JudgeChain
from src.rag_chain import RAGChain

# --- Test 1: Direct LLM Call ---
print("=" * 50)
print("Test 1: Testing direct LLM API call")
print("=" * 50)
llm = Gemma3LLM()
response = llm.invoke("Привет, как дела?")
print(f"LLM Response: {response}\n")


# --- Test 2: Pivot Chain (Backtranslation Detoxification) ---
print("=" * 50)
print("Test 2: Testing Pivot Chain (Tatar -> Rus -> Detox -> Tatar)")
print("=" * 50)
pivot_system = PivotChain()
pivot_chain = pivot_system.get_chain()
test_input_tatar = "Син дуңгыз!"
print(f"Input (Tatar): {test_input_tatar}")
detoxified_tatar = pivot_chain.invoke(test_input_tatar)
print(f"Pivot Chain Output (Detoxified Tatar): {detoxified_tatar}\n")


# --- Test 3: Judge Chain ---
print("=" * 50)
print("Test 3: Testing Judge Chain")
print("=" * 50)
judge_system = JudgeChain()
judge_chain = judge_system.get_chain()
judge_result = judge_chain.invoke({
    "original": "Син дуңгыз!",
    "candidate_a": "Син бик начар кеше.",
    "candidate_b": "Сез яхшы кеше түгел."
})
print(f"Judge Chain - Best Candidate: {judge_result}\n")


# --- Test 4: RAG Chain (Zero-Shot Fallback) ---
print("=" * 50)
print("Test 4: Testing RAG Chain (Zero-Shot Fallback)")
print("=" * 50)
# We pass empty training data to test the zero-shot fallback mechanism
rag_system_zero_shot = RAGChain(training_data=[])
rag_chain_zero_shot = rag_system_zero_shot.get_chain()
rag_input_tatar = "Ахмак!"
print(f"Input (Tatar): {rag_input_tatar}")
rag_detoxified_tatar = rag_chain_zero_shot.invoke(rag_input_tatar)
print(f"RAG Chain (Zero-Shot) Output: {rag_detoxified_tatar}\n")


print("=" * 50)
print("Simple tests completed!")
print("=" * 50)
