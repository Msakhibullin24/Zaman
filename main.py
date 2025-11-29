import os
import argparse
import pandas as pd
from tqdm import tqdm
from src.utils import load_test_data, load_train_data
from src.rag_chain import RAGChain
from src.pivot_chain import PivotChain
from src.judge_chain import JudgeChain

def main():
    parser = argparse.ArgumentParser(description="Tatar Text Detoxification Pipeline")
    parser.add_argument("--input_file", type=str, default="dummy_train.tsv", help="Path to input TSV file")
    parser.add_argument("--train_file", type=str, default="train.tsv", help="Path to training TSV file (optional)")
    parser.add_argument("--output_file", type=str, default="submission.tsv", help="Path to output TSV file")
    args = parser.parse_args()

    print("Loading data...")
    test_sentences = load_test_data(args.input_file)
    train_data = load_train_data(args.train_file)
    
    print(f"Loaded {len(test_sentences)} test sentences.")
    print(f"Loaded {len(train_data)} training pairs.")

    print("Initializing chains...")
    rag_system = RAGChain(train_data)
    rag_chain = rag_system.get_chain()
    
    pivot_system = PivotChain()
    pivot_chain = pivot_system.get_chain()
    
    judge_system = JudgeChain()
    judge_chain = judge_system.get_chain()

    results = []
    
    print("Processing sentences...")
    for sentence in tqdm(test_sentences):
        try:
            # Approach A: RAG
            # Note: In a real scenario, you might want to run these in parallel
            res_a = rag_chain.invoke({"input": sentence})
            
            # Approach B: Pivot
            res_b = pivot_chain.invoke({"input": sentence})
            
            # Approach C: Judge
            final_res = judge_chain.invoke({
                "original": sentence,
                "candidate_a": res_a,
                "candidate_b": res_b
            })
            
            # Clean up result (remove "Best Candidate:" prefix if present, though LLM should handle it)
            final_res = final_res.replace("Best Candidate:", "").strip()
            
            results.append(final_res)
            
        except Exception as e:
            print(f"Error processing sentence: {sentence[:30]}... Error: {e}")
            results.append(sentence) # Fallback to original

    # Save results
    df = pd.DataFrame({'tat_detox': results})
    df.to_csv(args.output_file, sep='\t', index=False, header=False)
    print(f"Results saved to {args.output_file}")

if __name__ == "__main__":
    main()
