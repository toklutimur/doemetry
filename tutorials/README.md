# Doemetry tutorial scenarios / Doemetry eğitim senaryoları

Türkçe önce, İngilizce sonra (ikisi de eksiksiz). / Turkish first, English second (both complete).

---

# Türkçe

Ekran kaydı videoları için 9 sıfırdan senaryo: soru, faktörler, tasarım, deneyleri yap, sonuçları gir, model, optimum,
doğrulama deneyi. Mevcut demolarla (`demos/`) çakışmazlar; her biri uygulamanın başka bir özelliğini gösterir.
Sesli (İngilizce) videolar depoda değil, [Releases](https://github.com/toklutimur/doemetry/releases/latest) sayfasındadır.

## `data.csv` sentetiktir

Her klasördeki `data.csv`, tasarımın üzerine **yapay** yanıtlar koyar: bilinen bir "gerçek model" artı gürültü
(`generate.py`, sabit tohum). Gerçek ölçüm değildir. Yalnızca (1) uygulamanın gerçek modeli geri bulduğunu kontrol etmek ve
(2) gerçek deneyin çekilemediği sahnelerde (ör. torna) kullanmak içindir. Videoda "sentetik veri" diye belirtin.
Gerçek deneyi çekerken kendi ölçümlerinizi deney tablosuna girin; sonuçlar `data.csv`'den farklı çıkar, bu beklenen durumdur.

## Klasör içeriği (üretilmiş veri, elle düzenlemeyin)

`tutorials/<nn>_<anahtar>/` altında: `design.json` (faktörler + tasarım isteği), `design.csv` (CLI'nin ürettiği tasarım),
`data.csv` (sentetik yanıtlar), `fit.json`, `optimize.json`. Dosyalardaki ad ve düzeyler İngilizcedir; GUI'de aşağıdaki
Türkçe etiketleri yazabilirsiniz. Değiştirmek için `generate.py`'yi düzenleyin ve `python tutorials/generate.py` çalıştırın
(`--check` yalnızca karşılaştırır); `tests/test_tutorials.py` her dosyayı yeniden üretip karşılaştırır.

CLI ile tekrar: `python -m doe design --config design.json --out design.csv`,
`python -m doe fit --config fit.json --data data.csv --out model.json`,
`python -m doe optimize --model model.json --config optimize.json --out result.json`.

Uygulamada: Analiz sayfasındaki **Modeli incelt** kutusu yeni bir projede işaretli gelir; `fit.json`'daki
`"refine": true` ile aynıdır ve aşağıdaki beklenen sonuçlar bu ayarla verilmiştir (kutuyu kaldırırsanız sayılar biraz
değişir). Kaydedilmiş bir projeyi yeniden açtığınızda model ve optimum kayıtlı veri ve ayarlarla otomatik olarak
yeniden hesaplanır.

## Önerilen sıra

| # | Klasör | Alan | Tasarım | Koşu | Öne çıkan özellik |
|---|---|---|---|---|---|
| 1 | `01_tablet` | Kimya | 2³ tam faktöriyel + 3 merkez | 11 | Temeller, kategorik faktör, etkileşim |
| 2 | `02_helicopter_screening` | Fizik | 2⁵⁻¹ kesirli faktöriyel | 16 | Eleme, kategorik faktörler |
| 3 | `03_helicopter_ccd` | Fizik | CCD (rotatable) + 4 merkez | 12 | Ardışık deney, eğrilik, yanıt yüzeyi |
| 4 | `04_catapult` | Mekanik | CCD yüz merkezli + 3 merkez | 17 | Hedef değer, Monte Carlo sağlamlık |
| 5 | `05_popcorn` | Mutfak | Box-Behnken + 3 merkez | 15 | Çok yanıtlı, çatışan hedefler |
| 6 | `06_cookies` | Mutfak | D-optimal, kısıtlı | 26 | 3 seviyeli kategorik, doğrusal kısıt |
| 7 | `07_cress` | Biyoloji | Plackett-Burman | 12 | 7 faktörü 12 koşuyla eleme |
| 8 | `08_turning` | Talaşlı imalat | Box-Behnken + 3 merkez | 15 | Türetilmiş yanıt (formül) |
| 9 | `09_cake` | Mutfak | CCD yüz merkezli + 3 merkez | 27 | Genel izleyici, açıklamalı video, etkileşim, iki hedef |

## 1. Efervesan tablet çözünme süresi (giriş videosu)

- **Soru:** Efervesan tablet en hızlı hangi koşulda çözünür?
- **Faktörler:** Su sıcaklığı `WaterTemp` 10-50 °C · Su hacmi `WaterVolume` 100-300 ml · Karıştırma `Stirring` {Yok, Var}.
- **Yanıt:** Çözünme süresi `DissolveTime` (s), son köpük kaybolana kadar kronometreyle.
- **Tasarım:** Tam faktöriyel 2³ + 3 merkez noktası = 11 koşu, rastgele sıra.
- **Çekim ipuçları:** Aynı marka/parti tablet. Sıcaklığı termometreyle gösterin. Merkez noktalar (30 °C, 200 ml)
  ölçüm tekrarlanabilirliğini gösterir; vurgulayın.
- **Uygulamada göster:** Faktör ekleme, kategorik faktör, rastgele sıra, deney tablosuna veri girişi, etki grafiği,
  etkileşim (sıcaklık × karıştırma).
- **Sentetik veride beklenen:** R² ≈ 0,996. Model `WaterTemp + WaterVolume + Stirring + WaterTemp×Stirring`. Optimum:
  50 °C, 300 ml, karıştırmalı, ≈ 42 s.

## 2. Kağıt helikopter: eleme

Box'ın klasik ders deneyi.
- **Soru:** Uçuş süresini en çok hangi tasarım özellikleri etkiler?
- **Faktörler:** Kanat boyu `WingLength` 6-10 cm · Gövde boyu `BodyLength` 6-10 cm · Gövde eni `BodyWidth` 3-5 cm ·
  Kağıt `Paper` {80 g, 120 g} · Ataş `Clip` {Yok, Var}.
- **Yanıt:** `FlightTime` (s): 2,5 m'den bırakılıp yere değene kadar; helikopter başına 3 atışın ortalaması.
- **Tasarım:** 2⁵⁻¹ kesirli faktöriyel (çözünürlük V) = 16 helikopter.
- **Çekim ipuçları:** Kapalı odada, cereyansız. Bırakan ve süre tutan hep aynı kişi. Şablonu çıktı alın.
- **Uygulamada göster:** Kesirli faktöriyel, çözünürlük ve takma etkiler, katsayı grafiği, önemsiz faktörü atma.
- **Önemli:** Modeli **doğrusal (ana etkiler)** seçin. 16 koşuya tam etkileşim modeli 16 bilinmeyen demektir (doymuş model).
- **Sentetik veride beklenen:** R² ≈ 0,976. Kanat boyu, gövde boyu, kağıt ve ataş kalır; gövde eni elenir.

## 3. Kağıt helikopter: yanıt yüzeyi (2. videonun devamı)

- **Faktörler:** `WingLength` 8-12 cm · `BodyLength` 4-8 cm (kağıt 80 g, ataşsız sabit).
- **Tasarım:** CCD, rotatable eksen noktaları + 4 merkez = 12 helikopter.
- **Sihirbazda:** 2 faktörde sihirbaz yüz merkezli **CCF**'yi önerir (eksenel noktalar faktör aralığının içinde kalır).
  Bu senaryo için **Alternatif** grubundan **CCC (dairesel)** tasarımı seçin ve **Merkez noktası:** 4 yapın (CCC eksen
  uzaklığı varsayılan olarak rotatable'dır; eksenel noktalar 8-12 / 4-8 aralığının biraz dışına çıkar).
- **Hikâye:** Eleme "kanat uzadıkça daha iyi" dedi; çok uzun kanat titreşip çöker. Eğriliği kare terimler yakalar.
- **Uygulamada göster:** Kontur/yanıt yüzeyi, eğrilik, optimum noktası, ardından optimumda **doğrulama uçuşu**.
- **Sentetik veride beklenen:** R² ≈ 0,989. Optimum ≈ kanat 11,2 cm, gövde 5,4 cm, ≈ 2,96 s.

## 4. Mancınık: tam hedefe atış

- **Soru:** Topu 250 cm'deki hedefe tutturmak ve atışları tekrarlanabilir yapmak.
- **Faktörler:** Çekme açısı `PullAngle` 100-160° · Lastik deliği `BandHole` 1-4 · Pim konumu `PinPosition` 1-4.
- **Yanıt:** Atış mesafesi `Distance` (cm), zemine serilmiş metreyle; topun iz bırakması için tebeşir tozu.
- **Tasarım:** CCD yüz merkezli (her faktör 3 seviye: delik/pim tam sayı ayarlanabilir) + 3 merkez = 17 atış.
- **Uygulamada göster:** "Hedef" türü istek fonksiyonu (235-250-265 cm); **Monte Carlo**: çekme açısını elle ±3° tutturmak
  hedef dışı kalma olasılığını nasıl değiştirir.
- **Sentetik veride beklenen:** R² ≈ 0,997. Optimum ≈ 137° / delik 2,7 / pim 2,4 → 250 cm.
- **Not:** Delik ve pim tam sayı: optimumda en yakın değeri seçin, o noktayı tahmin ettirip doğrulama atışı yapın.

## 5. Mikrodalga patlamış mısır

- **Soru:** Patlamayan tane en az, yanık da en az olsun.
- **Faktörler:** Süre `Time` 120-240 s · Güç `Power` %60-100 · Yağ `Oil` 0-15 ml.
- **Yanıtlar:** Patlayan % `PoppedPct` (patlamayan taneleri sayın/tartın) · Yanık puanı `BurntScore` 0-10 (fotoğraf skalası).
- **Tasarım:** Box-Behnken + 3 merkez = 15 parti (aynı marka, tartılmış 50 g mısır, kâğıt torba).
- **Uygulamada göster:** İki yanıt, çatışan hedefler: süre arttıkça patlayan artar ama yanık da artar. Desirability ile uzlaşma.
- **Sentetik veride beklenen:** R² ≈ 0,993 / 0,998. Optimum ≈ 177 s, %78 güç, 15 ml yağ → ≈ %87 patlayan, yanık ≈ 1,95.

## 6. Kurabiye: kategorik + kısıtlı tasarım (ileri seviye)

- **Faktörler:** Yağ `Fat` {Tereyağı `Butter`, Margarin `Margarine`, Hindistan cevizi yağı `CoconutOil`} · Şeker `Sugar` 80-160 g ·
  Fırın `OvenTemp` 160-200 °C · Pişirme `BakeTime` 8-14 dk.
- **Kısıt:** Hem çok sıcak hem çok uzun yanar: `0,1·OvenTemp + BakeTime ≤ 32` (200 °C'de en fazla 12 dk).
- **Yanıtlar:** Çap `Diameter` (cm, hedef 8) · Lezzet `Taste` (1-10, 3 kişilik kör tadım ortalaması).
- **Tasarım:** D-optimal, 26 koşu (kısıt klasik tasarımı dışlar). Her koşu 1 tepsi; 2 güne bölün.
- **Sihirbazda:** Amaç **Optimizasyon (RSM)**; `Fat` türünü **Nitel** yapıp 3 seviyeyi girin; **Deney bölgesine kısıt koy** ile
  `OvenTemp` 0,1, `BakeTime` 1, Sınır 32 yazın. Tasarım adımında **Merkez noktası:** 0 ve **D-Optimal deney:** 26 yapın
  (varsayılan **Otomatik** 18 + 3 = 21 koşu seçer).
- **Uygulamada göster:** 3 seviyeli kategorik faktör, kısıt tanımlama, D-optimal neden gerekli, seviye etkileri.
- **Neden 26:** Tam kuadratik model + 3 seviyeli kategorik 18 parametredir; 18 koşu doymuş olur.
- **Sentetik veride beklenen:** R² ≈ 0,964 / 0,980. Optimum: Tereyağı, ≈ 128 g şeker, ≈ 176 °C, ≈ 12,1 dk → çap 8,0, lezzet 8,0.

## 7. Tere çimlendirme

- **Soru:** 7 olası faktörden hangileri çimlenmeyi gerçekten etkiliyor?
- **Faktörler:** Günlük su `Water` 5-15 ml · Işık `Light` {Karanlık, Aydınlık} · Ortam `Temperature` {Oda, Sıcak} ·
  Zemin `Surface` {Pamuk, Peçete} · Ön ıslatma `Soak` 0-12 saat · Tohum sayısı `SeedCount` 20-60 · Örtü `Cover` {Açık, Kapalı}.
- **Yanıt:** 72. saatte çimlenme % `Germination`.
- **Tasarım:** Plackett-Burman 12 koşu (12 tabak, aynı anda).
- **Sihirbazda:** Amaç **Tarama**; tasarım adımında **Merkez noktası:** 0 ve **Plackett-Burman deney:** "12 deney" seçin,
  sonra **Alternatif** grubundan Plackett-Burman'ı seçin (sihirbaz 16 koşulu kesirli faktöriyeli önerir). **En küçük**
  boyut 8 koşudur: 7 faktör + sabit terim = 8 bilinmeyen, yani doymuş tasarım (artık serbestlik derecesi 0).
- **Uygulamada göster:** Eleme mantığı: 7 faktör için 12 koşu yeter. Time-lapse çekimi videoyu canlı yapar.
- **Sentetik veride beklenen:** Etkili 4 faktör (su, sıcaklık, ıslatma, örtü) bulunur, 3 etkisiz faktör elenir. R² ≈ 0,990.

## 8. Tornada yüzey pürüzlülüğü (endüstri)

Literatürde çok çalışılmış bir problem (Box-Behnken tornalama/frezeleme çalışmaları); hepsinde ilerleme baskın etkendir.
- **Faktörler:** Kesme hızı `CuttingSpeed` 100-300 m/dk · İlerleme `Feed` 0,05-0,25 mm/dev · Talaş derinliği `DepthOfCut` 0,5-1,5 mm.
- **Yanıtlar:** Ra `Ra` (µm) · Talaş kaldırma hızı `RemovalRate` = `[CuttingSpeed] * [Feed] * [DepthOfCut]`
  (formülle **türetilmiş yanıt**; `data.csv`'de sütunu yoktur, uygulama hesaplar).
- **Sihirbazda:** Formülü **Yanıtlar** adımında, faktörler henüz tanımlanmadan yazabilirsiniz; adlar Faktörler adımından
  çıkarken denetlenir.
- **Tasarım:** Box-Behnken + 3 merkez = 15.
- **Veri:** Tamamen sentetik, teorik Ra ≈ f²/(32·r) bağıntısından üretildi. Videoda mutlaka belirtin.
- **Uygulamada göster:** Türetilmiş yanıt, kalite ile verimlilik arasındaki çatışma.
- **Kamerada söyleyin:** `RemovalRate` yalnızca faktörlerden oluşan bir formüldür; bu yüzden optimizasyon onu uydurulmuş bir modelle
  tahmin etmez, optimumdaki değerini formülden birebir hesaplar (hız × ilerleme × derinlik). Monte Carlo'da da faktör dağılımları
  formülden geçirilir, artık hata eklenmez. (Box-Behnken'de x1·x2·x3 sütunu her koşuda sıfır olduğundan kuadratik bir uydurma
  bu optimumda (300; 0,0944; 1,5) ≈ 45,3 verirdi; formül 42,50 verir.) Ölçülen bir yanıta dayanan formüller regresyon modeliyle kalır.
- **Sentetik veride beklenen:** Ra R² ≈ 0,999. Optimum 300 m/dk, ≈ 0,094 mm/dev, 1,5 mm → Ra ≈ 0,75 µm, RemovalRate = 300 × 0,094 × 1,5 ≈ 42,5 (formülden).

## 9. Kek tarifi (genel izleyici, açıklamalı video)

- **Soru:** En iyi kek tarifi hangisi? Hem lezzetli olsun hem iyi kabarsın.
- **Faktörler:** Şeker `Sugar` 100-200 g · Tereyağı `Butter` 60-140 g · Fırın `OvenTemp` 160-200 °C · Pişirme `BakeTime` 25-45 dk.
- **Yanıtlar:** Lezzet `Taste` (1-10, tadım paneli puanı) · Yükseklik `Height` (cm, cetvelle).
- **Tasarım:** Yüz merkezli CCD (her faktör 3 seviye, ev fırınının aralığı dışına çıkmaz; bizim seçimimiz) + 3 merkez
  = 16 köşe + 8 eksenel + 3 = 27 kek; 15 parametreli kuadratik model.
- **Hikâye (tek seferde tek faktör tuzağı):** Şeker × fırın ve fırın × süre etkileşir. Tereyağı ve süre en lezzetli
  değerlerinde sabitken serin fırından (150 g, 160 °C) başlayan biri önce yalnızca şekeri değiştirir (200 g), sonra
  yalnızca sıcaklığı (180 °C) ve en lezzetli keke (≈ 125 g şeker, ≈ 192 °C) hiç ulaşmaz: lezzet ≈ 7,4 yerine 8,0.
- **İki hedef:** İkisi de en büyükle (`Taste` 5 → 10, `Height` 4 → 8 cm). Hedefler bölgede ulaşılamaz (bizim seçimimiz):
  istenebilirlik düzleşmez, en iyi tarif tek bir noktadır.
- **Video:** `python tutorials/record_footage.py --scenario 09_cake` önce 2B hareketli grafiklerle (`motion_graphics.py`)
  deney tasarımını sıfırdan anlatır, sonra uygulamayı boş projeden optimuma kadar kaydeder ve tarif kartıyla biter
  (İngilizce). Grafiklerdeki her sayı bu klasörün verisinden ve gerçek modelden gelir.
- **Sentetik veride beklenen:** R² ≈ 0,993 / 0,977. İki etkileşim ve dört kare terim kalır. Optimum ≈ 141 g şeker,
  93 g tereyağı, 188 °C, 35,7 dk → lezzet ≈ 7,7, yükseklik ≈ 6,1 cm.

## Videoları kaydetmek (`record_footage.py`)

- **Ses:** ses kimliği depoda tutulmaz: `--voice-id` verin ya da `ELEVENLABS_VOICE_ID` ortam değişkenini ayarlayın
  (ayrıca `ELEVENLABS_API_KEY`; ffmpeg kurulu olmalı). `--dry-run` bunların hiçbirini istemez.
- **Model ve hız:** varsayılan model `eleven_v4` (text-to-dialogue API, düz metin, stability 0,5, similarity 0,75);
  `--model eleven_multilingual_v2` eski text-to-speech API'sini kullanır. Her cümle ffmpeg `atempo` ile hızlandırılır
  (`--tempo`, varsayılan 1,12); hızlı dosya önbelleğe alınır, bütün zamanlama onun gerçek süresiyle yapılır.
- **Dil:** `--lang en` (varsayılan) `<nn>_<key>/footage.mp4` yazar; `--lang tr` uygulamayı Türkçe arayüzle, Türkçe
  anlatımla çalıştırır ve `<nn>_<key>/footage_tr.mp4` yazar.
- **Tek video:** `python tutorials/record_footage.py --join --lang tr` dokuz `footage_tr.mp4` dosyasını (klasör sırasıyla)
  `tutorials/tr_all.mp4` olarak birleştirir (`--lang en`: `en_all.mp4`); bir parça eksikse hata verir. Hepsi git'te yok sayılır.

## Kaynaklar

- Kağıt helikopter: Box, "Teaching engineers experimental design with a paper helicopter" ve ders uyarlamaları:
  https://www.ukm.my/kamal3/rro/note%20optimization%20Designing_a_Better_Paper_Helicopter.pdf,
  https://peer.asee.org/7154.pdf, https://ntrs.nasa.gov/citations/19960052156
- Mancınık, patlamış mısır, ders deneyleri: https://arxiv.org/pdf/1907.10684, https://ieeexplore.ieee.org/document/1408853,
  https://doaj.org/article/ac938d70eec14da3acc4ab295aaf9376, https://peer.asee.org/21662.pdf
- Tornalama Box-Behnken: https://dergipark.org.tr/en/download/article-file/2044656,
  https://dergipark.org.tr/en/download/article-file/1236028

---

# English

Nine from-scratch scenarios for screen-recorded videos: question, factors, design, run the experiments, enter the results,
fit, optimise, confirmation run. They do not overlap the bundled demos (`demos/`); each shows a different app feature.
The narrated (English) videos are not in the repository; they are on the [Releases](https://github.com/toklutimur/doemetry/releases/latest) page.

## `data.csv` is synthetic

The `data.csv` in each folder puts **artificial** responses on the design: a known "true model" plus noise
(`generate.py`, fixed seed). It is not a measurement. It exists only (1) to check that the app recovers the true model and
(2) for scenes where the real experiment is not filmed (e.g. turning). Say "synthetic data" in the video. When you film
the real experiment, enter your own measurements in the worksheet; they will differ from `data.csv`, as expected.

## Folder contents (generated data, never edit by hand)

`tutorials/<nn>_<key>/` holds `design.json` (factors + design request), `design.csv` (the design the CLI produced),
`data.csv` (synthetic responses), `fit.json`, `optimize.json`. Names and levels in the files are English; type the Turkish
labels above into the GUI if you film in Turkish. To change anything edit `generate.py` and run
`python tutorials/generate.py` (`--check` only compares); `tests/test_tutorials.py` regenerates every file and compares.

Reproduce by CLI: `python -m doe design --config design.json --out design.csv`,
`python -m doe fit --config fit.json --data data.csv --out model.json`,
`python -m doe optimize --model model.json --config optimize.json --out result.json`.

In the app: the **Thin the model** checkbox on the Analysis page is ticked in a new project; it is the same as
`"refine": true` in `fit.json`, and the expected results below are given with it (untick it and the numbers change
slightly). When you reopen a saved project, its model and optimum are recomputed automatically from the saved data
and settings.

## Suggested order

| # | Folder | Field | Design | Runs | Feature shown |
|---|---|---|---|---|---|
| 1 | `01_tablet` | Chemistry | 2^3 full factorial + 3 centre | 11 | Basics, categorical factor, interaction |
| 2 | `02_helicopter_screening` | Physics | 2^(5-1) fractional factorial | 16 | Screening, categorical factors |
| 3 | `03_helicopter_ccd` | Physics | CCD (rotatable) + 4 centre | 12 | Sequential experiment, curvature, response surface |
| 4 | `04_catapult` | Mechanics | Face-centred CCD + 3 centre | 17 | Target value, Monte Carlo robustness |
| 5 | `05_popcorn` | Kitchen | Box-Behnken + 3 centre | 15 | Multi-response, conflicting goals |
| 6 | `06_cookies` | Kitchen | D-optimal, constrained | 26 | 3-level categorical, linear constraint |
| 7 | `07_cress` | Biology | Plackett-Burman | 12 | 7 factors screened in 12 runs |
| 8 | `08_turning` | Machining | Box-Behnken + 3 centre | 15 | Derived response (formula) |
| 9 | `09_cake` | Kitchen | Face-centred CCD + 3 centre | 27 | General audience, explainer video, interaction, two goals |

## 1. Effervescent tablet dissolve time (intro video)

- **Question:** Under which conditions does an effervescent tablet dissolve fastest?
- **Factors:** Water temperature `WaterTemp` 10-50 C · water volume `WaterVolume` 100-300 ml · stirring `Stirring` {No, Yes}.
- **Response:** `DissolveTime` (s), stopwatch until the last fizz is gone.
- **Design:** 2^3 full factorial + 3 centre points = 11 runs, random order.
- **Filming tips:** Same brand and batch of tablets. Show the thermometer. The centre points (30 C, 200 ml) show measurement
  repeatability; stress it.
- **App features:** Adding factors, a categorical factor, random run order, entering data in the worksheet, effects plot,
  interaction (temperature x stirring).
- **Expected on the synthetic data:** R2 about 0.996. Model `WaterTemp + WaterVolume + Stirring + WaterTemp x Stirring`.
  Optimum: 50 C, 300 ml, stirred, about 42 s.

## 2. Paper helicopter: screening

Box's classic teaching experiment.
- **Question:** Which design features affect the flight time most?
- **Factors:** Wing length `WingLength` 6-10 cm · body length `BodyLength` 6-10 cm · body width `BodyWidth` 3-5 cm ·
  paper `Paper` {80 g, 120 g} · paper clip `Clip` {No, Yes}.
- **Response:** `FlightTime` (s): dropped from 2.5 m until it hits the floor; mean of 3 drops per helicopter.
- **Design:** 2^(5-1) fractional factorial (resolution V) = 16 helicopters.
- **Filming tips:** Closed room, no draught. The same person drops and times. Print the template.
- **App features:** Fractional factorial, resolution and aliasing, coefficient plot, dropping an inert factor.
- **Important:** Pick the **linear (main effects)** model. An interaction model on 16 runs has 16 unknowns (saturated).
- **Expected on the synthetic data:** R2 about 0.976. Wing length, body length, paper and clip stay; body width is dropped.

## 3. Paper helicopter: response surface (follow-up to video 2)

- **Factors:** `WingLength` 8-12 cm · `BodyLength` 4-8 cm (paper 80 g, no clip, fixed).
- **Design:** CCD, rotatable axial points + 4 centre points = 12 helicopters.
- **In the wizard:** With 2 factors the wizard recommends the face-centred **CCF** (its axial points stay inside the factor
  ranges). For this scenario pick **CCC (circumscribed)** from the **Alternative** group and set **Centre points:** to 4 (the
  CCC axial distance is rotatable by default; the axial points go slightly outside 8-12 / 4-8).
- **Story:** Screening said "longer wings are better"; wings that are too long flutter and collapse. Square terms capture the curvature.
- **App features:** Contour / response surface plot, curvature, the optimum, then a **confirmation flight** at the optimum.
- **Expected on the synthetic data:** R2 about 0.989. Optimum about wing 11.2 cm, body 5.4 cm, about 2.96 s.

## 4. Catapult: hit the target

- **Question:** Land the ball on a 250 cm target and make the shots repeatable.
- **Factors:** Pull-back angle `PullAngle` 100-160 deg · band hole `BandHole` 1-4 · pin position `PinPosition` 1-4.
- **Response:** Distance `Distance` (cm), tape measure on the floor; chalk dust marks the landing.
- **Design:** Face-centred CCD (3 levels per factor, so hole and pin stay integers) + 3 centre points = 17 shots.
- **App features:** A "target" goal (235-250-265 cm); **Monte Carlo**: how setting the angle by hand to within +-3 deg changes
  the probability of missing the target.
- **Expected on the synthetic data:** R2 about 0.997. Optimum about 137 deg / hole 2.7 / pin 2.4 -> 250 cm.
- **Note:** Hole and pin are integers: round at the optimum, let the app predict that point, then fire a confirmation shot.

## 5. Microwave popcorn

- **Question:** Fewest unpopped kernels and the least burning.
- **Factors:** Time `Time` 120-240 s · power `Power` 60-100 % · oil `Oil` 0-15 ml.
- **Responses:** Popped percentage `PoppedPct` (count/weigh the unpopped kernels) · burnt score `BurntScore` 0-10 (photo scale).
- **Design:** Box-Behnken + 3 centre points = 15 batches (same brand, 50 g weighed corn, paper bag).
- **App features:** Two responses with conflicting goals: more time pops more kernels but burns more. A compromise via desirability.
- **Expected on the synthetic data:** R2 about 0.993 / 0.998. Optimum about 177 s, 78 % power, 15 ml oil ->
  about 87 % popped, burnt score about 1.95.

## 6. Cookies: categorical + constrained design (advanced)

- **Factors:** Fat `Fat` {butter `Butter`, margarine `Margarine`, coconut oil `CoconutOil`} · sugar `Sugar` 80-160 g ·
  oven `OvenTemp` 160-200 C · bake time `BakeTime` 8-14 min.
- **Constraint:** Too hot and too long burns: `0.1*OvenTemp + BakeTime <= 32` (at most 12 min at 200 C).
- **Responses:** Diameter `Diameter` (cm, target 8) · taste `Taste` (1-10, mean of a 3-person blind tasting).
- **Design:** D-optimal, 26 runs (the constraint rules out classic designs). One tray per run; split over 2 days.
- **In the wizard:** Objective **Optimisation (RSM)**; set the kind of `Fat` to **Qualitative** and enter its 3 levels; tick
  **Add a constraint to the experimental region** and enter `OvenTemp` 0.1, `BakeTime` 1, bound 32. In the design step set
  **Centre points:** to 0 and **D-Optimal runs:** to 26 (the default **Automatic** picks 18 + 3 = 21 runs).
- **App features:** A 3-level categorical factor, defining a constraint, why D-optimal is needed, level effects.
- **Why 26:** A full quadratic model with a 3-level categorical factor has 18 parameters; 18 runs would be saturated.
- **Expected on the synthetic data:** R2 about 0.964 / 0.980. Optimum: butter, about 128 g sugar, about 176 C, about 12.1 min
  -> diameter 8.0, taste 8.0.

## 7. Cress germination

- **Question:** Which of 7 candidate factors really affect germination?
- **Factors:** Water per day `Water` 5-15 ml · light `Light` {Dark, Bright} · environment `Temperature` {Room, Warm} ·
  surface `Surface` {Cotton, Napkin} · pre-soak `Soak` 0-12 h · seed count `SeedCount` 20-60 · cover `Cover` {Open, Closed}.
- **Response:** Germination % at 72 h `Germination`.
- **Design:** Plackett-Burman, 12 runs (12 dishes at the same time).
- **In the wizard:** Objective **Screening**; in the design step set **Centre points:** to 0 and **Plackett-Burman runs:** to
  "12 runs", then pick Plackett-Burman from the **Alternative** group (the wizard recommends the 16-run fractional
  factorial). The **Minimum** size is 8 runs: 7 factors + the constant = 8 unknowns, a saturated design (0 residual DF).
- **App features:** Screening logic: 12 runs are enough for 7 factors. Time-lapse footage makes the video lively.
- **Expected on the synthetic data:** The 4 active factors (water, temperature, soak, cover) are found and the 3 inert ones
  dropped. R2 about 0.990.

## 8. Surface roughness in turning (industry)

A much studied problem (Box-Behnken turning/milling studies); the feed rate dominates in all of them.
- **Factors:** Cutting speed `CuttingSpeed` 100-300 m/min · feed `Feed` 0.05-0.25 mm/rev · depth of cut `DepthOfCut` 0.5-1.5 mm.
- **Responses:** Ra `Ra` (um) · metal removal rate `RemovalRate` = `[CuttingSpeed] * [Feed] * [DepthOfCut]`
  (a **derived response** from a formula; `data.csv` has no column for it, the app computes it).
- **In the wizard:** You can type the formula in the **Responses** step before the factors exist; the names are checked when
  you leave the Factors step.
- **Design:** Box-Behnken + 3 centre points = 15.
- **Data:** Entirely synthetic, generated from the theoretical Ra about f^2/(32 r). Always say so in the video.
- **App features:** The derived response, the conflict between quality and productivity.
- **Say on camera:** `RemovalRate` is a formula of factors only, so the optimiser does not predict it with a fitted model: it
  evaluates the formula exactly at the optimum (speed x feed x depth). Monte Carlo likewise pushes the factor distributions
  through the formula and adds no residual error. (In a Box-Behnken design the coded x1*x2*x3 column is zero at every run,
  so a quadratic fit would have given about 45.3 at this optimum (300; 0.0944; 1.5); the formula gives 42.50.) A formula that uses a measured
  response keeps its regression model.
- **Expected on the synthetic data:** Ra R2 about 0.999. Optimum 300 m/min, about 0.094 mm/rev, 1.5 mm -> Ra about 0.75 um, RemovalRate = 300 x 0.094 x 1.5 = about 42.5 (from the formula).

## 9. Cake recipe (general audience, explainer video)

- **Question:** What is the best cake recipe? It should taste good and rise well.
- **Factors:** Sugar `Sugar` 100-200 g · butter `Butter` 60-140 g · oven `OvenTemp` 160-200 C · bake time `BakeTime` 25-45 min.
- **Responses:** Taste `Taste` (1-10, tasting panel score) · height `Height` (cm, with a ruler).
- **Design:** Face-centred CCD (3 levels per factor, never outside a home oven's range; our choice) + 3 centre points
  = 16 corners + 8 axial + 3 = 27 cakes for a 15-parameter quadratic model.
- **Story (the one-factor-at-a-time trap):** Sugar x oven and oven x time interact. With butter and time held at their
  tastiest values, someone who starts from a cool oven (150 g, 160 C) changes only the sugar (to 200 g), then only
  the temperature (to 180 C), and never reaches the tastiest cake (about 125 g sugar, about 192 C): taste about 7.4 instead of 8.0.
- **Two goals:** Both maximize (`Taste` 5 -> 10, `Height` 4 -> 8 cm). The targets are out of reach in the region (our
  choice): the desirability never plateaus, so the best recipe is one point.
- **Video:** `python tutorials/record_footage.py --scenario 09_cake` first explains design of experiments from scratch
  with 2D motion graphics (`motion_graphics.py`), then records the app from a blank project to the optimum and ends on
  a recipe card (English). Every number in the graphics comes from this folder's data and the planted model.
- **Expected on the synthetic data:** R2 about 0.993 / 0.977. Both interactions and the four square terms stay. Optimum
  about 141 g sugar, 93 g butter, 188 C, 35.7 min -> taste about 7.7, height about 6.1 cm.

## Recording the videos (`record_footage.py`)

- **Voice:** the voice id is never stored in the repo: pass `--voice-id` or set `ELEVENLABS_VOICE_ID` (plus
  `ELEVENLABS_API_KEY`; ffmpeg must be installed). `--dry-run` needs none of them.
- **Model and speed:** default model `eleven_v4` (text-to-dialogue API, plain text, stability 0.5, similarity 0.75);
  `--model eleven_multilingual_v2` uses the older text-to-speech API. Every sentence is sped up with ffmpeg
  `atempo` (`--tempo`, default 1.12) and the sped-up file is cached, so all timing uses its real length.
- **Language:** `--lang en` (default) writes `<nn>_<key>/footage.mp4`; `--lang tr` runs the app in Turkish with the
  Turkish narration and writes `<nn>_<key>/footage_tr.mp4`.
- **One video:** `python tutorials/record_footage.py --join --lang tr` joins the nine `footage_tr.mp4` (folder order)
  into `tutorials/tr_all.mp4` (`--lang en`: `en_all.mp4`); it fails if a segment is missing. All of these are git-ignored.

## Sources

- Paper helicopter: Box, "Teaching engineers experimental design with a paper helicopter" and course adaptations:
  https://www.ukm.my/kamal3/rro/note%20optimization%20Designing_a_Better_Paper_Helicopter.pdf,
  https://peer.asee.org/7154.pdf, https://ntrs.nasa.gov/citations/19960052156
- Catapult, popcorn, teaching experiments: https://arxiv.org/pdf/1907.10684, https://ieeexplore.ieee.org/document/1408853,
  https://doaj.org/article/ac938d70eec14da3acc4ab295aaf9376, https://peer.asee.org/21662.pdf
- Turning Box-Behnken: https://dergipark.org.tr/en/download/article-file/2044656,
  https://dergipark.org.tr/en/download/article-file/1236028
