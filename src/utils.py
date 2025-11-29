import pandas as pd
from typing import List, Tuple

def load_test_data(file_path: str) -> List[str]:
    """
    Loads the test data (toxic sentences) from a TSV file provided by the customer.
    It specifically looks for the 'tat_toxic' column.
    """
    try:
        # Use sep='\t' for tab-separated files.
        df = pd.read_csv(file_path, sep='\t', engine='python')
        
        if 'tat_toxic' in df.columns:
            # Drop rows where the toxic sentence is missing and return the list.
            return df.dropna(subset=['tat_toxic'])['tat_toxic'].tolist()
        else:
            print(f"ERROR in load_test_data: Column 'tat_toxic' not found in {file_path}")
            return []
            
    except Exception as e:
        print(f"Error loading test data from {file_path}: {e}")
        return []

def load_train_data(file_path: str) -> List[Tuple[str, str]]:
    """
    Loads training pairs (Toxic, Neutral) from a TSV file for RAG.
    This requires 'toxic' and 'neutral' columns.
    """
    try:
        df = pd.read_csv(file_path, sep='\t', engine='python')
        
        if 'toxic' in df.columns and 'neutral' in df.columns:
            df = df.dropna(subset=['toxic', 'neutral'])
            return list(zip(df['toxic'], df['neutral']))
        else:
            # This function is not intended for the customer's test file.
            return []
            
    except Exception:
        # Silently fail if the file is not a valid training file.
        return []
