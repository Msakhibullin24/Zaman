import csv
import json

def convert_tsv_to_json(input_tsv_path, output_json_path):
    data = []
    with open(input_tsv_path, 'r', encoding='utf-8') as tsv_file:
        reader = csv.DictReader(tsv_file, delimiter='\t')
        for row in reader:
            data.append({
                "id": row["ID"],
                "tat_toxic": row["tat_toxic"]
            })

    with open(output_json_path, 'w', encoding='utf-8') as json_file:
        json.dump(data, json_file, ensure_ascii=False, indent=2)

    print(f"Successfully converted '{input_tsv_path}' to '{output_json_path}'.")

if __name__ == "__main__":
    input_tsv = 'dev_outputs.tsv'
    output_json = 'toxic_texts.json'
    convert_tsv_to_json(input_tsv, output_json)
