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

## Prerequisites

- Python 3.9 or higher
- [uv](https://docs.astral.sh/uv/) package manager

## Installation

### 1. Install UV

If you don't have `uv` installed, install it first:

```bash
# On macOS and Linux
curl -LsSf https://astral.sh/uv/install.sh | sh

# On Windows
powershell -c "irm https://astral.sh/uv/install.ps1 | iex"
```

### 2. Clone the Repository

```bash
git clone git@github.com:Msakhibullin24/Zaman.git
cd Zaman
```

### 3. Install Dependencies

```bash
uv sync
```

This will:
- Create a virtual environment in `.venv/`
- Install all required dependencies from `pyproject.toml`
- Set up the project for development

## Usage

### Running the Main Pipeline

```bash
uv run python main.py --input_file dev_inputs.tsv --train_file train.tsv --output_file submission.tsv
```

**Arguments:**
*   `--input_file`: Path to the input TSV file containing toxic sentences (default: `dev_inputs.tsv`)
*   `--train_file`: Path to the training TSV file with `tat_toxic` and `tat_detox1` columns (default: `train.tsv`)
*   `--output_file`: Path to save the results (default: `submission.tsv`)

### Testing

Run the simplified test (without RAG, faster):

```bash
uv run python test_simple.py
```

Run the full test pipeline:

```bash
uv run python test_pipeline.py
```

> [!NOTE]
> The first run will download the sentence-transformers model for RAG (~470MB), which may take some time.

## API Configuration

The project uses a custom LLM API endpoint:
- **Endpoint**: `http://83.151.2.114:11434/api/chat`
- **Model**: `theonemarket`

This is configured in `src/llm_wrapper.py` and is used for all LLM operations (translation, detoxification, judging).

## Project Structure

```
.
├── src/
│   ├── llm_wrapper.py      # LLM API wrapper
│   ├── rag_chain.py         # RAG implementation
│   ├── pivot_chain.py       # Pivot translation pipeline
│   ├── judge_chain.py       # Re-ranking judge
│   └── utils.py             # Utility functions
├── main.py                  # Main execution script
├── test_simple.py           # Simple tests (no RAG)
├── test_pipeline.py         # Full pipeline tests
├── pyproject.toml           # Project dependencies
└── README.md                # This file
```

## Development

To add new dependencies:

```bash
uv add package-name
```

To update dependencies:

```bash
uv sync --upgrade
```
