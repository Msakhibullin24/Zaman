import os
import pandas as pd
from src.final_chain import FinalChain
from tqdm import tqdm

# --- CONFIGURATION ---
# Set the desired quality mode:
# - "fast": (Default) Uses a streamlined RAG for high speed.
# - "best": Uses the full SOTA RAG for maximum quality (very slow).
QUALITY_MODE = "fast"

# --- PATH SETUP ---
try:
    project_root = os.path.dirname(os.path.abspath(__file__))
    CUSTOMER_DATA_FILE = os.path.join(project_root, "dummy_train.tsv")
    SUBMISSION_FILE_NAME = os.path.join(project_root, "submission.tsv")
except NameError:
    CUSTOMER_DATA_FILE = "dummy_train.tsv"
    SUBMISSION_FILE_NAME = "submission.tsv"


def main():
    print("=" * 60)
    print("      Generating Final Submission File      ")
    print(f"      (Quality Mode: {QUALITY_MODE})      ")
    print("=" * 60)

    # 1. Initialize the final chain with the selected quality mode.
    final_chain = FinalChain(quality_mode=QUALITY_MODE)
    if not final_chain.is_initialized:
        print("\nFATAL: Could not run because the chain failed to initialize.")
        return

    # 2. Load the customer's data file.
    print(f"\nLoading data from: {CUSTOMER_DATA_FILE}")
    try:
        df = pd.read_csv(CUSTOMER_DATA_FILE, sep='\t')
        print(f"Successfully loaded {len(df)} rows to process.")
    except FileNotFoundError:
        print(f"FATAL ERROR: Input file not found at {CUSTOMER_DATA_FILE}")
        return

    # 3. Process each row.
    results = []
    print("\nProcessing all rows...")
    
    for index, row in tqdm(df.iterrows(), total=df.shape[0], desc="Detoxifying"):
        toxic_text = row['tat_toxic']
        detoxified_text = final_chain.detoxify(toxic_text)
        
        if not detoxified_text or "ошибк" in detoxified_text.lower():
            detoxified_text = toxic_text
        
        results.append({
            'ID': row['ID'],
            'tat_toxic': toxic_text,
            'tat_detox1': detoxified_text
        })

    # 4. Save the submission file.
    print("\nProcessing complete. Saving the submission file...")
    submission_df = pd.DataFrame(results)
    submission_df = submission_df[['ID', 'tat_toxic', 'tat_detox1']]
    submission_df.to_csv(SUBMISSION_FILE_NAME, sep='\t', index=False)
    
    print("\n" + "=" * 60)
    print("      Submission File Created Successfully!      ")
    print("=" * 60)
    print(f"File saved as: {SUBMISSION_FILE_NAME}")
    print("\nIMPORTANT: Remember to create a .zip archive containing this single .tsv file for submission.")


if __name__ == "__main__":
    main()
