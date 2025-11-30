import os
import pandas as pd
from src.final_chain import FinalChain
from tqdm import tqdm

# --- CONFIGURATION ---
# This script is hardcoded to use the BEST quality mode to beat the leaderboard.
QUALITY_MODE = "best"

# --- PATH SETUP ---
try:
    project_root = os.path.dirname(os.path.abspath(__file__))
    # We read the file the user wants to improve.
    INPUT_FILE = os.path.join(project_root, "dev_outputs.tsv") 
    # We write to a new file to signify this is the final attempt.
    SUBMISSION_FILE_NAME = os.path.join(project_root, "final_submission.tsv")
except NameError:
    INPUT_FILE = "dev_outputs.tsv"
    SUBMISSION_FILE_NAME = "final_submission.tsv"


def main():
    """
    Generates the final submission file using the highest quality settings
    by reprocessing an existing submission file.
    """
    print("=" * 60)
    print("      Regenerating Submission for LEADERBOARD      ")
    print(f"      (Mode: {QUALITY_MODE} - MAX QUALITY)      ")
    print("=" * 60)

    # 1. Initialize the final chain with the BEST quality mode.
    final_chain = FinalChain(quality_mode=QUALITY_MODE)
    if not final_chain.is_initialized:
        print("\nFATAL: Could not run because the chain failed to initialize.")
        return

    # 2. Load the input file to reprocess.
    print(f"\nLoading data from: {INPUT_FILE}")
    try:
        df = pd.read_csv(INPUT_FILE, sep='\t')
        print(f"Successfully loaded {len(df)} rows to improve.")
    except FileNotFoundError:
        print(f"FATAL ERROR: Input file not found at {INPUT_FILE}")
        return

    # 3. Process each row.
    results = []
    print("\nReprocessing all rows for MAX QUALITY. This will be very slow.")
    
    for index, row in tqdm(df.iterrows(), total=df.shape[0], desc="Beating the Leaderboard"):
        toxic_text = row['tat_toxic']
        detoxified_text = final_chain.detoxify(toxic_text)
        
        if not detoxified_text or "ошибк" in detoxified_text.lower():
            detoxified_text = toxic_text
        
        results.append({
            'ID': row['ID'],
            'tat_toxic': toxic_text,
            'tat_detox1': detoxified_text
        })

    # 4. Save the new and improved submission file.
    print("\nProcessing complete. Saving the final submission file...")
    submission_df = pd.DataFrame(results)
    submission_df = submission_df[['ID', 'tat_toxic', 'tat_detox1']]
    submission_df.to_csv(SUBMISSION_FILE_NAME, sep='\t', index=False)
    
    print("\n" + "=" * 60)
    print("      Final Submission File Created Successfully!      ")
    print("=" * 60)
    print(f"File saved as: {SUBMISSION_FILE_NAME}")
    print("\nThis is our best shot. Good luck!")


if __name__ == "__main__":
    main()
