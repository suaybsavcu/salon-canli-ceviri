# Salon Canlı Çeviri

İngilizce konuşmayı canlı dinler, perdeye Türkçe altyazı yazar. Tek bir `index.html` dosyasıdır; kurulum ve sunucu gerektirmez.

**Aç:** https://suaybsavcu.github.io/salon-canli-ceviri/

## Hangi seçenek?

| Seçenek | Ücret | Anahtar | Ne zaman |
|---|---|---|---|
| Chrome | Ücretsiz | Gerekmez | Deneme ve yedek. Bilgisayarda Chrome 138+ |
| Soniox | Saati yaklaşık 0,18 $ | [console.soniox.com](https://console.soniox.com) | Etkinlik günü |
| Gemini Live Translate | Ücretsiz katman, limitli | [aistudio.google.com/apikey](https://aistudio.google.com/apikey) | Bedava deneme |

Fiyatlar Aralık 2026'da kontrol edildi.

## Kullanım

1. Sayfayı bilgisayarda Chrome ile aç.
2. Çeviri seçeneğini seç, gerekiyorsa API anahtarını yapıştır.
3. **Sesi test et**'e bas, mikrofonu ya da mikser girişini seç. Konuşurken çubuk oynamalı.
4. **Örnek altyazıyla perdeyi dene** ile en arka sıradan okunuyor mu bak.
5. Pencereyi projeksiyona taşı, **Çeviriyi başlat**'a bas, `F` ile tam ekran yap.

| Tuş | İş |
|---|---|
| `F` | Tam ekran |
| `Boşluk` | Duraklat / devam |
| `+` `-` | Yazı boyutu |
| `T` | Perdeyi temizle |

Bitirince konuşmanın Türkçe metnini `.txt` olarak indirebilirsin.

## Etkinlik günü kontrol listesi

- [ ] Ses mikserden laptopa kabloyla geliyor
- [ ] Mikserden gelen seste gürültü azaltma kapalı
- [ ] Konuşmacı adları ve terimler yazıldı (Soniox)
- [ ] Aynı salonda, aynı mikrofonla en az 10 dakika prova yapıldı
- [ ] Telefon hotspot'u yedek internet olarak hazır
- [ ] Laptop prize takılı, bildirimler kapalı
- [ ] PowerPoint canlı altyazı yedekte açık
- [ ] API hesabında bakiye var

## Güvenlik ve gizlilik

- **API anahtarını koda ya da repoya yazma.** Sayfa herkese açıktır. Anahtarı ekrana girersin; yalnızca açık sekmede tutulur.
- Sayfa, tarayıcı kuralı (CSP) gereği yalnızca Soniox ve Google çeviri adreslerine bağlanabilir.
- Konuşmanın sesi seçtiğin servise gider. Chrome seçeneğinde ses tanıma Google sunucularında yapılabilir. Konuşmacıya önceden haber ver.
- Etkinlikten sonra anahtarı servis panelinden silmek en temizidir.

## Bilinen sınırlar

- Yapay zekâ özel isimlerde, sayılarda ve teknik terimlerde hata yapabilir. Resmî ya da kritik etkinlikte insan tercüman kullan.
- Gemini bağlantısı yaklaşık 10 dakikada bir yenilenir; o anda kısa bir duraksama olabilir.
- İnternet kısa süre koparsa son 15 saniyenin sesi saklanır ve bağlantı gelince çevrilir (Soniox ve Gemini).

## Test

Testler gerçek API'ye bağlanmaz, servisleri taklit eder.

```bash
pip install playwright && playwright install chromium
python tests/test_sayfa.py
```
