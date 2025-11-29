import pandas as pd
from typing import List, Tuple, Optional

def load_test_data(file_path: str) -> List[str]:
    """Loads the test data (toxic sentences) from a TSV file."""
    try:
        df = pd.read_csv(file_path, sep='\t')
        if 'tat_toxic' in df.columns:
            return df['tat_toxic'].tolist()
        else:
            # Fallback if no header or different format
            return df.iloc[:, 1].tolist() # Assuming 2nd column is toxic
    except Exception as e:
        print(f"Error loading test data: {e}")
        return []

def load_train_data(file_path: str) -> List[Tuple[str, str]]:
    """Loads training pairs (Toxic, Neutral) from a TSV file."""
    try:
        df = pd.read_csv(file_path, sep='\t')
        if 'tat_toxic' in df.columns and 'tat_detox1' in df.columns:
            # Filter out rows where detox is missing
            df = df.dropna(subset=['tat_toxic', 'tat_detox1'])
            return list(zip(df['tat_toxic'], df['tat_detox1']))
        return []
    except Exception as e:
        print(f"Warning: Could not load training data from {file_path}. {e}")
        return []
