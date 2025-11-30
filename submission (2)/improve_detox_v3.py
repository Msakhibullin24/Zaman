import csv
import re

# Ordered list of replacements.
# Format: (Regex Pattern, Replacement String)
# Patterns are compiled with IGNORECASE.
REPLACEMENT_RULES = [
    # 1. Long Idioms & Phrases (Specific to General)
    (r'\bкутак сырлама\w*', 'юкны сөйләмә'),
    (r'\bкутак\s*баш\w*', 'акылсыз'),
    (r'\bкутакбаш\w*', 'акылсыз'),
    (r'\bбашны сэкм[эә]\w*', 'башны катырма'),
    (r'\bкүт(ен)?не кыстырып', 'тыныч кына'),
    (r'\bкүт(ен)?не кыс', 'тынычлан'),
    (r'\bавыз(ын)?ны яп', 'дәшмә'),
    (r'\bсиди ровно на жопе', 'тыныч утыр'),
    (r'\bиди\s*в\s*жопу', 'югал'),
    (r'\bпошел\s*в\s*жопу', 'югал'),
    (r'\bиди\s*на\s*хуй', 'югал'),
    (r'\bпошел\s*на\s*хуй', 'югал'),
    
    # 2. Russian Profanity (Roots)
    # Blya - catch variations like blyaaaa, blet
    (r'\bбл[яэ][тд]ь?\w*', ''), 
    (r'\bбля+\w*', ''),
    
    # Huy
    (r'\bху[йяеёию]\w*', 'юк'), # Catch huyna, huy...
    (r'\bнахуй\w*', 'кирәкми'),
    (r'\bпохуй\w*', 'барыбер'),
    (r'\bхули\w*', 'нигә'),
    
    # Pizd
    (r'\bп[ие]зд[а-я]*\b', 'начар'), # pizdets -> nachar
    
    # Ahuel (Crazy/Shocked)
    (r'\bахуе[лть]\w*', 'гаҗәпләнде'),
    (r'\bахуеть\w*', 'гаҗәп'),
    
    # Eb (Fuck)
    (r'\bзаеб[аи]сь\b', 'бик яхшы'),
    (r'\bза[еи][бп]\w*', 'ялыктырды'), # zaebal
    (r'\b[её]б[ау]\w*', 'бәр'), # ebnut -> bar (hit)
    (r'\b[её]б\b', 'сук'),
    (r'\bдолбо[её]б\w*', 'акылсыз'),
    (r'\bеблан\w*', 'акылсыз'),
    
    # Suka
    (r'\bс(?:с)?ук[аио]\w*', ' ' ), # delete suka
    (r'\bс(?:с)?учк[аи]\w*', 'тәрбиясез кыз'),
    
    # Insults
    (r'\bпид[оа]р\w*', 'начар кеше'),
    (r'\bгандон\w*', 'начар кеше'),
    (r'\bлох\w*', 'беркатлы'),
    (r'\bчмо\w*', 'тәрбиясез'),
    (r'\bшлюх\w*', 'тәрбиясез кыз'),
    (r'\bтварь\w*', 'начар кеше'),
    (r'\bублюдок\w*', 'начар кеше'),
    (r'\bидиот\w*', 'акылсыз'),
    (r'\bдурак\w*', 'акылсыз'),
    (r'\bдебил\w*', 'акылсыз'),
    (r'\bсволочь\w*', 'начар кеше'),
    (r'\bтормоз\w*', 'акылсыз'),
    (r'\bшалава\w*', 'тәрбиясез кыз'),
    
    # Dirty
    (r'\bговн\w*', 'пычрак'),
    (r'\bгавно\w*', 'пычрак'),
    (r'\bдерьмо\w*', 'пычрак'),
    
    # Body parts (Russian)
    (r'\bжоп[ауеы]\w*', 'арт'),
    
    # 3. Tatar Profanity
    # Kutak
    (r'\bкутак\w*', 'нәрсә'), # Generic replacement
    
    # Kut (Ass) - careful with "kuteru" (lift)
    # Negative lookahead for 'er/ar' immediately after 't'
    (r'\bк[уү]т(?!эр|ер|әр|ар|ү|у|еп|елә|ел)\w*', 'арт'), 
    # Specific cases for kut forms that might slip:
    (r'\bкүтеңне\b', 'артыңны'),
    (r'\bкүте\b', 'арты'),
    
    # Seg (Fuck) - careful with segments
    (r'\bс[еи]г(?!ез|сән)\w*', 'рәнҗет'), # sigez (8) - safe. sig-root -> ranjet
    (r'\bс[еи]к(?:те|кэн|кан|тегез|егез)\w*', 'рәнҗет'),
    
    # Insults
    (r'\bмарж[аые]\w*', 'рус кызы'),
    (r'\bурыс\w*', 'рус'),
    (r'\bдунгыз\w*', 'тәрбиясез'),
    (r'\bчучк[аы]\w*', 'тәрбиясез'),
    (r'\bангыра\w*', 'акылсыз'),
    (r'\bтиле\w*', 'сәер'),
    (r'\bшакшы\w*', 'пычрак'),
    (r'\bимгәк\w*', 'кеше'),
    (r'\bхайван\w*', 'кеше'),
    (r'\bусал\w*', 'кырыс'),
    (r'\bфәхишә\w*', 'тәрбиясез кыз'),
    (r'\bфахишә\w*', 'тәрбиясез кыз'),
    (r'\bсөйрәлчек\w*', 'тәрбиясез кыз'),
    (r'\bб[әэ]т[әэ]к\w*', 'кыз'),
    
    # Specific dangerous short words
    (r'\bам\b', 'кыз'),
    (r'\bамны\b', 'кызны'),
    (r'\bамы\b', 'кызы'),
    
    # Misc
    (r'\bбук\b', 'пычрак'), # buk - shit
    (r'\bблин\b', ' '),
    (r'\bхрен\w*', 'нәрсә'),
]

def detoxify_line(text):
    if not text: return ""
    
    original_text = text
    
    # Apply rules in order
    for pattern, repl in REPLACEMENT_RULES:
        text = re.sub(pattern, repl, text, flags=re.IGNORECASE)
        
    # Cleanup
    text = re.sub(r'\s+', ' ', text)
    text = re.sub(r'\s+([,.!?])', r'\1', text)
    text = text.strip()
    
    # If empty or punctuation only, fallback
    if not text or re.match(r'^[.,!?\s:)]*$', text):
        return "Начар сүз." # (Bad word) - minimal neutral.
        
    return text

def main():
    input_path = 'dev_outputs.tsv' # Reading from previous output to get IDs, but we need original toxic?
    # Wait, dev_outputs.tsv HAS 'tat_toxic'. I should use THAT column.
    
    output_path = 'dev_outputs_v3.tsv'
    
    with open(input_path, 'r', encoding='utf-8') as f_in, \
         open(output_path, 'w', encoding='utf-8', newline='') as f_out:
        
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
            
    print(f"Finished. Processed {count} lines. Saved to {output_path}.")

if __name__ == "__main__":
    main()
