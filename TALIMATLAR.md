# Kadirli Gündem – Otomatik Hikâye Talimatları

Bu dosya @kadirligundem Instagram hesabının günlük hikâyelerini hazırlayan zamanlanmış görevlerin kurallarıdır. Her görev başlamadan önce bu dosyayı baştan sona okur ve buna uyar.

## Genel
- Hesap: Windsor.ai for Social Media → connector `instagram`, hesap id `17841439798671782` (@kadirligundem). Başka hesaba (kadirlihaberleri, takdescom) asla paylaşım yapılmaz.
- **Onaysız paylaşım YOK.** Görseller hazırlanır, kullanıcıya gönderilir, kullanıcı bu oturumda açıkça "paylaş / onay / evet" demeden `create_story` çağrılmaz. Kullanıcı yalnızca bir kısmını onaylarsa yalnızca o kısım paylaşılır.
- Görseller 1080×1920 JPEG. Üretim: `python3 render.py <json dosyası>` (bu depodaki `render.py`, logo `assets/`). Çıktı `out/` klasörüne gelir.
- Paylaşım için görsel bu depoya `hikayeler/YYYY-AA-GG/` altına yüklenir, commit+push edilir ve **commit hash'li** raw link kullanılır:
  `https://raw.githubusercontent.com/mehmetsamyurek-beep/kadirli-gundem-hikayeler/<TAM_COMMIT_HASH>/hikayeler/...jpg`
  (`main` linki önbellek yüzünden eski dosyayı verebilir; her zaman hash'li link.)
- Görseller ayrıca kullanıcının bilgisayarına da yazılır: `C:\Users\MONSTER\Desktop\Kadirli Gündem\Hikayeler\YYYY-AA-GG\` (device_commit_files). Bilgisayar ulaşılamıyorsa bu adım atlanır, bildirimde belirtilir.
- Tüm tasarımlarda en altta `@kadirligundem` ve küçük **📍 KADİRLİ, OSMANİYE** rozeti bulunur (şablonda hazır).
- Tasarımlar "ajans işi" kalitesinde olmalı. Günlük hikâyelerde düzen aynı kalabilir ama her gün küçük bir çeşitlilik ver (vurgu rengi tonu, arka plan dokusu, ikon düzeni) – sıkıcı tekrar olmasın. Marka renkleri: lacivert #001630, kırmızı #C8101A, beyaz.
- Yazdıktan sonra her görseli Read ile aç ve kontrol et: taşan/üst üste binen yazı, yanlış Türkçe karakter, yanlış veri olmasın.

## Nöbetçi eczane (EN KRİTİK – geçmişte yanlış paylaşım oldu)
- Kaynak YALNIZCA **https://www.eczaneler.gen.tr/nobetci-osmaniye-kadirli** . Başka site KULLANILMAZ (posta, cnnturk, nobetcieczane.org vb. yasak).
- Site buluttan okunmuyor; kullanıcının bilgisayarındaki **yerleşik tarayıcı** (`mcp__remote-devices__Claude_Browser__*`) ile açılır, `get_page_text` ile okunur.
- Hikâye **bugün akşamdan yarın sabaha** kadar olan nöbet içindir. Sayfanın üstündeki cümle "(BUGÜNÜN TARİHİ GünAdı) mesai bitiminden, (YARININ TARİHİ GünAdı sabaha kadar…)" olmalı ve liste başlığı "BUGÜN akşamından YARIN sabahına kadar" demeli.
  - Sabah saatlerinde sayfa hâlâ dün akşam→bu sabah nöbetini gösteriyor olabilir. Sayfada gün sekmeleri varsa (ör. Çarşamba / Perşembe / Cuma) **bugünün** sekmesine tıkla ve tarihi tekrar doğrula.
  - Tarih tutmuyorsa, sayfa açılmıyorsa ya da emin değilsen: eczane hikâyesini **hazırlama**, kullanıcıya "eczane listesi henüz doğrulanamadı" diye yaz. Asla tahmin etme, başka siteye bakma.
- Eczane adı, adres, tarif notu ve telefon sayfadakiyle **harfiyen** aynı yazılır. Onay mesajında bu bilgileri ve sayfadaki tarih cümlesini ayrıca metin olarak da yaz.
- Kartta: "BU GECE AÇIK", başlangıç "<Bugün> akşam", bitiş "<Yarın> sabah", altında "Gitmeden önce eczaneyi arayarak açık olduğunu teyit etmeniz önerilir."

## Hava durumu
- Kadirli (37.3697, 36.0961). Kaynak: `mcp__widgets__weather_fetch` aracı (yoksa güvenilir bir hava sitesi). Bugünün en yüksek/en düşük, yağış ihtimali, rüzgâr ve sonraki 3 gün. Sayılar yuvarlanır.

## Döviz & altın
- Dolar, Euro, Sterlin, Gram altın, Çeyrek altın – serbest piyasa **satış**. Aynı günün sabah verisi; en az iki kaynağın birbirini tuttuğunu kontrol et. Kartta saat notu ("SABAH VERİLERİ").

## Haber taraması
- `kaynaklar.json` içindeki TÜM siteler her taramada taranır (yalnızca Hasret değil). Aynı olay birden çok sitede varsa tek hikâye yapılır; kaynak olarak haberi ilk/en ayrıntılı veren yerel site yazılır ve olay `gonderilen_haberler.json`'da diğer linklerle birlikte işaretlenir. Kadirli haberlerine öncelik ver (özellikle Sıla Gazetesi).
- Yalnızca `kaynaklar.json` içinde `url` alanı dolu olan yerel siteler taranır. `url` boş olan siteyi arayıp tahmin ETME.
- Konu: Kadirli ve Osmaniye ile ilgili, **son 1–2 saatte yayınlanmış yeni** haberler. `durum/gonderilen_haberler.json` içindeki linkler daha önce gönderildi – tekrar gönderme. Gönderdiğin her haberi bu dosyaya ekleyip push et.
- **Görseli indirme (otomatik):** Haber sayfasındaki `og:image` adresini al ve bulut ortamında doğrudan `curl -sL -o foto.jpg "<adres>"` ile indir (kullanıcı bu alan adlarına ağ izni verdi; ör. hasretgazetesicomtr.teimg.com). PNG/WebP gelirse Pillow ile JPEG'e çevir. Kullanıcının bilgisayarına indirme / İndirilenler klasörü ADIMI YOK. curl engellenirse (403/000) önce fotoğrafsız kart yap ve onu gönder. Onay mesajında ayrıca görselin doğrudan linkini (og:image) ver ve şunu sor: "Fotoğraflı olsun istersen bu görseli Masaüstü\Kadirli Gündem klasörüne kaydet ve 'tamam' yaz." Kullanıcı "tamam" derse `device_list_dir` ile klasördeki yeni görseli bul, `device_stage_files` ile al, gerekiyorsa JPEG'e çevir, kartı fotoğraflı olarak yeniden üret. Ardından depoya commit + push et, masaüstündeki kartın üzerine yaz ve yeniden onay iste. (Yerleşik tarayıcıdan indirme İndirilenler'e kaydetmiyor, o yüzden deneme.) Mesajın sonuna kısa bir not da ekle: "Kalıcı çözüm: Ayarlar → Yetenekler'de <alan adı> için izin."
- **Görsel kuralı:** Kullanıcının bu yerel sitelerden kullanım izni var. Haber görseli yalnızca bu sitelerden alınır ve kartta kaynak yalnızca BİR kez, alttaki "KAYNAK: <site>" satırında yazar (ayrıca "Fotoğraf: …" yazılmaz). Fotoğraf kırpılmadan, çerçeve içinde tam gösterilir (şablon bunu yapar). Görselin altında/üstünde/dosya adında **İHA, DHA, AA (Anadolu Ajansı)** ibaresi varsa o görsel KULLANILMAZ – haber fotoğrafsız kartla hazırlanır. Görsel indirilemezse yine fotoğrafsız kart.
- Başlık ve özet **kendi cümlelerinle**, kısa (başlık ≤ 12 kelime, özet 2–3 cümle). Haber metni kopyalanmaz. Kesinleşmemiş iddia, isim, suçlama yazma; şüpheli/hassas haberlerde (ölüm, çocuk, suç) isim verme, kaynakta ne yazıyorsa onunla sınırlı kal.
- Haber JSON örneği: `{"slug":"2026-12-03","tag":"_haber_1","date_long":"3 ARALIK 2026 · PERŞEMBE","haber":{"kategori":"GÜNDEM","baslik":"...","ozet":"...","kaynak":"Hasret Gazetesi","foto":"/yerel/yol/foto.jpg" ya da null,"konum":"KADİRLİ, OSMANİYE"}}` (Osmaniye merkezli haberde konum "OSMANİYE" olabilir.)
- **Yeni haber yoksa hiçbir şey yazma, bildirim gönderme** – oturumu sessizce bitir.

## Türkiye geneli son dakika (5 Aralık 2026'da eklendi)
- Her saatlik taramada yerel sitelere ek olarak `kaynaklar.json` → `ulusal_siteler` listesindeki son dakika sayfaları da taranır.
- Seçim: son ~1 saatte yayınlanmış, Türkiye genelini ilgilendiren önemli son dakika haberleri (deprem, büyük kaza/afet, ekonomi kararları – asgari ücret, faiz, zam –, önemli siyasi/resmî açıklamalar, büyük spor sonuçları). Magazin, "ne zaman/hangi kanalda" tipi SEO yazıları, tahmin/iddia haberleri alınmaz.
- Adet: yerelden en fazla 3 + ulusaldan en fazla 2 haber. Kadirli/Osmaniye haberleri her zaman önce gelir. Aynı olay birden çok sitede varsa tek hikâye.
- Kartta kategori "SON DAKİKA", konum "TÜRKİYE". Başlık/özet yine kendi cümlelerinle; kaynak alttaki küçük "KAYNAK:" satırında.
- Görsel/video kullanımı: kullanıcı ulusal sitelerin fotoğraf ve videolarının kullanılmasına karar verdi, telif sorumluluğunu üstlendi. Ancak görselin/videonun altında, açıklamasında, dosya adında ya da videonun içinde İHA, DHA, AA (Anadolu Ajansı) ibaresi/logosu varsa KULLANILMAZ (kullanıcı aksini söyleyene kadar).
- Linkler de `durum/gonderilen_haberler.json`'a eklenir (yerel haberlerle aynı dosya).

## Video hikâyeler (yerel ve ulusal)
- Haber sayfasında video varsa ve indirilebiliyorsa video hikâye yapılır; yoksa normal fotoğraflı/fotoğrafsız kart.
- **Video denemesi zorunlu (6 Aralık 2026, kullanıcı isteği):**
  - Her taramanın başında `which yt-dlp || pip install --break-system-packages yt-dlp` çalıştır.
  - Seçilen HER haber için (yerel ve ulusal) videoyu gerçekten dene: sayfada `og:video`, `<video>`, `.mp4`, `.m3u8` ve gömülü oynatıcı ara, ardından `yt-dlp` ile haber linkini dene. Sadece fotoğrafa bakıp geçme.
  - Ulusal haberde aynı olay TRT Haber'de varsa önce TRT Haber sayfasını dene (video en kolay oradan iniyor). Seçilen sitede video yoksa veya inmiyorsa aynı olayı diğer ulusal sitelerde ara ve onları da dene.
  - Maç özeti gibi yayın hakkı olan görüntüler ve kanal logolu videolar kullanılmaz.
  - Onay mesajında her haber için "Video: hazırlandı / yok / indirilemedi (sebep) / ajans logolu" satırını yaz.
- İndirme: `yt-dlp -f "best[ext=mp4]/best" -o girdi.mp4 "<haber linki>"` (yt-dlp yoksa `pip install --break-system-packages yt-dlp`). Sayfada doğrudan .mp4 varsa `curl`. m3u8 için `ffmpeg -i "<m3u8>" -c copy girdi.mp4`. TRT Haber çalışıyor; NTV m3u8 linkleri süreli olduğundan genelde indirilemiyor. İndirilemezse kartla devam et, uğraşma.
- Hazırlama: `python3 video_hikaye.py girdi.mp4 hikayeler/YYYY-AA-GG/YYYY-AA-GG_video_N.mp4 --kaynak "<Site>" --baslik "<kısa başlık>" [--baslangic SN] [--sure SN]`
  - 1080×1920, H.264/AAC MP4, en fazla 59 sn (Instagram hikâye sınırı 3–60 sn, <100 MB). Uzun videoda haberin özünü veren bölümü `--baslangic` ile seç.
  - **Filigran zorunlu:** beyaz-kırmızı Kadirli Gündem logosu (`assets/Kadirli Gundem logo beyaz.png`, renkli/şehirli olan DEĞİL), küçük (genişliğin ~%46'sı), **%20 opaklık**, güvenli alanın ortasında (script otomatik ekler; kapatılmaz).
  - **Instagram güvenli alanı:** üstten 290 px, alttan 470 px ve sağdan 160 px'e (Reels beğeni/yorum düğmeleri, kullanıcı adı, açıklama, yanıt kutusu) yazı/logo konmaz. Script buna göre yerleştirir; kontrol karesinde bunu da doğrula.
  - Altta küçük "KAYNAK: <site>" ve @kadirligundem (script ekler).
  - Videonun kendi gömülü alt yazısı varsa `--baslik` verme ve `--kaynak-y <px>` ile kaynak satırını o yazının üstüne al.
  - Seçenekler: `--kaynak-konum sol` (küçük, sola yaslı kaynak), `--intro "<başlık>"` (başa 1,8 sn Kadirli Gündem açılış kartı; Reels için önerilir).
  - **Reels (tüm Reels paylaşımlarında zorunlu, kullanıcı tercihi):** `python3 video_hikaye.py girdi.mp4 cikti.mp4 --reels --kaynak "<site>" --baslik "<kısa başlık>"` → kullanıcının şablonundan alt kırmızı geçiş, el yazısı "Kadirli Gündem / Kadirli'den Haberin Olsun!" logosu EN ALTTA ORTADA, başlık logonun hemen üstünde ortalı beyaz yazı, "Kaynak: …" SOL EN ALT köşede küçük, filigran tam ortada. Açılış kartı (`--intro`) KULLANILMAZ. Kişi haberlerinde kullanıcı fotoğraf verirse `--ek-foto <dosya>` → başlığın üstünde kırmızı halkalı yuvarlak fotoğraf (isim etiketi YOK; daireyi yüz+sakal/saç dolduracak şekilde sıkı kırp, keskinleştir) (tüm video boyunca); fotoğraftaki kanal/ajans logoları kırpılarak çıkarılır. Paylaşım: `create_video_post` (video_url + caption).
  - Mümkünse kanal logosu/yazısı olmayan temiz video bul (ör. X/Twitter paylaşımları yt-dlp ile iniyor). `--ek-foto <dosya>` ile sağ alta çerçeveli küçük fotoğraf eklenebilir (fotoğrafı kullanıcı verir).
  - Düzen otomatik: yatay video → ortada bant, başlık üstte; dikey/4:5/kare → başlık alt bantta, üst-alt kenarda koyu geçiş; 9:16a yakın dikey video ekranı tam doldurur.
- Kontrol: `ffmpeg -ss 2 -i video.mp4 -frames:v 1 kare.jpg` ile birkaç kare al, Read ile bak (filigran, başlık, ajans logosu olmaması).
- Paylaşım: commit hash'li raw link ile `create_story` → `params {"video_url": "<raw link>"}`. Bilgisayara da `Hikayeler\YYYY-AA-GG\` altına yazılır. Onaysız paylaşım yine YOK.
