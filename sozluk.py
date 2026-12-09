# sozluk.py  ->  Hafta 8 (dış servisten veri alma / API) + Hafta 5 (hata yönetimi)
import requests

# Ücretsiz, API anahtarı istemeyen sözlük servisi
API_ADRESI = "https://api.dictionaryapi.dev/api/v2/entries/en/"


def tanim_getir(kelime: str):
    """İngilizce bir kelimenin anlamını internetten çeker.
    Bulursa dict döner, bulamazsa veya internet yoksa None döner. (Hafta 8)"""
    try:
        cevap = requests.get(API_ADRESI + kelime.strip().lower(), timeout=8)

        if cevap.status_code != 200:        # 404 -> kelime sözlükte yok
            return None

        veri = cevap.json()                 # JSON metni -> Python list/dict
        kayit = veri[0]                     # liste geldi, ilk elemanı al

        sonuc = {
            "kelime": kayit.get("word", kelime),
            "telaffuz": kayit.get("phonetic", ""),
            "tur": "",
            "anlam": "",
            "ornek": "",
        }

        # Birden çok anlam türü olabilir (noun, verb...), ilkini alıyoruz
        for anlam_grubu in kayit.get("meanings", []):     # Hafta 2: döngü
            tanimlar = anlam_grubu.get("definitions", [])
            if len(tanimlar) == 0:                        # Hafta 2: koşul
                continue
            sonuc["tur"] = anlam_grubu.get("partOfSpeech", "")
            sonuc["anlam"] = tanimlar[0].get("definition", "")
            sonuc["ornek"] = tanimlar[0].get("example", "")
            break

        if sonuc["anlam"] == "":
            return None

        return sonuc

    except requests.exceptions.RequestException:
        # internet yok, sunucu kapalı, zaman aşımı... (Hafta 5)
        return None
    except (KeyError, IndexError, ValueError):
        # beklenmeyen JSON biçimi
        return None


if __name__ == "__main__":
    print(tanim_getir("serendipity"))
    print(tanim_getir("asdfghjkl"))   # bulunamaz -> None
