# Tatar Text Detoxification

This project implements a Hybrid Ensemble Architecture for detoxifying Tatar text, combining Retrieval-Augmented Generation (RAG) and a Pivot-Translation pipeline, with a final Re-ranking step using an LLM Judge.

## Architecture

1.  **Approach A: RAG (Dynamic Few-Shot)**
    *   Retrieves similar toxic/neutral pairs from a vector store (FAISS).
    *   Uses Gemma 3 to generate a neutral version based on these examples.

2.  **Approach B: Pivot-Translation Pipeline**
    *   Translates Tatar -> Russian (using Gemma 3).
    *   Detoxifies Russian text (using Gemma 3).
    *   Translates Russian (Neutral) -> Tatar (using Gemma 3).

3.  **Approach C: Judge (Re-ranker)**
    *   Evaluates outputs from Approach A and B.
    *   Selects the best candidate based on toxicity, meaning, and grammar.

## Setup

1.  Install dependencies using [uv](https://docs.astral.sh/uv/):
    ```bash
    uv sync
    ```

## Usage

Run the main pipeline:

```bash
uv run python main.py --input_file dev_inputs.tsv --train_file train.tsv --output_file submission.tsv
```

*   `--input_file`: Path to the input TSV file containing toxic sentences (default: `dev_inputs.tsv`).
*   `--train_file`: Path to the training TSV file containing `tat_toxic` and `tat_detox1` columns (default: `train.tsv`).
*   `--output_file`: Path to save the results (default: `submission.tsv`).

## Testing

Run the test pipeline to verify components:

```bash
python test_pipeline.py
```
