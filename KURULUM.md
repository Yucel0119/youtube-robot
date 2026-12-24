# YouTube çocuk şarkısı robotu

Sen her gün bir konu yazarsın, robot gerisini yapar:

1. GitHub'da başlığı konu olan bir **Issue** açarsın (ör. "Dinozorlar").
2. Robot konuyu 4 şarkılık bir hikâyeye çevirir, sözleri yazar ve kontrol eder.
3. Şarkıları üretir, sözler anlaşılıyor mu diye dinler, anlaşılmayanı yeniden yapar.
4. Animasyonu, kapağı, başlığı, açıklamayı ve etiketleri hazırlar.
5. YouTube'a **herkese açık** yükler, bağlantıyı Issue'nun altına yazar ve Issue'yu kapatır. GitHub bunu sana e-postayla da bildirir.

Bilgisayarının açık olması gerekmez, GitHub'ın sunucusunda çalışır.

## Kurulum (bir kez)

### 1. GitHub
1. github.com'da hesap aç, **New repository** ile **Public** bir depo oluştur.
2. Zip'i bilgisayarında aç. Depoda **Add file > Upload files** de, `youtube-robot` klasörünün **içindeki her şeyi** sürükle, **Commit changes** de.
3. Depoda `.github/workflows/robot.yml` dosyasını görüyorsan tamam. Görmüyorsan gizli klasörler gitmemiştir; aynı işi GitHub Desktop programıyla yap.

**Neden Public?** Günlük video için ücretsiz süre sınırsız olur ve sunucu daha hızlıdır. Dosyalar ve konular herkese görünür, anahtarların görünmez. Senden başkasının açtığı Issue'lar robotu çalıştırmaz. **Private** depoda ayda 2.000 dakika ücretsizdir; denememde bir video 35 dakika kadar sürdü (GitHub'da ölçülmedi), yani her güne yeter ama bol denemeye yetmez.

### 2. Google izni
1. console.cloud.google.com adresinde yeni proje aç.
2. **APIs & Services > Library** içinde **YouTube Data API v3** için **Enable** de.
3. **Google Auth Platform** bölümünde uygulamayı oluştur: ad, e-posta, **External**.
4. **Audience** sayfasında **Publish app** ile durumu **In production** yap. "Testing" kalırsa izin 7 günde bir düşer.
5. **Clients > Create client**: tür **Web application**. **Authorized redirect URIs** alanına şunu ekle:
   `https://developers.google.com/oauthplayground`
6. Çıkan **Client ID** ve **Client secret** değerlerini sakla.

### 3. Yenileme anahtarı
1. developers.google.com/oauthplayground adresini aç.
2. Sağ üstteki dişliye tıkla, **Use your own OAuth credentials** kutusunu işaretle, Client ID ve secret'ı yapıştır.
3. Soldaki **Input your own scopes** kutusuna yapıştır: `https://www.googleapis.com/auth/youtube.upload`
4. **Authorize APIs** de, kanalın olduğu hesabı seç. "Google bu uygulamayı doğrulamadı" uyarısında **Advanced** ile devam et; uygulama senin.
5. **Exchange authorization code for tokens** de, **Refresh token** değerini kopyala.

### 4. Anahtarları GitHub'a koy
Depoda **Settings > Secrets and variables > Actions > New repository secret**. Dördü de gerekli:

| Ad | Değer |
|---|---|
| `YT_CLIENT_ID` | Client ID |
| `YT_CLIENT_SECRET` | Client secret |
| `YT_REFRESH_TOKEN` | Refresh token |
| `GEMINI_API_KEY` | aistudio.google.com/apikey adresinden ücretsiz anahtar (konuyu şarkı sözüne bu çevirir) |

Bu değerleri kimseye gönderme, dosyalara ve Issue'lara yazma.

### 5. Kanal
youtube.com/verify adresinde kanalı telefonla doğrula. Doğrulanmazsa özel kapak konamaz.

### 6. Dene
Depoda **Actions > YouTube robotu > Run workflow**:
1. Önce **kontrol** seç. Anahtarları dener, bir şey yüklemez.
2. Sonra **uret** seç, **konu** kutusuna bir konu yaz. Videoyu yapar ama yüklemez; çalışmanın sayfasının altından indirip izle.
3. Beğendiysen günlük kullanıma geç.

## Her gün

**Issues > New issue**, başlığa konuyu yaz, **Create** de. Telefonda GitHub uygulamasından da olur.

- Başlık: `Trafik ışıkları`
- Açıklama (istersen): `Kırmızıda dur, yeşilde geç. Karamel ile Vakvak olsun.`

Robot hemen başlar. Kurallar:

- **Günde 1 video.** Birden çok konu açarsan sıraya girer, her gün 15:23'te sıradaki yapılır. Pazar günü 7 konu yazıp haftayı doldurabilirsin.
- **Konu yoksa video yok.** O gün bir şey yayınlanmaz.
- **Vazgeçmek:** Issue'yu robot başlamadan kapat. Başladıysa **Actions** sayfasında çalışmayı **Cancel** et ve Issue'yu kapat.
- **Hazır bölüm:** Başlığa `hazır` yazarsan `bolumler` klasöründeki hazır bölümlerden sıradaki yayınlanır.
- **Olmayan konu:** Çocuğa uygun olmayan konuyu nedenini yazıp kapatır. Marka ve çizgi film karakteri istenirse adını kullanmadan genel karşılığını anlatır.
- **Sorun çıkarsa** nedenini Issue'nun altına yazar ve ertesi çalışmada yeniden dener. Sözler 3 gün üst üste anlaşılmazsa konuyu bırakır.

Karakterler: Pofi (tavşan), Boncuk (kedi), Tonton (ayı), Vakvak (ördek), Karamel (köpek), Bulut (koyun), Minnoş (inek), Zıpzıp (kurbağa).

## Ayarlar

- **Günlük sınır:** `ayarlar.json` içinde `gunde_en_fazla`.
- **Konu yoksa hazır bölüm yayınlansın:** `konu_yoksa` değerini `hazir` yap.
- **Önce gizli yüklensin, ben bakıp açayım:** `gizlilik` değerini `private` yap.
- **Sıradaki konunun saati:** `.github/workflows/robot.yml` içindeki `cron` satırı (UTC yazılır, Türkiye saatinden 3 saat geri).
- **Durdurmak:** Actions > YouTube robotu > **Disable workflow**.
- **Yüklenenler:** `durum.json`.

## GitHub'ın kuralı ve kendi bilgisayarın

GitHub'ın sunucuları yazılım geliştirme ve yayınlama içindir; şartları, depodaki yazılımla ilgisiz işlerde ve aşırı kullanımda erişimi kısıtlayabileceğini söyler. Her gün video üretmek bu kurala takılabilir. Takılırsa aynı robot kendi bilgisayarında ücretsiz çalışır; bilgisayarın o sırada açık olması gerekir:

1. Depoyu **Private** yap (Settings > General > Change visibility).
2. Windows'ta Microsoft Store'dan **Ubuntu** kur, aç ve şunu çalıştır:
   `sudo apt update && sudo apt install -y build-essential cmake git curl libegl1 libgl1`
3. Depoda **Settings > Actions > Runners > New self-hosted runner > Linux** sayfasındaki komutları Ubuntu penceresine sırayla yapıştır.
4. **Settings > Secrets and variables > Actions > Variables** içinde `MAKINE` adında, değeri `self-hosted` olan bir değişken ekle.

Konu vermek yine aynı: Issue açarsın.

## Lisanslar

Şarkı motoru ACE-Step 1.5 ve acestep.cpp (MIT), yazı tipi Baloo 2 (OFL), nesne çizimleri Noto Emoji (OFL), `yt-*` skill'leri Jake Schincariol (MIT). Karakterler ve sahneler bu proje için yapıldı.
