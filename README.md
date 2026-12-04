# Kar Tatili Bildirim Ajanı (Konya: Selçuklu, Meram, Karatay, Ilgın)

GitHub Actions her 5 dakikada bir şu kaynakları tarar, Selçuklu / Meram / Karatay / Ilgın'ı
(veya il genelini) kapsayan bir kar tatili duyurusu çıkarsa **Google Takvim'inize 2 dakika
sonra başlayan kırmızı bir etkinlik ekler**. Etkinlik telefonda anında bildirim olarak gelir.

| Kaynak | Nasıl |
|---|---|
| Konya Valiliği, Konya İl MEB | Ana sayfadaki duyuru başlıkları; duyuru metninde hedef ilçe / il geneli aranır |
| Selçuklu, Meram, Karatay, Ilgın İlçe MEB | Ana sayfadaki duyuru başlıkları |
| Ilgın Kaymakamlığı, Ilgın Belediyesi | Ana sayfadaki duyuru başlıkları (Ömer Apil'in paylaşımları genelde buraya da düşer) |
| Google Haberler (son 2 gün) | "Konya / Ilgın okullar tatil" haberleri; tragikkonya, konyaakom gibi hesapların duyurduğu tatil birkaç dakikada yerel haber sitelerine düşer |
| X / Instagram (isteğe bağlı) | `EXTRA_FEEDS` secret'ına RSS adresi eklenirse (aşağıya bakın) |

- "Okullar tatil mi?" gibi soru başlıkları, yarıyıl/bayram tatilleri yok sayılır.
- Aynı duyuru için ikinci kez bildirim gelmez (`state.json`). Haberler için en fazla 6 saatte bir bildirim.
- İlk çalıştırmada sadece "✅ Kar tatili ajanı çalışıyor" test etkinliği gelir.

## Kurulum

### 1. Depo
Depoyu **public** açın. Neden: 5 dakikada bir çalışma ayda ~8.600 dakika eder; private depoda
ücretsiz kota 2.000 dakika, public depoda sınırsız. Şifreleriniz "secret" olarak saklandığı için
public depoda da görünmez.

### 2. Google Takvim izni (bir kere, ~10 dk)
Takvim bir **Google hesabına** ait olmalı. veliyavas@hotmail.com ile açılmış bir Google hesabınız
varsa (Gmail olmadan da açılabilir) onu kullanın; telefondaki Google Takvim uygulamasında da bu hesap açık olmalı.

1. https://console.cloud.google.com → yeni proje oluşturun.
2. "APIs & Services → Library" → **Google Calendar API** → Enable.
3. "OAuth consent screen" → External → uygulama adı ve e-postanızı girin → kaydedin →
   **Publish app / In production** yapın (Testing'de kalırsa izin 7 günde düşer; "doğrulanmamış uygulama"
   uyarısı kendi kullanımınız için sorun değil).
4. "Credentials → Create credentials → OAuth client ID → **Web application**".
   "Authorized redirect URIs" kısmına `https://developers.google.com/oauthplayground` ekleyin → Create.
   Çıkan **Client ID** ve **Client secret**'ı not edin.
5. https://developers.google.com/oauthplayground adresini açın (Python gerekmez):
   - Sağ üstteki ⚙️ → "Use your own OAuth credentials" işaretleyin → Client ID / secret'ı yapıştırın.
   - Soldaki kutuya `https://www.googleapis.com/auth/calendar` yazın → **Authorize APIs** →
     takvim hesabınızla giriş yapıp izin verin ("doğrulanmamış uygulama" uyarısında Gelişmiş → Devam).
   - **Exchange authorization code for tokens** → çıkan **Refresh token**'ı kopyalayın.

   (Python biliyorsanız alternatif: Desktop app türü client + `python tools/get_refresh_token.py client_secret.json`.)

### 3. GitHub secret'ları
Depo → Settings → Secrets and variables → Actions → New repository secret:

| Ad | Değer |
|---|---|
| `GOOGLE_CLIENT_ID` | 2. adımda çıkan |
| `GOOGLE_CLIENT_SECRET` | 2. adımda çıkan |
| `GOOGLE_REFRESH_TOKEN` | 2. adımda çıkan |
| `GOOGLE_CALENDAR_ID` | (isteğe bağlı) boş bırakılırsa ana takvim |
| `EXTRA_FEEDS` | (isteğe bağlı) her satıra bir RSS adresi |

### 4. Çalıştırma
Actions sekmesi → "Kar tatili taraması" → **Run workflow**. Birkaç dakika içinde telefonunuza test bildirimi gelmeli.
Sonrasında kendiliğinden 5 dakikada bir çalışır.

## Bilinmesi gerekenler
- **Zamanlama:** GitHub otomatik zamanlamayı saatlerce geciktirebildiği için her otomatik çalıştırma ~5,5 saat açık kalıp
  5 dakikada bir tarar; bir sonraki çalıştırma sıraya girip devralır. Valilik duyuruları
  genelde akşam yapıldığı için bu çoğu zaman sorun olmaz.
- **X / Instagram:** İkisi de giriş yapmadan otomatik okumayı engelliyor; resmi API'leri ücretli/izinli.
  Bu yüzden haber akışları kullanılıyor. Doğrudan takip isterseniz rss.app gibi bir servisten
  @tragikkonya, @konyaakom, Ömer Apil hesapları için RSS adresi alıp `EXTRA_FEEDS`'e ekleyin
  (bu servislerin çoğu ücretli).
- **Erişim:** Bazı .gov.tr siteleri yurt dışı sunuculara (GitHub sunucuları ABD'de) zaman zaman cevap vermez.
  Actions kayıtlarında `✗` görürseniz o kaynak o tur atlanmıştır; diğerleri çalışmaya devam eder.
- **Kaynak eklemek / kelime değiştirmek:** `config.py`.
- **Elle deneme:** `python monitor.py --dry-run` (takvime yazmaz, state kaydetmez).
