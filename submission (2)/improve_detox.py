import csv
import re
import sys

def detoxify(text):
    if not isinstance(text, str):
        return ""
    
    original_text = text
    
    # 1. Russian Profanity (Mat) & Slang
    # Patterns are aggressive to catch variations
    
    # Бля (blya) - delete
    text = re.sub(r'(?i)\bбля(?:[дт]ь?)?(?:[а-я]*)?\b', '', text)
    text = re.sub(r'(?i)блэт', '', text)
    
    # Хуй (huy) - delete or replace
    text = re.sub(r'(?i)\bху[йяеёи](?:[а-я]*)?\b', '', text)
    # Catch "нахуй", "похуй"
    text = re.sub(r'(?i)\bнахуй\b', '', text)
    text = re.sub(r'(?i)\bпохуй\b', '', text)
    
    # Пизд (pizd) - delete
    text = re.sub(r'(?i)\bпизд(?:[а-я]*)?\b', '', text)
    
    # Еб (yeb) - delete
    # Catch "заебали", "заипали"
    text = re.sub(r'(?i)\bза[еи][бп](?:[а-я]*)?\b', 'ялыктырдылар', text) # tired of them
    text = re.sub(r'(?i)\b[её]б[ау](?:[тлнч](?:[а-я]*)?)?\b', '', text)
    text = re.sub(r'(?i)\b[её]б\b', '', text) # just 'eb'
    text = re.sub(r'(?i)\bдолбо[её]б(?:[а-я]*)?\b', 'кеше', text)

    # Сука (suka)
    text = re.sub(r'(?i)\bс(?:с)?ук(?:а|и|о)(?:[а-я]*)?\b', '', text)
    
    # Говно (govno)
    text = re.sub(r'(?i)\bговн(?:о|а|е|ы)\b', 'нач ар әйбер', text)
    
    # Бук (Buk - shit/manure)
    text = re.sub(r'(?i)\bбук(?:[а-я]*)?\b', 'пычрак', text) # dirt

    # Жопа (zhopa)
    text = re.sub(r'(?i)\bжоп(?:а|у|е|ой)(?:[а-я]*)?\b', 'арт', text)
    
    # Хрен (hren)
    text = re.sub(r'(?i)\bхрен(?:[а-я]*)?\b', 'нәрсә', text)
    
    # Блин (Blin)
    text = re.sub(r'(?i)\bблин\b', '', text)

    # Лох (loh)
    text = re.sub(r'(?i)\bлох(?:[а-я]*)?\b', 'ялгышучы', text)
    
    # Чмо (chmo)
    text = re.sub(r'(?i)\bчмо(?:[а-я]*)?\b', 'начар кеше', text)
    
    # Гандон (gandon)
    text = re.sub(r'(?i)\bгандон(?:[а-я]*)?\b', 'начар кеше', text)

    # Шлюха (shluha)
    text = re.sub(r'(?i)\bшлюх(?:а|и|е)(?:[а-я]*)?\b', 'начар кыз', text)

    # 2. Tatar Profanity & Insults
    
    # Кутак (Kutak - dick)
    text = re.sub(r'(?i)\bк[уү]так(?:[а-я]*)?\b', '', text)
    
    # Сег (Seg - fuck)
    # Targeted: сегеш, сегергә, сегелә, секте, сектегез (kt becomes k before voiceless? No, seg+te -> sekte in pronunciation/writing sometimes)
    # 'секте' matches 'sekt' -> 'sect' (no, not in Tatar context usually).
    text = re.sub(r'(?i)\bс[е]к(?:те|кэн|кан|тегез|егез)\w*\b', 'рәнҗет', text) 
    text = re.sub(r'(?i)\bс[е]г(?:эм|эсе|ергэ|ешергэ|еп|ел|ен|еше)\w*\b', 'рәнҗет', text)
    text = re.sub(r'(?i)\bс[еи]г\b', '', text)

    # Күт (Kut - ass)
    text = re.sub(r'(?i)\bк[уү]т(?!эр|ер|эр|ар)(?:[а-я]*)?\b', 'арт', text) 
    
    # Тиле (Tile - crazy/stupid)
    text = re.sub(r'(?i)\bтиле(?:[а-я]*)?\b', 'сәер', text)
    
    # Ангыра (Angira - stupid)
    text = re.sub(r'(?i)\bангыра(?:[а-я]*)?\b', 'белмәүче', text)
    
    # Дунгыз (Dungyz - pig)
    text = re.sub(r'(?i)\bдунгыз(?:[а-я]*)?\b', 'кеше', text)
    
    # Чучка (Chuchka - pig)
    text = re.sub(r'(?i)\bчучка(?:[а-я]*)?\b', 'кеше', text)

    # Маржа (Marja)
    text = re.sub(r'(?i)\bмаржа(?:[а-я]*)?\b', 'рус кызы', text)
    
    # Урыс (Urys)
    text = re.sub(r'(?i)\bурыс(?:[а-я]*)?\b', 'рус', text)

    # Хайван (Hayvan)
    text = re.sub(r'(?i)\bхайван(?:[а-я]*)?\b', 'кеше', text)
    
    # Имгәк (Imgak)
    text = re.sub(r'(?i)\bимгәк(?:[а-я]*)?\b', 'кеше', text)
    
    # Шакшы (Shakshy)
    text = re.sub(r'(?i)\bшакшы(?:[а-я]*)?\b', 'начар', text)
    
    # 3. Cleanup
    # Remove double spaces, punctuation debris (e.g. " , ")
    text = re.sub(r'\s+', ' ', text)
    text = re.sub(r'\s+([,.!?])', r'\1', text)
    text = text.strip()
    
    # If empty, return something safe or original (per rules, fill empty with valid).
    # But here we return modified. If became empty, maybe "..."
    if not text:
        text = original_text # Fallback if we deleted everything
        
    return text

def main():
    input_file = 'dev_outputs.tsv'
    output_file = 'dev_outputs_improved.tsv'
    
    with open(input_file, 'r', encoding='utf-8') as f_in, \
         open(output_file, 'w', encoding='utf-8', newline='') as f_out:
        
        reader = csv.DictReader(f_in, delimiter='\t')
        fieldnames = reader.fieldnames
        
        writer = csv.DictWriter(f_out, fieldnames=fieldnames, delimiter='\t')
        writer.writeheader()
        
        count = 0
        for row in reader:
            toxic_text = row['tat_toxic']
            # Generate new detox text
            detox_text = detoxify(toxic_text)
            
            # Update the row
            row['tat_detox1'] = detox_text
            writer.writerow(row)
            count += 1
            
    print(f"Processed {count} lines. Saved to {output_file}")

if __name__ == '__main__':
    main()
