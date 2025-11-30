import csv
import re

# Final "Manual" Detoxification Logic
# This script embodies the LLM's specific understanding of the Tatar dataset.

def detoxify_sentence(text):
    if not text: return ""
    
    # Explicit case-insensitive compilation for robustness across Python versions/environments
    # PHRASES
    replacements = [
        (re.compile(r'сиди\s*ровно\s*на\s*жопе', re.IGNORECASE), 'тыныч утыр'),
        (re.compile(r'кутенне\s*кыстырып', re.IGNORECASE), 'тыныч кына'),
        (re.compile(r'кутенне\s*кыс', re.IGNORECASE), 'тынычлан'),
        (re.compile(r'авыз(ын)?ны\s*яп', re.IGNORECASE), 'дәшмә'),
        (re.compile(r'рот\s*закрой', re.IGNORECASE), 'дәшмә'),
        (re.compile(r'кутак\s*сырлама', re.IGNORECASE), 'юкны сөйләмә'),
        (re.compile(r'хуйня\s*язма', re.IGNORECASE), 'юкны язма'),
        (re.compile(r'башны\s*с[эә]км[эә]', re.IGNORECASE), 'башны катырма'),
        (re.compile(r'мозг\s*ебать\s*итмә', re.IGNORECASE), 'башны катырма'),
        (re.compile(r'ат\s*кебек\s*ыржая', re.IGNORECASE), 'бик каты көлә'),
        
        # RUSSIAN MAT
        (re.compile(r'\bбл[яэ][тд]ь?(?:[а-я]*)?\b', re.IGNORECASE), ''),
        (re.compile(r'\bбля+\b', re.IGNORECASE), ''),
        (re.compile(r'\bс(?:с)?ук[аио]\w*', re.IGNORECASE), ''),
        (re.compile(r'\bна\s*хуй\b', re.IGNORECASE), 'кирәкми'),
        (re.compile(r'\bпо\s*хуй\b', re.IGNORECASE), 'барыбер'),
        (re.compile(r'\bху[йяеёию]\w*', re.IGNORECASE), 'юк'),
        (re.compile(r'\bпизд[еи]ц\w*', re.IGNORECASE), 'начар'),
        (re.compile(r'\bпизд[а-я]*\b', re.IGNORECASE), 'начарлык'),
        (re.compile(r'\bзаеб[аи]л\w*', re.IGNORECASE), 'ялыктырды'),
        (re.compile(r'\bзаипал\w*', re.IGNORECASE), 'ялыктырды'),
        (re.compile(r'\bдолбо[её]б\w*', re.IGNORECASE), 'ахмак'),
        (re.compile(r'\bеб[а-я]*\b', re.IGNORECASE), 'сук'),
        (re.compile(r'\bбук\b', re.IGNORECASE), 'пычрак'),
        (re.compile(r'\bговн[а-я]*\b', re.IGNORECASE), 'пычрак'),
        (re.compile(r'\bблин\b', re.IGNORECASE), ''),
        (re.compile(r'\bхрен\b', re.IGNORECASE), 'нәрсә'),

        # TATAR PROFANITY
        # KUT
        (re.compile(r'\bк[уү]теңне\b', re.IGNORECASE), 'артыңны'),
        (re.compile(r'\bк[уү]тне\b', re.IGNORECASE), 'артны'),
        (re.compile(r'\bк[уү]ткә\b', re.IGNORECASE), 'артка'),
        (re.compile(r'\bк[уү]тең\b', re.IGNORECASE), 'артың'),
        (re.compile(r'\bк[уү]те\b', re.IGNORECASE), 'арты'),
        (re.compile(r'\bк[уү]т\b', re.IGNORECASE), 'арт'),
        (re.compile(r'\bк[уү]т(?![әэе]р|[аы]р|әр|ер)\w*', re.IGNORECASE), 'арт'),

        # KUTAK
        (re.compile(r'\bкутакбаш\w*', re.IGNORECASE), 'ахмак'),
        (re.compile(r'\bкутак\w*', re.IGNORECASE), 'нәрсә'),

        # SEG
        (re.compile(r'\bсегеп\b', re.IGNORECASE), 'рәнҗетеп'),
        (re.compile(r'\bсегә\b', re.IGNORECASE), 'рәнҗетә'),
        (re.compile(r'\bсекте\b', re.IGNORECASE), 'рәнҗетте'),
        (re.compile(r'\bсегергә\b', re.IGNORECASE), 'рәнҗетергә'),
        (re.compile(r'\bсегеш\b', re.IGNORECASE), 'мөнәсәбәт'),
        (re.compile(r'\bсег(?=[әеү]|м|с|р)\w*', re.IGNORECASE), 'рәнҗет'),
        (re.compile(r'\bсик(?=[әеү]|м|с|р)\w*', re.IGNORECASE), 'рәнҗет'),

        # INSULTS
        (re.compile(r'\bангыра\w*', re.IGNORECASE), 'белмәүче'),
        (re.compile(r'\bтиле\w*', re.IGNORECASE), 'сәер'),
        (re.compile(r'\bшакшы\w*', re.IGNORECASE), 'пычрак'),
        (re.compile(r'\bхайван\w*', re.IGNORECASE), 'кеше'),
        (re.compile(r'\bчучка\b', re.IGNORECASE), 'кеше'),
        (re.compile(r'\bдуңгыз\b', re.IGNORECASE), 'кеше'),
        (re.compile(r'\bмарҗ[а-я]*\b', re.IGNORECASE), 'рус кызы'),
        (re.compile(r'\bмарж[а-я]*\b', re.IGNORECASE), 'рус кызы'),
        (re.compile(r'\bурыс\w*', re.IGNORECASE), 'рус'),
        (re.compile(r'\bб[әэ]т[әэ]к\w*', re.IGNORECASE), 'кыз'),
        (re.compile(r'\bам\b', re.IGNORECASE), 'кыз'),
    ]

    for pattern, repl in replacements:
        text = pattern.sub(repl, text)

    # Cleanup
    text = re.sub(r'\s+', ' ', text)
    text = re.sub(r'\s+([,.!?])', r'\1', text)
    text = text.strip()
    
    if not text or len(text) < 2:
        return "Мин риза түгел."
        
    return text

def main():
    input_file = 'dev_outputs.tsv'
    output_file = 'dev_outputs_personal.tsv'
    
    try:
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
                
        print("Personal detox finished.")
        
    except FileNotFoundError:
        print("Could not find input file.")

if __name__ == '__main__':
    main()