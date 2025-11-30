import csv

# Load the LLM-processed data
llm_data = {}
with open('ллм.txt', 'r', encoding='utf-8') as f:
    reader = csv.DictReader(f, delimiter='\t')
    for row in reader:
        llm_data[row['id']] = row['tat_detox1']

# Read the original dev_outputs.tsv to preserve structure and fill missing IDs
output_rows = []
with open('dev_outputs.tsv', 'r', encoding='utf-8') as f_in:
    reader = csv.DictReader(f_in, delimiter='\t')
    fieldnames = reader.fieldnames
    
    for row in reader:
        row_id = row['ID']
        # If LLM has a version, use it. Otherwise keep existing (which is polished algorithmic)
        if row_id in llm_data:
            row['tat_detox1'] = llm_data[row_id]
        output_rows.append(row)

# Write the merged result
with open('dev_outputs.tsv', 'w', encoding='utf-8', newline='') as f_out:
    writer = csv.DictWriter(f_out, fieldnames=fieldnames, delimiter='\t')
    writer.writeheader()
    writer.writerows(output_rows)

print(f"Merged {len(llm_data)} LLM responses into dev_outputs.tsv")
