# sozluk.py  ->  Hafta 8 (dış servisten veri alma / API) + Hafta 5 (hata yönetimi)
from urllib.parse import quote

import requests

# Ücretsiz, API anahtarı istemeyen sözlük servisi
API_ADRESI = "https://api.dictionaryapi.dev/api/v2/entries/en/"


def tanim_getir(kelime: str) -> dict | None:
    """İngilizce bir kelimenin anlamını, telaffuzunu, ses dosyasını ve
    eş anlamlılarını internetten çeker. Bulamazsa veya ağ yoksa None döner."""
    temiz = str(kelime).strip().lower()
    if not temiz:
        return None

    try:
        cevap = requests.get(API_ADRESI + quote(temiz), timeout=8)
        if cevap.status_code != 200:
            return None

        veri = cevap.json()
        kayit = veri[0]

        telaffuz = kayit.get("phonetic", "") or ""
        ses_url = ""
        for p in kayit.get("phonetics", []):
            if not telaffuz and p.get("text"):
                telaffuz = p["text"]
            if not ses_url and p.get("audio"):
                ses_url = p["audio"]

        sonuc = {
            "kelime": kayit.get("word", temiz),
            "telaffuz": telaffuz,
            "ses_url": ses_url,
            "tur": "",
            "anlam": "",
            "ornek": "",
            "es_anlamlilar": [],
        }

        es_anlam_kumesi = set()  # Hafta 3: set ile tekrarsız eş anlamlılar

        for anlam_grubu in kayit.get("meanings", []):  # Hafta 2: döngü
            tanimlar = anlam_grubu.get("definitions", [])
            if not tanimlar:
                continue

            if not sonuc["anlam"]:
                sonuc["tur"] = anlam_grubu.get("partOfSpeech", "")
                sonuc["anlam"] = tanimlar[0].get("definition", "")

            if not sonuc["ornek"]:
                for t in tanimlar:
                    if t.get("example"):
                        sonuc["ornek"] = t["example"]
                        break

            for syn in anlam_grubu.get("synonyms", []):
                if syn:
                    es_anlam_kumesi.add(syn)
            for t in tanimlar:
                for syn in t.get("synonyms", []):
                    if syn:
                        es_anlam_kumesi.add(syn)

        sonuc["es_anlamlilar"] = sorted(es_anlam_kumesi)[:4]

        if not sonuc["anlam"]:
            return None

        return sonuc

    except requests.exceptions.RequestException:
        # internet yok, sunucu kapalı, zaman aşımı... (Hafta 5)
        return None
    except (KeyError, IndexError, ValueError, TypeError):
        # beklenmeyen JSON biçimi
        return None


if __name__ == "__main__":
    print(tanim_getir("serendipity"))
    print(tanim_getir("asdfghjkl"))  # bulunamaz -> None
