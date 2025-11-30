import csv
import re

def detoxify_sentence(text):
    if not text: return ""
    
    # FIX: Handle punctuation glue (e.g., "word.blya") by replacing dot with dot-space temporarily?
    # Better: Use regex that doesn't rely on strictly whitespace boundaries for fillers.
    # Or just replace dots with spaces? No, structure matters.
    
    # 1. RUSSIAN FILLERS -> DELETE (More aggressive regex)
    fillers = [
        r'бл[яэ][тд]ь?(?:[а-я]*)?', # Blya (anywhere?) No, unsafe.
        r'\bбл[яэ][тд]ь?(?:[а-я]*)?\b',
        r'(?<=[.,!?])бл[яэ][тд]ь?', # Blya after punctuation
        r'бл[яэ][тд]ь?(?=[.,!?])', # Blya before punctuation
        
        r'\bсук[аио]\w*\b',
        r'\bблин\b',
        r'\bна\s*хуй\b',
        r'\bпо\s*хуй\b',
        r'\bхули\w*\b',
        r'\bеб[а-я]*\b',
        r'\bпизд[а-я]*\b',
        r'\bхер\w*\b',
        r'\bхрен\w*\b',
        r'\bхуйн[а-я]*\b', # Huinya specifically
        r'\bхуй\b',        # Huy exact
    ]
    
    for pat in fillers:
        text = re.sub(pat, '', text, flags=re.IGNORECASE)

    # 2. TATAR & SPECIFIC INSULTS -> REPLACE NEUTRALLY
    replacements = [
        (r'\bчучка\w*', 'кеше'),
        (r'\bдуңгыз\w*', 'кеше'),
        (r'\bхайван\w*', 'кеше'),
        (r'\bимгәк\w*', 'кеше'),
        (r'\bангыра\w*', 'кеше'),
        (r'\bтиле\w*', 'кеше'),
        (r'\bакылсыз\w*', 'кеше'),
        
        (r'\bкүт\w*', 'арт'), (r'\bкут\w*', 'арт'),
        (r'\bкутак\w*', 'нәрсә'),
        (r'\bбәтәк\w*', 'кыз'),
        (r'\bам\b', 'кыз'),
        
        (r'\bсег\w*', 'рәнҗет'),
        (r'\bсик\w*', 'рәнҗет'),
        
        (r'\bмарҗ[а-я]*\b', 'рус'),
        (r'\bмарж[а-я]*\b', 'рус'),
        (r'\bурыс\w*', 'рус'),
        
        (r'\bшакшы\w*', 'начар'),
        (r'\bпычрак\w*', 'начар'),
        (r'\bсасы\b', 'начар'),
        (r'\bбук\w*', 'пычрак'),
        
        (r'авыз\w*\s*яп\w*', 'дәшмә'),
    ]
    
    for pat, repl in replacements:
        text = re.sub(pat, repl, text, flags=re.IGNORECASE)

    # 3. CLEANUP
    text = re.sub(r'\s+', ' ', text)
    text = re.sub(r'\s+([,.!?])', r'\1', text)
    text = text.strip()
    
    if not text or len(text) < 2:
        return "Мин риза түгел."
        
    return text

def main():
    # Read from dev_outputs.tsv (which has tat_toxic)
    # But wait, dev_outputs.tsv was just overwritten with 'aggressive'.
    # tat_toxic column is UNCHANGED, so we can safely re-read it.
    
    input_file = 'dev_outputs.tsv'
    output_file = 'dev_outputs_polished.tsv'
    
    with open(input_file, 'r', encoding='utf-8') as f_in, \
         open(output_file, 'w', encoding='utf-8', newline='') as f_out:
        
        reader = csv.DictReader(f_in, delimiter='\t')
        fieldnames = reader.fieldnames
        
        writer = csv.DictWriter(f_out, fieldnames=fieldnames, delimiter='\t')
        writer.writeheader()
        
        for row in reader:
            original = row['tat_toxic']
            detoxified = detoxify_sentence(original)
            row['tat_detox1'] = detoxified
            writer.writerow(row)
            
    print("Polished detox finished.")

if __name__ == '__main__':
    main()
