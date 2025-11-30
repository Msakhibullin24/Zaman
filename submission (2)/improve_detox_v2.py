import csv
import re

# Dictionary for exact word/phrase replacements (case-insensitive in logic)
# Key: Lowercase toxic phrase
# Value: Neutral replacement
PHRASE_MAP = {
    "кутак сырлама": "юкны сөйләмә",
    "кутак баш": "акылсыз",
    "кутакбаш": "акылсыз",
    "башны сэкмэ": "башны катырма",
    "башны сэкмә": "башны катырма",
    "кутенне кыстырып": "тыныч кына",
    "кутенне кыс": "тынычлан",
    "авызны яп": "дәшмә",
    "авызынны яп": "дәшмә",
    "кутак": "нәрсә",
    "сегеш": "мөнәсәбәт",
    "сегешергә": "яратышырга",
    "сегеп": "бик", # intensifier sometimes? "сегеп атты" -> "бәрде" (hit). "бик" (very)
    "сегел": "югал",
    "сегелеп": "югалып",
    "пизданулся": "егылды",
    "хуйня": "ялган",
    "хуй": "хәл",
    "нах": "кирәкми",
    "нахуй": "кирәкми",
    "похуй": "барыбер",
    "бля": " ",
    "блят": " ",
    "блядь": " ",
    "сука": " ",
    "еблан": "акылсыз",
    "ебан": "акылсыз",
    "ебанько": "акылсыз",
    "долбоеб": "акылсыз",
    "долбаеб": "акылсыз",
    "пидор": "начар кеше",
    "пидар": "начар кеше",
    "пидарас": "начар кеше",
    "гандон": "начар кеше",
    "гот": "арт", # got? no, 'күт'
    "жопа": "арт",
    "жопу": "артка",
    "маржа": "рус кызы",
    "марҗа": "рус кызы",
    "урыс": "рус",
    "урус": "рус",
    "чучка": "тәрбиясез",
    "дуңгыз": "тәрбиясез",
    "хайван": "кеше",
    "ангыра": "акылсыз",
    "тиле": "сәер",
    "усал": "кырыс",
    "шакшы": "пычрак",
    "имгәк": "кеше",
    "себерке": "хатын",
    "фанда": "арт", # slang?
    "әтәч": "кеше", # rooster -> person?
    "хәерче": "кеше",
    "заебал": "ялыктырды",
    "заебали": "ялыктырдылар",
    "заипали": "ялыктырдылар",
    "пиздец": "начар",
    "пизнец": "начар",
    "ахуеть": "гаҗәп",
    "ахуел": "гаҗәпләнде",
    "ахуели": "гаҗәпләнделәр",
    "мурдар": "начар",
    "бэтэк": "кыз",
    "бәтек": "кыз",
    "ам": "кыз",
    "сег": "рәнҗет",
    "сиг": "рәнҗет",
    "сегермен": "рәнҗетермен",
    "сегэм": "рәнҗетәм",
    "сыг": "рәнҗет",
    "шлюха": "тәрбиясез кыз",
    "фәхишә": "тәрбиясез кыз",
    "фахишә": "тәрбиясез кыз",
    "сөйрәлчек": "тәрбиясез кыз",
    "оятсыз": "тәрбиясез",
    "акбаш": "рус", # slang for russian
    "мудак": "акылсыз",
    "идиот": "акылсыз",
    "лох": "беркатлы",
    "тварь": "начар кеше",
    "сучка": "тәрбиясез кыз",
    "говно": "пычрак",
    "гавно": "пычрак",
    "дерьмо": "пычрак",
    "бук": "пычрак",
    "тизәк": "пычрак",
    "чүп": "әйбер",
    "хер": "нәрсә",
    "хрен": "нәрсә",
    "фиг": "нәрсә",
    "фига": "нәрсә",
    "блин": " ", # filler
}

REGEX_PATTERNS = [
    # Specific variations that dictionary might miss
    (r'(?i)\bбл[яэ][тд]ь?\b', ''),
    (r'(?i)\bс[уү]к[аио]\b', ''),
    (r'(?i)\bху[йяеёию]\w*', 'юк'),
    (r'(?i)\bп[ие]зд\w*', 'начар'),
    (r'(?i)\bеб[ау]\w*', 'бәр'),
    (r'(?i)\bкутак\w*', 'нәрсә'),
    (r'(?i)\bк[уү]т\b', 'арт'),
    (r'(?i)\bк[уү]т(?!эр|ер|әр|ар|ү|у)\w+', 'арт'), # kut but not kuteru/kutaru
    (r'(?i)\bсиг\w*', 'рәнҗет'),
    (r'(?i)\bсег\w*', 'рәнҗет'),
    (r'(?i)\bс[еи]к\w*', 'рәнҗет'),
    (r'(?i)\bм[ао]р[жҗ][аые]\w*', 'рус кызы'),
    (r'(?i)\bдунгыз\w*', 'тәрбиясез'),
    (r'(?i)\bчучк[аы]\w*', 'тәрбиясез'),
    (r'(?i)\bангыра\w*', 'акылсыз'),
    (r'(?i)\bтиле\w*', 'сәер'),
    (r'(?i)\bшакшы\w*', 'пычрак'),
    (r'(?i)\bакылсыз\w*', 'акылсыз'), # keep safe
    (r'(?i)\bюләр\w*', 'сәер'),
    (r'(?i)\bидиот\w*', 'акылсыз'),
    (r'(?i)\bлох\w*', 'беркатлы'),
    (r'(?i)\bчмо\w*', 'тәрбиясез'),
    (r'(?i)\bгандон\w*', 'тәрбиясез'),
    (r'(?i)\bпид[оа]р\w*', 'тәрбиясез'),
    (r'(?i)\bшлюх\w*', 'тәрбиясез кыз'),
    (r'(?i)\bфәхишә\w*', 'тәрбиясез кыз'),
    (r'(?i)\bб[әэ]т[әэ]к\w*', 'кыз'),
    (r'(?i)\bам\b', 'кыз'),
    (r'(?i)\bамны\b', 'кызны'),
    (r'(?i)\bамы\b', 'кызы'),
    (r'(?i)\bимгәк\w*', 'кеше'),
    (r'(?i)\bзаебал\w*', 'ялыктырды'),
    (r'(?i)\bахуел\w*', 'гаҗәпләнде'),
    (r'(?i)\bтварь\w*', 'начар кеше'),
    (r'(?i)\bублюдок\w*', 'начар кеше'),
    (r'(?i)\bдерьмо\w*', 'пычрак'),
    (r'(?i)\bгавно\w*', 'пычрак'),
    (r'(?i)\bжоп[ау]\w*', 'арт'),
    (r'(?i)\bрашк[ае]\w*', 'Россия'),
    (r'(?i)\bтупой\w*', 'акылсыз'),
    (r'(?i)\bдурак\w*', 'акылсыз'),
]

def simple_tokenize(text):
    # Split by space but keep punctuation attached to words is tricky
    # Let's just split by space
    return text.split()

def detoxify_line(text):
    original = text
    if not text: return ""
    
    # 1. Phrase replacements
    # Iterate through phrases longest to shortest to match "kutak bash" before "kutak"
    sorted_phrases = sorted(PHRASE_MAP.keys(), key=len, reverse=True)
    
    lower_text = text.lower()
    
    # We perform replacements on the original string using regex to preserve case if possible?
    # Actually, for simplicity, we might lose some casing, but we can try to match.
    
    for phrase in sorted_phrases:
        if phrase in lower_text:
            # Create a case-insensitive regex for the phrase
            pattern = re.compile(re.escape(phrase), re.IGNORECASE)
            # Replace with the mapped value
            text = pattern.sub(PHRASE_MAP[phrase], text)
            lower_text = text.lower() # update for next check

    # 2. Regex Patterns
    for pattern_str, replacement in REGEX_PATTERNS:
        text = re.sub(pattern_str, replacement, text)
    
    # 3. Cleanup
    # Remove double spaces
    text = re.sub(r'\s+', ' ', text)
    # Fix punctuation spaces (e.g. "word , word" -> "word, word")
    text = re.sub(r'\s+([,.!?])', r'\1', text)
    # Fix broken sentences like "Айнур.Джамшед" -> "Айнур. Джамшед" if needed? No, leave it.
    
    # 4. Fluency check
    # If we deleted everything, restore safe default
    if not text.strip() or text.strip() in ['.', '!', '?', ',', ':)']:
        # If original was just insults, replace with generic
        return "Мин риза түгел." # (I disagree) Better than empty
    
    return text.strip()

def main():
    input_path = 'dev_outputs.tsv'
    output_path = 'dev_outputs_v2.tsv'
    
    print(f"Reading from {input_path}...")
    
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
