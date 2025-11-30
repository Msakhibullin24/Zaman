import csv
import re

# ULTRA version: Combining the successful logic of V1 (0.5964 score)
# with the safety fixes of V3 (to prevent breaking valid words).

REPLACEMENT_RULES = [
    # 1. PHRASES
    (r'\bкутак\s*сырлама\w*', 'юкны сөйләмә'),
    (r'\bкутак\s*баш\w*', 'акылсыз'),
    (r'\bкутакбаш\w*', 'акылсыз'),
    (r'\bбашны\s*с[эә]км[эә]\w*', 'башны катырма'),
    (r'\bкүт(ен)?не\s*кыстырып', 'тыныч кына'),
    (r'\bавыз(ын)?ны\s*яп\b', 'дәшмә'),
    (r'\bсиди\s*ровно\s*на\s*жопе', 'тыныч утыр'),
    
    # 2. RUSSIAN PROFANITY
    # Blya - DELETE (V1 logic)
    (r'\bбл[яэ][тд]ь?\w*', ''), 
    (r'\bбля+\w*', ''),
    
    # Huy - DELETE (V1 logic)
    (r'\bху[йяеёию]\w*', ''), 
    (r'\bнахуй\w*', ''),
    (r'\bпохуй\w*', ''),
    
    # Pizd - DELETE (V1 logic)
    (r'\bп[ие]зд\w*', ''), 
    
    # Eb (Fuck) - DELETE or specific replacements
    (r'\bзаеб[аи]сь\b', 'бик яхшы'), # Keep this as it's positive emotion
    (r'\bза[еи][бп]\w*', 'ялыктырдылар'), # Tired of -> kept from V1
    (r'\b[её]б[ау]\w*', ''), # Delete general fuck verbs (V1 logic)
    (r'\b[её]б\b', ''),      # Delete root
    (r'\bдолбо[её]б\w*', 'кеше'), # Person (V1 logic)
    (r'\bеблан\w*', 'кеше'),
    
    # Suka - DELETE (V1 logic)
    (r'\bс(?:с)?ук[аио]\w*', ''), 
    
    # Insults - NEUTRAL replacements (V1 logic)
    (r'\bпид[оа]р\w*', 'начар кеше'),
    (r'\bгандон\w*', 'начар кеше'),
    (r'\bлох\w*', 'ялгышучы'), # V1 used 'ялгышучы'
    (r'\bчмо\w*', 'начар кеше'),
    (r'\bшлюх\w*', 'начар кыз'), # V1 used 'начар кыз'
    
    # Scat
    (r'\bговн\w*', 'начар әйбер'), # V1 used 'нач ар әйбер' (typo fixed to 'начар әйбер')
    (r'\bгавно\w*', 'начар әйбер'),
    (r'\bжоп[ауеы]\w*', 'арт'), # V1 used 'арт'
    
    # 3. TATAR PROFANITY
    
    # Kutak - DELETE (V1 logic)
    (r'\bкутак\w*', ''), 
    
    # Kut (Ass) - Safe replacement
    # Use V3 safety: exclude kuteru/kutaru
    (r'\bк[уү]т(?![әэе]р|[аы]р|әр|ер)\w*', 'арт'),
    
    # Seg (Fuck) - Safe replacement
    # Use V3 safety: exclude sigez
    (r'\bс[еи]г(?!ез|сән)\w*', 'рәнҗет'), # V1 used 'рәнҗет'
    (r'\bс[еи]к(?:те|кән|кан|тегез|егез|еп)\w*', 'рәнҗет'),
    
    # Insults
    (r'\bмарж[аые]\w*', 'рус кызы'), # V1
    (r'\bурыс\w*', 'рус'), # V1
    (r'\bдунгыз\w*', 'кеше'), # V1 used 'кеше'
    (r'\bчучк[аы]\w*', 'кеше'), # V1 used 'кеше'
    (r'\bангыра\w*', 'белмәүче'), # V1 used 'белмәүче' (This was key!)
    (r'\bтиле\w*', 'сәер'), # V1 used 'сәер'
    (r'\bшакшы\w*', 'начар'), # V1 used 'начар'
    (r'\bимгәк\w*', 'кеше'), # V1
    (r'\bхайван\w*', 'кеше'), # V1
    
    # Short dangerous words - STRICT \b BOUNDARIES
    (r'\bб[әэ]т[әэ]к\w*', 'кыз'),
    (r'\bам\b', 'кыз'),
    
    # Misc
    (r'\bбук\b', 'пычрак'), # V1
    (r'\bблин\b', ''), # V1 deleted this
    (r'\bхрен\w*', 'нәрсә'), # V1
]

def detoxify_line(text):
    if not text: return ""
    
    # Apply rules
    for pattern, repl in REPLACEMENT_RULES:
        text = re.sub(pattern, repl, text, flags=re.IGNORECASE)
        
    # Cleanup
    text = re.sub(r'\s+', ' ', text)
    text = re.sub(r'\s+([,.!?])', r'\1', text)
    text = text.strip()
    
    if not text or re.match(r'^[.,!?\s:)]*$', text):
        return "Мин риза түгел." 
        
    return text

def main():
    input_path = 'dev_outputs.tsv' # Assuming this is restored or accessible
    # If dev_outputs.tsv is missing, I will try to read dev_outputs_v2.tsv as source
    # But I need to write to dev_outputs.tsv for the user to use.
    
    output_path = 'dev_outputs_ultra.tsv'
    
    print(f"Processing...")
    
    try:
        f_in = open('dev_outputs.tsv', 'r', encoding='utf-8')
    except FileNotFoundError:
        print("dev_outputs.tsv not found, trying dev_outputs_v2.tsv")
        f_in = open('dev_outputs_v2.tsv', 'r', encoding='utf-8')
        
    with f_in, open(output_path, 'w', encoding='utf-8', newline='') as f_out:
        reader = csv.DictReader(f_in, delimiter='\t')
        fieldnames = reader.fieldnames
        
        writer = csv.DictWriter(f_out, fieldnames=fieldnames, delimiter='\t')
        writer.writeheader()
        
        count = 0
        for row in reader:
            toxic = row['tat_toxic']
            detox = detoxify_line(toxic)
            row['tat_detox1'] = detox
            writer.writerow(row)
            count += 1
            
    print(f"Done. {count} rows.")

if __name__ == "__main__":
    main()
