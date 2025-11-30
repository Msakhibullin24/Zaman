import os
import pandas as pd
from src.judge_chain import JudgeChain
from tqdm import tqdm

# --- CONFIGURATION ---
try:
    project_root = os.path.dirname(os.path.abspath(__file__))
    INPUT_FILE = os.path.join(project_root, "rag_training_data.tsv")
    OUTPUT_FILE = os.path.join(project_root, "rag_training_data_scored.tsv")
except NameError:
    INPUT_FILE = "rag_training_data.tsv"
    OUTPUT_FILE = "rag_training_data_scored.tsv"


def main():
    """
    Scores the quality of each example in the training data using the JudgeChain.
    """
    print("=" * 60)
    print("      Scoring RAG Training Dataset      ")
    print("=" * 60)

    # 1. Initialize the Judge.
    judge_system = JudgeChain()
    judge_chain = judge_system.get_chain()
    print("✅ Scoring Judge initialized.")

    # 2. Load the training data.
    print(f"\nLoading data from: {INPUT_FILE}")
    try:
        df = pd.read_csv(INPUT_FILE, sep='\t')
        print(f"Successfully loaded {len(df)} rows to score.")
    except FileNotFoundError:
        print(f"FATAL ERROR: Input file not found at {INPUT_FILE}")
        return

    # 3. Score each row.
    scores = []
    print("\nScoring all examples...")
    
    for index, row in tqdm(df.iterrows(), total=df.shape[0], desc="Scoring"):
        toxic_text = row['toxic']
        neutral_text = row['neutral']
        
        # Get the quality score from the judge
        score = judge_chain.invoke({
            "original": toxic_text,
            "candidate": neutral_text
        })
        scores.append(score)

    # 4. Add scores to the DataFrame and save.
    df['score'] = scores
    
    print("\nScoring complete. Saving the new scored dataset...")
    df.to_csv(OUTPUT_FILE, sep='\t', index=False)
    
    print("\n" + "=" * 60)
    print("      Scored Dataset Created Successfully!      ")
    print("=" * 60)
    print(f"File saved as: {OUTPUT_FILE}")
    print("Top 5 examples from the new dataset:")
    print(df.sort_values(by='score', ascending=False).head())


if __name__ == "__main__":
    main()
