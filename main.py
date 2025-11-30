import argparse
import pandas as pd
from tqdm import tqdm
from src.final_chain import FinalChain

def main():
    parser = argparse.ArgumentParser(description="Tatar Text Detoxification Pipeline")
    parser.add_argument("--input_file", type=str, default="dummy_train.tsv", help="Path to input TSV file")
    parser.add_argument("--output_file", type=str, default="submission.tsv", help="Path to output TSV file")
    parser.add_argument("--mode", type=str, default="fast", choices=["fast", "best"], help="Quality mode")
    args = parser.parse_args()

    print(f"Loading data from {args.input_file}...")
    try:
        # Explicitly specifying encoding='utf-8' to avoid Windows cp1251 issues
        df = pd.read_csv(args.input_file, sep='\t', encoding='utf-8')
    except UnicodeDecodeError:
        print("UTF-8 decoding failed, trying default...")
        try:
            df = pd.read_csv(args.input_file, sep='\t')
        except Exception as e:
            print(f"Error loading file: {e}")
            return
    except Exception as e:
        print(f"Error loading file: {e}")
        return
        
    if 'tat_toxic' not in df.columns:
        print("Error: Column 'tat_toxic' not found in input file.")
        return
    
    print(f"Loaded {len(df)} test sentences.")

    print("Initializing FinalChain...")
    final_chain = FinalChain(quality_mode=args.mode)
    
    if not final_chain.is_initialized:
        print("Error: FinalChain failed to initialize.")
        return

    results = []
    
    print("Processing sentences...")
    # Iterate over DataFrame rows
    for index, row in tqdm(df.iterrows(), total=df.shape[0]):
        sentence = row['tat_toxic']
        try:
            detoxified = final_chain.detoxify(sentence)
        except Exception as e:
            print(f"Error processing sentence: {sentence[:30]}... Error: {e}")
            detoxified = sentence # Fallback to original
            
        results.append(detoxified)

    # Add the results as a new column
    df['tat_detox1'] = results
    
    # Ensure only the required columns are saved in the correct order
    # Check if ID exists, if not, maybe create it or just save what we have
    cols_to_save = ['ID', 'tat_toxic', 'tat_detox1']
    if 'ID' not in df.columns:
        # If input didn't have ID, we can't invent it reliably for submission if strict, 
        # but let's assume inputs for submission usually have it.
        # If missing, we'll just save available cols + detox
        cols_to_save = [c for c in df.columns if c != 'tat_detox1'] + ['tat_detox1']
    
    # Filter to keep only relevant columns if they exist
    final_cols = [c for c in cols_to_save if c in df.columns]
    submission_df = df[final_cols]

    # Save results with header and explicit utf-8 encoding
    submission_df.to_csv(args.output_file, sep='\t', index=False, encoding='utf-8')
    print(f"Results saved to {args.output_file}")

if __name__ == "__main__":
    main()
