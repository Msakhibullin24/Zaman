import csv
import re

# Improved regex patterns with strict word boundaries for short words
# and broader matching for unambiguous explicit words.

# Placeholder for "word boundary" that works well with Cyrillic custom alphabet if needed,
# but standard \b usually works in Py3 for Unicode words. 
# To be ultra-safe against "Джамшед" -> "Джкызшед", we rely on \b.

REPLACEMENT_RULES = [
    # 1. PHRASES (Idioms) - Highest Priority
    (r'\bкутак\s*сырлама\w*', 'юкны сөйләмә'),
    (r'\bкутак\s*баш\w*', 'акылсыз'),
    (r'\bкутакбаш\w*', 'акылсыз'),
    (r'\bбашны\s*с[эә]км[эә]\w*', 'башны катырма'),
    (r'\bкүт(ен)?не\s*кыстырып', 'тыныч кына'),
    (r'\bкүт(ен)?не\s*кыс\b', 'тынычлан'),
    (r'\bавыз(ын)?ны\s*яп\b', 'дәшмә'),
    (r'\bсиди\s*ровно\s*на\s*жопе', 'тыныч утыр'),
    (r'\bиди\s*в\s*жопу', 'югал'),
    (r'\bпошел\s*в\s*жопу', 'югал'),
    (r'\bиди\s*на\s*хуй', 'югал'),
    (r'\bпошел\s*на\s*хуй', 'югал'),
    
    # 2. RUSSIAN PROFANITY
    # Roots that are almost always bad, can match prefixes/suffixes casually
    
    # Blya - full word or clear particle
    (r'\bбл[яэ][тд]ь?(?:ми)?\b', ''),
    (r'\bбля+\b', ''),
    
    # Huy - dangerous, ensure it's the root
    (r'\bху[йяеёию](?![a-z])\w*', 'юк'), # huy... but not accidental match?
    (r'\bнахуй\w*', 'кирәкми'),
    (r'\bпохуй\w*', 'барыбер'),
    (r'\bхули\b', 'нигә'),
    
    # Pizd
    (r'\bп[ие]зд\w*', 'начар'), # pizdec, pizda...
    
    # Eb (Fuck)
    (r'\bзаеб[аи]сь\b', 'бик яхшы'),
    (r'\bза[еи][бп]\w*', 'ялыктырды'),
    (r'\b[её]б[ау]\w*', 'бәр'), 
    (r'\b[её]б\b', 'сук'),
    (r'\bдолбо[её]б\w*', 'акылсыз'),
    (r'\bеблан\w*', 'акылсыз'),
    (r'\bебан\w*', 'акылсыз'),
    
    # Suka
    (r'\bс(?:с)?ук[аио]\b', ''), # delete "suka"
    (r'\bс(?:с)?ук[аио]р\w*', ''), # sukar (rare?)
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
    
    # Scat
    (r'\bговн\w*', 'пычрак'),
    (r'\bгавно\w*', 'пычрак'),
    (r'\bдерьмо\w*', 'пычрак'),
    (r'\bжоп[ауеы]\w*', 'арт'),
    
    # 3. TATAR PROFANITY - STRICTER
    
    # Kutak (Dick) - safe to replace usually
    (r'\bкутак\w*', 'нәрсә'), 
    
    # Kut (Ass) - DANGEROUS. "Kuteru" (raise).
    # Must use lookahead to forbid 'er', 'ar' immediately following the root if we match 'kut'.
    # Match 'kut' (case insensitive) at word start.
    # Logic: \bk[uü]t matches root. 
    # Exclude if followed by 'er', 'ar', 'ur' (kuteru, kutaru).
    # Accept suffixes: 'em', 'en', 'ka', 'ne', 'ten'...
    # Strategy: Explicitly match bad forms or use strict negative lookahead.
    (r'\bк[уү]т(?![әэе]р|[аы]р|әр|ер)\w*', 'арт'),
    
    # Seg (Fuck) - DANGEROUS. "Sigez" (8).
    # Bad: seg, segy, segep, sekt, sekte.
    # Safe: sigez.
    (r'\bс[еи]г(?!ез|сән)\w*', 'рәнҗет'),
    (r'\bс[еи]к(?:те|кән|кан|тегез|егез|еп)\w*', 'рәнҗет'),
    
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
    (r'\bсөйрәлчек\w*', 'тәрбиясез кыз'),
    
    # Short dangerous words - STRICT \b BOUNDARIES
    (r'\bб[әэ]т[әэ]к\w*', 'кыз'),
    (r'\bам\b', 'кыз'),      # Strict exact match
    (r'\bамны\b', 'кызны'),  # Strict exact match
    (r'\bамы\b', 'кызы'),    # Strict exact match
    
    # Misc
    (r'\bбук\b', 'пычрак'),
    (r'\bблин\b', ' '),
    (r'\bхрен\w*', 'нәрсә'),
    (r'\bфиг\w*', 'нәрсә'),
    (r'\bахуел\w*', 'гаҗәпләнде'),
]

def detoxify_line(text):
    if not text: return ""
    
    # Apply rules
    for pattern, repl in REPLACEMENT_RULES:
        # Use IGNORECASE
        text = re.sub(pattern, repl, text, flags=re.IGNORECASE)
        
    # Cleanup extra spaces
    text = re.sub(r'\s+', ' ', text)
    text = re.sub(r'\s+([,.!?])', r'\1', text)
    text = text.strip()
    
    # Fallback for empty result
    if not text or re.match(r'^[.,!?\s:)]*$', text):
        return "Мин риза түгел." 
        
    return text

def main():
    # Use the original file as source to ensure we have the original toxic text
    # Actually, previous dev_outputs might be corrupted. 
    # It is safer to read from "Задание.txt" if possible or the first provided dev_outputs.tsv.
    # But since we don't have the original input map, we rely on the current dev_outputs.tsv 'tat_toxic' column
    # which should be preserved (it is never modified, only tat_detox1 is).
    
    input_path = 'dev_outputs.tsv'
    output_path = 'dev_outputs_final.tsv'
    
    print(f"Processing {input_path}...")
    
    with open(input_path, 'r', encoding='utf-8') as f_in, \
         open(output_path, 'w', encoding='utf-8', newline='') as f_out:
        
        reader = csv.DictReader(f_in, delimiter='\t')
        fieldnames = reader.fieldnames
        
        writer = csv.DictWriter(f_out, fieldnames=fieldnames, delimiter='\t')
        writer.writeheader()
        
        count = 0
        for row in reader:
            toxic = row['tat_toxic'] # The source truth
            detox = detoxify_line(toxic)
            row['tat_detox1'] = detox
            writer.writerow(row)
            count += 1
            
    print(f"Done. {count} rows.")

if __name__ == "__main__":
    main()
