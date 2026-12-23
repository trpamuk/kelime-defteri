# Kelime Defteri

İngilizce kelime çalışırken kullandığım modern bir kelime takip ve quiz uygulaması. Kelimeyi sözlükten anında aratıp telaffuzu, türü, eş anlamlıları ve örnek cümlesiyle birlikte kaydediyorum; seviyeye ve baş harfe göre filtreliyor, canlı puanlama yapıyor ve **Flaş Kart / Yazarak Test** modlarında kendimi sınıyorum.

KTO Karatay Üniversitesi Bilgisayar Mühendisliği — **Python ile Uygulama Geliştirme** dersi dönem projesi.

## Neler yapıyor

- **Anlık Sözlük Arama (`Free Dictionary API`):** Telaffuz (IPA), sesli okuma (MP3 / tarayıcı `speechSynthesis`), kelime türü, tanım, örnek cümle ve eş anlamlıları getirir; kaydetmeden önce anlam alanını düzenleyip Türkçeye çevirme imkânı sunar.
- **Tam CRUD Kelime Defteri:** Ekleme, düzenleme modalı (`POST /duzenle/{id}`, `PUT /api/kelimeler/{id}`), silme ve doğrulama (`GecersizKelimeHatasi`).
- **Arama, Filtreleme ve Sıralama:** Serbest metin arama (kelime/anlam/örnek), CEFR seviye etiketleri (`A1`–`C2`), Python `set` ile üretilen benzersiz baş harf çipleri ve sıralama seçenekleri.
- **Öğrenme Durumu & Canlı Puanlama:** Puanı sayfa yenilemeden `− / +` ile güncelleme (`PATCH /api/kelimeler/{id}/puan`); `Yeni` / `Çalışılıyor` / `Öğrenildi` durumu ve üst KPI istatistikleri anlık güncellenir.
- **Quiz Stüdyosu (`/quiz`):**
  - **Flaş Kart modu:** 3D çevirmeli kart, sesli okuma, klavye kısayolları (`Space`, `←`, `→`).
  - **Yazarak Test modu:** `Kart.ipucu()` ile ilk harf ipucu, `Kart.cevapla()` ile `set` tabanlı çoklu anlam kontrolü (`POST /api/quiz/kontrol`).
- **Excel Uyumlu CSV İndirme:** `/disa-aktar` ucu `utf-8-sig` kodlamasıyla `data/kelimeler.csv` dosyasını oluşturur ve doğrudan tarayıcıdan indirir.
- **REST JSON API + Swagger:** `/docs` üzerinden denenebilen tam CRUD + quiz kontrol + istatistik + sözlük uçları.

## Kullanılan teknolojiler

| Katman | Teknoloji | Ne için |
|---|---|---|
| Dil | Python 3.10+ | tamamı |
| Web çatısı | FastAPI | HTML sayfaları ve JSON REST API |
| Sunucu | Uvicorn | ASGI sunucusu |
| Şablon | Jinja2 | HTML şablonları (`base` / `index` / `quiz`) |
| Arayüz | Vanilla CSS + JS | modern koyu tema, AJAX güncelleme, 3D kart |
| Veritabanı | SQLite (`sqlite3`) | kalıcı tek dosya veritabanı, ORM yok |
| Dış servis | Free Dictionary API | tanım, telaffuz, ses ve eş anlamlılar |
| HTTP istemcisi | requests | dış servise istek atmak |
| Test | unittest | model, veritabanı ve API testleri (24 test) |

## Kurulum

### Windows

```powershell
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
uvicorn main:app --reload
```

Ya da doğrudan `baslat.bat` dosyasına çift tıklayarak başlatabilirsiniz.

### Linux / macOS

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn main:app --reload
```

Adresler:

- Uygulama: <http://127.0.0.1:8000>
- Quiz Stüdyosu: <http://127.0.0.1:8000/quiz>
- Swagger (API dokümanı): <http://127.0.0.1:8000/docs>

Depoda `data/kelimeler.db` dosyası farklı CEFR seviyelerinde **15 örnek kelime** ile hazır gelir. Sıfırlayıp yeniden yüklemek için:

```bash
python ornek_veri.py
```

Testler:

```bash
python -m unittest discover -s tests -v
```

Toplam **24 test** (`tests/test_modeller.py` + `tests/test_app.py`) bulunur.

## Dosya yapısı

```
kelime-defteri/
├── main.py              FastAPI uygulaması: HTML sayfaları + REST JSON API
├── db.py                SQLite işlemleri, hafif şema migration, arama ve istatistik
├── modeller.py          Kelime, Kart(Kelime), GecersizKelimeHatasi, temizle()
├── sozluk.py            Free Dictionary API istemcisi (tanım, IPA, ses, eş anlamlı)
├── ornek_veri.py        15 örnek kelimeyi yükleyen yardımcı betik
├── config.json          Ayarlar (seviyeler, CSV yolu, öğrenme eşiği)
├── requirements.txt     Gerekli 5 paket
├── static/
│   └── style.css        Modern koyu tema tasarım sistemi ve animasyonlar
├── templates/
│   ├── base.html        Ortak üst menü, toast ve sesli okuma yardımcıları
│   ├── index.html       Ana panel: KPI kartları, sözlük arama, filtreler, tablo, modal
│   └── quiz.html        Quiz Stüdyosu: Flaş Kart (3D) ve Yazarak Test
├── tests/
│   ├── test_modeller.py Model ve kalıtım testleri
│   └── test_app.py      Geçici SQLite ile DB + API entegrasyon testleri
└── data/
    ├── kelimeler.db     SQLite veritabanı
    └── kelimeler.csv    CSV dışa aktarım dosyası
```

## Veritabanı şeması

```sql
CREATE TABLE kelimeler (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    kelime          TEXT NOT NULL UNIQUE,
    anlam           TEXT NOT NULL,
    seviye          TEXT NOT NULL,
    puan            INTEGER NOT NULL DEFAULT 0,
    ornek           TEXT DEFAULT '',
    tur             TEXT DEFAULT '',
    telaffuz        TEXT DEFAULT '',
    eklenme_tarihi  TEXT DEFAULT CURRENT_TIMESTAMP
);
```

`tablo_olustur()` eski şemadan kalma bir `kelimeler.db` gördüğünde `PRAGMA table_info(kelimeler)` ile kontrol edip eksik kolonları (`tur`, `telaffuz`, `eklenme_tarihi`) `ALTER TABLE` ile güvenle ekler.

## API uçları

| Metot | Yol | Açıklama |
|---|---|---|
| GET | `/` | Ana sayfa (`?harf=&seviye=&arama=&sirala=&onizle=`) |
| POST | `/ekle` | Formdan yeni kelime ekleme |
| POST | `/duzenle/{id}` | Düzenleme modalından kelime güncelleme |
| POST | `/sil/{id}` | Kelime silme |
| POST | `/puan/{id}` | Form tabanlı puan güncelleme |
| GET | `/quiz` | Quiz Stüdyosu (`?mod=kart\|yazma&seviye=&adet=`) |
| GET | `/disa-aktar` | CSV dosyasını `data/kelimeler.csv` olarak yazar ve indirir |
| GET | `/api/kelimeler` | Filtreli, aramalı ve sıralı JSON listesi |
| GET | `/api/kelimeler/{id}` | Tek kayıt (yoksa 404) |
| POST | `/api/kelimeler` | JSON ile ekleme (201, geçersiz 422, tekrar 409) |
| PUT | `/api/kelimeler/{id}` | JSON ile güncelleme (200, geçersiz 422, yok 404, tekrar 409) |
| PATCH | `/api/kelimeler/{id}/puan` | Puan artır/azalt (`{"degisim": 1}`) |
| DELETE | `/api/kelimeler/{id}` | Kayıt silme (204, yoksa 404) |
| POST | `/api/quiz/kontrol` | `Kart.cevapla()` ile yazılı cevabı kontrol eder |
| GET | `/api/istatistik` | Toplam, öğrenilen, dağılım, benzersiz baş harfler |
| GET | `/api/tanim/{kelime}` | Dış sözlükten tanım, ses URL ve eş anlamlılar |
| GET | `/docs` | Swagger arayüzü |

## Ders kapsamı (1–10. haftalar)

| Hafta | Konu | Nerede |
|---|---|---|
| 1 | Python temelleri, veri tipleri | `modeller.py` — tipler ve `__main__` deneme bloğu |
| 2 | Koşullar, döngüler, string işlemleri | `modeller.py` — `temizle()`, `ipucu()`, `seviye_atla()` |
| 3 | `list`, `tuple`, `set`, `dict` | `modeller.py` (`GECERLI_SEVIYELER` tuple, `kabul_edilen_cevaplar` set), `db.py` (`mevcut_harfler` set, `dict`, `list`), `sozluk.py` (`es_anlam_kumesi` set) |
| 4 | Fonksiyonlar, modüller, organizasyon | `main` / `db` / `modeller` / `sozluk` ayrımı |
| 5 | Dosya işlemleri, JSON/CSV, hata yönetimi | `config.json`, `disa_aktar()` (`utf-8-sig` CSV), `try/except` |
| 6 | OOP I: sınıf, nesne, kalıtım, property | `modeller.py` — `Kelime` ve `Kart(Kelime)` canlı olarak `/quiz` ve `/api/quiz/kontrol` içinde |
| 7 | OOP II: özel metotlar, özel exception, test | `__str__`, `__eq__`, `__repr__`, `GecersizKelimeHatasi`, `tests/` (24 test) |
| 8 | Dış servislerden veri alma / API | `sozluk.py` — `tanim_getir()` ve `/api/tanim/{kelime}` |
| 9 | SQLite | `db.py` — `CREATE` / `ALTER` / `INSERT` / `UPDATE` / `DELETE` / `SELECT` / `GROUP BY` |
| 10 | FastAPI ile web & REST API | `main.py` — Jinja2 sayfaları, `StaticFiles`, `FileResponse`, Pydantic şemaları, tam HTTP durum kodları |
