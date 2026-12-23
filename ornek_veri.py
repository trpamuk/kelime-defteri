# ornek_veri.py  ->  Hafta 3 (list/dict) + Hafta 9 (INSERT) tekrarı
# Defteri farklı CEFR seviyelerinde 15 örnek kelimeyle doldurur.
# Çalıştırma:  python ornek_veri.py

import db
import modeller

ORNEKLER = [
    {
        "kelime": "ubiquitous",
        "anlam": "her yerde olan, yaygın",
        "seviye": "C1",
        "tur": "adjective",
        "telaffuz": "/juːˈbɪkwɪtəs/",
        "puan": 4,
        "ornek": "Smartphones are ubiquitous in modern life.",
    },
    {
        "kelime": "resilient",
        "anlam": "dayanıklı, çabuk toparlanan",
        "seviye": "B2",
        "tur": "adjective",
        "telaffuz": "/rɪˈzɪliənt/",
        "puan": 3,
        "ornek": "She is remarkably resilient under pressure.",
    },
    {
        "kelime": "eloquent",
        "anlam": "belagatli, akıcı konuşan",
        "seviye": "C1",
        "tur": "adjective",
        "telaffuz": "/ˈɛləkwənt/",
        "puan": 2,
        "ornek": "He gave an eloquent speech at the ceremony.",
    },
    {
        "kelime": "candid",
        "anlam": "samimi, açık sözlü",
        "seviye": "B2",
        "tur": "adjective",
        "telaffuz": "/ˈkændɪd/",
        "puan": 1,
        "ornek": "She gave a candid answer about the delay.",
    },
    {
        "kelime": "meticulous",
        "anlam": "titiz, özenli",
        "seviye": "C1",
        "tur": "adjective",
        "telaffuz": "/məˈtɪkjʊləs/",
        "puan": 5,
        "ornek": "He is meticulous about code quality.",
    },
    {
        "kelime": "ambiguous",
        "anlam": "belirsiz, iki anlama gelen",
        "seviye": "B2",
        "tur": "adjective",
        "telaffuz": "/æmˈbɪɡjuəs/",
        "puan": 0,
        "ornek": "The specification was too ambiguous.",
    },
    {
        "kelime": "inevitable",
        "anlam": "kaçınılmaz",
        "seviye": "B1",
        "tur": "adjective",
        "telaffuz": "/ɪnˈɛvɪtəbl/",
        "puan": 3,
        "ornek": "Change is inevitable in software projects.",
    },
    {
        "kelime": "reluctant",
        "anlam": "isteksiz, gönülsüz",
        "seviye": "B1",
        "tur": "adjective",
        "telaffuz": "/rɪˈlʌktənt/",
        "puan": 1,
        "ornek": "He was reluctant to rewrite the module.",
    },
    {
        "kelime": "curious",
        "anlam": "meraklı",
        "seviye": "A2",
        "tur": "adjective",
        "telaffuz": "/ˈkjʊəriəs/",
        "puan": 4,
        "ornek": "She is curious about how databases work.",
    },
    {
        "kelime": "borrow",
        "anlam": "ödünç almak",
        "seviye": "A1",
        "tur": "verb",
        "telaffuz": "/ˈbɒrəʊ/",
        "puan": 5,
        "ornek": "Can I borrow your notebook for a minute?",
    },
    {
        "kelime": "journey",
        "anlam": "yolculuk, serüven",
        "seviye": "A2",
        "tur": "noun",
        "telaffuz": "/ˈdʒɜːni/",
        "puan": 2,
        "ornek": "Learning Python is an exciting journey.",
    },
    {
        "kelime": "concise",
        "anlam": "öz, kısa ve net",
        "seviye": "B2",
        "tur": "adjective",
        "telaffuz": "/kənˈsaɪs/",
        "puan": 2,
        "ornek": "Keep your documentation clear and concise.",
    },
    {
        "kelime": "ephemeral",
        "anlam": "geçici, kısa ömürlü",
        "seviye": "C2",
        "tur": "adjective",
        "telaffuz": "/ɪˈfɛmərəl/",
        "puan": 0,
        "ornek": "Fame on social media is often ephemeral.",
    },
    {
        "kelime": "pragmatic",
        "anlam": "faydacı, pratik",
        "seviye": "C1",
        "tur": "adjective",
        "telaffuz": "/præɡˈmætɪk/",
        "puan": 1,
        "ornek": "We need a pragmatic solution before the deadline.",
    },
    {
        "kelime": "library",
        "anlam": "kütüphane",
        "seviye": "A1",
        "tur": "noun",
        "telaffuz": "/ˈlaɪbrəri/",
        "puan": 3,
        "ornek": "I spent the afternoon studying in the library.",
    },
]


def yukle() -> int:
    db.tablo_olustur()
    eklenen = 0
    for kayit in ORNEKLER:
        kelime = modeller.Kelime(
            kelime=kayit["kelime"],
            anlam=kayit["anlam"],
            seviye=kayit["seviye"],
            puan=kayit.get("puan", 0),
            ornek=kayit.get("ornek", ""),
            tur=kayit.get("tur", ""),
            telaffuz=kayit.get("telaffuz", ""),
        )
        yeni_id = db.kelime_ekle(
            kelime.kelime,
            kelime.anlam,
            kelime.seviye,
            kelime.ornek,
            kelime.tur,
            kelime.telaffuz,
            kelime.puan,
        )
        if yeni_id != -1:
            eklenen += 1
    return eklenen


if __name__ == "__main__":
    eklenen = yukle()
    print(f"{eklenen} yeni kelime eklendi. Toplam: {db.toplam_kelime()}")
    print("İstatistikler:", db.istatistikler())
