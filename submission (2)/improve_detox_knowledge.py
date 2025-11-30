import csv
import re

# Knowledge-based Detoxification
# Strategy:
# 1. Aggressive normalization of Russian mat (phonetic matching).
# 2. Grammatically aware replacement for Tatar roots.
# 3. Context preservation.

def get_replacements():

    return [

        # --- Russian Mat (Phonetic/Regex) ---

        # Blya

        (r'\bбл[яэ][тд]ь?(?:[а-я]*)?\b', ''),

        (r'\bбля\b', ''),

        

        # Huy

        (r'\bна\s*хуй\w*', 'кирәкми'),

        (r'\bпо\s*хуй\w*', 'барыбер'),

        (r'\bхули\w*', 'нигә'),

        (r'\bни\s*хуя\b', 'бернәрсә дә'),

        (r'\bху[йяеёию]\w*', 'юк'),

        

        # Pizd

        (r'\bпизд[еи]ц\w*', 'начар'),

        (r'\bпизд[а-я]*\b', 'начарлык'),

        

        # Eb (Fuck)

        (r'\bзаеб[аи]л\w*', 'ялыктырды'),

        (r'\bзаеб[аи]ли\w*', 'ялыктырдылар'), # Explicit plural

        (r'\bзаипали\w*', 'ялыктырдылар'), # Misspelling

        (r'\bдолбо[её]б\w*', 'ахмак'),

        (r'\bеб[а-я]*\b', 'сук'),

        

        # Suka

        (r'\bс(?:с)?ук[аио]\w*', ''),

        

        # --- Tatar Profanity (Morphology Aware) ---

        

        # 1. KÜT (Ass) -> ART (Back/Behind)

        # Match both Cyrillic 'ү' and 'у' (misspelling)

        (r'\bк[уү]т\b', 'арт'),

        (r'\bк[уү]те\b', 'арты'),

        (r'\bк[уү]тне\b', 'артны'),

        (r'\bк[уү]ткә\b', 'артка'),

        (r'\bк[уү]ттән\b', 'арттан'),

        (r'\bк[уү]тең\b', 'артың'),

        (r'\bк[уү]теңне\b', 'артыңны'),

        (r'\bк[уү]тенә\b', 'артына'), # kütenä -> artyna

        (r'\bк[уү]тенэ\b', 'артына'), # kütenä (misspelled e)

        (r'\bк[уү]тләр\b', 'артлар'),

        # Catch-all safe (exclude 'kuteru' - lift)

        (r'\bк[уү]т(?![әэе]р|[аы]р|әр|ер)\w*', 'арт'),



        # 2. KUTAK (Dick) -> NÄRSÄ (Thing)

        (r'\bкутакбаш\w*', 'ахмак'),

        (r'\bкутак\w*', 'нәрсә'),

        

        # 3. SEG (Fuck) -> RÄNCET (Offend/Hurt)

        (r'\bсег\b', 'рәнҗет'),

        (r'\bсегә\b', 'рәнҗетә'),

        (r'\bсегеп\b', 'рәнҗетеп'),

        (r'\bсегән\b', 'рәнҗеткән'),

        (r'\bсекте\b', 'рәнҗетте'),

        (r'\bсегеш\b', 'мөнәсәбәт'),

        (r'\bсегешә\b', 'талаша'),

        # Catch-all

        (r'\bсег(?=[әеү]|м|с|р)\w*', 'рәнҗет'), 

        (r'\bсик(?=[әеү]|м|с|р)\w*', 'рәнҗет'),

        

        # 4. INSULTS

        (r'\bангыра\w*', 'белмәүче'),

        (r'\bтиле\w*', 'сәер'),

        (r'\bдуңгыз\w*', 'кеше'),

        (r'\bчучка\w*', 'кеше'),

        (r'\bмарҗ[а-я]*\b', 'рус кызы'),

        (r'\bмарж[а-я]*\b', 'рус кызы'),

        (r'\bурыс\w*', 'рус'),

        

        # 5. Phrase cleanup

        (r'\bавызны\s*яп\w*', 'дәшмә'),

        (r'\bбашны\s*сәкмә\w*', 'башны катырма'),

        (r'\bблин\b', ''),

        (r'\bбук\b', 'пычрак'),

    ]



def detoxify_line(text):

    if not text: return ""

    

    # Apply replacements with explicit IGNORECASE

    for pat, repl in get_replacements():

        text = re.sub(pat, repl, text, flags=re.IGNORECASE) # Fix flags here
        
    # Post-processing cleanup
    text = re.sub(r'\s+', ' ', text)
    text = re.sub(r'\s+([,.!?])', r'\1', text)
    text = text.strip()
    
    # Fluency safety: If we deleted everything (e.g. only "Blya!"), return neutral filler
    if not text or len(text) < 2:
        return "Мин риза түгел." # "I disagree"
        
    return text

def main():
    # Read from Задание.txt (original inputs) if possible to match IDs correctly
    # But simple way is to use current dev_outputs.tsv
    
    input_path = 'dev_outputs.tsv' 
    output_path = 'dev_outputs_knowledge.tsv'
    
    with open(input_path, 'r', encoding='utf-8') as f_in, \
         open(output_path, 'w', encoding='utf-8', newline='') as f_out:
        
        reader = csv.DictReader(f_in, delimiter='\t')
        fieldnames = reader.fieldnames
        
        writer = csv.DictWriter(f_out, fieldnames=fieldnames, delimiter='\t')
        writer.writeheader()
        
        for row in reader:
            # We MUST use the 'tat_toxic' column as source
            toxic = row['tat_toxic']
            detox = detoxify_line(toxic)
            row['tat_detox1'] = detox
            writer.writerow(row)
            
    print("Knowledge-based detox complete.")

if __name__ == "__main__":
    main()
