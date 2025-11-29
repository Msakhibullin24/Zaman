import os
from src.llm_wrapper import Gemma3LLM

# Test 1: Direct LLM call
print("=" * 50)
print("Test 1: Testing direct LLM API call")
print("=" * 50)

llm = Gemma3LLM()
response = llm.invoke("Привет, как дела?")
print(f"Response: {response}\n")

# Test 2: RAG Chain
print("=" * 50)
print("Test 2: Testing RAG Chain")
print("=" * 50)

from src.utils import load_train_data
from src.rag_chain import RAGChain

train_data = load_train_data("dummy_train.tsv")
print(f"Loaded {len(train_data)} training pairs")

rag_system = RAGChain(train_data)
rag_chain = rag_system.get_chain()

test_input = "Син дуңгыз!"
print(f"Input: {test_input}")
result = rag_chain.invoke(test_input)
print(f"RAG Output: {result}\n")

# Test 3: Pivot Chain
print("=" * 50)
print("Test 3: Testing Pivot Chain")
print("=" * 50)

from src.pivot_chain import PivotChain

pivot_system = PivotChain()
pivot_chain = pivot_system.get_chain()

test_input = "Син дуңгыз!"
print(f"Input: {test_input}")
result = pivot_chain.invoke(test_input)
print(f"Pivot Output: {result}\n")

# Test 4: Judge Chain
print("=" * 50)
print("Test 4: Testing Judge Chain")
print("=" * 50)

from src.judge_chain import JudgeChain

judge_system = JudgeChain()
judge_chain = judge_system.get_chain()

result = judge_chain.invoke({
    "original": "Син дуңгыз!",
    "candidate_a": "Син бик начар кеше.",
    "candidate_b": "Вы плохой человек."
})
print(f"Judge Output: {result}\n")

print("=" * 50)
print("All tests completed!")
print("=" * 50)
