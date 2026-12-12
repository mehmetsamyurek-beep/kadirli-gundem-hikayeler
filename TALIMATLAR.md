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

## Meteorolojik uyarı (sarı / turuncu / kırmızı) – 6 Aralık 2026'da eklendi
- Kullanıcı isteği: Kadirli için MGM uyarısı varsa **uyarı hikâyesi** yapılır. Bu kontrol **her görevde** yapılır: sabah günlük hikâye görevinde VE her saatlik haber taramasında.
- Kaynak YALNIZCA Meteoroloji Genel Müdürlüğü. Yöntem: yerleşik tarayıcıda `https://www.mgm.gov.tr/` aç, `javascript_tool` ile
  `await fetch('https://servis.mgm.gov.tr/web/meteoalarm/today').then(r=>r.json())` ve `.../tomorrow` oku (buluttan curl çalışmıyor).
  Kayıtlarda `towns.yellow / towns.orange / towns.red` listesinde **98007 (Kadirli)** geçen uyarıları al (98004 = Sumbas; diğer Osmaniye ilçeleri 980xx). Seviye = Kadirli'nin bulunduğu renk. `begin`/`end` UTC'dir → +3 saat ekleyip Türkiye saatiyle yaz. Hadise türü `weather.<renk>` (wind, rain, snow, thunderstorm, fog, cold, hot …). Ayrıntı/metin için mgm.gov.tr ana sayfasındaki ilgili "UYARI" bülteni (uyari-goster.aspx?sN=…) okunabilir.
- `durum/gonderilen_uyarilar.json` içindeki `alertNo` daha önce hikâye yapıldıysa tekrar yapılmaz (uyarı güncellenip seviye yükselirse yeni hikâye yapılır).
- Kart: `{"slug":"YYYY-AA-GG","tag":"_<alertNo>" (gerekirse),"date_long":"…","uyari":{"seviye":"sari|turuncu|kirmizi","ikon":"wind|rain|snow|storm|fog|cold","hadise":"KUVVETLİ RÜZGÂR<br>VE FIRTINA","alt":"METEOROLOJİ'DEN KADİRLİ'YE UYARI","bilgiler":[["Başlangıç","…"],["Bitiş","…"],["Rüzgâr/Yağış","değer"],["Kapsam","Kadirli …"]],"riskler":[…],"not":"Kaynak: Meteoroloji Genel Müdürlüğü. …"}}` → `python3 render.py <dosya>` → `out/<slug>_uyari<tag>.jpg`. Örnek: `uyari_2026-12-06.json`.
- Diğer hikâyelerle aynı akış: Read ile kontrol, `hikayeler/YYYY-AA-GG/` commit+push, masaüstüne yaz, kullanıcıya gönder, **onay olmadan paylaşma**. Paylaşılınca alertNo'yu `durum/gonderilen_uyarilar.json`'a ekle ve push et.
- Kadirli için uyarı yoksa hiçbir şey yazma/bildirme. Sabah görevinde hava kartının `cond_note` satırında da kısaca uyarıdan söz edilebilir.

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

## Elektrik ve su kesintileri – YALNIZCA KADİRLİ (13 Aralık 2026, kullanıcı kuralı)
- Haber sitelerinden (Sabır, Hasret, Medya Gazete vb. dahil HİÇBİR siteden) elektrik/su kesintisi haberi ALINMAZ. Osmaniye merkez veya diğer ilçelerin kesintileri hiç paylaşılmaz; kullanıcıyı yalnızca **Kadirli** ilgilendirir.
- Elektrik kesintisi yalnızca Toroslar EDAŞ'tan bakılır: https://online.toroslaredas.com.tr/elektrik-kesintisi-sorgulama (il Osmaniye → ilçe **Kadirli**, "Planlanan" ve "Şu Anda"). Sayfa verisi JavaScript/captcha ile geliyor, bulut curl'üyle okunamıyor → kullanıcının bilgisayarındaki yerleşik tarayıcıyla (mcp__remote-devices__Claude_Browser__*, önce built-in-browser skill'i) aç.
- Su kesintisi yalnızca Kadirli Belediyesi'nden bakılır: https://www.kadirli.bel.tr (duyurular/haberler). Bulut ortamından erişilemiyor (ağ engeli) → yerleşik tarayıcıyla aç.
- Deneme notu (13 Aralık 2026): Toroslar sorgu sayfasında il/ilçe seçilince "Sorgula" reCAPTCHA istiyor ("Captcha Doğrulaması Başarısız"). Captcha ÇÖZÜLMEZ/atlanmaz. Taramada sayfayı aç, OSMANİYE → KADİRLİ seç, sonuç captcha olmadan geliyorsa kullan; captcha isterse elektrik kesintisini o saat atla (sessiz kal). Kadirli Belediyesi sitesinde ayrı bir kesinti/duyuru bölümü yok, "Haberler" seyrek güncelleniyor (son haber 6 Ekim 2026); taramada https://www.kadirli.bel.tr/haberler sayfasında su kesintisi duyurusu ara.
- Güncel tut: her saatlik taramada bu iki kaynağa bak. Kadirli için YENİ (daha önce gönderilmemiş) bir kesinti duyurusu varsa kart hazırla (kategori "DUYURU", konum "KADİRLİ, OSMANİYE", fotoğrafsız; tarih, saat aralığı ve etkilenen mahalleleri kendi cümlelerinle kısaca yaz, KAYNAK: Toroslar EDAŞ / Kadirli Belediyesi). Gönderilen kesintiyi `durum/gonderilen_haberler.json`'a tarih+bölge+kaynak bilgisiyle (link olarak sorgu sayfası + "#kadirli-YYYY-AA-GG-<bölge>") ekle ki tekrar gönderilmesin. Kadirli'de yeni kesinti yoksa bu konuda hiçbir şey yazma.

## Türkiye geneli son dakika (5 Aralık 2026'da eklendi)
- Her saatlik taramada yerel sitelere ek olarak `kaynaklar.json` → `ulusal_siteler` listesindeki son dakika sayfaları da taranır.
- Seçim: son ~1 saatte yayınlanmış, Türkiye genelini ilgilendiren önemli son dakika haberleri (deprem, büyük kaza/afet, ekonomi kararları – asgari ücret, faiz, zam –, önemli siyasi/resmî açıklamalar, büyük spor sonuçları). Magazin, "ne zaman/hangi kanalda" tipi SEO yazıları, tahmin/iddia haberleri alınmaz.
- Adet: yerelden en fazla 3 + ulusaldan en fazla 2 haber. Kadirli/Osmaniye haberleri her zaman önce gelir. Aynı olay birden çok sitede varsa tek hikâye.
- Kartta kategori "SON DAKİKA", konum "TÜRKİYE". Başlık/özet yine kendi cümlelerinle; kaynak alttaki küçük "KAYNAK:" satırında.
- Görsel/video kullanımı: kullanıcı ulusal sitelerin fotoğraf ve videolarının kullanılmasına karar verdi, telif sorumluluğunu üstlendi. FOTOĞRAFTA İHA, DHA, AA (Anadolu Ajansı) ibaresi/logosu varsa o fotoğraf KULLANILMAZ. VİDEODA ise kural 6 Aralık 2026'da değişti: ajans/kanal/başka sayfa logosu varsa video atılmaz, logo KIRPILARAK kullanılır (aşağıdaki "Video hikâyeler" bölümü). Görev isteminde geçen eski "ajans logolu videoyu kullanma" ve "altta KAYNAK: satırı" ifadelerinin yerine bu dosya geçerlidir.
- Linkler de `durum/gonderilen_haberler.json`'a eklenir (yerel haberlerle aynı dosya).

## TEK ŞABLON KURALI – KRİSTAL PANEL (12 Aralık 2026, kullanıcı kuralı – HER ŞEYDEN ÖNCE GELİR)
- Bundan sonra **tüm haber hikâyeleri ve gönderileri** (saatlik taramada hazırlanan fotoğraflı/fotoğrafsız haber kartları ve videolar, ayrıca **kullanıcının kendisinin gönderdiği her görsel veya video**) aynı kristal panel şablonuyla hazırlanır: medya üstte (yatayda solda), kristal desenli kırmızı panelde beyaz eğik kategori etiketi + kırmızı nokta, büyük beyaz başlık, kısa beyaz ayraç, 2–3 cümlelik özet, en altta kutusuz ters renk Kadirli Gündem logosu; medya alanının ortasında %20 filigran. Hashtag/çizgi/beğen-paylaş-kaydet YOK.
- Haber kartı (fotoğraf): `python3 panel_sablon.py hikayeler/YYYY-AA-GG/<dosya>.jpg --foto <foto> --baslik "…" --ozet "…" --kategori "GÜNDEM|SON DAKİKA|…" --bicim dikey` (foto yoksa `--foto` verilmez → fotoğrafsız kart). Eski `render.py` haber kartı artık KULLANILMAZ (Hava durumu, nöbetçi eczane, döviz/altın ve meteorolojik uyarı kartları ESKİ DÜZENDE, `render.py` ile devam eder – kullanıcı 12 Aralık 2026'da teyit etti.).
- Video: `python3 video_hikaye.py girdi.mp4 çıktı.mp4 --baslik "…" --ozet "…" --kategori "…" --bicim dikey [--kirp …] [--odak …] [--baslangic …]` (varsayılan şablon panel/kristal).
- **Biçim:** kullanıcı ne isterse: `dikey` (9:16, 1080×1920 – hikâye/Reels, varsayılan), `34` (3:4, 1080×1440 – akış gönderisi), `yatay` (16:9, 1920×1080; medya solda, panel sağda). Kullanıcı biçim söylemezse hikâye/Reels için dikey.
- Kullanıcı görsel/video gönderip paylaşmamı istediğinde: dosyayı bu şablona yerleştir (başlık/özeti haberden veya kullanıcının metninden kendi cümlelerinle yaz), önizlemeyi gönder; kullanıcı açıkça "paylaş" dediyse istediği yerde (hikâye: create_story; açıklamalı gönderi/Reels: create_image_post / create_video_post + açıklama) sayfada paylaş. Açıklamalı paylaşımlarda açıklamanın en sonunda `#Kadirli` etiketi olur.

## Video hikâyeler (yerel ve ulusal) – KULLANICI ŞABLONU ZORUNLU (6 Aralık 2026)
- **GÜNCEL ŞABLON: PANEL / KRİSTAL (12 Aralık 2026 akşam, kullanıcı onayı – önceki tüm şablonların yerine):** `video_hikaye.py` varsayılanı `--sablon panel --desen kristal`. Video üstte (0–1060 px, tam dolduracak şekilde kırpılır), altta `panel_sablon.py` ile HTML/CSS'te çizilen kırmızı haber paneli: kristal (üçgen yüzeyli) desen, sol üstte beyaz eğik etiket + kırmızı nokta (`--kategori`, ulusalda "SON DAKİKA", yerelde ör. "GÜNDEM"), büyük beyaz başlık (`--baslik`), kısa beyaz ayraç, 2–3 cümlelik özet (`--ozet`, KENDİ cümlelerinle), en altta kutusuz ters renk Kadirli Gündem logosu; video alanının ortasında %20 filigran. Hashtag, dikey yazı, beğen/paylaş/kaydet ikonları YOK (kullanıcı kaldırttı). Aşağıdaki kurumsal ve klasik şablonlar yalnızca kullanıcı açıkça isterse kullanılır.
- Örnek: `python3 video_hikaye.py girdi.mp4 hikayeler/YYYY-AA-GG/YYYY-AA-GG_video_N.mp4 --reels --baslik "…" --ozet "…" --kategori "SON DAKİKA" [--kirp …] [--odak …] [--baslangic …]`
- **(ESKİ) KURUMSAL ŞABLON (12 Aralık 2026, kullanıcı isteği – eski kırmızı geçişli şablonun yerine):** `video_hikaye.py --reels` artık varsayılan olarak kurumsal şablonu kullanır: sol üstte beyaz-kırmızı KADİRLİ GÜNDEM logosu ve altında ince kırmızı/beyaz çizgi; altta haber kanalı tarzı alt bant → kırmızı eğik kategori etiketi (`--kategori`, varsayılan "SON DAKİKA"; yerel haberde ör. "GÜNDEM") + lacivert tarih etiketi, beyaz panelde lacivert kalın başlık (solda kırmızı şerit), altında lacivert imza şeridi ("KADİRLİ GÜNDEM · HABER" + "@kadirligundem"); ortada %20 filigran. Aşağıdaki maddelerde geçen eski şablon (`assets/reels_alt_sablon.png`, logonun üstünde ortalı beyaz başlık) yalnızca kullanıcı açıkça isterse `--sablon klasik` ile kullanılır.
- **Tüm videolar (hikâye, Reels ve kullanıcının ayrıca istediği her video haber) tek düzende hazırlanır:** `--reels` düzeni. Kullanıcının gönderdiği şablon (`assets/reels_sablon_orijinal.png`, alttaki kırmızı geçiş + el yazısı "Kadirli Gündem / Kadirli'den Haberin Olsun!" logosu = `assets/reels_alt_sablon.png`) EN ALTA yerleşir, başlık logonun hemen üstünde ortalı beyaz yazı, ortada %20 opak Kadirli Gündem filigranı. Örnek: `videolar/2026-12-05/` altındaki Barış Özbay Reels'i (v7).
- **Video ASLA yatay/bant halinde olmaz (12 Aralık 2026, kullanıcı kuralı):** Kaynak video yatay ya da kare olsa bile asıl video 9:16 Reels formatında ekranı TAM dolduracak şekilde kırpılır; bulanık arka planlı, ortada bant gibi duran düzen KULLANILMAZ. Şablon (alt kırmızı geçiş + logo + başlık + filigran) her zaman eklenir. `video_hikaye.py` bunu otomatik yapar; kişi/konu ortada değilse `--odak 0–1` (0=sol, 0.5=orta, 1=sağ) ile kırpma yeri seçilir. Dikey kırpma kenardaki kanal logolarını çoğu zaman kendiliğinden dışarıda bırakır; mikrofon logosu, alt yazı bandı gibi öğeler için gerekirse `--kirp` ve `--baslangic` kullanılır. Kontrol karesinde konunun kadrajda olduğunu doğrula.
- **Kaynak YAZILMAZ:** videoda "Kaynak: …" / "KAYNAK:" satırı, site adı veya kanal adı kesinlikle olmaz. `--kaynak` verilmez.
- **Logolar kırpılır:** kaynak videoda kanal logosu (NTV, CNN Türk, TRT vb.), ajans logosu (DHA, AA, İHA) veya başka bir sayfanın/hesabın logosu ya da kullanıcı adı varsa video atılmaz; `--kirp "sol,ust,sag,alt"` (oran, 0–0.4) ile logonun olduğu kenar kesilir. Önce bir kare al, logonun yerini gör, kırpma oranını seç; sonra kontrol karesinde logonun TAMAMEN gittiğini doğrula. Logo ekranın ortasındaysa (kırpınca görüntü bozuluyorsa) videoyu kullanma, kartla devam et ve onay mesajında belirt.
- Haber sayfasında video varsa ve indirilebiliyorsa video hikâye yapılır; yoksa normal fotoğraflı/fotoğrafsız kart.
- **Video denemesi zorunlu:**
  - Her taramanın başında `which yt-dlp || pip install --break-system-packages yt-dlp` çalıştır.
  - Seçilen HER haber için (yerel ve ulusal) videoyu gerçekten dene: sayfada `og:video`, `<video>`, `.mp4`, `.m3u8` ve gömülü oynatıcı ara, ardından `yt-dlp` ile haber linkini dene. Sadece fotoğrafa bakıp geçme.
  - Ulusal haberde aynı olay TRT Haber'de varsa önce TRT Haber sayfasını dene (video en kolay oradan iniyor). Seçilen sitede video yoksa veya inmiyorsa aynı olayı diğer ulusal sitelerde ara ve onları da dene.
  - Maç özeti gibi yayın hakkı olan görüntüler kullanılmaz.
  - Onay mesajında her haber için "Video: hazırlandı (kırpıldıysa hangi logo) / yok / indirilemedi (sebep)" satırını yaz.
- İndirme: `yt-dlp -f "best[ext=mp4]/best" -o girdi.mp4 "<haber linki>"`. Sayfada doğrudan .mp4 varsa `curl`. m3u8 için `ffmpeg -i "<m3u8>" -c copy girdi.mp4`. TRT Haber çalışıyor; NTV m3u8 linkleri süreli olduğundan genelde indirilemiyor. İndirilemezse kartla devam et.
- Hazırlama: `python3 video_hikaye.py girdi.mp4 hikayeler/YYYY-AA-GG/YYYY-AA-GG_video_N.mp4 --reels --baslik "<kısa başlık>" [--kirp "0,0.12,0,0"] [--baslangic SN] [--sure SN] [--ek-foto <dosya>]`
  - 1080×1920, H.264/AAC MP4, en fazla 59 sn (Instagram 3–60 sn, <100 MB). Uzun videoda haberin özünü veren bölümü `--baslangic` ile seç.
  - Filigran zorunlu ve kapatılmaz (script ekler, tam ortada, %20 opaklık).
  - Açılış kartı (`--intro`) KULLANILMAZ.
  - Kişi haberlerinde kullanıcı fotoğraf verirse `--ek-foto <dosya>` → başlığın üstünde kırmızı halkalı yuvarlak fotoğraf (isim etiketi YOK; daireyi yüz+saç/sakal dolduracak şekilde sıkı kırp); fotoğraftaki logolar da kırpılır.
  - Videonun kendi gömülü alt yazısı başlıkla çakışıyorsa `--baslik` verme.
  - Mümkünse logosuz temiz video bul (ör. X/Twitter paylaşımları yt-dlp ile iniyor).
- Kontrol: `ffmpeg -ss 2 -i video.mp4 -frames:v 1 kare.jpg` ile birkaç kare al, Read ile bak (filigran, başlık, ajans logosu olmaması).
- Paylaşım: commit hash'li raw link ile `create_story` → `params {"video_url": "<raw link>"}`. Reels için `create_video_post` (video_url + caption). Bilgisayara da `Hikayeler\YYYY-AA-GG\` altına yazılır. Onaysız paylaşım yine YOK.
