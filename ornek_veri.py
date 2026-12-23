# ornek_veri.py  ->  Hafta 3 (list/dict) + Hafta 9 (INSERT) tekrarı
# Defteri örnek kelimelerle doldurur (ilk kurulumda boş görünmesin).
# Çalıştırma:  python ornek_veri.py
import modeller
import db

# Hafta 3: liste içinde sözlük
ORNEKLER = [
    {"kelime": "ubiquitous", "anlam": "her yerde olan", "seviye": "C1",
     "ornek": "Smartphones are ubiquitous today."},
    {"kelime": "resilient", "anlam": "dayanıklı, çabuk toparlanan", "seviye": "B2",
     "ornek": "She is remarkably resilient."},
    {"kelime": "eloquent", "anlam": "belagatli, akıcı konuşan", "seviye": "C1",
     "ornek": "He gave an eloquent speech."},
    {"kelime": "candid", "anlam": "samimi, açık sözlü", "seviye": "B2",
     "ornek": "She gave a candid answer."},
    {"kelime": "meticulous", "anlam": "titiz", "seviye": "C1",
     "ornek": "He is meticulous about details."},
    {"kelime": "ambiguous", "anlam": "belirsiz, iki anlama gelen", "seviye": "B2",
     "ornek": "The answer was ambiguous."},
    {"kelime": "inevitable", "anlam": "kaçınılmaz", "seviye": "B1",
     "ornek": "Change is inevitable."},
    {"kelime": "reluctant", "anlam": "isteksiz", "seviye": "B1",
     "ornek": "He was reluctant to admit it."},
]

db.tablo_olustur()

eklenen = 0
for kayit in ORNEKLER:                      # Hafta 2: döngü
    kelime = modeller.Kelime(kayit["kelime"], kayit["anlam"], kayit["seviye"],
                             0, kayit["ornek"])
    if db.kelime_ekle(kelime.kelime, kelime.anlam, kelime.seviye, kelime.ornek) != -1:
        eklenen = eklenen + 1

print(f"{eklenen} kelime eklendi. Toplam: {db.toplam_kelime()}")
print("Seviye dağılımı:", db.seviye_dagilimi())
