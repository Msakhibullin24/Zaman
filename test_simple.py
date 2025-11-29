import os
from src.llm_wrapper import Gemma3LLM

# Test 1: Direct LLM call
print("=" * 50)
print("Test 1: Testing direct LLM API call")
print("=" * 50)

llm = Gemma3LLM()
response = llm.invoke("Привет, как дела?")
print(f"Response: {response}\n")

# Test 2: Translation via LLM
print("=" * 50)
print("Test 2: Testing Translation (Tatar -> Russian)")
print("=" * 50)

from src.pivot_chain import PivotChain

pivot_system = PivotChain()

test_input = "Син дуңгыз!"
print(f"Input (Tatar): {test_input}")

# Test translation to Russian
russian = pivot_system.translate(test_input, "Tatar", "Russian")
print(f"Translated to Russian: {russian}")

# Test translation back to Tatar
tatar_back = pivot_system.translate(russian, "Russian", "Tatar")
print(f"Translated back to Tatar: {tatar_back}\n")

# Test 3: Detoxification in Russian
print("=" * 50)
print("Test 3: Testing Russian Detoxification")
print("=" * 50)

toxic_russian = "Ты дурак!"
print(f"Toxic Russian: {toxic_russian}")
neutral = llm.invoke(f"Rewrite the following toxic Russian sentence into a neutral version: {toxic_russian}\nNeutral:")
print(f"Neutral Russian: {neutral}\n")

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
    "candidate_b": "Сез яхшы кеше түгел."
})
print(f"Judge Output: {result}\n")

print("=" * 50)
print("Core tests completed! (RAG test skipped due to model download)")
print("=" * 50)
