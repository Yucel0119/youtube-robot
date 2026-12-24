---
name: cocuk-bolumu
description: >-
  Pofi ve Arkadaşları kanalı için yeni animasyonlu şarkı bölümü yazar, düzeltir ve robota ekler.
  "yeni bölüm yaz", "şarkı ekle", "şu konuda bölüm yap", "sözleri düzelt", "robotu çalıştır" gibi isteklerde kullan.
---

# cocuk-bolumu

Günlük akışta sahibi GitHub'da Issue açar, robot konuyu Gemini'ye yazdırır. Bu skill elle bölüm yazmak içindir. `bolumler/` içindeki `konu` alanı olmayan dosyalar "hazır bölüm"dür; başlığı `hazır` olan Issue sıradakini yayınlar. Yeni bölüm = yeni bir JSON dosyası.

## Yeni bölüm

1. `bolumler/*.json` dosyalarındaki `baslik` ve `aciklama` alanlarını oku. Yeni konu ve hikâye bunlardan açıkça farklı olsun; YouTube aynı kalıbın tekrarını para kazandırmaz.
2. Tek bir küçük hikâye kur: başlangıç, küçük bir sorun, çözüm. 4-5 şarkı bu hikâyenin sırayla sahneleridir.
3. Dosyayı `bolumler/NN-kisa-ad.json` olarak yaz. Alanlar için `bolumler/01-pofinin-bir-gunu.json` örnektir.
4. `python -m robot denetle` çalıştır, çıkan her satırı düzelt.

## Söz kuralları

- Satır 5-10 hece; aynı kıtada heceler yakın, sonlar kafiyeli. Şarkı motoru uzun satırda kelime yutar.
- Düzen: kıta, nakarat, kıta, nakarat; her biri 4 satır, iki nakarat aynı.
- Kelimeler görüntüyü yönetir. Nesne adları (elma, güneş, balon...) ekranda belirir; hareket kelimeleri (zıpla, kaldır, çırp, dön, koş, uyu, fırçala) karaktere yaptırılır. Eşleme `robot/sozler.py` içindeki `NESNE_KOK` ve `HAREKET_KOK` tablolarındadır.
- Tabloda olmayan nesneler için bölümün `nesneler` alanı kullanılır: kelime kökü -> tek emoji, ör. `"nesneler": {"dino": "🦕", "yapra": "🌿"}`. Kök, kelimenin ek alınca değişmeyen başıdır. `say` ve `kapak_nesneler` bu kökleri de alır; `kapak_nesneler` sözsüz yerlerde arkadan geçit yapar.
- Olumsuz emir hareketi yine tetikler ("koşma" karakteri koşturur). Olumlu söyle: "yavaş ol".
- `say` alanı verilen şarkıda sayılar okundukça büyük rakam ve o kadar nesne çizilir. Sayının ardından nesne adı gelirse o sayılır ("üç çiçek"), gelmezse `say` nesnesi. `"say": "parmak"` el üzerinde parmak açar; `"mum"` pastada mum yakar, geriye sayarken söndürür.
- `say` olan şarkıda "bir" sözcüğünü yalnızca sayı olarak kullan, yoksa ekranda 1 çıkar.
- Korku, tehlikeli davranış, marka, tanınmış çizgi film karakteri, bilinen şarkıdan alıntı yok.

## Başlık ve kapak

Başlık adayları için `yt-package`, etiket ve açıklama için `yt-seo` skill'inden yararlan. O skill'lerin puanlayıcıları İngilizceye göre yazılmıştır; Türkçe başlıkta puana değil ilkeye bak (kapak yazısı başlığı tekrar etmesin, ilk 40 karakter konuyu söylesin).

Yorum, bildirim, bitiş ekranı gibi öğeler çocuklara özel videolarda kapalıdır. `yt-comment` yalnızca diğer kanallar için işe yarar.
