import os
from collections import Counter
import numpy as np
from src.utils import load_test_data, load_train_data
from src.rag_chain import RAGChain
from src.pivot_chain import PivotChain
from src.judge_chain import JudgeChain
from src.delete_chain import DeleteChain

# --- CONFIGURATION ---
NUM_SENTENCES_TO_PROCESS = 100

# --- PATH SETUP ---
try:
    project_root = os.path.dirname(os.path.abspath(__file__))
    customer_data_file = os.path.join(project_root, "dummy_train.tsv")
    rag_training_file = os.path.join(project_root, "rag_training_data.tsv")
except NameError:
    customer_data_file = "dummy_train.tsv"
    rag_training_file = "rag_training_data.tsv"


# --- INITIALIZATION ---
print("=" * 60)
print("      Zaman Detoxification - SOTA Statistics Run      ")
print("=" * 60)

rag_system = RAGChain(training_data=load_train_data(rag_training_file))
rag_chain = rag_system.get_chain()
print("✅ SOTA RAG chain initialized.")

pivot_system = PivotChain()
pivot_chain = pivot_system.get_chain()
print("✅ SOTA Pivot chain initialized.")

delete_system = DeleteChain()
delete_chain = delete_system.get_chain()
print("✅ Delete chain initialized.")

judge_system = JudgeChain()
judge_chain = judge_system.get_chain()
print("✅ SOTA Scoring Judge initialized.\n")


# --- DATA LOADING ---
print(f"Loading toxic sentences from: {customer_data_file}")
all_toxic_sentences = load_test_data(customer_data_file)

if not all_toxic_sentences:
    print("FATAL ERROR: No toxic sentences were loaded. Exiting.")
else:
    sentences_to_process = all_toxic_sentences[:NUM_SENTENCES_TO_PROCESS]
    total_count = len(sentences_to_process)
    print(f"Processing {total_count} sentences...\n")
    
    results = {
        "RAG": {"scores": [], "wins": 0},
        "Pivot": {"scores": [], "wins": 0},
        "Delete": {"scores": [], "wins": 0},
        "Errors": 0
    }
    
    # --- MAIN PROCESSING LOOP ---
    for i, toxic_sentence in enumerate(sentences_to_process):
        print(f"Processing sentence {i+1}/{total_count}...")
        try:
            candidates = {
                "RAG": rag_chain.invoke(toxic_sentence),
                "Pivot": pivot_chain.invoke(toxic_sentence),
                "Delete": delete_chain.invoke(toxic_sentence)
            }
            
            scores = {}
            for name, text in candidates.items():
                score = judge_chain.invoke({"original": toxic_sentence, "candidate": text})
                scores[name] = score
                results[name]["scores"].append(score)
                print(f"  -> {name} score: {score:.2f}")
            
            # Determine the winner (highest score)
            winner_name = max(scores, key=scores.get)
            results[winner_name]["wins"] += 1
            print(f"  -> Winner: {winner_name}")

        except Exception as e:
            print(f"  -> ERROR processing sentence: {e}")
            results["Errors"] += 1

    # --- FINAL STATISTICS ---
    print("\n" + "=" * 60)
    print("      Final SOTA Statistics      ")
    print("=" * 60)
    
    total_processed = total_count - results["Errors"]
    if total_processed > 0:
        print(f"Total sentences evaluated: {total_processed}\n")
        
        # Leaderboard based on wins
        sorted_wins = sorted(results.items(), key=lambda item: item[1].get("wins", 0), reverse=True)
        
        print("--- Win Count Leaderboard ---")
        for name, data in sorted_wins:
            if "wins" in data:
                wins = data["wins"]
                percentage = (wins / total_processed) * 100
                bar = "█" * int(percentage / 2)
                print(f"{name:<10} | {wins:>4} wins | {percentage:5.1f}% | {bar}")
        
        print("\n--- Average Score Analysis ---")
        for name, data in results.items():
            if "scores" in data and data["scores"]:
                avg_score = np.mean(data["scores"])
                print(f"{name:<10} | Average Score: {avg_score:.2f}")

    else:
        print("No sentences were successfully processed.")

print("\n" + "=" * 60)
print("SOTA statistics run finished!")
print("=" * 60)
