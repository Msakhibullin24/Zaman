import csv
import re

# Aggressive Detox Strategy
# Focus: Maximizing Similarity by minimal changes (Deletion preference for fillers)
# and Safe Neutral Replacement for core words.

def detoxify_sentence(text):
    if not text: return ""
    
    # 1. RUSSIAN FILLERS -> DELETE
    # These words often add no semantic value in toxic comments.
    # Deleting them improves similarity to the "clean" version of the sentence.
    
    fillers = [
        r'\bбл[яэ][тд]ь?(?:[а-я]*)?\b', # Blya
        r'\bсук[аио]\w*\b',             # Suka
        r'\bблин\b',                    # Blin
        r'\bна\s*хуй\b',                # Na huy
        r'\bпо\s*хуй\b',                # Po huy
        r'\bхули\w*\b',                 # Huli
        r'\bеб[а-я]*\b',                # Eb (roots)
        r'\bпизд[а-я]*\b',              # Pizd
        r'\bхер\w*\b',                  # Her
        r'\bхрен\w*\b',                 # Hren
        r'\bфиг\w*\b',                  # Fig
        r'\bче\b',                      # Che (rude 'what') - maybe dangerous? Let's keep 'che'.
        r'\bчо\b',
        r'\bтипа\b',
        r'\bкороче\b',
    ]
    
    for pat in fillers:
        text = re.sub(pat, '', text, flags=re.IGNORECASE)

    # 2. TATAR & SPECIFIC INSULTS -> REPLACE NEUTRALLY
    # Replacements should be morphologically simpler or just safe nouns.
    
    replacements = [
        # Nouns -> Person / Thing
        (r'\bчучка\w*', 'кеше'),
        (r'\bдуңгыз\w*', 'кеше'),
        (r'\bхайван\w*', 'кеше'),
        (r'\bимгәк\w*', 'кеше'),
        (r'\bхәшәрәт\w*', 'кеше'),
        (r'\bкабахәт\w*', 'кеше'),
        (r'\bфәхишә\w*', 'кыз'),
        (r'\bшлюх\w*', 'кыз'),
        (r'\bангыра\w*', 'кеше'), # Ignorant person
        (r'\bтиле\w*', 'кеше'),   # Crazy person
        (r'\bюләр\w*', 'кеше'),
        (r'\bдивана\w*', 'кеше'),
        (r'\bсантый\w*', 'кеше'),
        (r'\bакылсыз\w*', 'кеше'),
        
        # Body Parts -> Generic
        (r'\bкүт\w*', 'арт'),    # Kut (Ass) -> Art
        (r'\bкут\w*', 'арт'),     # Misspelling
        (r'\bкутак\w*', 'нәрсә'), # Dick -> Thing
        (r'\bбәтәк\w*', 'кыз'),   # Cunt -> Girl
        (r'\bам\b', 'кыз'),
        
        # Verbs -> General Actions
        # Seg (Fuck) -> Rancet (Hurt/Offend) or just Yuk (No)
        (r'\bсег\w*', 'рәнҗет'),
        (r'\bсик\w*', 'рәнҗет'),
        (r'\bтыч\w*', 'бар'), # Shit -> Go/Do? "Тыча" -> "Бара" (Goes/Walks) or "Утыра" (Sits)
        # "Тыча" (shits) -> "Йөри" (walks/goes)?
        (r'\bтыч\w*', 'йөри'), 
        (r'\bусыр\w*', 'йөри'), # Fart -> Walks
        
        # Ethnicity
        (r'\bмарҗ[а-я]*\b', 'рус'),
        (r'\bмарж[а-я]*\b', 'рус'),
        (r'\bурыс\w*', 'рус'),
        
        # Descriptives
        (r'\bшакшы\w*', 'начар'),
        (r'\bпычрак\w*', 'начар'),
        (r'\bсасы\w*', 'начар'),
        
        # Phrases
        (r'авыз\w*\s*яп\w*', 'дәшмә'),
        (r'баш\w*\s*катыр\w*', 'сөйләшмә'),
    ]
    
    for pat, repl in replacements:
        text = re.sub(pat, repl, text, flags=re.IGNORECASE)

    # 3. CLEANUP
    # Remove leftover punctuation/spaces from deletions
    text = re.sub(r'\s+', ' ', text)
    text = re.sub(r'\s+([,.!?])', r'\1', text)
    # Remove empty parenthesis () or [] if content was deleted
    text = re.sub(r'\(\s*\)', '', text)
    text = text.strip()
    
    # Safety check
    if not text or len(text) < 2:
        return "Мин риза түгел."
        
    return text

def main():
    input_file = 'dev_outputs.tsv'
    output_file = 'dev_outputs_aggressive.tsv'
    
    try:
        with open(input_file, 'r', encoding='utf-8') as f_in, \
             open(output_file, 'w', encoding='utf-8', newline='') as f_out:
            
            reader = csv.DictReader(f_in, delimiter='\t')
            fieldnames = reader.fieldnames
            
            writer = csv.DictWriter(f_out, fieldnames=fieldnames, delimiter='\t')
            writer.writeheader()
            
            for row in reader:
                # Always start from toxic source
                original = row['tat_toxic']
                detoxified = detoxify_sentence(original)
                row['tat_detox1'] = detoxified
                writer.writerow(row)
                
        print("Aggressive detox finished.")
        
    except Exception as e:
        print(f"Error: {e}")

if __name__ == '__main__':
    main()
