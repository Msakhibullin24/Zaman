import os
from src.utils import load_test_data
from src.final_chain import FinalChain

# --- CONFIGURATION ---
try:
    project_root = os.path.dirname(os.path.abspath(__file__))
    customer_data_file = os.path.join(project_root, "dummy_train.tsv")
except NameError:
    customer_data_file = "dummy_train.tsv"

NUM_SENTENCES_TO_PROCESS = 10


# --- MAIN EXECUTION ---
print("=" * 60)
print("      Zaman Detoxification - Final Cascade Fallback Demo      ")
print("=" * 60)

# 1. Initialize the final, robust chain.
# All complex logic (RAG, fallback to Delete) is hidden inside.
final_chain = FinalChain()

if not final_chain.is_initialized:
    print("\nFATAL: Could not run demo because the chain failed to initialize.")
else:
    # 2. Load the toxic sentences.
    print(f"\nLoading toxic sentences from: {customer_data_file}")
    toxic_sentences = load_test_data(customer_data_file)

    if not toxic_sentences:
        print("ERROR: No toxic sentences were loaded.")
    else:
        print(f"Successfully loaded {len(toxic_sentences)} sentences.")
        print(f"Processing the first {NUM_SENTENCES_TO_PROCESS} sentences...\n")
        
        # 3. Process each sentence using the simple 'detoxify' method.
        for i, toxic_sentence in enumerate(toxic_sentences[:NUM_SENTENCES_TO_PROCESS]):
            print(f"--- Sentence {i+1}/{NUM_SENTENCES_TO_PROCESS} ---")
            print(f"Original: {toxic_sentence}")
            
            # The call is simple and safe. The chain handles all complexity internally.
            detoxified_sentence = final_chain.detoxify(toxic_sentence)
            
            print(f"Result:   {detoxified_sentence}\n")

print("=" * 60)
print("Final Demo finished!")
print("=" * 60)
