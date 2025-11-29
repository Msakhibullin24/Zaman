# Zaman: SOTA Tatar Text Detoxification System

This project implements a state-of-the-art system for detoxifying text in the Tatar language. The final architecture is a robust **Cascade Fallback System** that prioritizes quality while ensuring high reliability.

## Final Architecture: Cascade Fallback

The system uses a multi-layered approach to guarantee the best possible result:

1.  **Primary Model (SOTA RAG):** By default, the system uses a highly advanced Retrieval-Augmented Generation (RAG) chain. This model incorporates modern techniques like **Chain-of-Thought (CoT)** prompting and an internal **Scoring-based Ranking** to produce the highest quality, context-aware detoxification.

2.  **Fallback Model (Dictionary Deletion):** If the primary RAG model fails for any reason (e.g., LLM error, network issue), the system **automatically and seamlessly** switches to a simple and 100% reliable dictionary-based deletion method.

This architecture ensures both maximum quality and extreme reliability, providing a result in virtually all circumstances.

## Implemented SOTA Techniques (PAN 2025)

This project was upgraded based on findings from recent text detoxification research, incorporating several advanced techniques:

-   **Chain-of-Thought (CoT) Prompting:** Both the RAG and (now deprecated) Pivot chains were upgraded to use CoT. The model is instructed to first `Identify` toxic parts, then `Reason` about why they are toxic, and only then `Detoxify` the text. This improves semantic preservation.
-   **Scoring-based Judge:** The final judge and the internal RAG ranker were upgraded to use a weighted scoring mechanism. Candidates are evaluated on `Style Transfer`, `Content Preservation`, and `Fluency` to produce a quantitative quality score.
-   **Lexicon-Guided Generation:** The (now deprecated) Pivot chain was enhanced to guide the LLM by explicitly pointing out toxic words found in the original text. While the Pivot approach was ultimately unsuccessful, this technique was part of the research.

## How to Run

### 1. Installation

This project uses `uv` for package management.

```bash
# Install dependencies and create a virtual environment
uv sync
```

### 2. Run the Final Production Demo

This script demonstrates the final, robust `FinalChain` with its cascade fallback logic. It processes the first 10 sentences from the customer's data file.

```bash
uv run python test_full.py
```

### 3. Run the Statistical Analysis

This script runs a comprehensive benchmark on the first 100 sentences to evaluate the performance of different models (`RAG`, `Pivot`, `Delete`) using the scoring-based judge. **Warning: This is very time-consuming.**

```bash
uv run python test_statistics.py
```

## Project Structure

```
.
├── src/
│   ├── final_chain.py       # ✅ The final, production-ready robust chain
│   ├── rag_chain.py         # SOTA RAG model with CoT and ranking
│   ├── judge_chain.py       # SOTA Scoring-based Judge
│   ├── delete_chain.py      # Simple and reliable dictionary-based chain
│   ├── llm_wrapper.py       # LLM API wrapper
│   └── utils.py             # Data loading utilities
├── test_full.py             # Demo script for the final system
├── test_statistics.py       # Benchmarking and statistics script
├── rag_training_data.tsv    # Few-shot examples for the RAG model
├── dummy_train.tsv          # Customer's input data file
├── pyproject.toml           # Project dependencies
└── README.md                # This file
```
