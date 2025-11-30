import csv
import re

# "Gemini" Logic - simulating high-quality human/LLM rewriting
# Focusing on Semantic Equivalence (Similarity) + Fluency

WORD_MAP = {
    # ANIMALS / INSULTS
    "чучка": "пычрак",      # Pig -> Dirty (better semantic fit for 'fat pig' context -> fat & dirty/messy)
    "чучканы": "пычракны",
    "дуңгыз": "пычрак",
    "дуңгызлар": "кешеләр", # Pigs -> People (context: "tege dungyzlar" -> "tege kesheler")
    "хайван": "кеше",       # Animal -> Person
    "хайваннар": "кешеләр",
    "имгәк": "кеше",
    "хәшәрәт": "кеше",
    "ангыра": "уйламый",    # Stupid -> Doesn't think / Thoughtless
    "тиле": "кызык",        # Crazy -> Funny/Interesting (softening)
    "юләр": "кызык",
    "акылсыз": "белмәүче",  # Mindless -> Unknowing
    "кутакбаш": "юләр",     # Dickhead -> Fool

    # BODY PARTS
    "күт": "арт",
    "күте": "арты",
    "күтең": "артың",
    "күтне": "артны",
    "күткә": "артка",
    "күттән": "арттан",
    "куте": "арты",
    "кутен": "артын",
    "кутенне": "артыңны",
    "кутак": "нәрсә",      # Dick -> Thing
    "бәтәк": "кыз",        # Cunt -> Girl
    "ам": "кыз",
    
    # VERBS (The hardest part - needs tense matching)
    "сегә": "рәнҗетә",     # Fucks -> Offends
    "сегеп": "рәнҗетеп",
    "сегеш": "талаш",      # Sex/Fight -> Quarrel
    "сегешә": "талаша",
    "сегешергә": "талашырга",
    "сигә": "рәнҗетә",
    "сигеп": "рәнҗетеп",
    "тыча": "бара",        # Shits -> Goes (slang) or 'utyra' (sits)
    "тычып": "утырып",     # Shitting -> Sitting
    "усыра": "утыра",      # Farts -> Sits
    "усырып": "утырып",
    
    # ETHNICITY
    "марҗа": "рус кызы",
    "марҗалар": "рус кызлары",
    "урыс": "рус",
    
    # SCAT
    "бук": "пычрак",
    "говно": "пычрак",
    "хуйня": "юк-бар",     # Bullshit -> Nonsense
    
    # MISC
    "заебал": "туйдырды",  # Tired -> Fed up (Tuydyrdy is native Tatar for 'fed up')
    "заебали": "туйдырдылар",
    "блин": "ич",          # Darn -> Emphatic particle 'ich'
    "бля": " ",            # Delete
}

def detoxify_line(text):
    if not text: return ""
    
    # 1. Handle Idioms First
    text = re.sub(r'(?i)кутак\s*сырлама', 'юкны сөйләмә', text)
    text = re.sub(r'(?i)баш\s*катырма', 'сөйләшмә', text)
    text = re.sub(r'(?i)сиди\s*ровно\s*на\s*жопе', 'тыныч утыр', text)
    
    # 2. Tokenize (simple split to handle exact word mapping)
    # This avoids regex partial matches like "Dzhamshed" hitting "am"
    
    tokens = re.split(r'(\W+)', text) # Split by non-word chars, keeping delimiters
    
    new_tokens = []
    for token in tokens:
        low_token = token.lower()
        
        # Check exact map
        if low_token in WORD_MAP:
            # Match case
            replacement = WORD_MAP[low_token]
            if token.isupper(): replacement = replacement.upper()
            elif token[0].isupper(): replacement = replacement.capitalize()
            new_tokens.append(replacement)
            continue
            
        # Check Russian Roots (StartsWith)
        if low_token.startswith("бля"):
            new_tokens.append("") # Delete
            continue
        if low_token.startswith("сук"):
             new_tokens.append("")
             continue
        if low_token.startswith("хуй"):
            # Check if it's exactly 'хуй' -> yuk
            if low_token == "хуй": new_tokens.append("юк")
            else: new_tokens.append("юк") # Huyna -> Yuk
            continue
        if low_token.startswith("пизд"):
            new_tokens.append("начар")
            continue
        if low_token.startswith("еб"):
            # Check if not 'eb' legitimate words (rare in Tatar/Russian context here)
            new_tokens.append("сук")
            continue
        if low_token == "нахуй" or low_token == "похуй":
             new_tokens.append("")
             continue
             
        # Check Tatar Roots (StartsWith - dangerous but necessary for agglutination)
        # KUT (Ass)
        if low_token.startswith("күт") or low_token.startswith("кут"):
             # Exclude kuteru/kutaru
             if "күтәр" in low_token or "күтәр" in low_token or "кутар" in low_token or "кутер" in low_token:
                 new_tokens.append(token) # Keep safe
             else:
                 # Try to map endings?
                 # Lazy approach: Root -> Art + keep approximate ending?
                 # Hard to reconstruct ending. Use generic 'арт'.
                 new_tokens.append("арт")
             continue
             
        # If no match, keep original
        new_tokens.append(token)
        
    result = "".join(new_tokens)
    
    # 3. Cleanup
    result = re.sub(r'\s+', ' ', result)
    result = re.sub(r'\s+([,.!?])', r'\1', result)
    result = result.strip()
    
    if not result or len(result) < 2:
        return "Мин риза түгел."
        
    return result

def main():
    input_path = 'dev_outputs.tsv'
    output_path = 'dev_outputs_gemini.tsv'
    
    # We assume dev_outputs.tsv exists and has the source column
    try:
        f_in = open(input_path, 'r', encoding='utf-8')
    except:
        # Fallback if previous step failed
        f_in = open('dev_outputs_polished.tsv', 'r', encoding='utf-8')

    with f_in, open(output_path, 'w', encoding='utf-8', newline='') as f_out:
        reader = csv.DictReader(f_in, delimiter='\t')
        fieldnames = reader.fieldnames
        
        writer = csv.DictWriter(f_out, fieldnames=fieldnames, delimiter='\t')
        writer.writeheader()
        
        for row in reader:
            original = row['tat_toxic']
            detox = detoxify_line(original)
            row['tat_detox1'] = detox
            writer.writerow(row)
            
    print("Gemini detox complete.")

if __name__ == "__main__":
    main()
