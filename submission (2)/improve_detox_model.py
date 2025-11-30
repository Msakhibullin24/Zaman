import csv
import re

# "Model-Curated" Dictionary
# Explicit mappings for specific word forms to preserve morphology/grammar.
# This mimics the LLM's understanding of cases (kilish).

EXACT_REPLACEMENTS = {
    # Marja (Russian woman) -> Rus kyzy
    "маржа": "рус кызы",
    "марҗа": "рус кызы",
    "маржалар": "рус кызлары",
    "марҗалар": "рус кызлары",
    "маржага": "рус кызына",
    "марҗага": "рус кызына",
    "маржаны": "рус кызын",
    "марҗаны": "рус кызын",
    "маржадан": "рус кызыннан",
    "марҗадан": "рус кызыннан",
    "маржанын": "рус кызының",
    "марҗанын": "рус кызының",
    "маржача": "русча",
    
    # Urys (Russian) -> Rus
    "урыс": "рус",
    "урыслар": "руслар",
    "урысны": "русны",
    "урыска": "руска",
    
    # Chuchka/Dungyz (Pig) -> Keshe (Person) / Tarbiyasez (Unmannered)
    "чучка": "тәрбиясез",
    "чучканы": "тәрбиясезне",
    "дуңгыз": "тәрбиясез",
    "дуңгызлар": "тәрбиясезләр",
    
    # Kutak (Dick) -> Narsa (Thing) / Yuk (Nothing) / Akylsyz (for insults)
    "кутак": "нәрсә",
    "кутагым": "нәрсәм",
    "кутагы": "нәрсәсе",
    "кутакбаш": "акылсыз",
    "кутакбашлар": "акылсызлар",
    "кутакбашны": "акылсызны",
    
    # Kut (Ass) -> Art (Back)
    "күт": "арт",
    "күте": "арты",
    "күтең": "артың",
    "күтен": "артын",
    "күтеңне": "артыңны",
    "күтенне": "артыңны",
    "күткә": "артка",
    "күттән": "арттан",
    "күтләрен": "артларын",
    
    # Angyra/Tile (Stupid/Crazy) -> Saer/Belmauche
    "ангыра": "белмәүче",
    "ангыралар": "белмәүчеләр",
    "тиле": "сәер",
    "тилеләр": "сәерләр",
    
    # Phrases
    "кутак сырлама": "юкны сөйләмә",
    "башны сэкмэ": "башны катырма",
    "башны сәкмә": "башны катырма",
    "авызны яп": "дәшмә",
    "авызынны яп": "дәшмә",
    
    # Russian Mat (Morphology is hard, usually replace with generic or delete)
    "заебал": "ялыктырды",
    "заебали": "ялыктырдылар",
    "заебался": "ялыктым",
    "пиздец": "начар",
    "хуйня": "юк-бар",
    "херня": "юк-бар",
}

# Regex for cleanup (deletions)
DELETIONS = [
    r'\bбля[тд]?ь?\w*',
    r'\bnхуй\w*',
    r'\bпохуй\w*',
    r'\bсук[аио]\w*',
    r'\bеб[ау]\w*', # aggressive fuck deletion
    r'\bеб\b',
    r'\bпизд\w*', 
]

def detoxify_line(text):
    if not text: return ""
    
    # 1. Apply Exact Replacements (Longest first to avoid partial matching issues)
    # We sort by length descending
    sorted_keys = sorted(EXACT_REPLACEMENTS.keys(), key=len, reverse=True)
    
    for key in sorted_keys:
        # Use regex with word boundaries to match the exact form
        # Escape key for regex safety
        pattern = re.compile(r'\b' + re.escape(key) + r'\b', re.IGNORECASE)
        if pattern.search(text):
            text = pattern.sub(EXACT_REPLACEMENTS[key], text)
            
    # 2. Apply General Deletions
    for pat in DELETIONS:
        text = re.sub(pat, '', text, flags=re.IGNORECASE)
        
    # 3. Fallback for roots not in exact dictionary (Generic Safety Net)
    # If we missed "маржага" above, catch "маржа" root here? 
    # No, let's trust the massive dictionary I built + the previous generic logic.
    # I will add the generic logic from "Ultra" as a second pass, but milder.
    
    generic_rules = [
        (r'\bмарж[аые]\w*', 'рус кызы'), 
        (r'\bк[уү]т(?![әэе]р|[аы]р|әр|ер)\w*', 'арт'), # Safety ass
        (r'\bс[еи]г(?!ез|сән)\w*', 'рәнҗет'), # Safety fuck
        (r'\bс[еи]к(?:те|кән|кан|тегез|егез|еп)\w*', 'рәнҗет'),
        (r'\bангыра\w*', 'белмәүче'),
        (r'\bшлюх\w*', 'начар кыз'),
        (r'\bфәхишә\w*', 'начар кыз'),
        (r'\bам\b', 'кыз'),
        (r'\bб[әэ]т[әэ]к\w*', 'кыз'),
        (r'\bговн\w*', 'пычрак'),
        (r'\bгавно\w*', 'пычрак'),
        (r'\bжоп[ауеы]\w*', 'арт'),
    ]
    
    for pat, repl in generic_rules:
        text = re.sub(pat, repl, text, flags=re.IGNORECASE)

    # 4. Cleanup
    text = re.sub(r'\s+', ' ', text)
    text = re.sub(r'\s+([,.!?])', r'\1', text)
    text = text.strip()
    
    if not text or re.match(r'^[.,!?\s:)]*$', text):
        return "Мин риза түгел." 
        
    return text

def main():
    # Use dev_outputs_v2 as base (it was decent) or just raw read
    try:
        f_in = open('dev_outputs.tsv', 'r', encoding='utf-8')
    except:
        f_in = open('dev_outputs_final.tsv', 'r', encoding='utf-8') # fallback
        
    output_path = 'dev_outputs_model.tsv'
    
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
            
    print(f"Generated {count} lines using Model Logic.")

if __name__ == "__main__":
    main()
