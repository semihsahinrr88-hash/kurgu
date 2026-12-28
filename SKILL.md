---
name: "video-studyo"
description: "Ham video (dikey Reels veya yatay YouTube) verildiğinde BorsaSemih stüdyosuyla (github.com/semihsahinrr88-hash/kurgu) kesim, Türkçe kelime hizalama, baş üstü bandı kartları, altyazı, 24+ video efekti, teslim öncesi son kontrol, lisanslı ses efektleri, Instagram çıkışı ve kapakla final.mp4 üretme. Ücretsiz."
---

# Video Stüdyo v2 (BorsaSemih)

Kod, fontlar, ses kütüphanesi ve tasarım dosyası **github.com/semihsahinrr88-hash/kurgu** reposunda. Bu dosya sadece kurallar ve akış. Temel: video-use (kesim/render) + HyperFrames (motion graphics) + kendi BorsaSemih katmanımız. Transkripsiyon ücretsiz, lokal (faster-whisper + wav2vec2 Türkçe hizalama).

**İKİ STÜDYO (18.12.2026):** Semih aksini söylemedikçe **Stüdyo 1** (bu dosyanın §0-8'i: petrol tema, baş üstü bandı, kelime kutulu altyazı). Semih **"Stüdyo 2"** derse → **§9 Tahta stili** geçerli; **hızlandırma YOK, ikisinde de (21.12.2026).** §9'da "aynen" denmeyen Stüdyo 1 görsel kuralları (petrol tema, bant kartları, split/prop, B-roll zorunluluğu, gömülü kelime, fx dozu) uygulanmaz.

İki format: **Reels** (1080×1920, 30-90 sn) ve **YouTube** (1920×1080, uzun). Konuşan kafa, borsa içeriği. Her şeyin üstünde: **anlamsız edit yok** (§1 anlamlılık kuralı). Görsel kimlik: `~/studio/frame.md` — renk, font, kart, hareket ve ses dili oradan gelir, yeni renk/stil icat etme.

## 0. Kurulum (her yeni oturumda bir kez, ~3-5 dk)
```bash
CA=/root/.ccr/ca-bundle.crt; [ -f $CA ] && export SSL_CERT_FILE=$CA REQUESTS_CA_BUNDLE=$CA NODE_EXTRA_CA_CERTS=$CA
test -d ~/kurgu || git clone --depth 1 https://github.com/semihsahinrr88-hash/kurgu ~/kurgu
bash ~/kurgu/setup.sh
```
Repo bu oturumda yoksa önce `add_repo(owner="semihsahinrr88-hash", repo="kurgu", access="push")`. Kurulum: video-use helper'ları + 3 render.py yaması (normal harf altyazı, webm alfa, zoom/push/layout) + BorsaSemih scriptleri + fontlar + `sfx/` + HyperFrames Chrome ve skill'leri (`talking-head-recut`, `embedded-captions`, `hyperframes-audio`, `media-use`). Hepsi `~/studio/` altında. Yeni bir script/sahne/efekt geliştirirsen repoya commit + push et (bir sonraki oturum da kullanabilsin).

**Ham videoyu al:** bağlı klasörden `device_list_dir` → `device_stage_files` (işleme bulutta). Klasör bağlı değilse `device_request_folder_access` iste ya da sohbete eklemesini söyle. Proje: `~/studio/<proje>/`, tüm çıktılar `<proje>/edit/`. Bitince final'i `SendUserFile` ile gönder + `device_commit_files` ile kaynağın yanına `<ad>_final.mp4` yaz.

**HIZLANDIRMA YOK — İKİ STÜDYODA DA (21.12.2026, Semih):** teslim edilen video normal hızda (1,0x) kalır. `hiz.py` repodan kaldırıldı. Semih açıkça istemedikçe hiçbir videoyu hızlandırma (atempo, rubberband, setpts dahil); tempo kesimle, yani boşlukları almakla sağlanır. Neden: 19.12'de 1,10x kural yapılmıştı (önce rubberband, sonra atempo), Semih 21.12'de "hızlandırmalı videolarımızda ses kalitesi bozulmuş hep, yankılı gibi" dedi ve işlemi iki stüdyodan da kaldırttı.

**Ses kuralları (19.12.2026):**
- **Altyazı sayı taraması (19.12.2026, Semih "100 1.000 lira" yakaladı):** "bin" düzeltmesi tek kelime kuralıyla yapılınca ilk eşleşen "100 bin"e uygulanıp "100 1.000" oldu. kcap'ten önce `kcap.words_out()` ile rakam ya da "bin" içeren TÜM kelimeleri bağlamıyla listele ve tek tek oku: "100 bin" → 100.000, "20 bin" → 20.000, tek "bin" → 1.000, "%1 veya 2" → "%1 veya %2". Bir videoda aynı birim hep aynı yazılır (10.000 ve 20 bin karışmaz).
- **Ses-dudak senkronu (base):** render.py klipleri ayrı AAC ile kodlayıp `concat -c copy` ile birleştiriyordu; her birleşimde ses ~21 ms geç kalıyor, 31 kesimde sonda 0,6 sn (19.12.2026, Semih: "ağız ses senkronu bozuk"; hızlandırmayla ilgisi yoktu). Artık render.py concat'tan sonra `ses_onar.duzelt()` ile sesi ham kaynaktan PCM, her klibin kare süresine hizalı yeniden kurar. Eski bir projede: `python3 ses_onar.py <edit> --video edit/base.mp4 --video edit/base_t.mp4 [--video edit/s2_stage1.mp4]` sonra bitir/export. Kontrol: klip başına ses-ham kayması ≤ 1 kare.
- **Seviye adımı pompalamaz** (render.py `apply_loudnorm_two_pass`): loudnorm linear hedefe sığmazsa ffmpeg sessizce `dynamic` moda (3 sn AGC) düşüyor ve sesi 1-11 dB arası açıp kısıyordu, duraklamalarda kalem/oda sesi yükseliyordu. Artık o durumda kompresör (3:1) + sabit kazanç + limiter (`_konusma_zinciri`) çalışır; log'da `seviye: kompresör+limiter` görünür.

## 0a. STÜDYO 1 GÜNCEL STİL (28.12.2026 — Semih onayladı; aşağıdaki eski kart/efekt kurallarıyla çelişirse BU bölüm geçerli)
Semih kurgunun "Claude editlemiş" havasından çıkmasını istedi; Vestel/Togg Reels'ini izleyip "video tamam, yeni stili de kaydet, Stüdyo 1 böyle devam etsin" dedi. Referans: `examples/vestel_281226/`. **Renk ve diş beyazlatmaya dokunulmaz.**
- **Kartlar `fx_band2.py`** (buzlu cam): `deal2 stat2 bol2 yil2 soru2 asil2 oy2 stock_card2 bars2` + `fiyat2` (fiyat çizgisi) `cift2` (iki değer) `deger2` (canlı lot × fiyat hesabı) `alim2` (bölerek alım) `catal2` (iki yol). İkinci örnek: `examples/iki_kisi_281226/` (gömülü kelime değişir: %0 → %33). `carp2` (a × n = sonuç) `eksi2` (ilk aylar eksi) `adim2` (üç adım); üçüncü örnek `examples/kenarda_kac_ay_281226/`. `basamak2` (merdiven, `devam`/`kal` ile kart kesilmeden basamak değişir) `oy4` (dört seçenek): `examples/borsaya_ne_kadar_281226/`.
- **Senaryo ile söylenen farklıysa** kelime listesine söyleneni yaz (Semih "Üçüncüsü" yerine "Üç, endeks birikimin" dedi; senaryoya göre hizalayınca altyazı yanlış çıktı). Final transkriptini altyazıyla karşılaştır. Klip arasına cümle eklenince kelime zamanlarını kesim sınırına göre elle kontrol et.
- **Baş kadrajda yukarıdaysa** (saç y≈500): kart en fazla ~285 px, `Y=215`, `soru2` `dar=1`; altyazı `--y 1490`.
- **Açık renk kıyafet:** beyaz altyazının altına yumuşak koyu gölge katmanı eklenir (kcap alfasından gblur; `fin.sh` stage2 satırı).
- **Maske arka planı da konuşan sanarsa** (duvar paneli/TV): alfa, başı çevreleyen elipsle sınırlanır (`film.py` `REG`).
- **Yedek kelime çekimi:** Semih "İkincisi / Üçüncüsü" gibi tek kelimelik ayrı klip atarsa bunlar cümlelerin başına yerleştirilir. Eski `fx_band.py` kartlarından v2 karşılığı olmayan (`year`, `locked_list`, `source_card`, `versus`) gerekirse önce Glass'tan v2'si yazılır; eski ve yeni görünüm aynı videoda karışmaz.
- **Az ama güçlü:** 50 sn'de ~8 kart anı + 1 gömülü kelime + 1-2 stok klip. Vitrin efekti ve whip geçişi yok; konu değişimi sert kesim + küçük yakınlaştırma farkıyla verilir. (0b'deki "5-8 fx", "whip_pan her konu değişiminde" ve "her madde split+prop" bu stilde zorunlu değil.)
- **Kart hikâye anlatır:** aynı kart cümleler boyunca kalıp değişebilir (`asil2`: "?" bekler, cevap söylenince rakam gelir). Kart, rakam söylenmeden en fazla ~0,4 sn önce girer; boş kart beklemez.
- **Gömülü kelime** kırık beyaz (#F3F7F7), alt kısmı saçın arkasında. Konuşanın pikseli maskeden ALINMAZ, sadece alfa kullanılır (webm'den alınca ten pembeleşiyordu) → `film.py`.
- **Açılış karesi (Semih yakaladı):** video ağız hazırlığıyla (dudak sıkılı, göz açık) başlamaz. İlk ~18 kareye bak; ses kırpılmadan ilk 0,6 sn'nin görüntüsü konuşan kareden başlatılıp sese yetiştirilir + 0,45 sn'lik hafif geri açılma (`film.py` render, `A60`).
- **Altyazı sakala da binmez:** yakın çekimde `kcap.py --y 1550 --y-max 1550`, zoom en fazla 1,08. `qa_final.py` bu durumda alt güvenli alan için uyarı verir (alt ~303 px); bilinen takas, Semih'e Instagram önizlemesine bakmasını söyle.
- **Kapanış:** izleyiciye iki seçenekli soru (`oy2`, içinde "Yatırım tavsiyesi değildir") + 1,8 sn donmuş kare. "Kaydet, yoruma yaz X" kalıbı yok.
- **Efekt sesleri kısık** (-14…-22 dB), sadece kart girişi / rakam inişi / zirve.
- **Birleştirme tek geçiş:** `film.py info | still t… | render`, sonra `fin.sh`. Kendi projen için `card(...)` satırlarını ve `B` listesini değiştir. 50 sn ≈ 6 dk.
- **Kapak:** `kapak_kare.py <proje>` ağzı kapalı 12 kare bulur → `export.py cover --y 0.675`; baş yüksekse kareyi ~%10 büyütüp yukarı kaydır, 3:4 kırpmada 3. satır kesilmesin.

## 0b. STANDART KONTROL LİSTESİ (her Reels'te, render'dan önce tek tek işaretle — 04.11.2026)
Bu dosya (repodaki SKILL.md) tek doğru kaynak. Hesaptaki skill kopyası bununla çelişirse BU dosya geçerli.
03.11'deki #2 kurgusunda eski kopyaya bakılıp aşağıdakilerin yarısı atlandı; Semih yakaladı. Planla birlikte bu listeyi de gönder.
- [ ] **Altyazı `kcap.py`** (ortalı, kelime kutulu — §4f). `make_ass.py` SADECE YouTube. kcap yüzü takip eder: her karede yazı çenenin en az 45 px altına iner (varsayılan `edit/base_t.mp4`'ten ölçer; kapatmak için `--no-face`). QA'da yazının yüze/ağza binmediğini kontrol et.
- [ ] **Kesim denetimi `cut_audit.py` (ZORUNLU, base render'dan ÖNCE — 10.12.2026):** `python3 cut_audit.py <proje>/edit` her range'in başında/sonunda sesin hâlâ konuşma olup olmadığını enerjiyle ölçer; `--fix` ile >0,1 sn kırpılmış uçları uzatır. Neden: wav2vec2 hizalama rakamları ("56", "2082", "%30", "2024'te", "4 yıla") olduğundan kısa biçiyor, auto_cut da bu zamanlarla kesince rakamın başı/sonu yarım kalıyor (Semih 10.12'de BES + Temettü'de yakaladı, 9 kesim). Plan/spec'ler yazıldıktan sonra düzeltme gerekirse önce `cp edl.json edl_old.json`, `--fix`, sonra `remap_times.py <edit>` (spec win/start, sfx, embed zamanlarını kaydırır).
- [ ] **Rakam uzun okunur (25.12.2026, Semih):** metinde "39,50" yazar ama Semih "otuz dokuz lira elli kuruş" der; Whisper/hizalama rakamı yazıldığı kadar kısa sanıp sonunu kestiriyor. Kural: rakamlar hizalamaya YAZIYLA verilir, sonra ekrandaki gösterimle birleştirilir; aralığın bitişi kelime zamanından değil sesin gerçekten bittiği yerden (-62 dB altı) + 0,16 sn alınır. Hazır uygulama: `examples/destek_251226/plan1.py`. Ardından `cut_audit.py` + `end_check.py` yine çalışır.
- [ ] **Yüz kapanmıyor (10.12.2026, Semih BES videosunda yakaladı):** her overlay/fx penceresinin %35 ve %80 anından kare al, kartın alt kenarı alın/kaşa inmesin. Çok satırlı bant kartı (4 satır `bars`, `checklist`) başa sığmıyorsa: checklist `y≈235`, uzun liste/çubuk → split panel (`timeline`/`list`, talk base'te `split_y0: 380` + edl.json'da o range'ler `layout: split` ki kcap panele insin). `question` perdesi yüzün üstüne yazı bastığı için Reels'te yerine `glass_type` (`y 400`, başın üstü) kullan.
- [ ] **Kesilen kelime yok:** auto_cut'ın attığı "Hmm/ııı" gibi kısa sesleri senaryoyla karşılaştır. Klip sonundaki tek kelime (ör. sonraki klibin "Eğer"i) Whisper'da filler görünebilir; sonraki klibin başında o kelime SESSİZ ama transkriptte varsa Whisper uydurmuştur, kelimeyi önceki klibin sonundan geri al (`silencedetect` ile doğrula). 03.11'de "Eğer" böyle kesildi. Geri alınan kelime çok kısıksa (konuşmadan >10 dB düşük, ör. cümle sonunda fısıltı) sesini açma, doğal durmaz: aynı çekimin başka cümlesinden tam sesli aynısını al (04.11: 6876'daki "Eğer panik"ten).
- [ ] **Parça ekleme/çıkarmada ses:** base'e sonradan parça eklenirse sesi AAC dosyalarını `concat -c copy` ile birleştirerek kurma (her ek yerinde ~60 ms tam sessiz delik oluşur; render.py'nin AAC'si ayrıca zaman damgası geri gidiyor). Sesi kaynak kliplerden EDL + offs.json'a göre örnek hassasiyetinde yeniden kur, videoyla mux et (`examples/geri_alim/rebuild_audio.py`).
- [ ] **Dudak senkronu:** opak efekt/split parçaları base'ten kesilir; pencere sonradan kaydırılırsa eski kesit kullanılıp görüntü sesten kayıyordu (04.11, 0,3 sn — Semih yakaladı; fx.py artık önbelleği base+at+dur anahtarıyla tutuyor). Teslimden önce `python3 examples/geri_alim/sync_check.py` çalıştır, hepsi TAMAM olmalı.
- [ ] **Hook bası:** `impact-bass-2` en fazla -8 dB, gömülü kelimeye ayrıca `impact-bass-1` KOYMA. Konuşmanın üstüne binen bas, kompresörü pompalatıp sesi "takılıyor/yansıyor" gibi yapıyor (04.11 Semih şikâyeti). Kural: hiçbir efekt sesi konuşmanın üstünde ondan yüksek kalmaz; final'de efekt anında 20 ms RMS zarfına bak.
- [ ] **Diş beyazlatma + netlik** (`teeth_video.py`, §5b) — base render'dan hemen sonra; önce `--still` karesini göster.
- [ ] **Ten:** "ten G" (§5). Semih "yüzümle oynama / renkle oynama / ışığı ben ayarladım" derse ten G YOK — ama grade'i boş bırakmak da yetmez: render.py'nin HLG tonemap'i (`hable desat=0`) tek başına teni turuncu, duvarı sarı/parlak yapıyor (10.12.2026, Semih "renkleri değiştirmişsin" dedi). Doğru yol: ham videonun telefonda durdurulmuş ekran görüntüsünü iste, karenin hangi klip/saniye olduğunu bul, tonemap çıktısını o kareye 3. derece RGB regresyonla eşleyip `.cube` yaz, grade = `lut3d=file=...`. Hazır: `luts/telefon_7272.cube` (10.12.2026 ev çekimi, gün ışığı + LED şerit, iPhone HLG) — aynı mekân/ışıkta önce bunu dene ve önce/sonra karesi göster. Grade değişince `fx/` ve `embed/` önbelleğini sil (anahtar dosya adı, eski renkli kesitler yeniden kullanılır).
- [ ] **Soru perdesi (`question`)**: vurgu rengi koyu perde üstünde `accent_video` (scene.py 10.12.2026 düzeltmesi).
- [ ] **Storyboard** (`storyboard.jpg` ya da QA kare sayfası) render'dan ÖNCE gönderildi.
- [ ] **fx dozu:** konuşmaya bağlı 5-8 video efekti (bant kartları sayılmaz). 2-3 tanesiyle teslim etme.
- [ ] **Geçiş:** her konu değişiminde (soru köprüsü, "ama", "ben…") `whip_pan` / `zoom_through` + `whoosh-short`.
- [ ] **Maddeler:** her madde `split` + `prop` fikir animasyonu (dev numara + başlık) → ardından yüz + zoom. Sadece liste kartı yetmez. Base yeniden render gerekmez: `examples/geri_alim/compose.py` split'i birleştirmede kurar (`SPLIT_Y0≈690`, baş panel kenarına değmesin, yüz çok alta düşmesin).
- [ ] **Gömülü kelime** (§4c): Reels başına 1 (hook cevabı ya da zirve).
- [ ] **Video B-roll (ZORUNLU ADIM — 17.12.2026, Semih onayladı):** plan aşamasında senaryodaki somut nesneleri tara (banka, market, liman, fabrika, para, ev, araba, borsa ekranı…), `broll.py search` ile en az 2-3 aday klip bul, küçük resim sayfasını storyboard'la birlikte gönder; Semih numarayla seçer. Reels'te 1-3 klip (§4b). Gerçekten somut nesne yoksa storyboard'a açıkça "Bu videoda B-roll yok — sebebi: …" yaz; sessizce atlamak YASAK. Neden: 10.12'deki BES + Temettü kurgusunda renk/kesim düzeltmeleri öne geçince B-roll adımı hiç sorulmadan atlandı, Semih fark etti.
- [ ] Hook yazısı · kaynak kartları gerçek ve birebir · donmuş kare CTA + "yatırım tavsiyesi değildir" · -14 LUFS.
- [ ] Kapak `STUDIO_THEME=petrol` ile (yoksa turuncu çıkar).
- [ ] **Hızlandırma yok** (21.12.2026): teslim `edit/final.mp4`'ten, normal hızda.
- [ ] **Son kontrol `qa_final.py`** (01.12.2026): `python3 qa_final.py <proje>/edit edit/final.mp4` → final'i yeniden yazıya döker (tekrar eden kelime, <90 ms kırpılmış hece, onaylı metne göre eksik/fazla kelime) + Instagram güvenli alanını ölçer + `qa/safe_sheet.jpg` kare sayfası. Çıkış 1 ise düzeltmeden teslim yok; kare sayfasına mutlaka bak (opak fx parçalarındaki yazıyı script ölçemez).
Referans uygulama (hepsi bir arada): `examples/geri_alim/` (compose.py + specs, 04.11.2026).
**Toplu gece kurgusu (17.12.2026, 3 video):** `examples/gece_171226/compose_gen.py <edit> [fx [isimler]]` (geri_alim compose'un genel hali: broll.json, embed opsiyonel, cta = specs/s99_cta.json) + `fin.sh <v>` (embed → fx → kcap → stage2 → ses → sfx → loudnorm → final). Dersler: (1) `cut_of` ve split `layout` indeksleri **cut_audit sonrası edl.json**'dan alınır, timeline.txt'den değil (A videosunda 1 kaydı, whip cümle ortasına düştü). (2) fx.py önbelleği spec içeriğine bakmaz: spec değişince `fx/<ad>.mp4` ve `.src.*` sil. (3) `versus` num sayısal olmalı, farklı birimlerde `bars` kullan; bars değerleri kısa tut (sağdan taşıyor). (4) pills/checklist baş üstüne (y≥240), göğüse koyma — altyazıyla çakışıyor. (5) Ev çekimi (gün ışığı + LED) grade = `lut3d=file=luts/match_b10.cube` (telefon eşleme + %10 bronz, 10.12 onaylı). (6) kcap `--y-max 1440`. (9) **Split'te kafa kesilmesi (17.12, Semih fark etti):** SPLIT_Y0=690 saçı kırpıyor, panelin degradesi de başın üstüne biniyordu. Ev çekiminde standart **SPLIT_Y0=520** (saç degradenin altında kalır). Her split'te bir kare al: saçın üstü panel degradesinin (ilk 150 px) altında olmalı. (8) **Rakam sonu kesilmesi (17.12, Araba "1.330.000 lira"):** cut_audit bunu yakalamadı; Whisper rakamı 0,4 sn sanıyor, gerçek söyleyiş 1,3 sn. Base render'dan ÖNCE `python3 examples/gece_171226/end_check.py <v>` çalıştır: her aralığın sonundan sonra ses enerjisi (-42 dB üstü) sürüyorsa bitişi uzatmayı önerir; önerileri edl'ye uygula. (7) Arka planda bekleme döngüsünde `pgrep -f "fin.sh X"` kendi komut satırını yakalar — sıralı işler için tek bash -c zinciri kullan.
**İkili kurgu (18.12.2026, Maaş + CarrefourSA — `examples/aralik_181226/`):** (1) **fx tabanlı storyboard:** `storyboard_fx.py <proje> "<başlık>"` (girdi `/tmp/sb_<proje>.json`: n, t, kind fx|split|scene|embed|talk, name, still, label, why) — base render beklemeden ham kare + tonemap + LUT (`proxy.py`) üstüne `fx.py --still` / `peek.py` karesini koyar (~45 sn). Eski `storyboard.py` sadece EDL-overlay akışı içindir. (2) Yeni prop'lar: `talimat` (maaş → otomatik talimat → ayrı hesap), `iki_hesap` (Harcama boşalır / Dokunma dolar + kilit), `oran` (zamla birikim dilimi büyür), `kesinti` (şelale: değer − borç = eksi), `bilanco` (borç satırları işaretlenir), `kat_kat` (kâr blokları borca yetişmez). (3) **kcap:** y-max artık satır sayısını hesaba katar; güvenli alana sığmayan iki satırlık altyazı otomatik tek satıra bölünür (yüz kuralı önce); tek satır en fazla 820 px (900 sağdaki 120 px'i aşıyordu); split↔konuşan geçişinde altyazı kırılır (panel konumunda başın üstünde asılı kalıyordu); skip penceresine (hook_stack/kinetic/versus) taşan altyazı kesilir. Standart `--y-max 1420` (gölge dahil alt 424 px). Birleştirmeden önce hızlı ölçüm: `kcap_safe.py edit/kcap.mov`. (4) `sync_check.py` (compose_gen uyumlu): parlaklık normalize edildi — hook_stack ve `dim`li pills yanlış KAYMA veriyordu; versus (yüz yok) atlanır. (5) `versus`ta 0 değeri görünmüyordu (düzeltildi). (6) Gömülü kelime `y` = `subj.webm`'deki konuşanın üst kenarı − harf yüksekliğinin %67'si; genişliği ölç ("Dokunma" Montserrat Black 190 px ≈ 1000 px, 330 taşıyordu). (7) headline_wall Reels'te 2 kart, `y 228, w 640` (3 kart alna iniyor). (8) zoom_through `point` duvara/ışığa ([560,420]) — alına dalmak kötü. (9) chart_grow'da `suffix ' TL'` sayıyı taşırıyor: birimi label'a yaz, `box [70,235,940,430]`. (10) `compare` sahnesi eski değeri üstü çizili gösterir — "maaş → %10'u" gibi parça/bütün için `bars` kullan. (11) Hız: 76 sn 60 fps ev çekimi base ~6 dk, teeth ~3 dk, fx ön render ~2 dk, birleştirme ~1,5 dk (2 CPU).

## 1. Format modu ve denge (ÖNCE BUNU BELİRLE)
`ffprobe` ile yön + süre → planın ilk satırı. Bütün kararlar bu moda göre.

| | **Reels** (dikey, ≤90 sn) | **YouTube** (yatay, uzun) |
|---|---|---|
| Amaç | ilk 1-3 sn'de durdur, sonuna kadar tut | anlat, öğret, güven ver |
| Görsel değişim | ~2-4 sn | ~6-12 sn |
| Layout dağılımı | çoğunluk talk + baş üstü bandı kartları, birkaç split/prop, 1-3 tam ekran | ~%60 talk, ~%30 split/pip, ~%10 tam ekran |
| `split` | konuşan altta %55, üst panel | konuşan sağda %50, sol panel |
| Zoom/punch-in | 30-60 sn'de 4-8 | dakikada ≤2-3, çoğunlukla yavaş `push` |
| Ses efekti | 30-60 sn'de 4-8 | dakikada ≤2-3, sadece geçişlerde |
| Altyazı | `kcap.py` (ortalı, kelime kutulu, ≤5 kelime) | `make_ass.py --youtube` (alt orta, 54 pt, ≤7 kelime) |
| Hook | ilk 3 sn sert açılış (`impact-bass-2` + push) | ilk 15-30 sn vaat + kısa ön izleme |
| Bölüm | yok | her ana konu başında 1.5-2 sn `chapter` sahnesi |
| Kapanış | 2-2.5 sn donmuş kare + `cta` | son 10-20 sn özet (`terminal`/`quote`) + abone çağrısı |

**Anlamlılık kuralı (taviz yok):** Efekt ancak konuşmada onu gerektiren somut bir şey varsa girer: rakam, liste, karşılaştırma, tarih, grafik, soru, konu değişimi. Plan tablosunda her efektin yanına "neden" (hangi kelime/cümle). Nedeni yazılamayan efekt plana girmez. Şüphedeysen koyma. Duygusal/kişisel/ciddi anlarda (kayıp, risk uyarısı, samimi itiraf) efekt ve ses efekti yok — temiz kesim + altyazı. Aynı sahne tipi arka arkaya ikiden fazla yok. Yoğunluk sınırları üst sınırdır, hedef değil.

## 2. Süreç (Sor → Onayla → Uygula → Kendini denetle → Kaydet)
1. **Envanter + transkript.** `ffprobe`. `python3 transcribe_local.py <video>` (large-v3-turbo; Türkçe filler'ları prompt + "voiced gap" ile yakalar, sessizlik halüsinasyonlarını atar). Metin için ikinci geçiş gerekirse `--model large-v3 --edit-dir <proje>/edit_v3`, iki metni karşılaştır.
2. **Kelime hizalama (her zaman):** `python3 align_words.py <proje>/edit <video>` — metni korur, zamanları wav2vec2 Türkçe modeliyle sese hizalar (ilk çalıştırmada ~1.2 GB model iner). Rapordaki "ortalama kayma" ve "hizalanamadı" sayısına bak; hizalanamayan çoksa yedek: `python3 retime_words.py <proje>/edit <video>`. Hizalanmadan altyazı sesin gerisinde kalır ve kesilen boşluğa düşen kelimeler kaybolur. Sonra `python3 pack_transcripts.py --edit-dir <proje>/edit` → `takes_packed.md` (ana okuma görünümü) + 1 adet `timeline_view.py`.
3. **Taslak kesim:** çok parçalı çekimde `python3 auto_cut_multi.py <proje>/edit klip1 klip2 ... --keep-maybe --max-gap 0.3` (sırayı içerikle doğrula; telefon IMG numarası genelde çekim sırasıdır) → tek `edl.json` + `timeline.txt` (çıktı zamanı + kelime zamanları, plan tablosunu buradan yaz). Tek klipte `python3 auto_cut.py <proje>/edit <video>` → filler, 0.35 sn üstü sessizlik ve tekrar çekim (aynı 3 kelimeyle yeniden başlayan cümle → öncekini at) çıkmış `edl.json` + rapor. TASLAK: raporu ve `takes_packed.md`'yi oku, düzelt. Senaryolu çekimde `--keep-maybe` ("aslında gerçek tam tersi" gibi anlamlı kullanımlar kalmalı). Akıcı konuşmada duraklamayı enerjiyle bul: `ffmpeg -i <video> -af silencedetect=n=-38dB:d=0.22 -f null -` → ≥0.38 sn sessizliklerin ortasını kes (0.12 / 0.15 sn nefes payı). Tempo: Reels `--max-gap 0.3`, sakin anlatım 0.5.
4. **Planı sun, onay bekle (ZORUNLU).** İlk satır format modu. 4-6 cümle: ham → hedef süre, ne kesiliyor, hook, renk. Sonra **katman planı tablosu**: `saniye | cümle | layout | katman (zoom/push, sahne tipi, B-roll, efekt) | neden`. Bilgi sahnelerindeki rakamların kaynağını burada iste; video B-roll adaylarını `broll.py search` ile kendin bul ve küçük resim sayfasını ekle. Onay yoksa render yok; onay gelince sorusuz ilerle. **Storyboard (görsel onay):** sahneleri `scene.py --no-render` ile yaz, EDL'i hazırla, `python3 storyboard.py <proje>/edit` → `edit/storyboard.jpg` (her range bir kare: layout/zoom + o anki sahne + altyazı + numara/neden). Tabloyla birlikte gönder; Semih numara üzerinden düzeltir ("3'ü tam ekran yap"). Render'a storyboard onayından sonra geç.
5. **Uygula:** EDL'e layout/zoom/push yaz (§8); range'i bölerken kesim noktasının kelime içine düşmediğini kontrol et. **Zaman kayması:** render.py her segmenti kaynak fps'ine göre yukarı yuvarlar (20 segmentte ~0.2 sn). Base render'dan sonra `python3 frame_offsets.py <proje>/edit --fps <kaynak fps>` → `offs.json` (overlay, sfx, gömülü kelime zamanları buradan) + `edl_adj.json` (make_ass bununla: geçici olarak edl.json yerine koy). `end` değeri base.mp4 süresiyle aynı olmalı. (Base: `render.py edit/edl_base.json -o edit/base.mp4 --no-subtitles --no-loudnorm` → render.py ara dosyayı zaten `edit/base.mp4` yazar; sondaki kendine-kopya adımı `exit 234` basar, zararsız — süreyi ffprobe ile doğrula.) Sahneleri `scene.py` ile üret (§4), efekt cue'ları `edit/sfx_cues.json` (§5). Önizleme: `python3 render.py edit/edl.json -o edit/preview.mp4 --preview --no-subtitles --no-loudnorm` + altyazı (§6 adım 2-3).
6. **Kendini denetle (göstermeden önce):** her kesim noktasında `timeline_view.py edit/preview.mp4 <t-1.5> <t+1.5>` → görüntü sıçraması, dalga formunda pop, overlay'in altyazıyı kapatması, yanlış kareden başlama. İlk/son 2 sn + her sahne/zoom anında bir kare: altyazı görünüyor mu, turuncu kelimeler doğru mu, yüz kesilmiş mi, kart yüzü kapatıyor mu, Türkçe karakterler (İ ı ş ğ) doğru mu. Ses: `ffmpeg -i out.mp4 -af ebur128=peak=true -f null -` (hedef -14 LUFS, ≤ -1 dBTP). Sesi dinleyemezsin, ölçümü raporla. En fazla 3 düzeltme turu; kalan sorunları söyle.
7. **Final + teslim + hafıza:** onaydan sonra `--preview`'sız render → §6 → `python3 export.py reels edit/final.mp4 edit/<ad>_reels.mp4` (YouTube: `export.py youtube`) + kapak `python3 export.py cover edit/final.mp4 edit/kapak.jpg --t <hook karesi> --title "Kısa *vurgulu* başlık"` (YouTube: `--youtube`). Teslim: sohbete gönderim sınırı **30 MiB** — 75 sn tam kalite ~95 MB tutar. `python3 export.py teslim edit/final.mp4 edit/<ad>_ig.mp4` (iki geçişli, ~28 MiB; Instagram zaten yeniden sıkıştırdığı için fark edilmez) gönder; tam kaliteyi bilgisayar bağlıysa `device_commit_files` ile kaynağın yanına yaz. `edit/project.md`'ye oturum özeti (Strateji / Kararlar / Gerekçe / Bekleyenler); yeni oturumda varsa önce onu oku.

## 3. Katman haritası — hangi an, hangi efekt
Her cümleyi etiketle, planda saniye saniye listele. Sahne tipleri `scene.py` adlarıyla:

| Konuşmada ne var? | Katman |
|---|---|
| Hook / ilk cümle | ilk segment `push: 0.05` + `impact-bass-2`; varsa en güçlü cümle başa (onayla) |
| Vurgulu kelime, iddia, "ama", "asıl mesele" | o segmente `zoom: 1.12`; sonraki 1.0'a döner (jump cut gizlenir) |
| Uzun sakin açıklama (>4 sn tek segment) | `push: 0.04-0.06` |
| Rakam, yüzde, fiyat, oran | `stat` (count-up, iniş = rakam kelimesi) + `ping` · eski→yeni ise `compare` + `pop` |
| Hisse kodu, endeks, emtia | `ticker` (band) veya grafik varsa tam ekran B-roll |
| Liste ("3 sebep", "birincisi…") | `split` + `list` (her madde `at` = söylendiği an) + her maddede `tick` |
| Fikir anlatılan madde/cümle (kural, örnek, "kira parasıyla girme", "%10'dan fazla koymam") | `split` + `prop` — söyleneni tekrar yazan liste/kart yerine fikri GÖSTEREN animasyon (önce `props.py`'deki hazırları dene; yoksa yeni prop yaz + push) |
| Maddeli videonun hook'u | `proof` kartları (gerçek ekran görüntüsü varsa onlar, yoksa madde ön izlemesi) |
| Soru / tez cümlesi | `question` (konuşan kararır, ortada büyük cümle, tek kelime turuncu) |
| Tarih, süreç, tarihçe | `timeline` (panel veya full) |
| Tablo, çok rakamlı karşılaştırma | `pip` + B-roll (tablo görseli) |
| Konu değişimi | `whoosh-short` + zoom seviyesi değişir; YouTube'da `chapter` |
| Grafik/haber/ekran görüntüsü | B-roll (§4b) + `whoosh` |
| Alıntı / "şu sözü seviyorum" | `quote` |
| Sonuç / çarpıcı cümle | `zoom: 1.15` + `impact-bass-1` YA DA `chime`; Reels başına en fazla 1 kez **gömülü kelime** (§4c) |
| Kapanış / CTA | donmuş kare + `cta` + `pop` · "kaydet" çağrısıysa `fx save_cta` |
| Sıralı sayma/deneme ("1. deneme, 2. deneme, olmadı", "faiz, enflasyon, kur", 3 hisse kodu art arda) | `fx pills` — hap etiketler sırayla patlar (her biri söylendiği an), göğüs/omuz hizası, yüze değmez · `pop` her hapta (-6 dB) |
| Videonun zirve kelimesi, dergi kapağı hissi ("Bileşik", "Temettü") | `fx sticker_word` — oda petrol zemine döner, arkada dev kelime satırları, konuşan beyaz çıkartma kenarlı. Gömülü kelime (§4c) YERİNE seçilir, ikisi aynı videoda yok |
| **— Video efektleri (`fx.py`, §4d) —** | |
| Kendini tanıtma ("ben Semih", ilk video, konuk) | `fx lower_third` |
| Birden çok hisse/piyasa sayılıyor (THYAO, altın, dolar…) | `fx orbit` (kartlar etrafında döner) |
| Grafik/ekran görüntüsü üstüne anlatım ("grafiğe bakın") | `fx green_screen` (image = TradingView ss) veya `fx frame_break` |
| Haber/gelişme ("faiz kararı çıktı", "KAP'a düştü") | `fx headline_wall` (gerçek manşetler, kaynaklı) |
| Getiri/büyüme rakamı, yıllar içinde artış | `fx chart_grow` (sayaç + sütunlar; `stat`ın güçlü hali) |
| Kontrol listesi ("almadan önce 4 şeye bakarım") | `fx checklist` (video üstünde; panelde `list`) |
| Tek kavram/başlık ("Nakit akışı", "Bileşik getiri") | `fx glass_type` |
| Manifesto/zirve cümlesi, her kelime önemli | `fx kinetic_captions` (o aralıkta altyazı kapalı) |
| Ciddi/dramatik hikâye (2008, büyük kayıp) | `fx cinemascope` (ses efekti yok) |
| "Şuraya bakın" — ekranda tek noktaya dikkat | `fx spotlight` |
| Kanıt/çok kaynak ("yüzlerce mesaj geldi") | `fx screen_wall` (gerçek ekran görüntüleri) |
| Ekrandaki bir şeyi gösterip açıklama | `fx doodle_boil` (konuşurken) / `fx freeze_frame` (duraklamada) |
| Yapay zekâ/araç/otomasyon anlatımı | `fx ui_world` |
| İki taraf ("bir yanda… öbür yanda") / üç seçenek | `fx mirror` / `fx triptych` |
| Seri/bölüm tanıtımı ("Borsa 101 · 3. bölüm") | `fx cover_story` |
| Sert geçiş, konu değişimi | `fx whip_pan` · ekrana "dalarak" geçiş: `fx zoom_through` |
| Açılış planı / mekân reveal | `fx pull_back_reveal` (yakından genişe) |
| Yazılı hook (ilk 3 sn, görsel kanıt yoksa) | `fx hook_stack` |
| **— Baş üstü bandı (`fx_band.py`, §4e) —** | |
| Yıl/tarih ("2008 krizinde", "2021'de faiz…") | `fx year` (rakam sayarak gelir + çizgi + etiket) |
| Maddeli video (6 hata, 5 hisse, 3 sinyal) | `fx locked_list` — hook'ta kilitli liste (açık döngü), her madde başında o maddenin kilidi açılır |
| Sektör / birden çok hisse | `fx stock_card` (sektör başlığı + hisse kodu kartları + rozet) |
| Eski↔yeni, ortalama↔bu yıl, enflasyon↔getiri | `fx bars` (gri → petrol çubuk + "4 kat" rozeti) |
| Videonun zirve karşılaştırması (mevduat vs borsa…) | `fx versus` — TAM EKRAN, videoda en fazla 1 |
| Haber / KAP / resmi açıklama iddiası | `fx source_card` — Claude kaynağı bulur, metin BİREBİR; bulamazsa kart yok |

**Yoğunluk (Reels; YouTube için §1):** 30-60 sn'de 4-8 punch-in, iki ardışık segment aynı zoomda olmasın. 4-8 ses efekti, her biri bir görsel olaya bağlı. Aynı anda tek kart/B-roll, ≥1.5 sn ekranda, ardışık iki kart arası ≥2 sn. İlk 0.5 sn'ye kart yok. Altyazı her zaman okunur (tam ekran sahnede de en üstte).

**Split'te altyazı (otomatik):** Reels split'inde konuşan alt %55'te olduğu için normal altyazı ağza düşer. `make_ass.py` split range'lerinde altyazıyı panelin alt şeridine (y≈650-850, %86 boy) taşır; `scene.py` panel sahnelerinde alt 220 px'i bu şerit için boş bırakır. Elle bir şey yapma, sadece QA'da kontrol et.

**Varsayılan yerleşim (20.10.2026, Semih onayladı): BAŞ ÜSTÜ BANDI.** Bilgi kartları konuşanın başının üstündeki boş duvarda (Reels y≈220-600; 01.12.2026'dan beri y<220 yok, Instagram üst arayüzü kapatıyor) durur, konuşan tam ekranda kalır (referans: oguzhan.guzelkaralar, `docs/referans-oguzhan-2040.md`). `split` + `prop` artık sadece fikri büyük göstermek gereken birkaç anda; tam ekran (`versus`, B-roll) videoda 1-3 kez.

**Layout (EDL range alanı, Yama 3):** `talk` (varsayılan, tam ekran) · `split` (Reels: konuşan alt %55, panel üst 864 px; YouTube: konuşan sağ %50) · `pip` (konuşan sağ altta küçük çerçeve). Layout değişimi kesim noktasında olur; cümle ortasında gerekirse range'i kelime sınırında böl. İlk 3 sn her zaman `talk` + hook altyazısı.

## 4. Sahne kütüphanesi (`scene.py`) — önce bunu kullan
Her bilgi sahnesi tek bir JSON → şeffaf `.webm`. Tasarım frame.md'den gelir; sıfırdan HTML yazma. Kütüphanede olmayan bir sahne gerekiyorsa önce `hyperframes-registry` (`npx hyperframes catalog --query "..."`) ve `talking-head-recut` fikirlerine bak, sonra frame.md atomlarıyla yaz ve **scene.py'ye yeni tip olarak ekleyip repoya push et**.
```bash
python3 scene.py spec.json -o edit/animations/slot_1 --still 1.4   # önce tek kare QA (~10 sn)
python3 scene.py spec.json -o edit/animations/slot_1               # render.webm (~30 sn)
```
Tipler ve alanlar (ortak: `format` reels|youtube, `region` band|panel|full, `duration`, `land`, `eyebrow`, `source`, `step` ("3/6" numaralı madde rozeti, maddeli videolarda her panelde); metinde `*kelime*` = turuncu):
- `stat`: value, decimals, prefix ("%"), suffix, unit, label, bar (0-1), direction (up|down)
- `compare`: old, new, note — `ticker`: code, price, change ("+3,2") — `question`: text
- `list`: title, items, at[] — `timeline`: title, points[{label,text}], at[] — `chapter`: index, title — `quote`: text, who — `cta`: text, sub — `terminal`: lines[], at[] (yazılarak gelen "$" satırları, kapanış dersi)
- `prop` (fikir animasyonu, `props.py`): bir cümlenin FİKRİNİ küçük animasyonla anlatır. Alanlar: prop, title (`*kelime*`), step ("3/6" → solda turuncu numara), at[], land. Hazır prop'lar:
  `kasa` (sermaye 10 dilim, %10'luk dilim batar, %90 yerinde — at:[doldur, bat]) · `yasak_para` (Kira/Taksit/Borç kartları borsa kutusundan geri itilir) · `plan_formu` (giriş/çıkış/miktar/süre satırları dolar + `stamp`) · `para_akisi` (Mevduat/Altın/Borsa/Döviz arasında para akar, land'de `target`'a toplanır) · `risk` (kadran ibresi `value` 0-1) · `odak` (piyasa çipleri, land'de `pick` seçilir) · `yonetim` (iyi gün balonları / kötü gün sessizlik) · `alici` (panik satışta fiyat düşer, "Şirket alıyor" bloğu girip fiyatı tutar — label, sell, land; 04.11).
  Yeni bir fikir sık tekrar ediyorsa props.py'ye yeni prop olarak ekle + push. Prop da anlamlılık kuralına tabi: konuşmada o fikir yoksa girmez.
- `proof` (kanıtlı hook): items `[{"img":"grafik.png"}]` (gerçek ekran görüntüsü — tercih) veya `[{"n":"1","text":"Yönetim"}]` (maddeli videoda ön izleme); kartlar ilk 1-1.5 sn'de yelpaze gibi dizilir. `region: band`. İlk 3 sn kuralı: hook'ta tek izinli kart budur, 0.15 sn'den başlayabilir.
- Hızlı QA: `python3 peek.py <sahne_klasörü> --at 1.2 2.5 --bg kare.jpg [--split]` (hyperframes render'ı beklemeden kare) · `--mp4 x.mp4` kısa önizleme.
- Kütüphanede henüz yok, gerekince yaz ve ekle: nokta ızgarası ("binlerce yatırımcı" → yüzlerce nokta, bir kısmı turuncu), mini çizgi grafik, kapanış künyesi ("Montaj: Claude · Son kontrol: Semih", Semih isterse).
- `region`: `band` = başın üstündeki boş duvar (önce kare alıp başın nerede başladığına bak), `panel` = `split` layout'un paneli (EDL'de aynı range `layout: "split"` olmalı), `full` = tam ekran (opak zemin; altyazı üstte kalır).
- **Payoff senkronu:** `land` = anahtar kelimenin çıktı zamanı − overlay başlangıcı. Liste/timeline `at[]` aynı mantık.
- EDL: `"overlays": [{"file": "animations/slot_1/render.webm", "start_in_output": 3.4, "duration": 3.5}]`. Birden fazla sahne → paralel alt ajanlar (her biri kendi slot klasörü).
- Rakam kaynaklı olmalı (`source`). Varsayımsal rakamda `source: "Örnek hesaplama"` ve kullanıcıya söyle. Rakam biçimi Türkçe: 47,5 · 1.000 · %3,2.

### 4b. B-roll
**Video B-roll (20.10.2026): `broll.py` — Pixabay video arşivi** (Pixabay Content License: ticari kullanım serbest, atıf zorunlu değil). Anahtar `~/.config/borsasemih/pixabay_key` ya da `PIXABAY_KEY`; oturumda yoksa Semih'ten iste, **repoya asla yazma** (repo herkese açık). Pexels yeni anahtar vermiyor (Ekim 2026), açılınca ikinci kaynak olarak eklenebilir.
- Ara (İngilizce sorgu): `python3 broll.py search "cargo port containers" --n 6` → liste + `edit/broll/cand_<sorgu>.jpg` numaralı küçük resim sayfası. Bunu storyboard'la birlikte gönder; Semih numarayla seçer.
- Hazırla: `python3 broll.py get <id> -o edit/broll/b1.mp4 --dur 2.5 [--start 4] [--x 0.3] [--grade warm|cool|none]` → 1080x1920 (YouTube: `--format youtube`), 30 fps, sessiz, %4 push-in, sıcak renk uyumu. `credits.json` otomatik yazılır.
- **Zorunlu adım (17.12.2026):** her Reels planında B-roll aday araması yapılır ve sonucu storyboard'da görünür (seçilen klipler ya da "B-roll yok — sebebi"). "Uygun yer varsa" diye atlanmaz; karar Semih'in.
- Kullanım: Reels'te 1-3 klip, 1.5-3 sn, cümlenin somut nesnesi için (ihracat → liman, enflasyon → market, faiz → banka). Soyut cümleye B-roll koyma. Marka logosu/tanınır yüz öne çıkan klibi ve `[AI]` işaretli klipleri sadece Semih onaylarsa kullan. Altyazı üstte kalır; giriş sesi `whoosh` (0.1 sn önce).

**Görsel B-roll:** Semih'in verdiği ekran görüntüleri (TradingView, haber, tablo), KAP/haber kaynak görselleri veya `scene.py`. Telifli görsel/video indirme. Görseli klibe çevir:
```bash
ffmpeg -y -loop 1 -t 2.5 -i grafik.png -vf "scale=1080:1920:force_original_aspect_ratio=decrease:flags=bicubic,pad=1080:1920:(ow-iw)/2:(oh-ih)/2:color=0xEFE8DB,scale=w='trunc(1080*(1+0.05*t/2.5)/2)*2':h='trunc(1920*(1+0.05*t/2.5)/2)*2':eval=frame,crop=1080:1920,format=yuv420p" -r 30 -an edit/broll/b1.mp4
```
Opak overlay olarak ekle; 1.5-3 sn; ilgili cümleyle başlar.

### 4c. Gömülü kelime (konuşanın arkasında) — Reels'te en fazla 1, YouTube'da bölüm başına en fazla 1
En çarpıcı tek kelime/rakam ("%47,5", "Kriz") konuşanın ARKASINDA dev yazı. Pahalı görünür ama ucuzlar — sadece zirve anında. Tarif (reels1'de doğrulandı — saç kenarı temiz, ~2 dk / 3 sn segment CPU'da):
1. Segmenti base kurgudan **offs.json zamanıyla** çıkar (EDL zamanıyla değil — 0.1 sn kayarsa dudak senkronu bozulur): `ffmpeg -ss <offs[i]> -t <offs[i+1]-offs[i]> -i edit/base.mp4 -vf fps=30 -c:v libx264 -crf 12 -an seg.mp4`
2. Konuşanı ayır: `npx hyperframes remove-background seg.mp4 -o subj.webm --quality best`
3. Kelime PNG (PIL): Montserrat Black ~420 px, turuncu #FF8C1E, hafif gölge, yatay ortalı. **Dikey konum:** kelimenin alt üçte biri başın arkasına girmeli (kelime başın tamamen üstünde kalırsa "arkada" hissi olmaz). 1.15 zoom'lu dikey kadrajda y≈360 doğru çıktı; önce bir kare alıp başın üst sınırına göre ayarla.
4. Birleştir: `[seg][kelime: fade in 0.45/0.3, fade out sonda 0.3, alpha]overlay[a];[a][subj]overlay` → `embed.mp4`; final birleştirmede o aralığa opak overlay. Efekt sesi (`impact-bass-1`) kelimenin belirdiği karede.
5. QA: kelime okunuyor mu, saç/omuz kenarında titreme var mı. Kenar kötüyse bu efekti bırak — sade daha iyidir. Gelişmiş ihtiyaçta `embedded-captions` skill'ine bak (çekim tek kişilik ve tek planlı olmalı).

### 4d. Video efekt kütüphanesi (`fx.py`) — 22 efekt + 2 kalıp
Referans: "22 video efekti — Claude ile, sadece kod" Reels'i (20.10.2026, Semih "hepsini ekle, gerekli yerlerde kullanalım" dedi). `scene.py` şeffaf KART üretir; `fx.py` videonun KENDİSİNİ işler (maske, zoom, kağıt kolaj, el çizimi…) ve aralığın yerine geçen **opak mp4** döndürür. Hepsi ücretsiz, CPU (numpy + OpenCV + PIL).
```bash
python3 fx.py list                                                                      # efektler + alanlar
python3 fx.py spec.json --base edit/base.mp4 --at <offs zamanı> --dur 3.2 -o edit/fx/slot_3.mp4
python3 fx.py spec.json --in edit/fx/slot_3.src.mp4 --still 1.4 -o edit/fx/slot_3.png    # tek kare QA (~5 sn)
```
Spec: `{"fx": "<ad>", "theme": "petrol|krem", ...}` — koordinatlar çıktı pikseli (Reels 1080×1920), metinde `*kelime*` = vurgu, büyük harf yok.
- **Maskeli** (konuşanı ayırır, `remove-background` ~35 sn CPU / 1 sn video, `<seg>.subj.mov` cache): `orbit`, `frame_break`, `green_screen`, `paper_cut`, `cover_story` (başlık konuşanın arkasında), `doodle_boil`. Sadece o segmenti maskele, bütün videoyu değil.
- **Kart/arayüz** (maskesiz): `ui_world` (sohbet + terminal + çipler), `checklist`, `headline_wall`, `chart_grow`, `lower_third`, `kinetic_captions`, `glass_type`, `screen_wall`, `hook_stack`, `save_cta`.
- **Kamera/kurgu**: `mirror`, `triptych`, `spotlight`, `cinemascope`, `pull_back_reveal` (`reverse: true` → push-in), `freeze_frame` (video donar, ses akar — konuşmanın durduğu yerde ya da kapanışta), geçişler `zoom_through` ve `whip_pan` (`cut` = segment içindeki kesim anı; segmenti kesimin ±0.4 sn'sini kapsayacak şekilde al).
- Birleştirme (§6.3): fx mp4'ü base'in o aralığına opak overlay — `[k:v]setpts=PTS-STARTPTS+T/TB` + `overlay=eof_action=pass:enable='between(t,T,T+d)'` (webm değil, `-c:v libvpx-vp9` gerekmez). Zaman `offs.json`'dan (gömülü kelimedeki gibi; EDL zamanı dudak senkronunu kaydırır).
- **Sınır flaşı:** `--base` kesimi `at + 1/60` sn'den başlar (yoksa önceki range'in son karesi — ör. split paneli — 1 kare görünür). Teslimden önce tek kare sıçrama taraması yap (üst köşe parlaklığı, komşu karelerden >40 fark).
- Koordinat ayarı: önce `--still` ile kare al (baş/ekran nerede?), `center`/`window`/`box`/`shapes` değerlerini ona göre yaz; doodle/freeze etiketleri `label_xy`.
- **Doz:** Reels'te konuşmaya bağlı 5-8 fx (20.10 v2 kabul edildi; bant kartları bu sayıya dahil değil), aynı fx bir videoda bir kez (geçişler `whip_pan`/`zoom_through` hariç); YouTube'da bölüm başına ≤2. Anlamlılık kuralı aynen: konuşmada o şey yoksa fx yok. Duygusal/ciddi anda sadece `cinemascope` olabilir.
- **Marka notu:** `paper_cut` ve `green_screen bg: gun_batimi` eğlenceli/kişisel içerik içindir (BorsaSemih finans videosunda nadiren). `kinetic_captions`/`hook_stack` aralığında normal altyazıyı `captions.ass`'tan o aralık için çıkar (iki yazı üst üste binmesin).
- Fontlar: Instrument Serif Italic (kapak/manşet/kinetic) ve Caveat (el yazısı notlar) — ikisi de OFL, `fonts/`. Videonun üstünde vurgu `accent_video` (petrol: #35C2D2), kartta `accent`.
- **Referans efektleri (`fx_ref.py`, 01.12.2026 — elifnurozdemir.co "Bu videoyu Claude editledi" Reels'inden):** `pills` (maskesiz; items [{text,x,y,rot}], at[], size 62, dim) · `sticker_word` (maskeli; word, bg, rows 5, border 16, speed). Tamamı büyük harf yok; haplarda vurgu `*kelime*` petrol.
- Demo: `examples/fx_demo/` (24 efektin spec'leri). Yeni efekt gerekirse `fx.py`'ye `@fx("ad", "açıklama")` sınıfı ekle + push.

### 4e. Baş üstü bandı bileşenleri (`fx_band.py`) — ESKİ görünüm, yenisi §0a `fx_band2.py`
Hepsi `fx.py spec.json --base edit/base.mp4 --at T --dur D -o edit/fx/x.mp4` ile (opak segment, §4d birleştirme). Koyu petrol kart (#101E22), vurgu `accent_video` #35C2D2, beyaz metin; `y` ile dikey konum (önce `--still` ile başın üst sınırına bak, kart başa değmesin).
- `year`: to, from, label, y, size — takvim yaprağı yerine (Semih "1B — sadece yıl"ı seçti; takvim kaba bulundu).
- `locked_list`: title, eyebrow, items, opened (açık başlayan sayısı), unlock (bu segmentte açılacak index), at — maddeli videoda hook'ta (opened 0, unlock null) + her madde başında 1.5-2.5 sn.
- `stock_card`: eyebrow, title, tickers [{code, change | note}], badge, at[], badge_at — logo YOK (telif), hisse kodu kartı.
- `bars`: eyebrow, rows [{label, value, frac, muted}], at[], badge.
- `versus` (tam ekran): eyebrow, left/right {label, num, value?, icon:'bina'}, unit, stamp, at[], stamp_at.
- `source_card`: site, eyebrow (tür · tarih), text (kaynaktan BİREBİR), highlight (altı çizilen ifade), circle (daireye alınan), url (planda Semih'e yaz), at. **Uydurma kaynak yok:** WebSearch/WebFetch ile bul, metni aynen al; bulunamazsa kart koyma ve söyle. Birebir ekran görüntüsü istenirse Claude in Chrome ile çekilir (Semih'in Chrome'u açıksa).
- Rakamlar konuşmadan + kaynaktan; demo/varsayımsal değer kullanılıyorsa Semih'e söyle.
- Demo: `examples/band_demo/` (6 bileşen spec'i).

### 4f. Altyazı — STANDART: kelime kutulu (`kcap.py`, 20.10.2026 Semih onayladı)
`python3 kcap.py <edit_dir> -o edit/kcap.mov [--skip a-b,...]` → ortalı, iki satır, beyaz Montserrat ExtraBold 56 px, sert kontur yok (yumuşak gölge); söylenen kelime OPAK açık krem kutuda (#F0ECE4) koyu harfle (referans: oguzhan.guzelkaralar). Alfa katmanı (qtrle mov), final birleştirmede EN SON `overlay` edilir (ass yerine). Dikey konum `--y 1240` (göğüs hizası); split range'lerde panel şeridine (kutu petrol, harf beyaz). `kinetic_captions`/`hook_stack` aralıklarını `--skip` ile çıkar. `make_ass.py` (sola hizalı, renkli kelime) artık sadece YouTube için.

## 5. Ses
**Ses temizliği varsayılan KAPALI.** Semih yankıyı çekimde engelliyor; sesi orijinal bırak, plana koyma. Sadece açıkça isterse DeepFilterNet tarifi (`docs/ses-temizligi.md` repoda).

**Ses efektleri:** `sfx/` lisanslı kütüphane (Pixabay Content License, ticari kullanım serbest — `sfx/CREDITS.md`). `python3 sfx.py list` ile gör. Olay → efekt: kart girişi `pop`/`click-soft` (iniş karesinde), geçiş `whoosh-short` (kesimden 0.15 sn önce), B-roll `whoosh` (0.1 sn önce), rakam inişi `ping`, liste maddesi `tick`, sonuç `impact-bass-1` ya da `chime`, terminal `typing`, hook `impact-bass-2`. Glitch sesleri marka dışı. `edit/sfx_cues.json`: `[{"t": 3.2, "type": "whoosh-short"}]` (t çıktı zamanı; `"db"` opsiyonel). Miksaj loudnorm'dan önce: `python3 sfx.py mix in.mp4 edit/sfx_cues.json out.mp4`.

**Müzik:** Kendi kütüphanemiz yok, telifli müzik indirme. Varsayılan müziksiz teslim; Semih Instagram'da trend sesi düşük ekler (planda hatırlat). Telifsiz parça verirse ducking:
```bash
ffmpeg -y -i in.mp4 -stream_loop -1 -i muzik.mp3 -filter_complex "[1:a]volume=-18dB,aresample=48000[m];[m][0:a]sidechaincompress=threshold=0.03:ratio=8:attack=20:release=300[md];[0:a][md]amix=inputs=2:normalize=0:duration=first[a]" -map 0:v -map "[a]" -c:v copy -c:a aac -b:a 256k out.mp4
```
**Loudness:** iki geçişli loudnorm (`render.apply_loudnorm_two_pass`) → -14 LUFS, ≤ -1 dBTP. Ölçüm -15 altında kalırsa önce `acompressor=threshold=-26dB:ratio=3:attack=5:release=90:makeup=8`.

**Renk — STANDART "ten G" (20.10.2026 Semih onayladı):** F'nin ÜSTÜNE `luts/ten_G.cube` (auto_cut_multi `--grade bronz` iki LUT'u zincirler). G = referans (oguzhan) ten ölçümüne göre: Lab'da ton sarıdan şeftaliye (-10°), doygunluk ×0,77 (referans eşleşmesi ×0,70 + Semih'in "%10 daha bronz"u), parlak alanlar (alın) bastırılır, ten %3 koyulaşır. Ölçüm (yanak/alın): F → L72 a20 b30 · G → L64 a19 b20 · referans L54 a17 b17. Üretim: `docs/renk/ten_G_uret.py`. Arka plan sıcaklığı referanstaki gibi istenirse çekimde arkaya sıcak lamba (renkle tam gelmez).
**Eski — "ten F" (15.10.2026; önceki bronz fazla turuncuydu):** `auto_cut_multi.py --grade bronz` EDL'e şunu yazar: `BRONZ` sabiti + `,lut3d=file=<studio>/luts/ten_F.cube`. LUT = eski bronz görünüm %72 + doğal görünüm %28 (Semih iki görünüm arasında %72'yi seçti). Asıl turunculuk kaynağı: iPhone HLG HDR → render.py'deki `hable desat=0` tonemap ten doygunluğunu ~2 katına çıkarıyor; LUT bunu dengeliyor. Ölçüm (IMG_6603 2. sn yüz): doygunluk ham 0.22 · eski 0.46 · F 0.40; patlak piksel %0.
Grade layout'tan ÖNCE uygulanır (patch_zoom): split/pip paneli tema rengini birebir korur. Yeni ışık/kamerada önce/sonra karesini Semih'e göster; "daha doğal/daha sıcak" isterse LUT karışım oranını değiştir (doğal zincir: `zscale=tin=bt709:t=bt709:pin=bt2020:p=bt709:min=bt2020nc:m=bt709` + `eq=contrast=1.08:saturation=1.05:gamma=0.96`).
**Split kadraj:** Reels split'te konuşan alt %55; kırpma penceresi `SPLIT_Y=0.55` (0.25 yüzü çok alta itiyordu — Semih: "beni o kadar alta kaydırma").

### 5b. Diş beyazlatma + görüntü kalitesi — STANDART (03.11.2026 Semih istedi, 04.11 standart yaptı)
`python3 teeth_video.py edit/base.mp4 edit/base_t.mp4` → her karede mediapipe ağız-içi maskesi, sadece dişlerdeki sarılık alınır (Lab b* −%55, L +%10, güç 0.9); dudak/dil/diş eti değişmez. Aynı geçişte `hqdn3d=1.2:1.0:3:3` + `unsharp=5:5:0.55` (hafif gürültü temizliği + netlik). Ten rengine dokunmaz. Sonraki her şey (fx, split, gömülü kelime, donmuş kare) `base_t.mp4`'ten. Önce `python3 teeth_video.py --still <video> <sn> qa.jpg` ile önce/sonra karesi gönder; "fazla" derse `--strength 0.6`. Model: `~/studio/models/face_landmarker.task` (setup indirir). 84 sn / 60 fps ≈ 12 dk.

## 6. Final geçiş (render.py dışı)
**Hız notu:** iPhone 60 fps HEVC kaynak 2 CPU'lu bulutta yavaş çözülür (72 sn video ≈ 22 dk base render). Bu yüzden base'i (kesim + layout + zoom + grade, overlay'siz) BİR kez render et, sahne/gömülü kelime/CTA/altyazıyı tek ffmpeg birleştirme geçişinde ekle (repoda `examples/alti_hata/compose.py` örneği: her overlay `setpts=PTS-STARTPTS+T/TB` + `enable=between`, en sonda `ass`). Düzeltme gerekirse sadece birleştirme geçişi tekrarlanır, base değil. **Önizleme tuzağı:** şeffaf webm'de `-ss` girişten önce verilirse kare boş gelir; tek kare kontrolünde `-c:v libvpx-vp9 -i x.webm -ss T` (çıktı tarafı seek) kullan.
1. `python3 render.py edit/edl.json -o edit/stage1.mp4 --no-subtitles --no-loudnorm` (kesim + layout/zoom/push + grade + sahne/B-roll overlay'leri)
2. Altyazı: önce `master.srt` üret ve metni düzelt (`python3 -c "import sys,json;sys.path.insert(0,'.');import render;from pathlib import Path;E=Path('<proje>/edit');render.build_master_srt(json.load(open(E/'edl.json')),E,E/'master.srt')"`) → hisse kodları, rakam formatı ("1000" → "1.000"), yanlış kelimeler. Düzeltmeleri `edit/transcripts/<ad>.json` kelimelerine de işle, sonra Reels: `python3 kcap.py <proje>/edit -o edit/kcap.mov --skip <hook/kinetic aralıkları>` (STANDART, §4f; birleştirmede EN SON overlay). YouTube: `python3 make_ass.py <proje>/edit --youtube --hl "<kökler>"`.
3. Tek ffmpeg: `[0:v]tpad=stop_mode=clone:stop_duration=2.25` → `cta` webm'i (`-c:v libvpx-vp9 -i`, `setpts=PTS-STARTPTS+T/TB`, `overlay=enable='between(t,T,T+dur)'`) → `ass=edit/captions.ass:fontsdir=/root/studio/fonts` **EN SON**; ses `apad=pad_dur=2.25`; libx264 crf 18 → `stage2.mp4`.
4. Efektler `sfx.py mix` → `stage3.mp4` (müzik verildiyse ducking).
5. Loudnorm → `final.mp4` → `export.py` (§2.7) + QA kareleri + ebur128. Kapak altyazısız kareden yapılır (base.mp4 + hook sahnesinin peek karesi → kısa mp4 → `export.py cover`); başlıkta turuncu her kelime ayrı yıldızlanır (`*6* *hatası*`).

## 7. Sert kurallar (taviz yok)
1. Altyazı filtre zincirinde EN SONA. 2. Segment başına extract → kayıpsız concat (render.py). 3. Her kesimde 30 ms ses fade. 4. Overlay'ler `setpts=PTS-STARTPTS+T/TB`. 5. Altyazı zamanları çıktı zaman çizelgesine göre. 6. Kelimenin ortasından asla kesme. 7. Kesim kenarına 30-200 ms pay (varsayılan 50 ms önce / 80 ms sonra). 8. Sadece kelime seviyesinde transkript. 9. Transkripti cache'le. 10. Birden fazla sahne → paralel alt ajanlar. 11. Onaysız kesim yok. 12. Tüm çıktılar `<proje>/edit/` içinde.

**Türkçe Whisper tuzakları:** filler yutma (script prompt + voiced gap ile yakalar; "voiced gap" görürsen `timeline_view` ile bak) · sessizlikte uydurma ("Altyazı M.K.", "İzlediğiniz için teşekkürler" — son cümleyi kontrol et) · hisse kodları/terimler (THYAO, BIST, VİOP) yanlış yazılabilir → `master.srt`'de düzelt.

**Güvenli alanlar (01.12.2026, ölçülü):** Reels 1080×1920 — yazı üstten ≥220, alttan ≥420 px içeride; sağdaki 120 px (alt yarı, beğen/yorum düğmeleri) ve soldaki 60 px şeride yazı girmez; overlay bandı y≈220-600 (başın üstü; kart yüzü kapatmasın). `qa_final.py` saydam katmanları (kcap, webm sahneler) ölçer. Altyazı ile güvenli alan çakışırsa (çene çok aşağıda) yüz kuralı önce gelir: altyazıyı 1 satıra indir ya da zoom'u düşür, yazıyı yüze bindirme. YouTube — alt %10 ve sağ alt köşe boş.

## 8. EDL formatı
```json
{"version": 1, "sources": {"klip": "/abs/klip.mp4"},
 "ranges": [{"source": "klip", "start": 0.0, "end": 3.5, "beat": "HOOK", "quote": "...", "reason": "...", "push": 0.05},
            {"source": "klip", "start": 4.1, "end": 6.0, "beat": "VURGU", "quote": "...", "reason": "...", "zoom": 1.12},
            {"source": "klip", "start": 6.3, "end": 11.0, "beat": "LİSTE", "quote": "...", "reason": "...", "layout": "split"}],
 "grade": "<bronz, parlamasız — §5>", "overlays": [], "total_duration_s": 12.9}
```
Kaynak adı = dosyanın uzantısız adı. `zoom` 1.08-1.18, `push` 0.03-0.06; ikisi birlikte olur. Dikeyde kırpma %35'ten (yüz üstte); kafa kesiliyorsa zoom'u düşür.

## Semih'in kalıcı tercihleri
- **Onaylı standart (18.10.2026, "6 hata" yeniden kurgusu — "bu şekilde devam edelim"):** hook'ta `proof` kartları · her madde = `split` + `prop` fikir animasyonu (dev turuncu numara + başlık), ardından yüz + zoom/push (split'ler arka arkaya gelmez) · zirve cümlede zoom 1.15 + `impact-bass-1` · donmuş kare + `cta` · render öncesi `storyboard.jpg` onayı. Referans proje: `examples/alti_hata/` (plan.py + compose.py).
- Tema: **krem** (15.10.2026) — split/pip paneli ve kartlar krem #EFE8DB, koyu metin, dev turuncu madde numarası, panel videoya degradeyle erir; split altyazısı panelde koyu. Lacivert artık kullanılmıyor (gerekirse `STUDIO_THEME=lacivert`). **Petrol (19.10 seçildi, 20.10 'deneme1' ile test edilip beğenildi → yeni standart):** `STUDIO_THEME=petrol` — panel #E9ECEC, metin #14262B, vurgu #0F7C8C (videoda #35C2D2), soluk #8FA0A3; altyazı vurgusu açık petrol; bant kartları koyu petrol #101E22.
- Altyazı (20.10.2026 onaylı): ortalı, beyaz ExtraBold 56 px, yumuşak gölge, söylenen kelime açık krem kutuda koyu harf (`kcap.py`); normal harf; imza satırı ve "YENİ BÖLÜM" bandı yok.
- Ten (20.10.2026 onaylı): "ten G" — referans tonu + %10 bronz, parlamasız (§5). Semih ışığı kendisi ayarlayıp "yüzümle oynama" derse grade yok (03.11).
- (03.11.2026) Diş beyazlatma + netleştirme her videoda standart (§5b).
- Tamamı büyük harf yok (altyazı + kartlar + kapak). Ses orijinal — yankı temizliği yok (açıkça istemedikçe). Ten G grade (§5). Kartlar yüzü kapatmaz.
- Format modu her editte önce; efekt dozu moda göre; her efektin konuşmada nedeni var — anlamsız edit yok.
- Uygun an varsa animasyonlu motion graphics (sayaç, mini grafik, ticker/% etiketi, sıralı liste, fikir animasyonu) kullan; statik karta kaçma.
- (20.10.2026) "22 video efekti" referansındaki tüm efektler stüdyoda (`fx.py`); uygun an geldiğinde kullan, efekt göstermek için efekt koyma.
- (20.10.2026) "6 hata" petrol denemesi v2 beğenildi ("güzel, tamamdır"): Reels'te konuşmaya bağlı ~8 fx dozu kabul (`examples/deneme1_petrol/`). Semih ilk sürümde (3 fx) "yeni yeteneklerden çok azını kullanmışsın" dedi — anlamlı yer varsa çekinme, ama vitrin yapma.
- (20.10.2026) Baş üstü bandı varsayılan; yıl için takvim değil `year`; kaynak kartlarını Claude kendisi bulur (gerçek kaynak, birebir metin).
- Hedef seviye: Tasarımcı Dayı "Bu Videoyu Ben Editlemedim!" — tek tasarım sistemi (frame.md), sürekli değişen layout, kaynaklı bilgi sahneleri.
- Planı onaylamadan render yok; onaylarsa sorusuz ilerle. Her şey ücretsiz ve bulutta.
- (17.12.2026) Semih rakamları konuşurken yuvarlıyor (238 → "230"); kartta/kaynak kartında kesin rakam yazılır, ses ile kart arasındaki bu fark sorun değil, sorulmaz.
- (17.12.2026) Video B-roll her Reels'te zorunlu adım: Pixabay'den adaylar storyboard'la gelir, Semih seçer; kullanılmayacaksa sebebi yazılır. Geriye dönük edit yok, kural bundan sonraki kurgular için.
- (01.12.2026) elifnurozdemir.co "Claude ile video edit paneli" rehberinden alınanlar: son kontrol (`qa_final.py`: sesi yeniden yazıya dökme + ölçülü güvenli alan + kare sayfası), `pills` ve `sticker_word` efektleri. Tıklamalı cümle-cümle seçim paneli KURULMADI (darboğaz kurgu değil çekim; mevcut storyboard onayı yeterli). Bu eklemeler için Semih deneme videosu istemedi; ilk gerçek kurguda kullanılacak.

## Anti-pattern'ler
Altyazıyı overlay'den önce basmak · lineer easing · doğrulanmamış web fontu (paket fontlarını kullan) · konuşmayla bağı olmayan efekt · glitch/parlama/sallantı · telifli müzik veya görsel · kaynaksız rakam · kesimde sert ses · onaysız edit · transkripti tekrar almak · her sahneyi sıfırdan HTML yazmak (önce `scene.py`) · söyleneni panelde aynen tekrar yazmak (fikri göster: `prop`) · fx vitrini yapmak (konuşmada karşılığı olmayan fx, aynı fx iki kez) · bütün videoyu maskelemek (sadece fx segmenti) · kaynak kartına uydurma/özetlenmiş metin koymak (birebir alıntı + url) · şirket logosu kullanmak (hisse kodu yaz) · gömülü kelimeyi birden fazla kullanmak · videonun türünü varsaymak — önce bak, sonra sor, en son edit et.

## 9. STÜDYO 2 — TAHTA (defter) STİLİ (18.12.2026)
Referans: burcus.universe Reels'leri (Semih 18.12.2026'da iki video gönderdi; uzunlukları ~2 dk ama **Semih'in uzun video planı yok — senaryoyu tahta için uzatma**). Tarz Stüdyo 1'den tamamen farklı: konuşan krem kâğıda küçülür, üstteki boşluğa anlatım KELİMEYLE SENKRON keçeli kalemle çizilir, her çizimin kalem sesi vardır.

**Semih'in kararları (18.12.2026):** yazılar normal yazım (tamamı büyük harf yok — referanstaki BÜYÜK HARF başlıklar alınmadı, "B" seçeneği) · **B-roll yok** (Pixabay araması yapılmaz; bir sahnede video şartsa Semih'e "şu konu, X saniyelik klip" diye iste, kendisi bulup kesip gönderir) · kişi fotoğrafı yok (çizgi `kisi`/`kisiler` çıkartması + el yazısıyla isim) · logo yok (hisse kodu yaz) · **ses efektleri (kalem yazma sesi vb.) önemli** — her tahta öğesinin sesi olmalı.

### 9a. Yapı (45 sn Reels ≈ 7 / 30 / 6 sn)
1. **Giriş (~%15, `mod: video`):** konuşan tam ekran, hook. Üstüne 1-3 öğe: beyaz kenarlı çıkartma pat diye gelir, beyaz konturlu el yazısı rakam/söz (`kontur: "beyaz"`). En güçlüsü: Semih'in kamerada elinde tuttuğu gerçek nesne (çekim tavsiyesi).
2. **Tahta (~%70, `mod: tahta`):** konuşan arka planından ayrılır (`kesit.py`, RVM), 0,45 sn'de sağ alta küçülür (beyaz çıkartma kenarı + ince mürekkep kontur), zemin krem kâğıt. Anlatım üst alana kurulur, öğeler BİRİKİR; konu değişince `temizle` (sayfa çevir sesi) ve yeni sayfa. Sonda 0,4 sn'de tahta silinir, konuşan tam ekrana büyür.
3. **Kapanış (~%15, `mod: video`):** tam ekran konuşan; istenirse 1 çıkartma/söz. Klasik "kaydet + yoruma X yaz" kapanışı kullanılmaz (Semih 13.12'de eskimiş buldu).

### 9b. Görsel dil
- **Kâğıt:** krem #F2EEE7, hafif doku (tahta_kit `kagit()`).
- **GÜNCEL STANDART — KARA TAHTA + KART (19.12.2026, Semih iki referans görsel gönderdi: "şu daha iyi, beni yine köşede yaparsın" + "arkaplansızda böyle"):** `STUDIO2_TEMA=kara` (varsayılan). Zemin tebeşir tozlu kara tahta #1F2425 + hafif vinyet; yazı **Roboto Condensed** (OFL, `fonts/RobotoCondensed-VF.ttf`; başlık 700, not 500); metin beyaz, kırmızı #EC6858, yeşil #7ACC8E, sarı/altın #E4C060, mavi #7EACD6. Fosfor yerine **tebeşirle alt çizgi** (sarı). Bilgi **`kart`** öğesiyle gruplanır: yuvarlak köşeli kart, renkli başlık bandı (`renk` yesil|mavi|altin|kirmizi|gri, `baslik`, `alt`, `alt_t`, `baslik_h`), madde satırları `ok` + `yazi hiza:l`. Üç seçenek/kişi/risk → yan yana 3 renkli kart (referanstaki matris). **Video modunda (giriş/kapanış) `kart` + `cam: true`** = buzlu cam (arkası bulanıklaşır, koyu yarı saydam dolgu, ince parlak kenar), yazılar kartın içinde, kontursuz. Semih köşede (sağ alt, ölçek ~0,72). Başlıklar normal yazım (tamamı büyük harf kuralı geçerli; referansta büyük harf vardı, Semih'e soruldu). Örnek spec'ler: `examples/studyo2/kara_10kayip_*.json`, `kara_lot_*.json`.
- **TEMA (19.12.2026, Semih: "arkaplansız görüntülerde o renkler, yazı tipi hiç bana göre değil" → üç seçenekten C'yi seçti; AYNI GÜN yerini yukarıdaki KARA temaya bıraktı, artık varsayılan değil): `STUDIO2_TEMA=koyu`**: koyu petrol zemin #13262A, yazılar Montserrat (başlık ExtraBold, not SemiBold; Caveat el yazısı ve keçeli renkler kullanılmaz), `lacivert` → krem #F2EEE7 metin, `kirmizi` #FF7A6B, `yesil` #6EDC9A, `turuncu`/kutu → açık petrol #35C2D2, fosfor koyu petrol. Video modunda (giriş/kapanış) yazılara `kontur: "koyu"` ver (krem yazı + beyaz kontur okunmaz). Eski görünüm: `STUDIO2_TEMA=defter`; sade açık seçenek: `petrol`. Aşağıdaki renk kodu ve font satırları sadece `defter` teması için.
- **Keçeli kalem renk kodu:** `kirmizi` para/rakam · `lacivert` kavram/başlık · `yesil` kazanç/artı · `turuncu` kutu/ikincil · `murekkep` küçük notlar · `pembe` vurgu çıkartması. Fosfor (sarı/pembe/yeşil/gri) önemli satırın altına sonradan çekilir.
- **Font:** başlık/rakam `Caveat Brush` (keçeli), notlar `Caveat` 600 (el yazısı). İngilizce terim kullanılırsa altına küçük Türkçe karşılığı not olarak.
- **Öğeler (`tahta.py` docstring'inde alanlar):** `yazi` · `not` · `ok` · `cizgi` · `kutu` · `daire` · `kume` (süslü parantez) · `cikartma` (26 hazır: `python3 tahta_kit.py liste` / `katalog katalog.jpg`) · `ikon` (çıkartmanın kalemle çizilen hali) · `ekran` (iğnelenmiş ekran görüntüsü, `tasi` ile köşeye küçülür) · `grafik` (siyah fiyat kartı, çizgi çizilerek gelir, `isaret` ile kırmızı daire) · `cubuk` (parçalı çubuk, taralı parça) · `pasta` · `temizle`. Yazıya ek: `alti`, `ustu_t` (üstünü çiz), `daire_t`, `fosfor`.
- **Yeni öğeler (25.12.2026, görünüm dili aynı; Semih ilk kullanımda storyboard'da görüp onaylar):** `seviye` = destek/direnç kırılımı (fiyat çizgisi aşama aşama çizilir, kesikli destek çizgisi, yığılan "stop" etiketleri `patla_t` anında "satış"a döner; "örnek" yazısı otomatik, örnek: `examples/studyo2/seviye_destek.json`). `sayac` = dönen rakam, `deger` → `yeni` (artı yeşil, eksi kırmızı; örnek: `sayac_hacim.json`).
- **Denetim (25.12.2026):** `python3 tahta.py denetle spec.json --dur D --alt Y` üst üste binen yazı, kart/ekran taşması, güvenli alan, segment bittikten sonra başlayan öğe (HATA) ile <1 sn görünen yazı ve 4 sn'den uzun durgun tahta (UYARI) arar. İlk çalıştırmada Kaç Lot spec'inde "kayıp hep 1.000 TL" satırının `temizle`den 0,7 sn önce geldiğini yakaladı: ana sonuç satırına en az 1,5 sn bırak.
- **Yerleşim:** tahta alanı y 220 → (konuşanın alnı − 130). `tahta.py` çalışınca bu sınırı yazdırır ("TAHTA ALANI y 220–…"); öğeleri bu bandın içine koy, sağ alt köşe konuşanın. Konuşan her zaman en üstte çizilir → öğe yüzü kapatamaz. Yan güvenli alan: x 60-1000.
- **Yoğunluk/senkron:** yeni öğe ~0,8-1,5 sn'de bir; `t` = anahtar kelimenin başlangıcı − 0,1 sn (`python3 tahta.py kelimeler <edit> --at T --dur D` segment-içi kelime zamanlarını basar). Anlamlılık kuralı (§1) aynen: konuşmada karşılığı olmayan öğe yok, söyleneni harfi harfine yazmak yerine FİKRİ çiz (ok, eşitlik, kutu, çubuk).

### 9c. Malzeme kuralları
- **Grafik:** gerçek veriyle `grafik` öğesi (BorsaMCP `get_historical_data` ya da Semih'in TradingView/Midas ekran görüntüsü `ekran` olarak). Örnek/varsayımsal veri kullanırsan kartta "örnek" yaz ve Semih'e söyle.
- **Haber/KAP:** Claude kendisi bulur (Stüdyo 1 §4e kuralı aynen: gerçek kaynak, birebir metin, uydurma yok); ekran görüntüsünü `ekran` ile iğnele, önemli cümleye `fosfor`/`daire`, kaynağı `not` ile yaz. Haberin tamamı değil, başlık + 1-2 cümle.
- **Çıkartmalar (Semih onayı 19.12.2026):** NESNELERDE gerçek fotoğraf çıkartması öncelikli (altın, petrol varili, uçak, banknot, ev…): `python3 foto_cikartma.py "gold bullion" -n 8 -o edit/s2/aday/altin` → Pixabay'den aday indirir (şeffaf önce, sonra beyaz zemin), arka planı siler, beyaz kenarlı çıkartma önizlemeli `aday_sayfa.jpg` yapar; spec'te `{"tip": "cikartma", "resim": "aday/altin/aday_03.png"}`. KAVRAMLARDA (risk, hedef, zaman, kişi, soru) `tahta_kit` çizimleri / `ikon`. 26 parçalık çizim seti sadece başlangıç: her videoda konuya özel yeni çizim gerekirse DSL ile ekle + push (kütüphane büyür); gerekirse ücretsiz ikon setleri (Tabler/Lucide, MIT) kalem çizgisine uyarlanabilir. Adayları storyboard'la Semih'e göster, o seçer — önce alakasızları ele. Logo/marka görünen (havayolu boyası, ürün etiketi) ya da tanınır insan yüzlü adaylar ELENİR. Arama İngilizce yapılır. Pixabay anahtarı `~/.config/borsasemih/pixabay_key` (repoya yazılmaz). Mem/tepki görselleri (hak sahibi belirsiz) kullanılmaz.
- **Kişiler:** tanınmış kişilerin fotoğrafı internetten alınmaz; `cikartma kisi` + `not` isim. Semih kullanma hakkı olan bir fotoğraf gönderirse `ekran` ya da çıkartma yapılabilir.

### 9d. Ses
- `tahta.py` her segment için `<çıktı>.sfx.wav` yazar: yazı açıldıkça gerçek keçeli kalem darbeleri (süreye göre dizilir), ok/çizgi tek uzun darbe + uç, kutu 4 darbe, daire çizme sesi, çıkartma `pop`, ekran/grafik kâğıt kayması, `temizle` sayfa çevirme, girişte kâğıt kayması. Kaynak `sfx/kalem/` (Freesound CC0, `sfx/CREDITS.md`).
- Seviye otomatik: `s2_birlestir.py bitir` kalem izinin aktif RMS'ini konuşmanın **18 dB altına** ayarlar (`goreli_db: -18`, üst sınır `KALEM_DB`), tizleri kısar (highshelf 4,5 kHz −7 dB, lowpass 9 kHz) ve **konuşma varken sidechain ile ayrıca bastırır** (duraklamada duyulur, cümlenin üstünde kaybolur). Neden: 19.12.2026'da -10 dB ile Kaç Lot videosunda kalem sesi Semih'in sesini bastırdı (ölçüm: kalem pencerelerinin yarısında konuşmaya 6 dB'den fazla yaklaşıyordu). Semih "kalem sesi az/çok" derse `KALEM_DB`yi değiştir.
- Hook'ta Stüdyo 1 sesleri (`impact-bass-2` en fazla -8 dB vb.) sadece gerçekten gerekiyorsa, `--cues` ile.

### 9d-2. Diş + renk (25.12.2026, Semih: "diş beyazlatmayı, stüdyo 1'in renk ayarlarını bu stüdyoya da ekle") — STANDART, sormadan uygulanır
- **Diş beyazlatma + netlik:** `teeth_video.py` her Stüdyo 2 videosunda base'ten hemen sonra (ayarlar §5b ile aynı). Base'e sonradan yeniden çıkarılan tek klip olursa ona da uygulanır.
- **Renk:** Stüdyo 1'in onaylı ayarları aynen. Ev çekimi (gün ışığı + LED, zeytin dalı/bej duvar) → grade `lut3d=file=luts/match_b10.cube`; diğer ışıkta "ten G" (§5). "Renkle/yüzümle oynama" kuralı (§0b Ten) burada da geçerli. Referans: Destek videosu, `examples/destek_251226/`.
- **Hız:** normal (1,0x); ses hızlandırılmaz.

### 9e. Akış (Stüdyo 1 §2 adımları 1-3 + kesim denetimleri AYNEN: transkript, hizalama, auto_cut, `cut_audit.py`, `end_check.py`; base'te zoom/push serbest, split yok)
```bash
# 1) base + diş/netlik (§5b aynen; renk: Semih'in "renkle oynama" kuralı aynen)
python3 teeth_video.py edit/base.mp4 edit/base_t.mp4
# 2) plan: hook / tahta / kapanış aralıkları (cümle sınırında), her tahta için spec (examples/studyo2/)
python3 tahta.py kelimeler <edit> --at 7.2 --dur 29.5
# 2b) yerleşim denetimi (0 hata olmadan storyboard gönderme; --alt = altyazı y − 60)
python3 tahta.py denetle edit/s2/tahta1.json --dur 29.5 --alt 835
# 3) storyboard: her tahta için kare sayfası → Semih'e gönder, onaydan sonra render
python3 tahta.py edit/s2/tahta1.json --base edit/base_t.mp4 --at 7.2 --dur 29.5 --still 2,8,15,24 -o edit/s2/tahta1_kare.jpg
# 4) render (30 sn ≈ 3 dk maske + ~1,5 dk çizim; maske önbellekte kalır)
python3 tahta.py edit/s2/tahta1.json --base edit/base_t.mp4 --at 7.2 --dur 29.5 -o edit/s2/tahta1.mp4
python3 tahta.py edit/s2/hook.json   --base edit/base_t.mp4 --at 0.0 --dur 7.2  -o edit/s2/hook.mp4
# 5) birleştir → altyazı (yüz takibi tahta yerleşmiş görüntüden) → ses + loudnorm
python3 s2_birlestir.py goruntu <edit> --base edit/base_t.mp4 --seg edit/s2/hook.mp4@0 --seg edit/s2/tahta1.mp4@7.2 -o edit/s2_stage1.mp4
python3 s2_altyazi.py <edit> --face edit/s2_stage1.mp4 --tahta 7.2-36.7:<alın−250> -o edit/kcap.mov
python3 s2_birlestir.py bitir <edit> --stage1 edit/s2_stage1.mp4 --kcap edit/kcap.mov -o edit/final.mp4
# 6) qa_final.py → teslim (Stüdyo 1 §2.7 aynen; hızlandırma yok)
python3 export.py teslim edit/final.mp4 edit/<ad>_ig.mp4
```
**Altyazı — GÜNCEL (19.12.2026, ilk gerçek kurguda bulundu):** ölçek 0,72'de konuşanın çenesi y≈1470-1520'ye iniyor; `--y-max 1420` güvenli alanı yüzünden altyazı göğse değil **sakalın üstüne** biniyordu. Tahta aralığında altyazı **başın üstündeki boşluğa** konur: iki geçiş → (a) video modu: `kcap.py <edit> --stil s2 --words 3 --face s2_stage1.mp4 --y-max 1420 --skip <tahta aralığı>`, (b) tahta: `kcap.py <edit> --stil s2 --words 3 --no-face --y <alın−250> --skip <video aralıkları>` (alın değerini tahta.py çıktısı verir; 10 Kayıp: alın 1141 → y 895, Lot: alın 1191 → y 960), sonra `ffmpeg -i a.mov -i b.mov -filter_complex "[0:v][1:v]overlay=format=auto,format=argb" -c:v qtrle kcap.mov`. Tahtadaki öğeler bu bandın üstünde biter (alt sınır ≈ y−60). **25.12.2026: bu iki geçişi ve birleştirmeyi `s2_altyazi.py` tek komutta yapar; elle yapma.** `--words 3` iki satıra düşmeyi önler (iki satır saça değer). `kcap_safe.py` ile ölç: ihlal yok olmalı.
**Altyazı (`kcap.py --stil s2`):** küçük beyaz Montserrat SemiBold 46, kutusuz, yumuşak gölge + ince koyu kenar, ≤4 kelime, tek satır. Yüz kuralı aynen (çenenin altında); tahta aralığında `--merkez` ile küçülen konuşanın göğsüne ortalanır (x ≈ konuşanın merkezi, `tahta.py` çıktısındaki ölçek/konumdan: sağa yaslı 0,6 ölçekte ≈ 760).

### 9f. Stüdyo 2 kontrol listesi (render'dan önce, planla birlikte gönder)
- [ ] Kesim denetimleri: `cut_audit.py` + `end_check.py` (rakam sonu kesilmesi) · dudak senkronu (`sync_check` mantığı: segment `--at` = offs.json zamanı).
- [ ] Diş + netlik (`teeth_video.py`) · renk: Semih'in renk kuralı (§0b "Ten") aynen.
- [ ] Hook (video modu) + tahta + kapanış aralıkları cümle sınırında; tahta toplamın ~%60-75'i.
- [ ] Her tahta için kare sayfası (`--still`) Semih'e gitti; öğeler TAHTA ALANI içinde, yazılar normal yazım, Türkçe karakterler doğru.
- [ ] Rakamlar kaynaklı; grafik verisi gerçek (örnekse "örnek" yazıyor); KAP/haber birebir + kaynak notu.
- [ ] Kişi fotoğrafı / logo / mem / B-roll yok; nesneler gerçek fotoğraf çıkartması (adaylar Semih'e gösterildi), kavramlar çizim.
- [ ] Kalem sesi her öğede var, seviye konuşmanın 18 dB altı (otomatik, §9d); final -14 LUFS, ≤ -1 dBTP.
- [ ] `tahta.py denetle` her tahta spec'inde 0 hata; uyarılar tek tek okundu.
- [ ] Altyazı `s2_altyazi.py` ile: tahta aralığında başın üstündeki bantta, video aralığında çenenin altında; yüze binmiyor.
- [ ] Çekimde Semih kadraja yakınsa: hesap/ayrı klip bölümünü ayrı tahta segmenti yap (`kisi.olcek` 0,64), altyazı için `s2_altyazi.py --video-y 1470` (sakal ucunun altı), koltuk görünüyorsa `kisi.koltuk_sil: true`. Örnek: `examples/destek_251226/`.
- [ ] Konuşan küçülür/büyürken altyazı alnına binmesin: `s2_altyazi.py --gizle <giriş−0,1>-<giriş+0,45> --gizle <çıkış−0,4>-<çıkış>`. Segment sınırlarında (±2 kare) çıplak base parlaması var mı bak.
- [ ] Kapak: ağzı kapalı, sakin bir kare; yüz yakınsa `export.py cover --y 0.695`. Başlıkta `|` elle satır kırar (`"En iyi sistem de|*art* *arda* *10* *kez*|kaybettirir"`): vurgulu ifade tek satırda kalsın, en fazla 3 satır (3:4 ızgarada kesilmesin, 1080x1440 orta kırpmayla kontrol et). Satır 104 px Montserrat Black ile 940 px'i geçmesin.
- [ ] `qa_final.py` + kare sayfasına bak.
- [ ] **Elde mikrofon varsa** maske delinir (tüyün çevresi beyaz konturlu boşluk olur): `KESIT_DOLDUR=0.77` ile `tahta.py` çalıştır (28.12.2026, `examples/hacim_281226/s2.sh`). Önbellekteki `.src.*` dosyalarını önce sil.
- [ ] **Açık renk kıyafet:** `kcap.mov`'a alfadan bulanık koyu gölge ekle (`gblur sigma=9`), beyaz altyazı bejde kayboluyor.
- [ ] **Elde tablet/telefon ekranı görünüyorsa** ön kamera çekimi aynalıdır, yazı ters okunur: `base_t.mp4` tamamı `hflip` ile çevrilir (kapak karesi de), sonra `tahta.py` çalışır (28.12.2026, `examples/takas_281226/`).
- [ ] **Hızlandırma yok** (21.12.2026, Stüdyo 1 ile aynı): teslim `edit/final.mp4`'ten, normal hızda.

**Durum (18.12.2026):** stüdyo kuruldu; motor referans görüntüyle içeride test edildi (kesit ~180 ms/kare, 12 sn tahta ~40 sn render, birleştirme -14,2 LUFS). Semih'in kendi çekimiyle ilk deneme henüz yapılmadı ("demoyu sonra test ederiz") — ilk gerçek kurguda ölçek/tahta alanı ve kalem sesi seviyesini Semih'e kareyle onaylat.
