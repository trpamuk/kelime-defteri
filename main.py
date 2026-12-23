# main.py
# -----------------------------------------------------------------------------
# Uygulamanın giriş noktası. FastAPI buradan başlar:  uvicorn main:app --reload
#
#   Hafta 4  -> modül organizasyonu: db / modeller / sozluk ayrı dosyalarda
#   Hafta 5  -> config.json okuma, CSV indirme (dosya işlemleri) + try/except
#   Hafta 6  -> Kelime ve Kart(Kelime) sınıfları canlı akışta
#   Hafta 8  -> dış sözlük servisini çağıran uçlar (sozluk.py üzerinden)
#   Hafta 9  -> SQLite CRUD + istatistik (db.py üzerinden)
#   Hafta 10 -> FastAPI: HTML sayfaları, statik dosyalar, tam REST JSON API, /docs
# -----------------------------------------------------------------------------

import csv
import json
import os
import random
from urllib.parse import urlencode

from fastapi import FastAPI, Form, HTTPException, Request
from fastapi.responses import FileResponse, HTMLResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel

import db
import modeller
import sozluk

# FastAPI uygulaması. title ve version /docs sayfasında görünür.
app = FastAPI(title="Kelime Defteri", version="2.0")

# Statik dosyalar (CSS) ve Jinja2 HTML şablonları
os.makedirs("static", exist_ok=True)
app.mount("/static", StaticFiles(directory="static"), name="static")
sablonlar = Jinja2Templates(directory="templates")

# Hafta 5: ayarları JSON dosyasından oku
with open("config.json", encoding="utf-8") as dosya:
    AYAR = json.load(dosya)

SEVIYELER = tuple(AYAR["seviyeler"])
OGRENME_ESIGI = int(AYAR.get("ogrenme_esigi", 3))

# Uygulama açılırken tabloyu hazırla (varsa eksik kolonları güvenle ekler)
db.tablo_olustur()


# -----------------------------------------------------------------------------
# Hafta 10: Pydantic istek gövdesi şemaları
# -----------------------------------------------------------------------------
class KelimeGirdi(BaseModel):
    kelime: str
    anlam: str
    seviye: str = "B1"
    ornek: str = ""
    tur: str = ""
    telaffuz: str = ""


class PuanGirdi(BaseModel):
    degisim: int = 1


class QuizCevapGirdi(BaseModel):
    kelime_id: int
    cevap: str


def _durum_ekle(kayit: dict) -> dict:
    """Veritabanı satırına Kelime sınıfından hesaplanan 'durum' alanını ekler."""
    k = modeller.Kelime.kayittan_olustur(kayit)
    sonuc = dict(kayit)
    sonuc["durum"] = k.durum_hesapla(OGRENME_ESIGI)
    return sonuc


def _yonlendir(mesaj: str, tur: str = "basari") -> RedirectResponse:
    """POST/Redirect/GET deseni ile mesaj ve türünü URL'e güvenle ekler."""
    sorgu = urlencode({"mesaj": mesaj, "mesaj_tur": tur})
    return RedirectResponse(f"/?{sorgu}", status_code=303)


# =============================================================================
#  1) ARAYÜZ (HTML) UÇLARI
# =============================================================================

@app.get("/", response_class=HTMLResponse)
def ana_sayfa(
    request: Request,
    harf: str | None = None,
    seviye: str | None = None,
    arama: str | None = None,
    sirala: str = "yeni",
    onizle: str | None = None,
    mesaj: str | None = None,
    mesaj_tur: str = "basari",
):
    """Ana sayfa: KPI özetleri, sözlük arama, filtreleme ve kelime tablosu."""
    if sirala not in db.SIRALAMA_SECENEKLERI:
        sirala = "yeni"

    ham_kelimeler = db.kelimeleri_getir(harf=harf, seviye=seviye, arama=arama, sirala=sirala)
    kelimeler = [_durum_ekle(k) for k in ham_kelimeler]

    onizleme = sozluk.tanim_getir(onizle) if onizle else None
    istatistik = db.istatistikler(OGRENME_ESIGI)

    return sablonlar.TemplateResponse(
        request=request,
        name="index.html",
        context={
            "kelimeler": kelimeler,
            "seviyeler": SEVIYELER,
            "istatistik": istatistik,
            "ogrenme_esigi": OGRENME_ESIGI,
            "harf": (harf or "").upper(),
            "secilen_seviye": (seviye or "").upper(),
            "arama": arama or "",
            "sirala": sirala,
            "onizleme": onizleme,
            "aranan": onizle or "",
            "mesaj": mesaj,
            "mesaj_tur": mesaj_tur,
        },
    )


@app.post("/ekle")
def kelime_ekle_form(
    kelime: str = Form(...),
    anlam: str = Form(...),
    seviye: str = Form("B1"),
    ornek: str = Form(""),
    tur: str = Form(""),
    telaffuz: str = Form(""),
):
    """HTML formundan veya sözlük önizlemesinden yeni kelime kaydeder."""
    try:
        yeni = modeller.Kelime(kelime, anlam, seviye, 0, ornek, tur, telaffuz)
    except modeller.GecersizKelimeHatasi as hata:
        return _yonlendir(str(hata), tur="hata")

    yeni_id = db.kelime_ekle(
        yeni.kelime, yeni.anlam, yeni.seviye, yeni.ornek, yeni.tur, yeni.telaffuz
    )
    if yeni_id == -1:
        return _yonlendir(f"'{yeni.kelime}' zaten defterde kayıtlı.", tur="hata")

    return _yonlendir(f"'{yeni.kelime}' deftere eklendi.")


@app.post("/duzenle/{kelime_id}")
def kelime_duzenle_form(
    kelime_id: int,
    kelime: str = Form(...),
    anlam: str = Form(...),
    seviye: str = Form("B1"),
    ornek: str = Form(""),
    tur: str = Form(""),
    telaffuz: str = Form(""),
):
    """Düzenleme modalından gelen değişiklikleri kaydeder."""
    try:
        guncel = modeller.Kelime(kelime, anlam, seviye, 0, ornek, tur, telaffuz, id=kelime_id)
    except modeller.GecersizKelimeHatasi as hata:
        return _yonlendir(str(hata), tur="hata")

    durum = db.kelime_guncelle(
        kelime_id, guncel.kelime, guncel.anlam, guncel.seviye,
        guncel.ornek, guncel.tur, guncel.telaffuz,
    )
    if durum == "yok":
        return _yonlendir("Güncellenecek kelime bulunamadı.", tur="hata")
    if durum == "tekrar":
        return _yonlendir(f"'{guncel.kelime}' zaten başka bir kayıtta var.", tur="hata")

    return _yonlendir(f"'{guncel.kelime}' güncellendi.")


@app.post("/sil/{kelime_id}")
def kelime_sil_form(kelime_id: int):
    """Tablodaki sil butonu."""
    if not db.kelime_sil(kelime_id):
        return _yonlendir("Silinecek kelime bulunamadı.", tur="hata")
    return _yonlendir("Kelime silindi.")


@app.post("/puan/{kelime_id}")
def puan_artir_form(kelime_id: int, degisim: int = Form(1)):
    """Form tabanlı puan güncelleme (JS kapalıyken de çalışsın diye)."""
    if degisim == 0 or abs(degisim) > 10:
        return _yonlendir("Geçersiz puan değişimi.", tur="hata")
    guncel = db.puan_ekle(kelime_id, degisim)
    if guncel is None:
        raise HTTPException(status_code=404, detail="Kelime bulunamadı")
    return _yonlendir(f"'{guncel['kelime']}' puanı: {guncel['puan']}")


@app.get("/quiz", response_class=HTMLResponse)
def quiz(
    request: Request,
    adet: int = 5,
    seviye: str | None = None,
    mod: str = "kart",
):
    """Quiz Stüdyosu: Flaş Kart ve Yazarak Test modları.
    Hafta 6: her soru modelleri.Kart sınıfından üretilir."""
    if mod not in ("kart", "yazma"):
        mod = "kart"

    temiz_seviye = seviye.strip().upper() if seviye else None
    if temiz_seviye and temiz_seviye not in SEVIYELER:
        temiz_seviye = None

    havuz = db.kelimeleri_getir(seviye=temiz_seviye)
    adet = max(1, min(adet, 50))
    secilen_satirlar = random.sample(havuz, min(adet, len(havuz)))

    # Hafta 6: SQLite satırlarını canlı Kart nesnelerine dönüştür
    sorular = []
    for satir in secilen_satirlar:
        kart = modeller.Kart.kayittan_olustur(satir)
        veri = kart.sozluge_cevir()
        veri["durum"] = kart.durum_hesapla(OGRENME_ESIGI)
        veri["ipucu"] = kart.ipucu()
        sorular.append(veri)

    return sablonlar.TemplateResponse(
        request=request,
        name="quiz.html",
        context={
            "sorular": sorular,
            "adet": adet,
            "mod": mod,
            "secilen_seviye": temiz_seviye or "",
            "seviyeler": SEVIYELER,
            "havuz_boyutu": len(havuz),
            "ogrenme_esigi": OGRENME_ESIGI,
        },
    )


@app.get("/disa-aktar")
def disa_aktar():
    """Tüm kelimeleri UTF-8 BOM'lu CSV olarak diske yazar ve indirir. (Hafta 5)"""
    yol = AYAR["csv_yolu"]
    os.makedirs(os.path.dirname(yol) or ".", exist_ok=True)

    with open(yol, "w", newline="", encoding="utf-8-sig") as dosya:
        yazici = csv.writer(dosya)
        yazici.writerow(["id", "kelime", "anlam", "seviye", "tur", "telaffuz", "puan", "ornek"])
        for k in db.kelimeleri_getir(sirala="alfabetik"):
            yazici.writerow([
                k["id"], k["kelime"], k["anlam"], k["seviye"],
                k.get("tur", ""), k.get("telaffuz", ""), k["puan"], k["ornek"],
            ])

    return FileResponse(yol, media_type="text/csv; charset=utf-8", filename="kelimeler.csv")


# =============================================================================
#  2) JSON REST API UÇLARI  (Swagger arayüzü: http://127.0.0.1:8000/docs)
# =============================================================================

@app.get("/api/kelimeler")
def api_kelimeler(
    harf: str | None = None,
    seviye: str | None = None,
    arama: str | None = None,
    sirala: str = "yeni",
    limit: int = 50,
):
    """Filtreli, aramalı ve sıralı JSON listeleme."""
    limit = max(1, min(limit, 200))
    kayitlar = [_durum_ekle(k) for k in db.kelimeleri_getir(harf, seviye, arama, sirala)]
    return {"adet": len(kayitlar), "kelimeler": kayitlar[:limit]}


@app.get("/api/kelimeler/{kelime_id}")
def api_kelime(kelime_id: int):
    """Tek kayıt döner. Bulunamazsa 404."""
    kayit = db.kelime_getir(kelime_id)
    if kayit is None:
        raise HTTPException(status_code=404, detail="Kelime bulunamadı")
    return _durum_ekle(kayit)


@app.post("/api/kelimeler", status_code=201)
def api_kelime_ekle(girdi: KelimeGirdi):
    """JSON gövdesiyle yeni kelime ekler (201 Created, 422 geçersiz, 409 tekrar)."""
    try:
        yeni = modeller.Kelime(
            girdi.kelime, girdi.anlam, girdi.seviye, 0,
            girdi.ornek, girdi.tur, girdi.telaffuz,
        )
    except modeller.GecersizKelimeHatasi as hata:
        raise HTTPException(status_code=422, detail=str(hata))

    yeni_id = db.kelime_ekle(
        yeni.kelime, yeni.anlam, yeni.seviye, yeni.ornek, yeni.tur, yeni.telaffuz
    )
    if yeni_id == -1:
        raise HTTPException(status_code=409, detail="Bu kelime zaten kayıtlı")

    kayit = db.kelime_getir(yeni_id)
    return _durum_ekle(kayit) if kayit else {"id": yeni_id, "kelime": yeni.kelime}


@app.put("/api/kelimeler/{kelime_id}")
def api_kelime_guncelle(kelime_id: int, girdi: KelimeGirdi):
    """Mevcut kelimeyi günceller (200 OK, 422 geçersiz, 404 yok, 409 tekrar)."""
    try:
        guncel = modeller.Kelime(
            girdi.kelime, girdi.anlam, girdi.seviye, 0,
            girdi.ornek, girdi.tur, girdi.telaffuz, id=kelime_id,
        )
    except modeller.GecersizKelimeHatasi as hata:
        raise HTTPException(status_code=422, detail=str(hata))

    sonuc = db.kelime_guncelle(
        kelime_id, guncel.kelime, guncel.anlam, guncel.seviye,
        guncel.ornek, guncel.tur, guncel.telaffuz,
    )
    if sonuc == "yok":
        raise HTTPException(status_code=404, detail="Kelime bulunamadı")
    if sonuc == "tekrar":
        raise HTTPException(status_code=409, detail="Bu kelime zaten kayıtlı")

    return _durum_ekle(db.kelime_getir(kelime_id))


@app.patch("/api/kelimeler/{kelime_id}/puan")
def api_puan_guncelle(kelime_id: int, girdi: PuanGirdi):
    """Kelimenin puanını artırır/azaltır (AJAX ve API için)."""
    if girdi.degisim == 0 or abs(girdi.degisim) > 10:
        raise HTTPException(status_code=422, detail="degisim -10 ile +10 arasında (0 hariç) olmalıdır")

    guncel = db.puan_ekle(kelime_id, girdi.degisim)
    if guncel is None:
        raise HTTPException(status_code=404, detail="Kelime bulunamadı")
    return _durum_ekle(guncel)


@app.delete("/api/kelimeler/{kelime_id}", status_code=204)
def api_kelime_sil(kelime_id: int):
    """Kaydı siler. Gövde döndürmez (204 No Content)."""
    if not db.kelime_sil(kelime_id):
        raise HTTPException(status_code=404, detail="Kelime bulunamadı")
    return None


@app.post("/api/quiz/kontrol")
def api_quiz_kontrol(girdi: QuizCevapGirdi):
    """Yazarak test modunda cevabı modeller.Kart.cevapla() ile kontrol eder."""
    kayit = db.kelime_getir(girdi.kelime_id)
    if kayit is None:
        raise HTTPException(status_code=404, detail="Kelime bulunamadı")

    kart = modeller.Kart.kayittan_olustur(kayit)
    dogru = kart.cevapla(girdi.cevap)

    if dogru:
        guncel = db.puan_ekle(girdi.kelime_id, 1)
        yeni_puan = guncel["puan"] if guncel else kart.puan
        yeni_durum = _durum_ekle(guncel)["durum"] if guncel else kart.durum_hesapla(OGRENME_ESIGI)
    else:
        yeni_puan = kayit["puan"]
        yeni_durum = _durum_ekle(kayit)["durum"]

    return {
        "dogru": dogru,
        "beklenen": kayit["anlam"],
        "yeni_puan": yeni_puan,
        "durum": yeni_durum,
    }


@app.get("/api/istatistik")
def api_istatistik():
    """Panel istatistiklerini JSON olarak döner."""
    return db.istatistikler(OGRENME_ESIGI)


@app.get("/api/tanim/{kelime}")
def api_tanim(kelime: str):
    """Dış sözlük servisinden anlam çeker (Hafta 8)."""
    sonuc = sozluk.tanim_getir(kelime)
    if sonuc is None:
        raise HTTPException(
            status_code=404,
            detail="Sözlükte bulunamadı veya internet bağlantısı yok",
        )
    return sonuc
