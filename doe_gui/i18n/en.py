# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Fırat Tekmanlı
"""English catalogue: Turkish source text -> English."""

STRINGS = {
    'Bana bir kahve ısmarla':
        'Buy me a coffee',
    'Kapat':
        'Close',
    '{0} hakkında':
        'About {0}',
    'Yükleniyor...':
        'Loading...',
    'Proje açılamadı':
        'Could not open the project',
    'Sürüm {__version__}':
        'Version {__version__}',
    '{APP_NAME} - beklenmeyen hata':
        '{APP_NAME} - unexpected error',
    '\n\nAyrıntılar günlük dosyasına yazıldı:\n{0}':
        '\n\nDetails were written to the log file:\n{0}',
    'Normal yüzdelik (z)':
        'Normal percentile (z)',
    'Uyum özeti (Summary of fit)':
        'Summary of fit',
    'Ölçekli katsayı':
        'Scaled coefficient',
    'Katsayılar: {} (%95 GA)':
        'Coefficients: {} (95% CI)',
    'Tahmin edilen':
        'Predicted',
    'Gözlenen':
        'Observed',
    'Standartlaştırılmış artık':
        'Standardised residual',
    'Artıkların normal olasılık grafiği: {}':
        'Normal probability plot of the residuals: {}',
    'Hiçbir hedef karşılanmıyor':
        'No goal is met',
    'Arzu edilirlik: {}':
        'Desirability: {}',
    'Arzu edilirlik (d)':
        'Desirability (d)',
    'Tasarım uzayı (kodlanmış)':
        'Design space (coded)',
    'Pareto: {}':
        'Pareto: {}',
    'Henüz veri yok':
        'No data yet',
    'Model geçerliliği':
        'Model validity',
    'Tekrarlanabilirlik':
        'Reproducibility',
    'Modelde yalnızca sabit terim var':
        'The model has only the constant term',
    'Yanıt sabit: artıklar yalnızca yuvarlama gürültüsü, grafik çizilmedi':
        'Response is constant: the residuals are only rounding noise, no chart drawn',
    'Gözlenen - tahmin: {}':
        'Observed vs predicted: {}',
    'Tüm hedefler karşılanıyor ({n_goals} / {n_goals}): sweet spot':
        'All goals are met ({n_goals} / {n_goals}): sweet spot',
    'Optimum':
        'Optimum',
    'Bazı hedefler karşılanıyor ({0} / {n_goals})':
        'Some goals are met ({0} / {n_goals})',
    'geçersiz bir terim var':
        'an invalid term',
    'Örnek: Kimyasal reaksiyon (3 faktör)':
        'Example: chemical reaction (3 factors)',
    'Sıcaklık, süre ve katalizör miktarının verim (Yield) ve safsızlık (Impurity) üzerindeki etkisi. Yanıtlar examples/make_responses.py ile simüle edilmiştir.':
        'Effect of temperature, time and catalyst amount on yield (Yield) and impurity (Impurity). The responses were simulated with examples/make_responses.py.',
    "'-1' (sabit terim yok) ile sabit terim birlikte seçilmiş":
        "'-1' (no constant term) was selected together with the constant term",
    'alt sınırı':
        'lower limit',
    'üst sınırı':
        'upper limit',
    'sabit değeri':
        'fixed value',
    'Çalışma tablosu boş: önce Yeni tasarım sihirbazıyla bir tasarım oluşturun veya bir tablo içe aktarın.':
        'The worksheet is empty: first create a design with the New design wizard or import a table.',
    "Tüm deneyler 'Hariç' işaretli: en az bir deneyi 'Dahil' yapın.":
        "All runs are marked 'Exclude': mark at least one run 'Include'.",
    "'{resp}' yanıtının modeli geçersiz: {reason}. Analiz sayfasında 'Modeli düzenle' ile terimleri yeniden seçin.":
        "The model of response '{resp}' is invalid: {reason}. Select its terms again with 'Edit model' in the Analysis page.",
    'Uydurulacak veri yok: en az bir yanıt sütununa en az 2 sayısal değer girin.':
        'Nothing to fit: enter at least 2 numeric values in at least one response column.',
    'Sabit':
        'Fixed',
    ' Sütunu boş kaldı; formülü Yanıtlar sayfasında düzeltin.':
        ' The column stayed empty; fix the formula in the Responses page.',
    'En az bir yanıt için bir hedef (maksimize / minimize / hedef) seçin.':
        'Select a goal (maximise / minimise / target) for at least one response.',
    'Optimizasyon sınırları: bir faktörün alt sınırı üst sınırından büyük.':
        'Optimisation limits: the lower limit of a factor is greater than its upper limit.',
    'Kontur grafiği için iki farklı faktör seçin.':
        'Select two different factors for the contour plot.',
    'Kontur grafiği yalnızca sürekli faktörlerle çizilebilir.':
        'The contour plot can only be drawn with continuous factors.',
    'Sweet spot grafiği için iki farklı faktör seçin.':
        'Select two different factors for the sweet spot plot.',
    'Sweet spot grafiği yalnızca sürekli faktörlerle çizilebilir.':
        'The sweet spot plot can only be drawn with continuous factors.',
    'Kısıtlar kullanılamıyor:\n':
        'Constraints cannot be used:\n',
    'sınırda':
        'at the limit',
    'Seçilen model ({model}, {terms} terim) bu tasarımla tahmin edilemez: tasarımda yalnızca {pts} farklı nokta var veya bazı terimler birbirinden ayırt edilemiyor (örneğin 2 seviyeli bir tasarımda kare terimleri). Daha basit bir model seçin ya da CCD/Box-Behnken gibi 3 seviyeli bir tasarım kullanın.':
        'The selected model ({model}, {terms} terms) cannot be estimated with this design: the design has only {pts} distinct points or some terms cannot be told apart (for example squared terms in a 2-level design). Choose a simpler model or use a 3-level design such as CCD/Box-Behnken.',
    '{k} faktör var: önce önemli faktörleri ayıklamak için Plackett-Burman tarama tasarımı (doğrusal model) önerilir.':
        'There are {k} factors: first a Plackett-Burman screening design (linear model) is recommended to weed out the important factors.',
    'Örnek yanıtlar üretilemedi.':
        'The example responses could not be generated.',
    'içinde':
        'inside',
    'dışında':
        'outside',
    ' ve {0} hücre daha':
        ' and {0} more cells',
    '{name}: {0} hücre sayı değil ve modele katılmadı ({listed}{more}). Ölçülen değeri sayı olarak yazın; notları Notlar sayfasına taşıyın.':
        '{name}: {0} cells are not numbers and did not take part in the model ({listed}{more}). Enter the measured value as a number; move notes to the Notes page.',
    'Kategorik faktör var: ':
        'There are categorical factors: ',
    '{k} sürekli faktör için merkezi kompozit tasarım (CCF, kuadratik model, 3 merkez noktası) önerilir: optimum aramak için standart seçimdir.':
        'For {k} continuous factors a central composite design (CCF, quadratic model, 3 centre points) is recommended: it is the standard choice for finding an optimum.',
    'Örnek simülasyon betiği bulunamadı: {script}':
        'Example simulation script not found: {script}',
    'satır {i}: {0!r}':
        'row {i}: {0!r}',
    '{name}: model {terms} terim içeriyor, ancak veriler yalnızca {0} tanesini ayırt edebiliyor ({pts} farklı deney noktası). Katsayılar, Q2 ve optimizasyon güvenilmez: daha basit bir model seçin (ör. 2 seviyeli tasarımda kuadratik yerine etkileşimli) veya tasarımı yanıt yüzeyi tasarımıyla (CCD) genişletin.':
        '{name}: the model has {terms} terms, but the data can tell only {0} of them apart ({pts} distinct run points). Coefficients, Q2 and the optimisation are unreliable: choose a simpler model (e.g. interaction instead of quadratic in a 2-level design) or extend the design with a response surface design (CCD).',
    'D-optimal tasarım, kuadratik model, {runs} deney + 3 merkez noktası önerilir.':
        'A D-optimal design with a quadratic model, {runs} runs + 3 centre points, is recommended.',
    "'{name}' yanıtı için model yok: önce bu yanıta veri girip modeli uydurun.":
        "There is no model for response '{name}': enter data for it and fit the model first.",
    "Optimizasyon: '{name}' faktörünün {0} sayı değil ({v!r}).":
        "Optimisation: the {0} of factor '{name}' is not a number ({v!r}).",
    'Örnek dosyası bulunamadı: {path}':
        'Example file not found: {path}',
    "'{0}' teriminde artık olmayan bir faktör var ('{1}'; faktör silinmiş veya adı değiştirilmiş olabilir)":
        "Term '{0}' contains a factor that no longer exists ('{1}'; the factor may have been deleted or renamed)",
    "'{0}' terimi geçersiz (nitel bir faktörün karesi veya kübikten yüksek bir terim)":
        "Term '{0}' is invalid (the square of a qualitative factor, or a term above cubic)",
    '{name}: artık serbestlik derecesi yok (deney sayısı = terim sayısı); Q2, ANOVA ve güven aralıkları hesaplanamaz. Daha fazla deney veya daha basit bir model gerekir.':
        '{name}: no residual degrees of freedom (runs = terms); Q2, ANOVA and confidence intervals cannot be calculated. More runs or a simpler model are needed.',
    '{k} faktör için: ':
        'For {k} factors: ',
    "Optimizasyon: '{name}' için sabit değer şu seviyelerden biri olmalı: {0} ({fx!r}).":
        "Optimisation: the fixed value for '{name}' must be one of these levels: {0} ({fx!r}).",
    "'{name}' için değer şu seviyelerden biri olmalı: {0} ({v!r}).":
        "The value for '{name}' must be one of these levels: {0} ({v!r}).",
    "'{name}' için girilen değer sayı değil ({v!r}).":
        "The value entered for '{name}' is not a number ({v!r}).",
    "Çalışma tablosu satır {i}: '{0}' faktörünün değeri ({1}) seviyelerinden biri değil: {2}.":
        "Worksheet row {i}: the value of factor '{0}' ({1}) is not one of its levels: {2}.",
    'boş':
        'empty',
    "Çalışma tablosu satır {i}: '{0}' faktörünün değeri eksik veya sayı değil.":
        "Worksheet row {i}: the value of factor '{0}' is missing or not a number.",
    '{name}: Q2 tanımsız. Birini dışarıda bırakma (LOO) çapraz doğrulamasında kaldıracı 1 olan bir deney var: o deney bir model terimini tek başına belirliyor, dışarıda bırakılınca kalan deneylerden tahmin edilemiyor, bu yüzden Q2 hesaplanamaz. R2 ve katsayılar geçerli. Q2 için o bölgeye deney ekleyin veya daha basit bir model seçin.':
        '{name}: Q2 is undefined. In the leave-one-out (LOO) cross-validation there is a run with leverage 1: that run alone determines a model term and cannot be predicted from the remaining runs once left out, so Q2 cannot be calculated. R2 and the coefficients are valid. Add runs in that region for Q2, or choose a simpler model.',
    "Monte Carlo: '{n}' dağılımı için parametre negatif olmayan bir sayı olmalı ({0!r}).":
        "Monte Carlo: the parameter for the distribution of '{n}' must be a non-negative number ({0!r}).",
    'Ekle...':
        'Add...',
    'Nicel':
        'Quantitative',
    'Nitel':
        'Qualitative',
    'Gerekli':
        'Required',
    'Kritik':
        'Critical',
    'Yok':
        'None',
    'Maksimize':
        'Maximise',
    'Minimize':
        'Minimise',
    'Hedef':
        'Target',
    '<p><b>Ad</b>: faktörün adı (ör. Sıcaklık). Grafiklerde ve raporda bu ad görünür.</p>':
        '<p><b>Name</b>: the name of the factor (e.g. Temperature). This name appears in charts and in the report.</p>',
    '<p><b>Kısaltma</b>: kısa ad (ör. Temp). Boş bırakılırsa adın ilk harfleri kullanılır.</p>':
        '<p><b>Abbreviation</b>: a short name (e.g. Temp). If left empty, the first letters of the name are used.</p>',
    '<p><b>Birim</b>: ör. °C, dk, g. İsteğe bağlı ama raporu okunur kılar.</p>':
        '<p><b>Unit</b>: e.g. °C, min, g. Optional, but it makes the report readable.</p>',
    '<p><b>Tür</b>: <b>Nicel</b> faktör sayısal bir aralıkta ayarlanır (sıcaklık, süre). <b>Nitel</b> faktörün iki veya daha fazla adlandırılmış seviyesi vardır (tedarikçi A / B / C).</p>':
        '<p><b>Type</b>: a <b>quantitative</b> factor is set in a numeric range (temperature, time). A <b>qualitative</b> factor has two or more named levels (supplier A / B / C).</p>',
    '<p><b>Ayarlar</b>: nicel faktörde alt ve üst değer, ör. <b>40 – 60</b> veya <b>2,5 - 4</b>; nitel faktörde seviyeler virgülle ayrılarak, ör. <b>A, B</b> veya <b>Su, Etanol, Aseton</b>.</p>':
        '<p><b>Settings</b>: for a quantitative factor the low and high value, e.g. <b>40 – 60</b> or <b>2.5 - 4</b>; for a qualitative factor the levels separated by commas, e.g. <b>A, B</b> or <b>Water, Ethanol, Acetone</b>.</p>',
    '<p><b>Ad</b>: ölçtüğünüz sonucun adı (ör. Verim).</p>':
        '<p><b>Name</b>: the name of the result you measure (e.g. Yield).</p>',
    '<p><b>Kısaltma</b>: kısa ad (ör. Ni%).</p>':
        '<p><b>Abbreviation</b>: a short name (e.g. Ni%).</p>',
    '<p><b>Birim</b>: ör. %, mg/L. İsteğe bağlı.</p>':
        '<p><b>Unit</b>: e.g. %, mg/L. Optional.</p>',
    '<p><b>Koşul</b>: <b>Kritik</b> yanıt sınırların dışına çıkarsa optimum kabul edilmez.</p>':
        '<p><b>Condition</b>: if a <b>Critical</b> response falls outside its limits, the optimum is not accepted.</p>',
    '<p><b>Amaç</b>: optimizasyonda yanıtla ne yapılacağı (maksimize, minimize, hedef değer).</p>':
        '<p><b>Goal</b>: what to do with the response in the optimisation (maximise, minimise, target value).</p>',
    '<p><b>Min</b>: kabul edilebilir en düşük değer.</p>':
        '<p><b>Min</b>: the lowest acceptable value.</p>',
    '<p><b>Hedef</b>: ulaşmak istediğiniz değer.</p>':
        '<p><b>Target</b>: the value you want to reach.</p>',
    '<p><b>Maks</b>: kabul edilebilir en yüksek değer.</p>':
        '<p><b>Max</b>: the highest acceptable value.</p>',
    'tablo düzenleme':
        'table edit',
    'Öğe':
        'Item',
    'Tablo güncellendi':
        'Table updated',
    'öğe':
        'item',
    'Faktörler':
        'Factors',
    'faktör düzenleme':
        'factor edit',
    'Faktör':
        'Factor',
    'Faktör değişikliği':
        'Factor change',
    'faktör':
        'factor',
    'Yanıtlar':
        'Responses',
    'yanıt düzenleme':
        'response edit',
    'Yanıt':
        'Response',
    'yanıt':
        'response',
    'kısıt düzenleme':
        'constraint edit',
    'Ad':
        'Name',
    'Kısaltma':
        'Abbreviation',
    'Birim':
        'Unit',
    'Tür':
        'Type',
    'Ayarlar':
        'Settings',
    'Koşul':
        'Condition',
    'Amaç':
        'Goal',
    'Min':
        'Min',
    'Maks':
        'Max',
    'Formül':
        'Formula',
    'Yeni...':
        'New...',
    'Düzenle...':
        'Edit...',
    'Sil':
        'Delete',
    'Yeni bir satır eklemek için buraya adı yazın.':
        'Type the name here to add a new row.',
    'Seçili satırları siler.':
        'Deletes the selected rows.',
    'Seçili hücreyi düzenler (çift tıklamakla aynı).':
        'Edit the selected cell (same as double-clicking).',
    'Her satır bir kısıt: katsayı × faktör toplamı ≤ (veya ≥) sınır, gerçek birimlerle. Boş katsayı sıfırdır.':
        'Each row is one constraint: sum of coefficient × factor ≤ (or ≥) limit, in real units. An empty coefficient is zero.',
    'Kısıt ekle':
        'Add constraint',
    'Kısıtı sil':
        'Delete constraint',
    'Yeni bir doğrusal kısıt satırı ekler.':
        'Adds a new linear constraint row.',
    'Seçili kısıtları siler.':
        'Deletes the selected constraints.',
    'Silmek için önce tabloda bir satır seçin.':
        'Select a row in the table first to delete it.',
    'Düzenlemek için önce tabloda bir hücre seçin.':
        'Select a cell in the table first to edit it.',
    'Geçersiz değer':
        'Invalid value',
    'Ad kullanılamaz':
        'Name not available',
    'Formül kullanılamaz':
        'Formula not available',
    'Silmek için önce tabloda bir kısıt seçin.':
        'Select a constraint in the table first to delete it.',
    "Ayarları '40 – 60' biçiminde yazın (alt – üst); girilen: '{text}'.":
        "Write the settings as '40 – 60' (low – high); entered: '{text}'.",
    "Alt ve üst değeri yazın (ör. 40 – 60); girilen: '{text}'.":
        "Enter the low and high value (e.g. 40 – 60); entered: '{text}'.",
    "'{name}' ayrılmış bir sütun adı; başka bir ad seçin.":
        "'{name}' is a reserved column name; choose another name.",
    "'{name}' adı bir {other_kind} için kullanılıyor. Faktör ve yanıt adları birbirinden farklı olmalı; başka bir ad seçin.":
        "The name '{name}' is already used for a {other_kind}. Factor and response names must differ; choose another name.",
    "'{name}' adı başka bir {kind} için kullanılıyor; başka bir ad seçin.":
        "The name '{name}' is already used for another {kind}; choose another name.",
    "'{name}' adı, '{twin}' {twin_kind} adından yalnızca büyük/küçük harf veya Türkçe harflerle ayrılıyor; bu ikisi aynı ad sayılır. Başka bir ad seçin.":
        "The name '{name}' differs from the {twin_kind} name '{twin}' only in letter case or Turkish letters; the two count as the same name. Choose another name.",
    "'{name}' formülü kullanılamaz: {0}. Eski formül ({1}) geri yazıldı.":
        "The formula of '{name}' cannot be used: {0}. The old formula ({1}) was restored.",
    'yok':
        'none',
    'İşaret':
        'Sign',
    'Sınır':
        'Limit',
    'Kısıt':
        'Constraint',
    'Kısıtlar: {0}':
        'Constraints: {0}',
    'Kısıt için önce en az bir nicel faktör tanımlayın.':
        'Define at least one quantitative factor before adding a constraint.',
    "Nitel faktörün en az iki seviyesini virgülle ayırarak yazın (ör. A, B, C); girilen: '{text}'.":
        "Write at least two levels of the qualitative factor separated by commas (e.g. A, B, C); entered: '{text}'.",
    'Nitel faktör en çok {MAX_LEVELS} seviye alabilir; girilen: {0}.':
        'A qualitative factor can have at most {MAX_LEVELS} levels; entered: {0}.',
    "Nitel faktörün seviyeleri birbirinden farklı olmalı; girilen: '{text}'.":
        "The levels of a qualitative factor must differ from each other; entered: '{text}'.",
    "Ayarlar sayı olmalı (ör. 2,5 – 4); girilen: '{text}'.":
        "The settings must be numbers (e.g. 2.5 – 4); entered: '{text}'.",
    "{0} adı boş bırakılamaz; eski ad ('{before}') geri yazıldı. Silmek için satırı seçip 'Sil' düğmesini kullanın.":
        "The {0} name cannot be left empty; the old name ('{before}') was restored. To delete, select the row and use the 'Delete' button.",
    "'{resp}' modelinden nitel faktörün kare (üs) terimleri çıkarıldı: {0}. Nitel bir faktörün karesi tahmin edilemez.":
        "The squared (power) terms of qualitative factors were removed from the model of '{resp}': {0}. The square of a qualitative factor cannot be estimated.",
    "'{name}' formülü silinmiş bir adı kullanıyordu ({0}); bu ad artık yeni bir faktöre veya yanıta ait ve formül onun değerlerini kullanıyor. İstemediyseniz formülü Yanıtlar sayfasında düzeltin.":
        "The formula of '{name}' used a deleted name ({0}); that name now belongs to a new factor or response and the formula uses its values. If you do not want that, fix the formula in the Responses page.",
    "'{name}' faktörünün seviyeleri yeniden adlandırıldı ({pairs}); çalışma tablosunda {n} hücre yeni adı aldı. Geri almak için Düzen → Geri al.":
        "The levels of factor '{name}' were renamed ({pairs}); {n} cells in the worksheet took the new name. To undo: Edit → Undo.",
    'En çok {MAX_CONSTRAINTS} kısıt girilebilir.':
        'At most {MAX_CONSTRAINTS} constraints can be entered.',
    "'{name}': çalışma tablosundaki şu değerler hiçbir seviyeye uymuyor: {0}. Bu hücreleri seviyelerden biriyle düzeltin.":
        "'{name}': these worksheet values match no level: {0}. Correct those cells with one of the levels.",
    "{0}: '{text}' bir sayı değil.":
        "{0}: '{text}' is not a number.",
    "'{0}' bir sayı değil.":
        "'{0}' is not a number.",
    "'{name}': çalışma tablosundaki şu değerler sayı değil: {0}. Bu hücrelere sayı girin.":
        "'{name}': these worksheet values are not numbers: {0}. Enter numbers in those cells.",
    '{APP_NAME} projesi (*{FILE_SUFFIX});;Tüm dosyalar (*)':
        '{APP_NAME} project (*{FILE_SUFFIX});;All files (*)',
    'İptal':
        'Cancel',
    '&Yeni tasarım (sihirbaz)...':
        '&New design (wizard)...',
    '&Aç...':
        '&Open...',
    '&Kaydet':
        '&Save',
    'Örnek projeyi aç':
        'Open the example project',
    'Son kullanılanlar':
        'Recent',
    'Geri al':
        'Undo',
    'Yinele':
        'Redo',
    'Tasarım sihirbazı (bu projeyi düzenle)...':
        'Design wizard (edit this project)...',
    'Deney bölgesi kısıtı ekle':
        'Add experimental region constraint',
    'Modeli uydur':
        'Fit model',
    'Optimize et':
        'Optimise',
    'Rapor oluştur (HTML / PDF)...':
        'Create report (HTML / PDF)...',
    'Komut ara':
        'Search commands',
    'Bu sayfa için yardım':
        'Help for this page',
    'Araç çubuğu':
        'Toolbar',
    'Yeni bir deney tasarımı: sihirbaz amaç, yanıtlar, faktörler ve tasarım seçimini sorar (Ctrl+N).':
        'A new experimental design: the wizard asks for the objective, responses, factors and design choice (Ctrl+N).',
    'Kayıtlı bir projeyi (.doeproj) aç (Ctrl+O).':
        'Open a saved project (.doeproj) (Ctrl+O).',
    'Projeyi kaydet (Ctrl+S).':
        'Save the project (Ctrl+S).',
    'Rapor oluştur (HTML / PDF, Ctrl+R).':
        'Create the report (HTML / PDF, Ctrl+R).',
    'Sonuçlar hazır: raporu oluşturun (HTML / PDF) ve projeyi kaydedin (Ctrl+S).':
        'Results are ready: create the report (HTML / PDF) and save the project (Ctrl+S).',
    'Rapor oluştur...':
        'Create report...',
    'Rapor için önce geçerli faktörler tanımlayın (Yeni tasarım sihirbazı).':
        'Define valid factors first for the report (New design wizard).',
    'Rapor oluştur':
        'Create report',
    'PDF belgesi (*.pdf);;Web sayfası (*.html)':
        'PDF document (*.pdf);;Web page (*.html)',
    'Rapor hazırlanıyor...':
        'Preparing the report...',
    'Adsız':
        'Untitled',
    'Geri alındı':
        'Undone',
    'Yinelendi':
        'Redone',
    'Değişiklikleri kaydetmek istiyor musunuz?':
        'Do you want to save the changes?',
    'Kaydet':
        'Save',
    'Kaydetme':
        "Don't save",
    'Tasarım sihirbazı':
        'Design wizard',
    'Tasarım oluşturuluyor...':
        'Generating the design...',
    "Yeni proje: 'Yeni tasarım (sihirbaz)' ile başlayın.":
        "New project: start with 'New design (wizard)'.",
    'Proje aç':
        'Open project',
    'Projeyi kaydet':
        'Save project',
    'Örnek proje yüklendi: tasarım ve simüle ölçümler hazır. Analiz sayfasına geçebilirsiniz.':
        'Example project loaded: the design and simulated measurements are ready. You can go to the Analysis page.',
    'Hızlı başlangıç':
        'Quick start',
    'Farklı kaydet...':
        'Save as...',
    'Çı&kış':
        'E&xit',
    'Hakkında':
        'About',
    'Yeni tasarım':
        'New design',
    'Aç':
        'Open',
    'Analiz':
        'Analysis',
    'Optimizasyon':
        'Optimisation',
    'Rapor':
        'Report',
    '(boş)':
        '(empty)',
    'Yeni tasarım sihirbazını başlatın: amaç, yanıtlar, faktörler ve tasarım adım adım seçilir.':
        'Start the new design wizard: the objective, responses, factors and design are chosen step by step.',
    'Yeni tasarım sihirbazı →':
        'New design wizard →',
    'Faktör tablosunun altındaki kırmızı uyarıları düzeltin.':
        'Fix the red warnings below the factor table.',
    'Yanıtlar sayfasında ölçeceğiniz sonuçları tanımlayın (veya sihirbazı kullanın).':
        'Define the results you will measure in the Responses page (or use the wizard).',
    'Yanıt tablosunun altındaki kırmızı uyarıları düzeltin.':
        'Fix the red warnings below the response table.',
    "Tasarım sihirbazında bir tasarım seçip 'Bitir'e basın: çalışma tablosu oluşturulur.":
        "Choose a design in the design wizard and press 'Finish': the worksheet is created.",
    'Tasarım sihirbazı →':
        'Design wizard →',
    "Deneyleri Çalışma Sırası'na göre yapın ve ölçtüğünüz değerleri çalışma tablosunun yeşil başlıklı yanıt sütunlarına girin (eksikler boş kalabilir).":
        'Do the runs in the Run order and enter your measurements in the green-headed response columns of the worksheet (gaps may stay empty).',
    "Analiz sayfasında 'Modeli uydur' düğmesine basın.":
        "Press the 'Fit model' button in the Analysis page.",
    'Optimizasyon sayfasında en az bir yanıt için amaç seçin (Maksimize / Minimize / Hedef).':
        'Select a goal for at least one response in the Optimisation page (Maximise / Minimise / Target).',
    "Optimizasyon sayfasında 'Optimize et' düğmesine basın.":
        "Press the 'Optimise' button in the Optimisation page.",
    'Rapor oluşturulamadı':
        'The report could not be created',
    'rapor':
        'report',
    'Rapor dosyası yazılıyor...':
        'Writing the report file...',
    'Bir hesaplama sürüyor; bitmesini bekleyin.':
        'A calculation is running; wait for it to finish.',
    'Bir hesaplama sürüyor. Bitince yeniden deneyin.':
        'A calculation is running. Try again when it is done.',
    'değişiklik':
        'change',
    'Kısıt eklenemedi':
        'The constraint could not be added',
    'proje':
        'project',
    'Hesaplama sürerken proje değişti; sonuç kullanılmadı. Lütfen yeniden çalıştırın.':
        'The project changed during the calculation; the result was not used. Please run it again.',
    'Hesaplama sürerken proje değişti; sonuç kullanılmadı.':
        'The project changed during the calculation; the result was not used.',
    'Onay':
        'Confirm',
    'Soru':
        'Question',
    "'{0}' projesinde kaydedilmemiş değişiklikler var.":
        "Project '{0}' has unsaved changes.",
    'Tasarım oluşturulamadı':
        'The design could not be created',
    'Proje açıldı: {path}':
        'Project opened: {path}',
    'Kaydedilmedi: dosya başka bir yerde değiştirilmiş.':
        'Not saved: the file was changed elsewhere.',
    'Proje kaydedilemedi':
        'The project could not be saved',
    'Kaydedildi: {path}':
        'Saved: {path}',
    'Örnek proje açılamadı':
        'The example project could not be opened',
    'Rapor kaydedildi: {path}':
        'Report saved: {path}',
    'Proje dosyası, siz açtıktan veya son kaydettikten sonra başka bir pencere ya da program tarafından değiştirildi:\n{0}\n\nÜzerine yazarsanız oradaki değişiklikler kaybolur. Projeyi başka bir adla kaydedebilirsiniz.':
        'The project file was changed by another window or program after you opened or last saved it:\n{0}\n\nIf you overwrite it, the changes there are lost. You can save the project under another name.',
    'Üzerine yaz':
        'Overwrite',
    'Vazgeç':
        'Cancel',
    '{0} sayfasını aç →':
        'Open the {0} page →',
    '{0} - rapor':
        '{0} - report',
    "Tasarım oluşturuldu: {0} deney. Deneyleri Çalışma Sırası'na göre yapın.":
        'Design created: {0} runs. Do the runs in the Run order.',
    "Her yanıt için regresyon modeli uydurulur. R2 uyumu, Q2 tahmin gücünü gösterir (ikisi de 1'e yakın ve aralarındaki fark 0,3'ten küçük olmalı). Model geçerliliği 0,25'in, tekrarlanabilirlik 0,5'in üzerinde olmalıdır.":
        'A regression model is fitted for each response. R2 shows the fit, Q2 the predictive power (both should be close to 1 and differ by less than 0.3). Model validity should be above 0.25 and reproducibility above 0.5.',
    'Toplam (düzeltilmiş)':
        'Total (corrected)',
    'Regresyon':
        'Regression',
    'Artık':
        'Residual',
    'Uyum eksikliği':
        'Lack of fit',
    'Saf hata (tekrarlar)':
        'Pure error (replicates)',
    'Önce Faktörler sayfasında geçerli faktörler tanımlayın.':
        'First define valid factors on the Factors page.',
    "Çalışma tablosu boş: önce Tasarım sayfasında 'Oluştur'a basın.":
        "The worksheet is empty: first press 'Create' on the Design page.",
    "Çalışma Tablosu'nda en az bir yanıta en az 2 ölçüm girin.":
        'Enter at least 2 measurements for at least one response in the Worksheet.',
    'Önce geçerli faktörler tanımlayın.':
        'Define valid factors first.',
    'Önce en az bir yanıt tanımlayın.':
        'Define at least one response first.',
    'Modeli incelt':
        'Thin the model',
    'Modeli düzenle...':
        'Edit model...',
    'Her yanıt için regresyon modelini uydurur.':
        'Fits the regression model for each response.',
    'Her yanıt için modelde kalacak terimleri seçin (elle model inceltme).':
        'Choose the terms that stay in the model for each response (manual model thinning).',
    'model ayarı':
        'model setting',
    'Model uyduruluyor...':
        'Fitting the model...',
    'Model uydurulamadı':
        'The model could not be fitted',
    "Model henüz uydurulmadı: 'Modeli uydur' düğmesine basın.":
        "The model has not been fitted yet: press the 'Fit model' button.",
    'Grafik':
        'Chart',
    'Model:':
        'Model:',
    'Yöntem:':
        'Method:',
    'Çapraz doğrulama:':
        'Cross-validation:',
    'Grup:':
        'Group:',
    'Gösterilen yanıt:':
        'Response shown:',
    'Yanıt yüzeyi':
        'Response surface',
    'Kontur':
        'Contour',
    'Pareto':
        'Pareto',
    'Gözlenen - tahmin':
        'Observed - predicted',
    'Katsayılar':
        'Coefficients',
    'Uyum özeti':
        'Summary of fit',
    'Artıkların normal olasılık grafiği':
        'Normal probability plot of the residuals',
    'Özet tablosu':
        'Summary table',
    'Model inceltme':
        'Model thinning',
    'Modeli düzenle':
        'Edit model',
    'Model uyarısı':
        'Model warning',
    'R2 düz.':
        'Adj. R2',
    'Terim':
        'Term',
    'Artık serb. d.':
        'Resid. d.f.',
    'Artık std. sapma':
        'Resid. std. dev.',
    'Koşul sayısı':
        'Condition number',
    'Yöntem':
        'Method',
    'Kaynak':
        'Source',
    'Serbestlik derecesi':
        'Degrees of freedom',
    'Kareler toplamı':
        'Sum of squares',
    'Kareler ortalaması':
        'Mean square',
    'Katsayı':
        'Coefficient',
    'Std. hata':
        'Std. error',
    '%95 GA alt':
        '95% CI lower',
    '%95 GA üst':
        '95% CI upper',
    'Çıkarılan terim':
        'Removed term',
    'Kalan terim':
        'Remaining term',
    ". Diğerleri 'Model:' ayarını kullanır.":
        ". The others use the 'Model:' setting.",
    'Model uyduruldu: ':
        'Model fitted: ',
    'Veri olmadığı için modellenmedi (en az 2 ölçüm gerekir): ':
        'Not modelled because there is no data (at least 2 measurements are needed): ',
    'İnceltme kapalı':
        'Thinning is off',
    'Grafik çizilemedi':
        'The chart could not be drawn',
    'Kendi modeli olan yanıtlar: ':
        'Responses with their own model: ',
    'Deney sayısı ({runs}) model terim sayısına ({terms}) eşit veya daha az: artık serbestlik derecesi kalmıyor, model sınanamaz ve çapraz doğrulanamaz. Model terimi sayısını azaltın veya deney ekleyin.':
        'Number of runs ({runs}) is not more than the number of model terms ({terms}): no residual degrees of freedom are left, so the model can be neither tested nor cross-validated. Reduce the number of model terms or add runs.',
    '{name}: model doymuş (artık serbestlik derecesi yok), bu yüzden terim çıkarma (inceltme) yapılmadı ve tüm terimler korundu. R2 = 1 bu durumda bir anlam taşımaz.':
        '{name}: the model is saturated (no residual degrees of freedom), so no terms were eliminated (refinement skipped) and all terms were kept. R2 = 1 means nothing here.',
    '(tam model, doymuş: inceltme yapılmadı)':
        '(full model, saturated: not refined)',
    '(tam model)':
        '(full model)',
    '{label}: yanıt yüzeyi':
        '{label}: response surface',
    '{label}: tahmin kontur grafiği':
        '{label}: predicted contour plot',
    ' (veri yok, atlandı: {0})':
        ' (no data, skipped: {0})',
    ' ({0} bileşen)':
        ' ({0} components)',
    'Evet':
        'Yes',
    'Hayır':
        'No',
    'Bu sayfa için kısa yardım (F1)':
        'Short help for this page (F1)',
    'Yardımı kapat':
        'Close help',
    'Sonraki adım: ':
        'Next step: ',
    '<p><b>Şu an kullanılamaz:</b> {0}</p>':
        '<p><b>Not available right now:</b> {0}</p>',
    'İncelediğiniz değişkenler. Ayarlar sütununa nicel faktör için alt ve üst değeri (ör. 40 – 60), nitel faktör için seviyeleri virgülle ayırarak (ör. A, B, C) yazın. Ondalık ayırıcı olarak virgül veya nokta kullanılabilir.':
        'The variables you investigate. In the Settings column write the low and high value for a quantitative factor (e.g. 40 – 60) and the levels separated by commas for a qualitative factor (e.g. A, B, C). Either a comma or a point can be used as the decimal separator.',
    'Ölçeceğiniz sonuçlar (ör. verim, safsızlık). Her yanıt çalışma tablosunda yeşil başlıklı bir sütun olur; Amaç, Min, Hedef ve Maks optimizasyonda kullanılır.':
        'The results you will measure (e.g. yield, impurity). Each response becomes a green-headed column in the worksheet; Goal, Min, Target and Max are used in the optimisation.',
    'Kısıtlar (deney bölgesi)':
        'Constraints (experimental region)',
    'Terimler:':
        'Terms:',
    'Sabit terim':
        'Intercept',
    'Sabit terim (1)':
        'Constant term (1)',
    'Modelde sabit terim olsun mu? Neredeyse her zaman açık kalmalıdır.':
        'Should the model have a constant term? It should almost always stay on.',
    'Tümünü seç':
        'Select all',
    'Bu yanıt için listedeki bütün terimleri seçer.':
        'Selects every term in the list for this response.',
    'Yalnızca ana etkiler':
        'Main effects only',
    'Bu yanıt için yalnızca faktörlerin kendisini (doğrusal model) seçer.':
        'Selects only the factors themselves (linear model) for this response.',
    'Tümünü geri al':
        'Undo all',
    'Tamam':
        'OK',
    'Yanıt:':
        'Response:',
    '⚠ Yalnızca sabit terim seçili: model ortalamayı tahmin eder.':
        '⚠ Only the constant term is selected: the model estimates the mean.',
    "Model terimleri değişti: 'Modeli uydur' ile yeniden uydurun.":
        "The model terms changed: fit again with 'Fit model'.",
    "Bütün yanıtları 'Model:' ayarındaki modele döndürür ({0}).":
        "Returns all responses to the model in the 'Model:' setting ({0}).",
    'Seçili terim: {n} (sabit dahil) · dahil edilen deney: {runs}':
        'Terms selected: {n} (including constant) · runs included: {runs}',
    'Terimler: {0}':
        'Terms: {0}',
    '⚠ Hiyerarşi bozuk: {shown} modelde yok. Genellikle alt terimler de seçilmelidir.':
        '⚠ Broken hierarchy: {shown} not in the model. Lower-order terms should usually be selected too.',
    '⚠ Terim sayısı ({n}) dahil deney sayısından ({runs}) küçük olmalı.':
        '⚠ The number of terms ({n}) must be smaller than the number of runs included ({runs}).',
    '{t} için {m}':
        '{m} for {t}',
    'Notlar':
        'Notes',
    'Projenin adı ve açıklaması (amaç, malzeme, ölçüm yöntemi) ve projenin genel durumu.':
        'The project name and description (objective, material, measurement method) and the general state of the project.',
    'Proje bilgileri':
        'Project information',
    'Örn. Reaksiyon verimi optimizasyonu':
        'E.g. Reaction yield optimisation',
    'Amaç, malzeme, ölçüm yöntemi gibi notlar...':
        'Notes on the objective, material, measurement method...',
    'Proje adı':
        'Project name',
    'Açıklama':
        'Description',
    'Dosya':
        'File',
    'Genel bakış':
        'Overview',
    'proje adı':
        'project name',
    'açıklama':
        'description',
    'Henüz kaydedilmedi':
        'Not saved yet',
    '<b>Tasarım:</b> henüz oluşturulmadı':
        '<b>Design:</b> not created yet',
    '<b>Faktörler ({0}):</b> ':
        '<b>Factors ({0}):</b> ',
    '<b>Yanıtlar ({0}):</b> ':
        '<b>Responses ({0}):</b> ',
    '<b>Amaç:</b> {0}':
        '<b>Goal:</b> {0}',
    '<b>Tasarım:</b> {0}, {1} deney':
        '<b>Design:</b> {0}, {1} runs',
    '<b>Girilen ölçümler:</b> {filled}':
        '<b>Measurements entered:</b> {filled}',
    '<b>Model:</b> uyduruldu (':
        '<b>Model:</b> fitted (',
    '<b>Optimizasyon:</b> toplam istenebilirlik {d}':
        '<b>Optimisation:</b> overall desirability {d}',
    '<b>Hariç tutulan deney:</b> {excluded}':
        '<b>Excluded runs:</b> {excluded}',
    "Nitel bir faktörün Monte Carlo dağılımı her zaman 'Sabit': seviyeler arasında sapma tanımlı değildir. Sapmayı nicel faktörlere girin.":
        "The Monte Carlo distribution of a qualitative factor is always 'Fixed': spread between levels is not defined. Enter the spread on the quantitative factors.",
    'Alt sınır':
        'Lower limit',
    'Üst sınır':
        'Upper limit',
    'Ağırlık':
        'Weight',
    'MC dağılımı':
        'MC distribution',
    'Parametre':
        'Parameter',
    'Sabit tutulan faktör':
        'Held factor',
    'Değer (boş = optimum)':
        'Value (empty = optimum)',
    'Her yanıt için hedefi ve kabul sınırlarını girin. Maksimize: alt sınır < hedef; minimize: hedef < üst sınır; hedef: alt < hedef < üst. Hata olasılığı, faktörlerdeki sapmalarla (Monte Carlo) bir yanıtın sınırların dışına çıkma olasılığıdır.':
        'Enter the target and the acceptance limits for each response. Maximise: lower limit < target; minimise: target < upper limit; target: lower < target < upper. The probability of failure is the probability, under the spread of the factors (Monte Carlo), that a response falls outside its limits.',
    "Hedefler tablosunun 'Amaç' sütununda en az bir yanıt için Maksimize, Minimize veya Hedef seçin.":
        "In the 'Goal' column of the goals table select Maximise, Minimise or Target for at least one response.",
    'Yanıt hedefleri':
        'Response goals',
    'Faktör sınırları ve Monte Carlo dağılımları (boş sınır = tasarım aralığı)':
        'Factor limits and Monte Carlo distributions (empty limit = design range)',
    'Hata olasılığını hesapla (Monte Carlo)':
        'Calculate the probability of failure (Monte Carlo)',
    'Artık gürültüsünü ekle':
        'Add the residual noise',
    '<p>Grafikte görünmeyen faktörlerin değeri. Boş bırakılırsa optimum (henüz optimizasyon yoksa tasarımın merkezi) kullanılır.</p>':
        '<p>The value of the factors that are not shown in the chart. If left empty, the optimum is used (the design centre if there is no optimisation yet).</p>',
    'Kontur grafiği':
        'Contour plot',
    'Sweet spot':
        'Sweet spot',
    'En iyi faktör ayarlarını arar (çok başlangıçlı) ve hata olasılığını hesaplar.':
        'Searches for the best factor settings (multi-start) and calculates the probability of failure.',
    'yanıt hedefi':
        'response goal',
    'Geçersiz hedef değeri':
        'Invalid goal value',
    'faktör sınırı / dağılımı':
        'factor limit / distribution',
    'Geçersiz faktör değeri':
        'Invalid factor value',
    'Monte Carlo ayarı':
        'Monte Carlo setting',
    'sabit tutulan değer':
        'held value',
    'Optimizasyon çalışıyor...':
        'Optimisation is running...',
    'Optimizasyon başarısız':
        'Optimisation failed',
    'Sweet spot: karşılanan hedef sayısı':
        'Sweet spot: number of goals met',
    'optimumda':
        'at the optimum',
    'tasarım merkezinde':
        'at the design centre',
    'Simülasyon sayısı:':
        'Number of simulations:',
    'Tohum:':
        'Seed:',
    'X ekseni:':
        'X axis:',
    'Y ekseni:':
        'Y axis:',
    'Kırmızı işaretli hücrelere sayı girin; bu değerlerle optimizasyon yapılamaz.':
        'Enter numbers in the cells marked red; the optimisation cannot run with these values.',
    'Hesaplanmadı (Monte Carlo kapalı).':
        'Not calculated (Monte Carlo is off).',
    '{name} (formülden)':
        '{name} (from formula)',
    'Alt':
        'Lower',
    'Üst':
        'Upper',
    'En iyi ayar':
        'Best setting',
    'Tahmin':
        'Prediction',
    'Puan':
        'Score',
    'Kısıtlar optimumda: ':
        'Constraints at the optimum: ',
    'Kontur grafiği için iki farklı sürekli faktör seçin.':
        'Select two different continuous factors for the contour plot.',
    'Sweet spot için önce Analiz sayfasında modeli uydurun.':
        'For the sweet spot, first fit the model on the Analysis page.',
    'Sweet spot için hedefler tablosunda en az bir amaç seçin.':
        'For the sweet spot, select at least one goal in the goals table.',
    'Sweet spot için iki farklı sürekli faktör seçin.':
        'Select two different continuous factors for the sweet spot.',
    '. Sabit sütunu boşsa optimizasyon her seviyeyi dener; bir seviye yazarak sabitleyin.</p>':
        '. If the Held column is empty, the optimisation tries every level; type a level to fix it.</p>',
    'Şu hücreler sayı olmalı (kırmızı işaretlendi):\n':
        'These cells must be numbers (marked red):\n',
    'Kontur grafiği çizilemedi':
        'The contour plot could not be drawn',
    '<p>Nitel faktör. Seviyeler: ':
        '<p>Qualitative factor. Levels: ',
    '; kısıt dışı: %{0:.2f}':
        '; outside constraints: {0:.2f}%',
    '± %{0:.2f}; {1} simülasyon; {per}':
        '± {0:.2f}%; {1} simulations; {per}',
    "'{resp}' için model yok.":
        "There is no model for '{resp}'.",
    '{0}: tahmin kontur grafiği':
        '{0}: predicted contour plot',
    'Diğer faktörler optimumda sabit: ':
        'Other factors held at the optimum: ',
    'Sweet spot çizilemedi:\n':
        'The sweet spot could not be drawn:\n',
    '{name}: {0} dağılımı için parametreye pozitif bir değer girin.':
        '{name}: enter a positive value for the parameter of the {0} distribution.',
    'Diğer faktörler (boş olanlar {where}): ':
        'Other factors (empty ones {where}): ',
    'Deney No':
        'Run No',
    'Deney Adı':
        'Run Name',
    'Çalışma Sırası':
        'Run Order',
    'Dahil/Hariç':
        'Include/Exclude',
    'Dahil':
        'Include',
    'Hariç':
        'Exclude',
    '<p><b>Deney No</b>: tasarımdaki standart sıra.</p>':
        '<p><b>Run No</b>: the standard order in the design.</p>',
    '<p><b>Deney Adı</b>: deneyin adı (N1, N2, ...); değiştirebilirsiniz.</p>':
        '<p><b>Run Name</b>: the name of the run (N1, N2, ...); you can change it.</p>',
    '<p><b>Çalışma Sırası</b>: deneyleri bu (rastgele) sırayla yapın.</p>':
        '<p><b>Run Order</b>: do the runs in this (random) order.</p>',
    '<p><b>Dahil/Hariç</b>: <b>Hariç</b> seçilen deney gri görünür ve modele katılmaz (ör. hatalı bir ölçüm).</p>':
        '<p><b>Include/Exclude</b>: a run set to <b>Exclude</b> is greyed out and does not take part in the model (e.g. a faulty measurement).</p>',
    'Çalışma Tablosu':
        'Worksheet',
    "Deneyleri Çalışma Sırası'na göre yapın ve ölçtüğünüz değerleri yeşil başlıklı yanıt sütunlarına girin. Excel'den hücre kopyalayıp Ctrl+V ile yapıştırabilirsiniz.":
        'Do the runs in the Run Order and enter your measured values in the green-headed response columns. You can copy cells from Excel and paste them with Ctrl+V.',
    'Örnek ölçümleri simüle et':
        'Simulate example measurements',
    'Yalnızca örnek projede: examples/make_responses.py ile yanıtları doldurur.':
        'Example project only: fills the responses with examples/make_responses.py.',
    'Yanıttan hariç tut / dahil et':
        'Exclude from response / include',
    'hücre düzenleme':
        'cell edit',
    'yapıştırma':
        'paste',
    'hücreleri temizleme':
        'clearing cells',
    'Tablo içe aktar':
        'Import table',
    'Excel veya CSV (*.xlsx *.csv);;Tüm dosyalar (*)':
        'Excel or CSV (*.xlsx *.csv);;All files (*)',
    'Tablo dışa aktar':
        'Export table',
    'Excel (*.xlsx);;CSV (*.csv)':
        'Excel (*.xlsx);;CSV (*.csv)',
    'örnek ölçüm simülasyonu':
        'example measurement simulation',
    'İçe aktar (Excel/CSV)...':
        'Import (Excel/CSV)...',
    'Dışa aktar (Excel/CSV)...':
        'Export (Excel/CSV)...',
    'Kopyala':
        'Copy',
    'Yapıştır':
        'Paste',
    'Tablo boş: Yeni tasarım sihirbazıyla bir tasarım oluşturun veya bir Excel/CSV dosyası içe aktarın.':
        'The table is empty: create a design with the New design wizard or import an Excel/CSV file.',
    'Formülle hesaplanan sütun':
        'Column calculated by a formula',
    'Yapıştırma':
        'Paste',
    'Yanıttan hariç tut':
        'Exclude from response',
    'Önce bir yanıt sütununda (yeşil başlık) bir veya daha fazla hücre seçin. Deneyi tüm yanıtlardan çıkarmak için Dahil/Hariç sütununu kullanın.':
        'First select one or more cells in a response column (green header). To remove a run from all responses use the Include/Exclude column.',
    'yanıttan hariç tutma':
        'exclusion from a response',
    'yanıta yeniden dahil etme':
        're-inclusion in a response',
    'içe aktarma':
        'import',
    'İçe aktarma notu':
        'Import note',
    'tablo':
        'table',
    ' Yalnızca bir yanıttan hariç değer: {per_response}.':
        ' Values excluded from a single response only: {per_response}.',
    'Bazı hücreler alınamadı:\n':
        'Some cells could not be taken:\n',
    'İçe aktarma başarısız':
        'Import failed',
    '{n} satır içe aktarıldı.':
        '{n} rows imported.',
    'Dışa aktarma başarısız':
        'Export failed',
    'Tablo kaydedildi: {path}':
        'Table saved: {path}',
    'Simülasyon başarısız':
        'Simulation failed',
    'Tür: {0}':
        'Type: {0}',
    '{text} Girilen ölçümler: {filled}':
        '{text} Measurements entered: {filled}',
    "'{col}' için seviye şunlardan biri olmalı: {0}.":
        "The level for '{col}' must be one of: {0}.",
    "'{text}' bir sayı değil ({col}).":
        "'{text}' is not a number ({col}).",
    "'{0}' türetilmiş bir yanıt: değerleri formülden hesaplanır ve elle girilemez. Formülü Yanıtlar sayfasında değiştirin.":
        "'{0}' is a derived response: its values are calculated from the formula and cannot be entered by hand. Change the formula in the Responses page.",
    "'{0}' sütunu tasarımdan gelir ve değiştirilemez. Yapıştırmak için Deney Adı, Dahil/Hariç, bir faktör veya bir yanıt sütununda bir hücre seçin.":
        "The '{0}' column comes from the design and cannot be changed. To paste, select a cell in the Run Name, Include/Exclude, a factor or a response column.",
    '{outside} hücre tablonun dışında kaldığı için alınmadı.':
        '{outside} cells were not taken because they fall outside the table.',
    '{locked} hücre Deney No / Çalışma Sırası sütununa denk geldiği için alınmadı (bu sütunlar değiştirilemez).':
        '{locked} cells were not taken because they fall on the Run No / Run Order columns (these columns cannot be changed).',
    '{computed} hücre formülle hesaplanan (türetilmiş) bir yanıt sütununa denk geldiği için alınmadı.':
        '{computed} cells were not taken because they fall on a response column calculated by a formula (derived).',
    'Önce faktör ve yanıt tanımlarını düzeltin:\n':
        'First fix the factor and response definitions:\n',
    'İçe aktarılan tablo mevcut çalışma tablosunun yerini alacak. Devam edilsin mi?':
        'The imported table will replace the current worksheet. Continue?',
    "Bu deney yalnızca '{col}' yanıtının modelinden hariç (diğer yanıtlar kullanır).":
        "This run is excluded only from the model of the '{col}' response (the other responses use it).",
    'Formülle hesaplanır, düzenlenemez: {0}':
        'Calculated by a formula, cannot be edited: {0}',
    '{0}: türetilmiş yanıt, formülle hesaplanır (salt okunur): {1}':
        '{0}: derived response, calculated by a formula (read-only): {1}',
    ' ({excluded} hariç)':
        ' ({excluded} excluded)',
    "Dahil/Hariç değeri anlaşılamadı ('{0}'); Dahil/Hariç, evet/hayır, yes/no veya 1/0 yazın.":
        "The Include/Exclude value was not understood ('{0}'); write Include/Exclude, yes/no, evet/hayır or 1/0.",
    'Satır {0}: {err}':
        'Row {0}: {err}',
    'Tercihler':
        'Preferences',
    '&Tercihler...':
        '&Preferences...',
    'Dil':
        'Language',
    'Tema':
        'Theme',
    'Varsayılan proje klasörü':
        'Default project folder',
    'Başlangıç ipucunu göster':
        'Show the start tip',
    'Listeyi temizle':
        'Clear the list',
    'Gözat...':
        'Browse...',
    'Son kullanılan klasör':
        'Last used folder',
    'Aç ve Kaydet pencereleri bu klasörde başlar. Boşsa son kullanılan klasör kullanılır.':
        'The Open and Save dialogs start in this folder. If empty, the last used folder is used.',
    'Arayüz dili. Değişiklik uygulamanın yeniden başlatılmasıyla geçerli olur.':
        'Interface language. A change takes effect when the application is restarted.',
    'Dil değişikliği uygulamanın yeniden başlatılmasıyla geçerli olur.':
        'The language change takes effect when the application is restarted.',
    'Şimdi yeniden başlat':
        'Restart now',
    'Bu klasör yok: {path}':
        'This folder does not exist: {path}',
    '{n} kayıt':
        'Entries: {n}',
    'Uygula':
        'Apply',
    'dosya':
        'file',
    'geçersiz içerik':
        'invalid content',
    'kısıtlar bir liste olmalı':
        'constraints must be a list',
    'metin olmalı':
        'must be text',
    'true/false olmalı':
        'must be true/false',
    'tasarım ayarı':
        'design setting',
    "'randomize' true/false olmalı":
        "'randomize' must be true/false",
    'bir nesne olmalı':
        'must be an object',
    "'resolution' sayı olmalı":
        "'resolution' must be a number",
    "'refine' true/false olmalı":
        "'refine' must be true/false",
    "'refine_tolerance' sayı olmalı":
        "'refine_tolerance' must be a number",
    "'models' bir nesne olmalı":
        "'models' must be an object",
    'optimizasyon':
        'optimisation',
    "'limits' bir nesne olmalı":
        "'limits' must be an object",
    "'held' bir nesne olmalı":
        "'held' must be an object",
    "'distributions' bir nesne olmalı":
        "'distributions' must be an object",
    'formül geçersiz':
        'invalid formula',
    'Yeni proje':
        'New project',
    'yazılamadı':
        'could not be written',
    'okunamadı':
        'could not be read',
    'kullanılamadı':
        'could not be used',
    "dosya salt okunur, başka bir programda (örneğin Excel'de) açık ya da bu klasöre yazma izniniz yok":
        'the file is read-only, open in another program (for example Excel) or you have no permission to write to this folder',
    'erişim izni yok ya da dosya başka bir programda açık':
        'no access permission or the file is open in another program',
    "'coefficients' bir nesne olmalı":
        "'coefficients' must be an object",
    "'rhs' sayı olmalı":
        "'rhs' must be a number",
    'bir liste olmalı':
        'must be a list',
    'adı metin olmalı':
        'the name must be text',
    'birimi metin olmalı':
        'the unit must be text',
    'kısaltması metin olmalı':
        'the abbreviation must be text',
    'türü metin olmalı':
        'the type must be text',
    "'derived' true/false olmalı":
        "'derived' must be true/false",
    "formülü ('formula') metin olmalı":
        "the formula ('formula') must be text",
    "'include' true/false olmalı":
        "'include' must be true/false",
    "'exp_name' metin olmalı":
        "'exp_name' must be text",
    "'excluded_for' bir liste olmalı":
        "'excluded_for' must be a list",
    "'critical' true/false olmalı":
        "'critical' must be true/false",
    "'goal' metin olmalı":
        "'goal' must be text",
    'eksik alan':
        'missing field',
    'yanlış veri türü':
        'wrong data type',
    'geçersiz değer':
        'invalid value',
    'eksik öğe':
        'missing item',
    'yanlış yapı':
        'wrong structure',
    'çok büyük sayı':
        'number too large',
    'Proje dosyası bozuk: {where} {what}.':
        'The project file is damaged: {where} {what}.',
    'kısıt {i}':
        'constraint {i}',
    'çok fazla katsayı içeriyor':
        'contains too many coefficients',
    'katsayı adı metin olmalı':
        'the coefficient name must be text',
    "'rhs' sonlu bir sayı olmalı":
        "'rhs' must be a finite number",
    "'type' '<=' veya '>=' olmalı":
        "'type' must be '<=' or '>='",
    'tanınmayan alan içeriyor':
        'contains an unrecognised field',
    'faktör {i}':
        'factor {i}',
    "adı ('name') yok":
        "has no name ('name')",
    "seviyeleri ('levels') bir liste olmalı":
        "the levels ('levels') must be a list",
    'yanıt {i}':
        'response {i}',
    'çalışma tablosu satır {i}':
        'worksheet row {i}',
    "'excluded_for' çok uzun":
        "'excluded_for' is too long",
    "'excluded_for' yanıt adlarından oluşmalı":
        "'excluded_for' must consist of response names",
    "'{name}' hedefi":
        "goal of '{name}'",
    'formül boş':
        'the formula is empty',
    'parantezler veya eksi işaretleri çok derin iç içe':
        'parentheses or minus signs are nested too deeply',
    'En az bir faktör tanımlayın.':
        'Define at least one factor.',
    "Proje dosyası bozuk: 'format_version' bir tam sayı olmalı.":
        "The project file is damaged: 'format_version' must be an integer.",
    'tasarım türü':
        'design type',
    'deney amacı':
        'experiment objective',
    'tasarım modeli':
        'design model',
    'CCD türü':
        'CCD type',
    'uydurma yöntemi':
        'fitting method',
    'çapraz doğrulama':
        'cross-validation',
    'istenebilirlik şeması':
        'desirability scheme',
    'sınır yöntemi':
        'limit method',
    'Proje dosyası bozuk: faktör, yanıt veya tablo satırı biçimi hatalı.':
        'The project file is damaged: the format of a factor, response or table row is wrong.',
    'Bu bir klasör, dosya değil: {shown}. Bir dosya seçin.':
        'This is a folder, not a file: {shown}. Choose a file.',
    'Dosya {verb}: {shown}.\nNedeni: {why}.':
        'File {verb}: {shown}.\nReason: {why}.',
    'Dosya bulunamadı: {shown}':
        'File not found: {shown}',
    'Dosya {verb}: {shown}.\nDiskte yeterli boş yer yok.':
        'File {verb}: {shown}.\nThere is not enough free space on the disk.',
    'Dosya {verb}: {shown}.\nDosya adı geçersiz (Windows şu karakterleri kabul etmez: {0}).':
        'File {verb}: {shown}.\nThe file name is invalid (Windows does not accept these characters: {0}).',
    'Dosya {verb}: {shown}.\nİşletim sistemi işlemi reddetti':
        'File {verb}: {shown}.\nThe operating system refused the operation',
    '{0} kısıt içeriyor, en çok {MAX_CONSTRAINTS} olabilir':
        'contains {0} constraints, at most {MAX_CONSTRAINTS} are allowed',
    'seviyeleri sayı veya metin olmalı':
        'the levels must be numbers or text',
    "'{k}' metin olmalı":
        "'{k}' must be text",
    "'{k}' bir nesne olmalı":
        "'{k}' must be an object",
    "tasarım değerlendirmesi '{k}' sayı olmalı":
        "design evaluation '{k}' must be a number",
    "'{name}' terimleri bir liste olmalı":
        "the terms of '{name}' must be a list",
    "'{name}' sınırları":
        "limits of '{name}'",
    "'{name}' sabit değeri":
        "fixed value of '{name}'",
    "'{k}' true/false olmalı":
        "'{k}' must be true/false",
    "'{name}' dağılımı":
        "distribution of '{name}'",
    "'{name}' formülü: {problem}.":
        "formula of '{name}': {problem}.",
    'Proje dosyası okunamadı: dosya bozuk veya JSON değil.':
        'The project file could not be read: the file is damaged or not JSON.',
    'Dosya {verb}: {shown}.\nKlasör veya sürücü bulunamadı (sürücü takılı değil ya da klasör silinmiş olabilir). Başka bir klasör seçin.':
        'File {verb}: {shown}.\nThe folder or drive was not found (the drive may not be attached or the folder may have been deleted). Choose another folder.',
    ' (hata kodu {code}).':
        ' (error code {code}).',
    "'{key}' bir tam sayı olmalı (bulunan: {v!r})":
        "'{key}' must be an integer (found: {v!r})",
    "'{0}' katsayısı sayı olmalı":
        "the coefficient '{0}' must be a number",
    "'{k}' sayı veya metin olmalı":
        "'{k}' must be a number or text",
    'formülü {MAX_FORMULA} karakterden uzun':
        'the formula is longer than {MAX_FORMULA} characters',
    "'{0}' modelinde {1} terim var, en çok {MAX_TERMS} olabilir":
        "the model of '{0}' has {1} terms, at most {MAX_TERMS} are allowed",
    "'{name}' terimleri metin olmalı":
        "the terms of '{name}' must be text",
    "'{k}' sayı olmalı":
        "'{k}' must be a number",
    "'{0}' sabit değeri":
        "fixed value of '{0}'",
    '{MAX_HELD_TEXT} karakterden uzun':
        'is longer than {MAX_HELD_TEXT} characters',
    'formül {MAX_FORMULA} karakterden uzun':
        'the formula is longer than {MAX_FORMULA} characters',
    "formül okunamadı ('{d}' kısmında); yalnızca sayılar, adlar, + - * / ve parantez kullanılabilir":
        "the formula could not be read (at '{d}'); only numbers, names, + - * / and parentheses can be used",
    "'{d}' bir faktör veya yanıt değil":
        "'{d}' is not a factor or response",
    "'{d}' nitel bir faktör; formülde yalnızca sayısal değerler kullanılabilir":
        "'{d}' is a qualitative factor; only numeric values can be used in a formula",
    "formül '{d}' üzerinden kendisine dayanıyor (döngü)":
        "the formula depends on itself through '{d}' (cycle)",
    "formülü hatalı olan türetilmiş yanıtı ('{d}') kullanıyor":
        "uses the derived response ('{d}') whose formula is faulty",
    'Faktör {i}':
        'Factor {i}',
    'Yanıt {i}':
        'Response {i}',
    'Bu dosya bir {APP_NAME} proje dosyası (.doeproj) değil.':
        'This file is not a {APP_NAME} project file (.doeproj).',
    'Bu proje daha yeni bir {APP_NAME} sürümüyle kaydedilmiş.':
        'This project was saved with a newer version of {APP_NAME}.',
    "'{0}': binlik ve ondalık ayırıcı belirsiz; 1234,5 veya 1.234,5 biçiminde yazın.":
        "'{0}': the thousands and decimal separators are ambiguous; write 1234.5 or 1,234.5.",
    "'{0}' katsayısı sonlu bir sayı olmalı":
        "the coefficient '{0}' must be a finite number",
    '{0} seviye içeriyor, en çok {MAX_LEVELS} olabilir':
        'contains {0} levels, at most {MAX_LEVELS} are allowed',
    "'{k}' değeri sayı, metin veya boş olmalı":
        "the value of '{k}' must be a number, text or empty",
    '{where}: ad boş olamaz.':
        '{where}: the name cannot be empty.',
    'Kısıt {i}: tanımlı olmayan faktör: {0}.':
        'Constraint {i}: undefined factor: {0}.',
    'Kısıt {i}: nitel faktör kısıtta kullanılamaz: {0}.':
        'Constraint {i}: a qualitative factor cannot be used in a constraint: {0}.',
    'Kısıt {i}: en az bir faktörün katsayısı sıfırdan farklı olmalı.':
        'Constraint {i}: at least one factor must have a non-zero coefficient.',
    'Proje dosyası bozuk veya eksik bilgi içeriyor ({0}).':
        'The project file is damaged or lacks information ({0}).',
    "'{name}' hedef türü":
        "goal type of '{name}'",
    "'{0}' faktör türü":
        "factor type of '{0}'",
    'Proje dosyasında geçersiz {label}: {value!r}. Geçerli değerler: {0}.':
        'Invalid {label} in the project file: {value!r}. Valid values: {0}.',
    "'{0}' modelinde çok uzun veya {MAX_DEGREE}. dereceden yüksek (kübikten büyük) ya da üssü geçersiz bir terim var":
        "the model of '{0}' has a term that is too long, of higher than degree {MAX_DEGREE} (above cubic), or with an invalid exponent",
    "{where}: '{name}' ayrılmış bir sütun adı, başka bir ad seçin.":
        "{where}: '{name}' is a reserved column name, choose another name.",
    '{where}: nitel faktörün en az iki seviyesini girin (boş seviye olamaz).':
        '{where}: enter at least two levels of the qualitative factor (a level cannot be empty).',
    '{where}: alt ve üst değeri girin.':
        '{where}: enter the low and high value.',
    "{where}: ad '*', '^' veya ',' içeremez.":
        "{where}: the name cannot contain '*', '^' or ','.",
    '{where}: seviyeler birbirinden farklı olmalı.':
        '{where}: the levels must differ from each other.',
    '{where}: alt ve üst değer sayı olmalı.':
        '{where}: the low and high value must be numbers.',
    '{where}: üst değer alt değerden büyük olmalı.':
        '{where}: the high value must be greater than the low value.',
    '{where}: bu ad bir faktörde veya başka bir yanıtta kullanılmış.':
        '{where}: this name is used by a factor or another response.',
    '{where}: bu ad birden fazla kez kullanılmış.':
        '{where}: this name is used more than once.',
    '{where}: en çok {MAX_LEVELS} seviye girilebilir.':
        '{where}: at most {MAX_LEVELS} levels can be entered.',
    '<span class="bad">zayıf</span>':
        '<span class="bad">weak</span>',
    '<h2>Özet</h2>':
        '<h2>Summary</h2>',
    '<h2>Faktörler ve yanıtlar</h2>':
        '<h2>Factors and responses</h2>',
    '<h2>Tasarım</h2>':
        '<h2>Design</h2>',
    '<h2>Analiz</h2>':
        '<h2>Analysis</h2>',
    '<h2>Optimizasyon</h2>':
        '<h2>Optimisation</h2>',
    'Tasarım':
        'Design',
    '<h3>Model kalitesi</h3>':
        '<h3>Model quality</h3>',
    '<h3>Kısıtlar (deney bölgesi)</h3>':
        '<h3>Constraints (experimental region)</h3>',
    '<h3>Tasarım değerlendirmesi</h3>':
        '<h3>Design evaluation</h3>',
    '<h2>Çalışma tablosu</h2>':
        '<h2>Worksheet</h2>',
    '<h3>En iyi ayarlar</h3>':
        '<h3>Best settings</h3>',
    'Sayfa {index} / {pages}':
        'Page {index} / {pages}',
    'Toplam istenebilirlik':
        'Overall desirability',
    'Konu':
        'Subject',
    'Değer':
        'Value',
    'Model henüz uydurulmadı.':
        'The model has not been fitted yet.',
    'Alt değer / Seviyeler':
        'Low value / Levels',
    'Üst değer':
        'High value',
    'Ölçüm sayısı':
        'Number of measurements',
    'Kısıtlar gerçek birimlerle yazılır; tasarım ve optimum bu bölgenin içinde kalır.':
        'Constraints are written in real units; the design and the optimum stay inside this region.',
    'Model':
        'Model',
    'Merkez noktası':
        'Centre point',
    'Tekrar sayısı':
        'Replicates',
    'Rastgele sıra':
        'Random order',
    'Tasarım henüz oluşturulmadı.':
        'The design has not been created yet.',
    "Model henüz uydurulmadı: Analiz sayfasında 'Modeli uydur' düğmesine basın.":
        "The model has not been fitted yet: press the 'Fit model' button on the Analysis page.",
    'Hiçbir yanıt için amaç seçilmedi.':
        'No goal was selected for any response.',
    '<h3>Hata olasılığı (Monte Carlo)</h3>':
        '<h3>Probability of failure (Monte Carlo)</h3>',
    '<h3>Sweet spot</h3>':
        '<h3>Sweet spot</h3>',
    'Oluşturulma: {0:%d.%m.%Y %H:%M}   ·   {APP_NAME} {__version__}':
        'Created: {0:%d.%m.%Y %H:%M}   ·   {APP_NAME} {__version__}',
    'henüz oluşturulmadı':
        'not created yet',
    'Hata olasılığı':
        'Probability of failure',
    'No':
        'No',
    'Optimumdaki değer':
        'Value at the optimum',
    'Durum':
        'Status',
    'Ayar':
        'Setting',
    'Ölçüt':
        'Criterion',
    '<table class="t" cellspacing="0" cellpadding="3"><tr><th>Değerlendirme</th><th>R2 ≥ 0,5</th><th>Q2 ≥ 0,5</th><th>Geçerlilik ≥ 0,25</th><th>Tekrarlanabilirlik ≥ 0,5</th></tr>':
        '<table class="t" cellspacing="0" cellpadding="3"><tr><th>Assessment</th><th>R2 ≥ 0.5</th><th>Q2 ≥ 0.5</th><th>Validity ≥ 0.25</th><th>Reproducibility ≥ 0.5</th></tr>',
    'Hata olasılığı hesaplanmadı (Monte Carlo kapalı).':
        'The probability of failure was not calculated (Monte Carlo is off).',
    'Kontur ve sweet spot grafikleri için en az iki sürekli faktör gerekir.':
        'At least two continuous factors are needed for the contour and sweet spot charts.',
    "Optimizasyon henüz çalıştırılmadı: Optimizasyon sayfasında 'Optimize et' düğmesine basın.":
        "The optimisation has not been run yet: press the 'Optimise' button on the Optimisation page.",
    'Adsız proje':
        'Untitled project',
    '{0}, {1} deney':
        '{0}, {1} runs',
    'Deney sayısı':
        'Number of runs',
    'Model terimi sayısı':
        'Number of model terms',
    'D-verimlilik (%)':
        'D-efficiency (%)',
    'G-verimlilik (%)':
        'G-efficiency (%)',
    'Ort. tahmin varyansı':
        'Avg. prediction variance',
    'Çözünürlük':
        'Resolution',
    'Model: {0}; yöntem: {1}; çapraz doğrulama: {2}; inceltme: {3}.':
        'Model: {0}; method: {1}; cross-validation: {2}; thinning: {3}.',
    'açık':
        'on',
    'kapalı':
        'off',
    'Veri olmadığı için modellenmedi: ':
        'Not modelled because there is no data: ',
    'Toplam istenebilirlik: {0:.2f} (0 = tüm hedefler karşılandı, -100 = sınırda, daha düşük = sınır dışında).':
        'Overall desirability: {0:.2f} (0 = all goals met, -100 = at the limit, lower = outside the limits).',
    'Sınır dışına çıkma olasılığı (%)':
        'Probability of falling outside the limits (%)',
    'Rapor dosyası yazılamadı: {path}\nDosya başka bir programda açık olabilir veya klasöre yazma izniniz yok.':
        'The report file could not be written: {path}\nThe file may be open in another program or you may have no permission to write to the folder.',
    '{0}, {1} deney (içe aktarılmış tablo)':
        '{0}, {1} runs (imported table)',
    "Çalışma tablosunun ilk {REPORT_ROWS} deneyi gösterildi (toplam {0}). Tablonun tamamı için Çalışma Tablosu sayfasında 'Dışa aktar (Excel/CSV)' kullanın.":
        "The first {REPORT_ROWS} runs of the worksheet are shown (of {0} in total). For the whole table use 'Export (Excel/CSV)' in the Worksheet page.",
    "{excluded} deney 'Hariç' işaretli: modele katılmadı.":
        "{excluded} runs are marked 'Exclude': they did not take part in the model.",
    '<h3>Kontur grafiği: {0}</h3>':
        '<h3>Contour plot: {0}</h3>',
    'yok (yalnızca artık gürültüsü)':
        'none (residual noise only)',
    'Kısıt dışına düşen simülasyonların oranı: %{0:.2f} (bu simülasyonlar hata sayıldı).':
        'Share of simulations that fell outside the constraints: {0:.2f}% (these simulations were counted as failures).',
    "Tüm hedeflerin karşılandığı bölge, çizilen alanın %{share:.1f}'i.":
        'The region where all goals are met is {share:.1f}% of the plotted area.',
    'Toplam: %{0:.2f} (± %{1:.2f}), {2} simülasyon. Faktör sapmaları: ':
        'Total: {0:.2f}% (± {1:.2f}%), {2} simulations. Factor spreads: ',
    'Başlangıç':
        'Start',
    'Yeni tasarım\n(sihirbaz)':
        'New design\n(wizard)',
    'Proje aç...':
        'Open project...',
    'Örnek proje':
        'Example project',
    'Henüz kayıtlı proje yok. Kaydettiğiniz veya açtığınız projeler burada listelenir; açmak için çift tıklayın.':
        'There are no saved projects yet. Projects you save or open are listed here; double-click to open one.',
    'Nasıl çalışır?':
        'How does it work?',
    "CSV dosyasının karakter kodlaması tanınamadı (UTF-8, Windows-1254 veya Windows-1252 olmalı). Dosyayı Excel'de 'CSV UTF-8' olarak kaydedip yeniden deneyin.":
        "The character encoding of the CSV file was not recognised (it must be UTF-8, Windows-1254 or Windows-1252). Save the file in Excel as 'CSV UTF-8' and try again.",
    'Tabloda başlık satırı ve en az bir veri satırı olmalı.':
        'The table must have a header row and at least one data row.',
    "Excel dosyası açılamadı: {0}. Dosya bozuk ya da gerçek bir Excel (.xlsx) dosyası değil (örneğin uzantısı değiştirilmiş bir CSV). Excel'de açıp .xlsx olarak yeniden kaydedin veya CSV olarak içe aktarın.":
        'The Excel file could not be opened: {0}. The file is damaged or not a real Excel (.xlsx) file (for example a CSV with a changed extension). Open it in Excel and save it again as .xlsx, or import it as CSV.',
    "Satır {n}: '{0}' değeri ({1!r}) bu nitel faktörün seviyelerinden biri değil: {shown}.\nDeğeri düzeltin veya Faktörler sayfasında seviyeyi ekleyin.":
        "Row {n}: the value '{0}' ({1!r}) is not one of the levels of this qualitative factor: {shown}.\nCorrect the value or add the level in the Factors page.",
    '.\nSütun başlıkları faktör adlarıyla aynı olmalı.':
        '.\nThe column headers must be the same as the factor names.',
    "Eski Excel biçimi (.xls) desteklenmiyor: {0}. Dosyayı Excel'de .xlsx veya CSV olarak kaydedip yeniden deneyin.":
        'The old Excel format (.xls) is not supported: {0}. Save the file as .xlsx or CSV in Excel and try again.',
    'İçe aktarılan tabloda şu faktör sütunları yok: ':
        'The imported table lacks these factor columns: ',
    "Satır {n}: '{0}' ({col}) değeri 1 veya daha büyük bir tam sayı olmalı (bulunan: {1!r}).\nSütunu düzeltin veya silin; boş bırakılırsa satır numarası kullanılır.":
        "Row {n}: the value '{0}' ({col}) must be an integer of 1 or more (found: {1!r}).\nCorrect or delete the column; if left empty the row number is used.",
    'Dosya bulunamadı: {path}':
        'File not found: {path}',
    "Dosya okunamadı: {0}. Erişim izni yok veya dosya başka bir programda (örneğin Excel'de) açık.":
        'The file could not be read: {0}. No access permission, or the file is open in another program (for example Excel).',
    'Dosya okunamadı: {0}. Dosya bozuk veya desteklenmeyen bir biçimde.':
        'The file could not be read: {0}. The file is damaged or in an unsupported format.',
    "İçe aktarılan tabloda '{0}' ve '{h}' sütunları aynı sütunu ({key}) gösteriyor. Birini silin veya yeniden adlandırın.":
        "In the imported table the columns '{0}' and '{h}' refer to the same column ({key}). Delete or rename one of them.",
    'Şu sütunlar hiçbir faktör veya yanıtla eşleşmedi ve alınmadı: ':
        'These columns matched no factor or response and were not taken: ',
    'Tabloda şu yanıt sütunları yok; boş bırakıldı: ':
        'The table lacks these response columns; they were left empty: ',
    'Satır {n}: Dahil/Hariç değeri anlaşılamadı ({v!r}); 1/0, Dahil/Hariç veya Incl/Excl yazın.':
        'Row {n}: the Include/Exclude value was not understood ({v!r}); write 1/0, Include/Exclude or Incl/Excl.',
    "Satır {n}: '{0}' değeri sayı değil ({v!r}).":
        "Row {n}: the value '{0}' is not a number ({v!r}).",
    '{0}. sütun (başlıksız)':
        'Column {0} (no header)',
    "Satır {n}: '{0}' nitel faktörünün hücresi boş. Her deney için seviyelerden birini girin: {shown}.":
        "Row {n}: the cell of the qualitative factor '{0}' is empty. Enter one of the levels for every run: {shown}.",
    "Satır {n}: '{0}' faktörünün hücresi boş. Her deney için faktörün ayarını sayı olarak girin.":
        "Row {n}: the cell of the factor '{0}' is empty. Enter the factor setting as a number for every run.",
    "Satır {n}: '{0}' değeri sayı değil ({1!r}).":
        "Row {n}: the value '{0}' is not a number ({1!r}).",
    '&Tema':
        '&Theme',
    'Komut ara (Ctrl+Q)':
        'Search commands (Ctrl+Q)',
    'Menü komutlarını ara: yazın, listeden seçin, komut çalışsın (Ctrl+Q).':
        'Search the menu commands: type, pick from the list and the command runs (Ctrl+Q).',
    'Bu komut şu an kullanılamıyor.':
        'This command is not available right now.',
    '&Kısayollar':
        '&Shortcuts',
    'Klavye kısayolları':
        'Keyboard shortcuts',
    'Kısayolu olan menü komutları listelenir; Ctrl+Q komut aramasını açar.':
        'Lists the menu commands that have a shortcut; Ctrl+Q opens the command search.',
    'Tasarım: {}':
        'Design: {}',
    'Deney: {}':
        'Runs: {}',
    '{}: R2 {} · R2 düz. {}':
        '{}: R2 {} · Adj. R2 {}',
    'Model: -':
        'Model: -',
    'Kaydedildi':
        'Saved',
    '● Kaydedilmemiş değişiklik':
        '● Unsaved changes',
    'Hesaplama iptal edildi; proje değişmedi.':
        'The calculation was cancelled; the project did not change.',
    'İptal edilen hesaplama durduruluyor; birkaç saniye sonra yeniden deneyin.':
        'The cancelled calculation is being stopped; try again in a few seconds.',
    'İptal edilen hesaplama durduruluyor; durunca tasarım karşılaştırması kendiliğinden başlayacak.':
        'The cancelled calculation is being stopped; the design comparison will start by itself when it has stopped.',
    "Tasarım karşılaştırması iptal edildi. Listeyi hesaplamak için 'Yeniden hesapla' düğmesine basın.":
        "The design comparison was cancelled. Press 'Recalculate' to compute the list.",
    'Tasarım oluşturma iptal edildi; proje değişmedi.':
        'Design creation was cancelled; the project did not change.',
    'Kısıt dışı bölge (taralı)':
        'Region outside the constraints (hatched)',
    'Taralı alan proje kısıtlarının dışında kalıyor (deney bölgesinin dışı); eksende olmayan faktörler sabit değerlerinde alındı.':
        'The hatched area lies outside the project constraints (outside the experimental region); factors not on the axes were taken at their held values.',
    'Bu eksenler ve sabit değerlerle grafiğin tamamı kısıtların dışında kalıyor; sabit tutulan faktörlerin değerlerini kısıtlara uyacak şekilde değiştirin.':
        'With these axes and held values the whole chart lies outside the constraints; change the held factor values so that they satisfy the constraints.',
    'Kısıtlar geçersiz olduğu için kısıt dışı bölge gösterilmiyor: ':
        'The region outside the constraints is not shown because the constraints are invalid: ',
    'Fareyle sürükleyerek döndürün.':
        'Drag with the mouse to rotate.',
    'Fareyi grafiğin üzerinde gezdirin: o noktanın tahmini gösterilir.':
        'Move the mouse over the chart: the prediction at that point is shown.',
    'Çubuk kritik çizgiyi aşarsa terim %5 düzeyinde anlamlıdır.':
        'If a bar passes the critical line the term is significant at the 5% level.',
    'Diğer faktörler tasarım merkezinde sabit: ':
        'Other factors held at the design centre: ',
    'Yüzey ve kontur grafikleri için en az iki sürekli faktör gerekir.':
        'At least two continuous factors are needed for the surface and contour charts.',
    "Bu model Pareto grafiği için gereken t değerlerini içermiyor (eski bir sürümle uydurulmuş): 'Modeli uydur' ile yeniden uydurun.":
        "This model lacks the t values needed for the Pareto chart (it was fitted with an older version): fit again with 'Fit model'.",
    'Modelde yalnızca sabit terim var: Pareto grafiği çizilecek terim yok.':
        'The model has only the constant term: there is no term to draw in the Pareto chart.',
    'Kritik t = {}':
        'Critical t = {}',
    'Kritik t hesaplanamadı (artık serbestlik derecesi yok)':
        'The critical t could not be calculated (no residual degrees of freedom)',
    '+{} terim daha':
        '+{} more terms',
    'Standartlaştırılmış etki |t|':
        'Standardised effect |t|',
    'Tahmin: {}':
        'Prediction: {}',
    'İstenebilirlik (0 - 1)':
        'Desirability (0 - 1)',
    'Optimumda, 0 - 1 ölçeğinde: 1 = tüm hedefler tam karşılandı. Ham puan Optimizasyon sayfasındadır.':
        'At the optimum, on a 0 - 1 scale: 1 = all goals fully met. The raw score is on the Optimisation page.',
    'İstenebilirlik (0 - 1 ölçeği): {} (1 tüm hedeflerin tam karşılandığı anlamına gelir).':
        'Desirability (0 - 1 scale): {} (1 means all goals are fully met).',
    'Aday nokta sınırı ({cap}) dolduğu için kısıtlı bölgenin {n} köşe noktası aday kümeye alınmadı.':
        'Because the candidate point limit ({cap}) was reached, {n} vertices of the constrained region were not added to the candidate set.',
    'Kısıt sayısı bu faktör sayısı için çok yüksek: kısıtlı bölgenin köşe noktaları aday kümeye eklenmedi (sınır: {cap} denklem sistemi); tasarım ızgara ve kesim noktalarından seçildi.':
        'The number of constraints is too high for this number of factors: the vertices of the constrained region were not added to the candidate set (limit: {cap} equation systems); the design was chosen from the grid and edge points.',
    'Full Fac (karışık seviye)':
        'Full Fac (mixed level)',
    "<p>Soldan bir yanıt seçin, sağda o yanıtın modelinde kalacak terimleri işaretleyin. Her yanıtın kendi modeli olabilir. Anlamsız terimleri çıkarmak Q2'yi genellikle artırır; bir etkileşim veya kare terimi kalıyorsa ilgili ana etkiler de kalmalıdır. <b>Tümünü geri al</b> bütün yanıtları 'Model:' ayarına döndürür. Değişiklik Düzen → Geri al ile geri alınabilir.</p>":
        "<p>Select a response on the left and tick on the right the terms that stay in the model of that response. Every response can have its own model. Removing meaningless terms usually raises Q2; if an interaction or square term stays, the related main effects should stay too. <b>Undo all</b> returns all responses to the 'Model:' setting. The change can be undone with Edit → Undo.</p>",
    "<ol><li><b>Yeni tasarım</b> sihirbazında amacı, ölçeceğiniz yanıtları ve faktörleri tanımlayın, önerilen tasarımı seçin.</li><li><b>Çalışma tablosu</b> açılır: deneyleri Çalışma Sırası'na göre yapın ve sonuçları yeşil başlıklı yanıt sütunlarına girin.</li><li><b>Analiz</b> sayfasında modeli uydurun, <b>Optimizasyon</b> sayfasında en iyi ayarları bulun, <b>Rapor</b> ile kaydedin.</li></ol><p>Soldaki proje ağacından her sayfaya ulaşabilirsiniz. Ctrl+Z son değişikliği geri alır, F1 açık sayfanın yardımını gösterir.</p>":
        '<ol><li>In the <b>New design</b> wizard define the objective, the responses you will measure and the factors, and choose the recommended design.</li><li>The <b>Worksheet</b> opens: do the runs in the Run Order and enter the results in the green-headed response columns.</li><li>Fit the model in the <b>Analysis</b> page, find the best settings in the <b>Optimisation</b> page, and save with <b>Report</b>.</li></ol><p>You can reach every page from the project tree on the left. Ctrl+Z undoes the last change, F1 shows the help of the open page.</p>',
    'Hızlı Başlangıç':
        'Quick Start',
    'İpucu':
        'Tip',
    'Bir tasarım kartına tıklayın: faktörleriniz ve yanıtlarınız hazırsa tasarım hemen oluşturulur, değilse sihirbaz açılır. Soldaki ağaçtan her sayfaya ulaşabilir, Ctrl+Z ile son değişikliği geri alabilirsiniz.':
        'Click a design card: if your factors and responses are ready the design is created at once, otherwise the wizard opens. You can reach every page from the tree on the left and undo the last change with Ctrl+Z.',
    'Bu ipucunu Görünüm menüsünden yeniden gösterebilirsiniz.':
        'You can show this tip again from the View menu.',
    'Anladım':
        'Got it',
    'Seçili':
        'Selected',
    'Çalışma tablosunda girilmiş ölçümler var. Yeni tasarım tablonun yerini alacak ve ölçümler silinecek (Düzen → Geri al ile geri alınabilir). Devam edilsin mi?':
        'The worksheet holds measurements you entered. The new design will replace the table and the measurements will be deleted (can be undone with Edit → Undo). Continue?',
    'Tasarımı oluşturur (Düzen > Geri al ile geri alınır). Faktör ve yanıt yoksa sihirbaz açılır.':
        'Creates the design (undo with Edit > Undo). If there are no factors and responses the wizard opens.',
    'Son kullanılan projeler':
        'Recent projects',
    'Optimum sonuçları':
        'Optimum results',
    'Faktörlerin en iyi ayarı ve bu ayarda tahmin edilen yanıtlar.':
        'The best setting of the factors and the responses predicted at that setting.',
    'Ham uzaklık puanı':
        'Raw distance score',
    'Ham puan: 0 = tüm hedefler tam karşılandı, -100 = sınırda, daha düşük = sınır dışında.':
        'Raw score: 0 = all goals fully met, -100 = at the limit, lower = outside the limits.',
    '0 - 1 ölçeği: aynı sonuç, 1 = tüm hedefler tam karşılandı.':
        '0 - 1 scale: the same result, 1 = all goals fully met.',
    'En iyi faktör ayarları':
        'Best factor settings',
    'Tahmin edilen yanıtlar':
        'Predicted responses',
    'Optimum: ham uzaklık puanı {}, istenebilirlik (0 - 1) {}':
        'Optimum: raw distance score {}, desirability (0 - 1) {}',
    "Optimizasyon henüz çalıştırılmadı: 'Optimize et' düğmesine basın.":
        "The optimisation has not been run yet: press the 'Optimise' button.",
    'Deney çalışma tablosu':
        'Experiment worksheet',
    '{} deney · {} faktör · {} yanıt':
        '{} runs · {} factors · {} responses',
    'Adım {} / {}':
        'Step {} / {}',
    'Önizleme':
        'Preview',
    'Çalışma tablosu (ilk {} satır)':
        'Worksheet (first {} rows)',
    'Optimizasyon özeti':
        'Optimisation summary',
    '+{} satır daha (Çalışma Tablosu sayfasında)':
        '+{} more rows (in the Worksheet page)',
    'Deney':
        'Run',
    'Önizleme grafiği çizilemedi.':
        'The preview chart could not be drawn.',
    'Grafik için önce Analiz sayfasında modeli uydurun.':
        'For the chart, first fit the model in the Analysis page.',
    'Örnek projeler':
        'Example projects',
    'Yapay (tanıtım amaçlı) verilerle dört hazır proje. Proje arayüz dilinde açılır; model ve optimizasyon kendiliğinden hesaplanır.':
        'Four ready projects with artificial (demonstration) data. The project opens in the interface language; the model and optimisation are calculated automatically.',
    '{} faktör · {} deney · {}':
        '{} factors · {} runs · {}',
    'Örnek projeyi arayüz dilinde açar (dosyası yoksa İngilizce açılır).':
        'Opens the example project in the interface language (in English if there is no file for it).',
    'Yapay örnek veri: bu proje yalnızca tanıtım amaçlıdır; veriler gerçek bir deneyden alınmamıştır.':
        'Synthetic example data: this project is for illustration only; the data does not come from a real experiment.',
    'Örnek proje hesaplanıyor (model ve optimizasyon)...':
        'Calculating the example project (model and optimisation)...',
    'Örnek proje hazır: model ve optimizasyon hesaplandı. Kaydetmek isterseniz Farklı kaydet ile yeni bir dosya seçin.':
        'The example project is ready: the model and optimisation were calculated. To save it, choose a new file with Save as.',
    'Örnek proje hesaplanamadı':
        'The example project could not be calculated',
    'Sistem':
        'System',
    'Açık':
        'Light',
    'Koyu':
        'Dark',
    "Windows'un uygulama modunu (açık / koyu) izler; uygulama açılırken okunur.":
        'Follows the Windows app mode (light / dark); read when the application starts.',
    'Açık renk tema: açık zemin, koyu yazı.':
        'Light theme: light background, dark text.',
    'Koyu renk tema: koyu zemin, açık yazı.':
        'Dark theme: dark background, light text.',
    'Stüdyo':
        'Studio',
    'Stüdyo teması: sıcak antrasit zemin, fildişi yazı, bronz vurgu.':
        'Warm charcoal theme: ivory text, bronze accents.',
    'Canlı':
        'Vivid',
    'Canlı tema: lavanta zemin, beyaz kartlar, mor başlık bandı ve canlı vurgular (varsayılan).':
        'Vivid theme: lavender background, white cards, a violet header band and lively accents (the default).',
    '&Dosya':
        '&File',
    'Dü&zen':
        '&Edit',
    '&Tasarım':
        '&Design',
    '&Analiz':
        '&Analysis',
    '&Optimizasyon':
        '&Optimisation',
    '&Rapor':
        '&Report',
    '&Görünüm':
        '&View',
    '&Yardım':
        '&Help',
    'Komut':
        'Command',
    'Kısayol':
        'Shortcut',
    'Tam faktöriyel':
        'Full factorial',
    'Kesirli faktöriyel':
        'Fractional factorial',
    'Merkezi kompozit (CCD)':
        'Central composite (CCD)',
    'Doğrusal':
        'Linear',
    'Etkileşimli':
        'Interaction',
    'Kuadratik':
        'Quadratic',
    'CCF (yüzey merkezli)':
        'CCF (face-centred)',
    'CCC (dairesel)':
        'CCC (circumscribed)',
    'CCI (iç)':
        'CCI (inscribed)',
    'MLR (çoklu doğrusal regresyon)':
        'MLR (multiple linear regression)',
    'PLS (kısmi en küçük kareler)':
        'PLS (partial least squares)',
    'Birini dışarıda bırak (LOO)':
        'Leave one out (LOO)',
    'k-katlı gruplar':
        'k-fold groups',
    'Normal (sd)':
        'Normal (sd)',
    'Düzgün (±yarı genişlik)':
        'Uniform (±half-width)',
    'Üçgen (±yarı genişlik)':
        'Triangular (±half-width)',
    'Faktöriyel':
        'Factorial',
    'Merkez':
        'Centre',
    'Eksenel':
        'Axial',
    'Kenar':
        'Edge',
    'Optimal':
        'Optimal',
    'Tarama':
        'Screening',
    'Kesir':
        'Fraction',
    'İçe aktarılmış':
        'Imported',
    'Nicel (sürekli)':
        'Quantitative (continuous)',
    'Tasarım seç':
        'Choose design',
    'Özet':
        'Summary',
    'Sistem karakterizasyonu':
        'System characterisation',
    'Optimizasyon (RSM)':
        'Optimisation (RSM)',
    'Sağlamlık doğrulama':
        'Robustness verification',
    'Sağlamlık\ndoğrulama':
        'Robustness\nverification',
    'Tarama, bir araştırmanın ilk aşamasıdır: amaç önemli nicel faktörleri ayıklamak ve nitel faktörlerin en iyi ayarını bulmaktır. Tarama tasarımlarında varsayılan model doğrusaldır; isterseniz etkileşim terimleri eklenebilir.\nTarama, sistem karakterizasyonu veya optimizasyona geçmeden önce problemi sadeleştirir.':
        'Screening is the first stage of an investigation: the aim is to sort out the important quantitative factors and to find the best setting of the qualitative factors. In screening designs the default model is linear; interaction terms can be added if you wish.\nScreening simplifies the problem before moving on to system characterisation or optimisation.',
    'Sistem karakterizasyonu, tüm iki faktörlü etkileşimleri içeren modellerle sistemin davranışını anlamayı hedefler. En etkili nicel faktörler ve nitel ayarlar incelenir; makul bir deney sayısı için tercihen altıdan az faktör. Elde edilen modeller ayar noktası kararlarında kullanılabilir.\nÖnce bir tarama tasarımı yapılması önerilir.':
        'System characterisation aims to understand the behaviour of the system with models that contain all two-factor interactions. The most influential quantitative factors and the qualitative settings are studied; for a reasonable number of runs preferably fewer than six factors. The resulting models can be used for set-point decisions.\nA screening design is recommended first.',
    'Optimizasyon / yanıt yüzeyi yöntemi (RSM), kuadratik modellerle yanıtları optimize etmeyi veya çelişen hedefler arasında en iyi uzlaşmayı bulmayı amaçlar. Tasarım, optimizasyon ve tasarım uzayı için kullanılabilecek iyi tahmin modellerine odaklanır.\nBirden çok hedef birleştirilebilir (maksimize, minimize veya bir aralıkta tutma).\nOptimizasyon çalışmaları çoğunlukla iki ile beş nicel faktörle yapılır; nitel faktörlerin en iyi ayarı genellikle taramada belirlenmiştir.':
        'Optimisation / response surface methodology (RSM) aims to optimise responses with quadratic models or to find the best compromise between conflicting goals. The design focuses on good prediction models that can be used for optimisation and the design space.\nSeveral goals can be combined (maximise, minimise or keep within a range).\nOptimisation studies are mostly done with two to five quantitative factors; the best setting of the qualitative factors has usually been found in screening.',
    'Sağlamlık doğrulama, seçilmiş bir çalışma noktasında faktörlerdeki küçük sapmaların yanıtları şartname dışına çıkarıp çıkarmadığını sınar. Faktörler dar aralıklarda değiştirilir; doğrusal model ve az deneyli tasarımlar (Frac Fac Res III, Plackett-Burman) kullanılır.':
        'Robustness verification tests whether small deviations in the factors at a chosen working point push the responses out of specification. The factors are varied in narrow ranges; a linear model and designs with few runs (Frac Fac Res III, Plackett-Burman) are used.',
    'Önerilen':
        'Recommended',
    'Alternatif':
        'Alternative',
    'Kriter karşılanmadı':
        'Criterion not met',
    'Tam faktöriyel: seviyelerin tüm kombinasyonları (nicel faktör 2 seviyede, nitel faktör tüm seviyelerinde). Ana etkiler ve tüm etkileşimler birbirinden ayrı tahmin edilir.':
        'Full factorial: all combinations of the levels (a quantitative factor at 2 levels, a qualitative factor at all its levels). Main effects and all interactions are estimated separately from each other.',
    "Kesirli faktöriyel: tam faktöriyelin dengeli bir alt kümesi (iki seviye). Çözünürlük III'te ana etkiler iki faktörlü etkileşimlerle, IV'te etkileşimler kendi aralarında karışır. 2'den fazla seviyeli nitel faktörle kullanılamaz.":
        'Fractional factorial: a balanced subset of the full factorial (two levels). In resolution III main effects are confounded with two-factor interactions, in IV interactions are confounded among themselves. Cannot be used with a qualitative factor of more than 2 levels.',
    'Kesirli faktöriyel, çözünürlük V veya üstü: ana etkiler ve tüm iki faktörlü etkileşimler birbirinden ayrı (karışmasız) tahmin edilir.':
        'Fractional factorial, resolution V or higher: main effects and all two-factor interactions are estimated separately from each other (not confounded).',
    "Plackett-Burman: çok sayıda faktörden önemli olanları en az deneyle ayıklayan tarama tasarımı; yalnızca ana etkiler, iki seviye (2'den fazla seviyeli nitel faktörle kullanılamaz).":
        'Plackett-Burman: a screening design that sorts the important factors out of many with the fewest runs; main effects only, two levels (cannot be used with a qualitative factor of more than 2 levels).',
    'D-Optimal: bilgisayarla seçilen tasarım; verilen deney sayısında katsayı belirsizliğini en aza indirir. Nitel faktörler, kısıtlı bölgeler ve sınırlı deney bütçesi için uygundur.':
        'D-Optimal: a computer-selected design; for the given number of runs it minimises the uncertainty of the coefficients. Suitable for qualitative factors, constrained regions and a limited experiment budget.',
    'CCF (yüzey merkezli kompozit): faktöriyel köşeler + küp yüzlerinde eksenel noktalar + merkez; her faktör 3 seviyede ve aralığın içinde kalır.':
        'CCF (face-centred composite): factorial corners + axial points on the faces of the cube + centre; every factor at 3 levels and within the range.',
    'CCC (dairesel kompozit): eksenel noktalar küpün dışında (±α, dönüşlü); 5 seviye. Eksenel noktalar faktör aralığını aşar, bunun uygulanabilir olduğundan emin olun.':
        'CCC (circumscribed composite): axial points outside the cube (±α, rotatable); 5 levels. The axial points exceed the factor range, so make sure this is feasible.',
    'BBD (Box-Behnken): her faktör 3 seviyede, köşe noktaları yok; uç kombinasyonlardan kaçınır. En az 3 faktör gerekir.':
        'BBD (Box-Behnken): every factor at 3 levels, no corner points; avoids extreme combinations. At least 3 factors are needed.',
    'Full Fac (2 seviye)':
        'Full Fac (2 levels)',
    'uygulanamaz':
        'not applicable',
    '<p><b>Amaç</b>: çalışmanızın amacını seçin. Seçime göre önerilen model ve tasarımlar değişir: tarama (doğrusal), sistem karakterizasyonu (etkileşimli), optimizasyon (kuadratik), sağlamlık (doğrulama).</p>':
        '<p><b>Goal</b>: choose the objective of your study. The recommended model and designs change with the choice: screening (linear), system characterisation (interaction), optimisation (quadratic), robustness (verification).</p>',
    "<p><b>Yanıtlar</b>: ölçeceğiniz sonuçları girin. 'Ekle...' satırına ad yazmak veya <b>Yeni...</b> yeni bir yanıt ekler. Amaç, Min, Hedef ve Maks optimizasyonda kullanılır; sonra da değiştirilebilir.</p>":
        "<p><b>Responses</b>: enter the results you will measure. Typing a name in the 'Add...' row or <b>New...</b> adds a new response. Goal, Min, Target and Max are used in the optimisation; they can be changed later.</p>",
    '<p><b>Faktörler</b>: değiştireceğiniz ayarları girin. Ayarlar sütununa nicel faktör için alt ve üst değeri (ör. 40 – 60), nitel faktör için en az iki seviyeyi virgülle ayırarak (ör. A, B, C) yazın.</p>':
        '<p><b>Factors</b>: enter the settings you will vary. In the Settings column write the low and high value for a quantitative factor (e.g. 40 – 60) and at least two levels separated by commas for a qualitative factor (e.g. A, B, C).</p>',
    "<p><b>Tasarım seç</b>: tablo, amacınıza uyan tasarımları karşılaştırır. <b>Önerilen</b> tasarım seçili gelir. <b>SD</b> artık serbestlik derecesidir (en az 1, tercihen 5+). <b>I-optimallik</b> ortalama tahmin varyansıdır (küçük iyi), <b>koşul sayısı</b> 1'e yakın olmalıdır. Sağdaki panelden merkez noktası ve modeli değiştirebilir, deney sayısına üst sınır koyabilirsiniz.</p>":
        '<p><b>Choose design</b>: the table compares the designs that fit your objective. The <b>Recommended</b> design comes selected. <b>DF</b> is the residual degrees of freedom (at least 1, preferably 5+). <b>I-optimality</b> is the average prediction variance (small is good), the <b>condition number</b> should be close to 1. In the right-hand panel you can change the centre points and the model, and put an upper limit on the number of runs.</p>',
    "<p><b>Özet</b>: seçimlerinizi kontrol edin ve <b>Bitir</b>'e basın. Çalışma tablosu açılır; deneyleri Çalışma Sırası sütunundaki sırayla yapın.</p>":
        '<p><b>Summary</b>: check your choices and press <b>Finish</b>. The worksheet opens; do the runs in the order of the Run Order column.</p>',
    '<p><b>Yeni tasarım</b>: sihirbaz amaç, yanıtlar, faktörler ve tasarım seçimi adımlarıyla sizi yönlendirir; sonunda çalışma tablosu hazır olur.</p>':
        '<p><b>New design</b>: the wizard guides you through the objective, responses, factors and design choice; at the end the worksheet is ready.</p>',
    '<p>Hazır bir örnek: 3 faktörlü kimyasal reaksiyon, tasarım ve (simüle) ölçümlerle. Analiz ve optimizasyonu denemek için.</p>':
        '<p>A ready example: a 3-factor chemical reaction, with a design and (simulated) measurements. To try the analysis and the optimisation.</p>',
    '<p>Projenize bir ad verin ve amaç, malzeme, ölçüm yöntemi gibi notları yazın. Genel bakış projenin durumunu özetler.</p>':
        '<p>Give your project a name and write notes on the objective, material and measurement method. The overview summarises the state of the project.</p>',
    '<p><b>Faktör</b>, deneyde değiştirdiğiniz ayardır (sıcaklık, süre, malzeme...).</p><p><b>Nicel</b> faktör için Ayarlar sütununa en düşük ve en yüksek değeri (ör. 40 – 60) girin. <b>Nitel</b> faktör (ör. tedarikçi A / B / C) için seviyelerin adlarını virgülle ayırarak yazın; iki veya daha fazla seviye olabilir.</p><p>Aralık ne kadar genişse etkiler o kadar net görünür; ama güvenli ve uygulanabilir sınırlar içinde kalın.</p><p><b>Kısıtlar</b>: bazı faktör kombinasyonları yapılamıyorsa (ör. yüksek sıcaklıkta uzun süre) <b>Tasarım → Deney bölgesi kısıtı ekle</b> ile doğrusal bir kısıt girin: her nicel faktörün katsayısı, ≤ veya ≥ ve sınır, gerçek birimlerle (ör. 1 × Sıcaklık + 2 × Süre ≤ 200); tablo bu sayfanın altında görünür. Kısıtlar tasarımı ve optimizasyonu birlikte sınırlar: D-Optimal tasarım yalnızca kısıtlara uyan noktaları seçer, klasik tasarımlar (CCD, faktöriyel...) bir deneyi kısıt dışında kalıyorsa kullanılamaz; optimum her zaman kısıtların içindedir.</p>':
        '<p>A <b>factor</b> is a setting you change in the experiment (temperature, time, material...).</p><p>For a <b>quantitative</b> factor enter the lowest and highest value in the Settings column (e.g. 40 – 60). For a <b>qualitative</b> factor (e.g. supplier A / B / C) write the names of the levels separated by commas; there can be two or more levels.</p><p>The wider the range, the clearer the effects show; but stay within safe and feasible limits.</p><p><b>Constraints</b>: if some factor combinations cannot be run (e.g. a long time at high temperature) enter a linear constraint with <b>Design → Add experimental region constraint</b>: a coefficient for each quantitative factor, ≤ or ≥ and a limit, in real units (e.g. 1 × Temperature + 2 × Time ≤ 200); the table appears under this page. Constraints limit the design and the optimisation together: a D-Optimal design selects only points that satisfy the constraints, classical designs (CCD, factorial...) cannot be used if one of their runs falls outside the constraints; the optimum is always inside the constraints.</p>',
    '<p><b>Yanıt</b>, her deneyde ölçtüğünüz sonuçtur (verim, safsızlık, maliyet...). Her yanıt çalışma tablosunda yeşil başlıklı bir sütun olur. Amaç, Min, Hedef ve Maks optimizasyonda kullanılır.</p>':
        '<p>A <b>response</b> is the result you measure in each run (yield, impurity, cost...). Every response becomes a green-headed column in the worksheet. Goal, Min, Target and Max are used in the optimisation.</p>',
    "<p>Deneyleri <b>Çalışma Sırası</b> sütunundaki sırayla yapın ve sonuçları yeşil başlıklı yanıt sütunlarına yazın. Eksik ölçümleri boş bırakabilirsiniz. <b>Dahil/Hariç</b> sütununda <b>Hariç</b> seçilen deney gri görünür ve modele katılmaz. Bir ölçümü yalnızca kendi yanıtının modelinden çıkarmak için hücreyi seçip sağ tıklayın: <b>Yanıttan hariç tut / dahil et</b> (Ctrl+H); hücre üstü çizili görünür. Başlığı <b>=</b> ile başlayan sütun formülle hesaplanır (türetilmiş yanıt) ve elle değiştirilemez.</p><p>Excel'den kopyalayıp Ctrl+V ile yapıştırabilir, .xlsx/.csv içe ve dışa aktarabilirsiniz. Ctrl+Z son değişikliği geri alır, Ctrl+Y yineler.</p>":
        '<p>Do the runs in the order of the <b>Run Order</b> column and write the results in the green-headed response columns. You may leave missing measurements empty. A run set to <b>Exclude</b> in the <b>Include/Exclude</b> column is greyed out and does not take part in the model. To remove a measurement only from the model of its own response, select the cell and right-click: <b>Exclude from response / include</b> (Ctrl+H); the cell is shown struck through. A column whose header starts with <b>=</b> is calculated by a formula (derived response) and cannot be changed by hand.</p><p>You can copy from Excel and paste with Ctrl+V, and import and export .xlsx/.csv. Ctrl+Z undoes the last change, Ctrl+Y redoes it.</p>',
    "<p>Her yanıt için bir regresyon modeli uydurulur. Dört çubuk modelin kalitesini gösterir:</p><ul><li><b>R2</b> (uyum): 1'e yakın olmalı.</li><li><b>Q2</b> (tahmin gücü): 0,5'in üzeri iyi; R2 ile farkı 0,3'ten küçük olmalı.</li><li><b>Model geçerliliği</b>: 0,25'in üzeri.</li><li><b>Tekrarlanabilirlik</b>: 0,5'in üzeri.</li></ul><p><b>Katsayı grafiği</b>: mavi çubuklar anlamlı etkilerdir (güven aralığı sıfırı içermiyor); gri olanlar gürültüden ayırt edilemez.</p>":
        '<p>A regression model is fitted for each response. Four bars show the quality of the model:</p><ul><li><b>R2</b> (fit): should be close to 1.</li><li><b>Q2</b> (predictive power): above 0.5 is good; the difference from R2 should be smaller than 0.3.</li><li><b>Model validity</b>: above 0.25.</li><li><b>Reproducibility</b>: above 0.5.</li></ul><p><b>Coefficient chart</b>: blue bars are significant effects (the confidence interval does not contain zero); grey ones cannot be told apart from noise.</p>',
    'Tasarımın amacı':
        'Objective of the design',
    'Yanıtları tanımlayın':
        'Define the responses',
    'Faktörleri tanımlayın':
        'Define the factors',
    'Model ve tasarım seçin':
        'Choose the model and design',
    'Deneyin amacına göre uygun tasarım ailesi önerilir.':
        'A suitable design family is recommended for the objective of the experiment.',
    'Ölçeceğiniz yanıtları, birimlerini ve hedeflerini girin.':
        'Enter the responses you will measure, their units and goals.',
    'Değiştireceğiniz faktörleri ve sınırlarını girin.':
        'Enter the factors you will vary and their limits.',
    'Aday tasarımları karşılaştırın ve birini seçin.':
        'Compare the candidate designs and choose one.',
    'Seçimi gözden geçirin; Bitir ile çalışma tablosu oluşturulur.':
        'Review the choice; Finish creates the worksheet.',
    'Grafikler':
        'Charts',
    'Yanıt yüzeyi, kontur, Pareto ve gözlenen - tahmin grafikleri.':
        'Response surface, contour, Pareto and observed - predicted charts.',
    'Varyans analizi tablosu.':
        'The analysis of variance table.',
    'Katsayı grafiği ve tablosu.':
        'The coefficient chart and table.',
    'Tanı':
        'Diagnostics',
    'Uyum özeti, artık grafiği, özet tablosu ve model inceltme geçmişi.':
        'Summary of fit, residual chart, summary table and the model thinning history.',
    "2'den fazla seviyeli nitel faktörle kullanılamaz (iki seviyeli tasarım)":
        'Cannot be used with a qualitative factor of more than 2 levels (two-level design)',
    'nitel faktörle kullanılamaz':
        'cannot be used with a qualitative factor',
    'en az 3 faktör gerekir':
        'at least 3 factors are needed',
    'en az 2 faktör gerekir':
        'at least 2 factors are needed',
    'kısıt varken yalnızca D-Optimal kullanılabilir':
        'only D-Optimal can be used when there are constraints',
    'bazı deneyleri kısıtların dışında kalıyor (kısıtlı bölgede D-Optimal kullanın)':
        'some runs fall outside the constraints (use D-Optimal in the constrained region)',
    'bu faktör sayısı için uygun kesir yok':
        'there is no suitable fraction for this number of factors',
    'aday nokta sayısı çok büyük':
        'the number of candidate points is too large',
    'deney sayısı çok büyük':
        'the number of runs is too large',
    'kısıtlı bölge faktör aralıklarına göre çok küçük (aralıkları daraltın)':
        'the constrained region is too small relative to the factor ranges (narrow the ranges)',
    'kısıtlı bölge bu modeli desteklemiyor':
        'the constrained region does not support this model',
    'model bu tasarımla tahmin edilemez':
        'the model cannot be estimated with this design',
    'artık serbestlik derecesi yetersiz':
        'not enough residual degrees of freedom',
    'maks. deney sayısını aşıyor':
        'exceeds the maximum number of runs',
    'güç, istenen en düşük değerin altında':
        'the power is below the required minimum',
    'Tam Faktöriyel':
        'Full Factorial',
    'Her düzey birleşimi denenir; etkileşimleri açıkça ayırır.':
        'Every level combination is run; interactions are separated clearly.',
    'Köşe noktası yok; 3 veya daha fazla faktörde ikinci derece model.':
        'No corner points; a second-order model for 3 or more factors.',
    'Merkezi Bileşik':
        'Central Composite',
    'Yüzey merkezli (CCF) ikinci derece model; optimizasyon için önerilir.':
        'Face-centred (CCF) second-order model; recommended for optimisation.',
    'Güç (%) - bizim tanımımız':
        'Power (%) - our definition',
    "Bir model katsayısı artık standart sapma kadar büyükse (kodlu birimde 1σ), iki yönlü t-testinin bu etkiyi α = 0,05 düzeyinde anlamlı bulma olasılığı. Sabit dışındaki terimlerin en küçüğü gösterilir; artık serbestlik derecesi yoksa '-'.":
        "The probability that a two-sided t-test finds a model coefficient significant at the α = 0.05 level when the coefficient is as large as the residual standard deviation (1σ in coded units). The smallest of the non-constant terms is shown; '-' if there are no residual degrees of freedom.",
    '%80 veya üstü. Düşükse gerçek bir etki gözden kaçabilir: deney sayısını artırın.':
        '80% or more. If it is low a real effect may be missed: increase the number of runs.',
    'R2 (uyum)':
        'R2 (fit)',
    'Modelin ölçülen değerlerdeki değişimin ne kadarını açıkladığı (0-1).':
        'How much of the variation in the measured values the model explains (0-1).',
    "1'e yakın. 0,5'in altı zayıf bir modeldir. Tek başına yeterli değildir: Q2'ye de bakın.":
        'Close to 1. Below 0.5 is a weak model. It is not enough on its own: look at Q2 too.',
    'R2 düzeltilmiş':
        'Adjusted R2',
    'Terim sayısına göre düzeltilmiş R2; gereksiz terim eklemek onu düşürür.':
        'R2 corrected for the number of terms; adding unnecessary terms lowers it.',
    "R2'ye yakın olmalı. R2'den çok düşükse modelde gereksiz terimler vardır.":
        'Should be close to R2. If much lower than R2 the model has unnecessary terms.',
    'Q2 (tahmin gücü)':
        'Q2 (predictive power)',
    'Çapraz doğrulama ile ölçülür: model, görmediği bir deneyi ne kadar iyi tahmin ediyor (en fazla 1, negatif olabilir).':
        'Measured by cross-validation: how well the model predicts a run it has not seen (at most 1, can be negative).',
    "0,5'in üzeri iyi, 0,9'un üzeri mükemmel. R2 ile farkı 0,2-0,3'ten küçük olmalı.":
        'Above 0.5 is good, above 0.9 excellent. The difference from R2 should be smaller than 0.2-0.3.',
    'Uyum eksikliği testine dayanır: modelin hatası, tekrar deneylerinin (saf hata) gösterdiği gürültüden büyük mü?':
        'Based on the lack-of-fit test: is the error of the model larger than the noise shown by the replicates (pure error)?',
    "0,25'in üzeri. Altındaysa model bir şeyi kaçırıyor (eksik terim, aykırı değer). Tekrar deneyi yoksa hesaplanamaz.":
        'Above 0.25. If below, the model misses something (a missing term, an outlier). It cannot be calculated without replicates.',
    'Tekrar deneylerindeki (ör. merkez noktaları) dağılımın toplam değişime oranından hesaplanır: aynı ayarda ölçüm ne kadar aynı çıkıyor?':
        'Calculated from the ratio of the spread among replicates (e.g. centre points) to the total variation: how similar are measurements at the same setting?',
    "0,5'in üzeri. Düşükse ölçüm gürültüsü büyüktür.":
        'Above 0.5. If low, the measurement noise is large.',
    'Modelin katsayı sayısı (sabit, ana etkiler, etkileşimler, kareler).':
        'The number of model coefficients (constant, main effects, interactions, squares).',
    'Deney sayısından küçük olmalı; en az 3-5 deney fazlası güvenilir bir model verir.':
        'Should be smaller than the number of runs; at least 3-5 extra runs give a reliable model.',
    'Tasarımın model katsayılarını ne kadar kesin tahmin ettiğinin ölçüsü (ideal ortogonal tasarıma göre).':
        'A measure of how precisely the design estimates the model coefficients (relative to an ideal orthogonal design).',
    "Yüksek olması iyi; %50'nin üzeri genellikle yeterli.":
        'High is good; above 50% is usually sufficient.',
    'Deney bölgesindeki en kötü tahmin varyansının ideal değere oranı.':
        'The ratio of the worst prediction variance in the experimental region to the ideal value.',
    "%50'nin üzeri iyi; düşükse bölgenin bir köşesinde tahminler belirsizdir.":
        'Above 50% is good; if low, predictions are uncertain in a corner of the region.',
    "Tasarım matrisinin ne kadar 'dengeli' olduğu; terimlerin birbirine karışma derecesi.":
        "How 'balanced' the design matrix is; the degree to which terms are confounded with each other.",
    "1'e yakın en iyisi. 10'un altı iyi, 100'ün üstü sorunludur.":
        'Close to 1 is best. Below 10 is good, above 100 is problematic.',
    'Ortalama tahmin varyansı':
        'Average prediction variance',
    'Deney bölgesi boyunca tahminlerin ortalama belirsizliği (hata varyansı biriminde).':
        'The average uncertainty of the predictions over the experimental region (in units of the error variance).',
    'Küçük olması iyi; I-optimal tasarım bunu en aza indirir.':
        'Small is good; an I-optimal design minimises it.',
    'Kesirli faktöriyelde hangi etkilerin birbirine karıştığını gösterir.':
        'Shows which effects are confounded with each other in a fractional factorial.',
    'III: ana etkiler etkileşimlerle karışır; IV: ana etkiler temiz; V ve üstü: iki faktörlü etkileşimler de temiz.':
        'III: main effects are confounded with interactions; IV: main effects are clean; V and above: two-factor interactions are clean too.',
    'Tasarım türü':
        'Design type',
    'Deney noktalarının nasıl seçileceği. Her türün açıklaması listede üzerine gelince görünür.':
        'How the experimental points are chosen. The description of each type appears when you hover over it in the list.',
    'Optimizasyon için CCD veya Box-Behnken; kategorik faktör varsa D-optimal; çok faktörlü tarama için kesirli faktöriyel veya Plackett-Burman.':
        'CCD or Box-Behnken for optimisation; D-optimal if there are categorical factors; fractional factorial or Plackett-Burman for screening many factors.',
    'Doğrusal: yalnızca ana etkiler. Etkileşimli: + iki faktörlü etkileşimler. Kuadratik: + kare terimleri (eğrilik, optimum noktası).':
        'Linear: main effects only. Interaction: + two-factor interactions. Quadratic: + square terms (curvature, an optimum point).',
    'Optimum aramak için kuadratik; tarama için doğrusal veya etkileşimli.':
        'Quadratic to look for an optimum; linear or interaction for screening.',
    'Eksenel (yıldız) noktaların yeri. CCF: küp yüzlerinde, 3 seviye. CCC: küpün dışında. CCI: küpün içine sığdırılmış.':
        'The position of the axial (star) points. CCF: on the faces of the cube, 3 levels. CCC: outside the cube. CCI: inscribed inside the cube.',
    'Faktör sınırları aşılamıyorsa CCF (en güvenli seçim).':
        'CCF if the factor limits cannot be exceeded (the safest choice).',
    'Üreteç sayısı (p)':
        'Number of generators (p)',
    'Kesirli faktöriyelde deney sayısı 2^(k-p) olur; p arttıkça deney azalır.':
        'In a fractional factorial the number of runs is 2^(k-p); the higher p, the fewer runs.',
    'Çözünürlük en az IV kalacak şekilde küçük p.':
        'The smallest p that keeps the resolution at IV or above.',
    'Deney sayısı (Plackett-Burman)':
        'Number of runs (Plackett-Burman)',
    "Tarama tasarımının deney sayısı (4'ün katı).":
        'The number of runs of the screening design (a multiple of 4).',
    'Otomatik: faktör sayısından büyük en küçük boyut.':
        'Automatic: the smallest size larger than the number of factors.',
    'D/I-optimal tasarımda yapılacak deney sayısı.':
        'The number of runs in a D/I-optimal design.',
    'Model terimi sayısından en az 3-5 fazla.':
        'At least 3-5 more than the number of model terms.',
    'Tüm faktörlerin orta değerinde tekrarlanan deneyler. Ölçüm gürültüsünü (tekrarlanabilirlik) ve eğriliği ölçmeye yarar.':
        'Runs repeated at the middle value of all factors. They measure the measurement noise (reproducibility) and curvature.',
    '3 (en az 2). Merkez noktası olmadan model geçerliliği hesaplanamaz.':
        '3 (at least 2). Without centre points the model validity cannot be calculated.',
    'Tüm tasarımın kaç kez tekrarlanacağı; deney sayısı aynı oranda artar.':
        'How many times the whole design is repeated; the number of runs grows in the same proportion.',
    'Genellikle 1 (merkez noktaları tekrar görevini görür).':
        'Usually 1 (the centre points act as replicates).',
    'Deney sırasını rastgele yap':
        'Randomise the run order',
    'Deneyler rastgele sırayla yapılır; zamanla değişen etkiler (ısınma, malzeme partisi) sonuçlara karışmaz.':
        'Runs are done in random order; effects that change with time (warm-up, material batch) do not get mixed into the results.',
    'Açık bırakın.':
        'Leave it on.',
    'Rastgele tohum':
        'Random seed',
    'Aynı tohum aynı rastgele sırayı / aynı tasarımı verir.':
        'The same seed gives the same random order / the same design.',
    'Herhangi bir sayı; tekrar üretilebilirlik için değiştirmeyin.':
        'Any number; do not change it for reproducibility.',
    'MLR: klasik çoklu doğrusal regresyon. PLS: yanıtlar ve terimler birbiriyle ilişkiliyse veya deney az ise daha kararlı.':
        'MLR: classical multiple linear regression. PLS: more stable if the responses and terms are correlated or there are few runs.',
    'Tasarlanmış deneylerde MLR.':
        'MLR for designed experiments.',
    'Çapraz doğrulama':
        'Cross-validation',
    "Q2'nin nasıl hesaplanacağı: her deney (LOO) veya her grup sırayla dışarıda bırakılıp kalanlardan tahmin edilir.":
        'How Q2 is calculated: each run (LOO) or each group is left out in turn and predicted from the rest.',
    'LOO (birini dışarıda bırak) varsayılandır.':
        'LOO (leave one out) is the default.',
    'Grup sayısı':
        'Number of groups',
    'k-katlı çapraz doğrulamada deneylerin bölüneceği grup sayısı.':
        'The number of groups the runs are divided into in k-fold cross-validation.',
    "Q2'yi düşürmeyen (önemsiz) terimleri hiyerarşiye uyarak çıkarır.":
        'Removes terms that do not lower Q2 (insignificant ones), respecting the hierarchy.',
    'Açık: daha sade ve genellikle daha iyi tahmin eden bir model.':
        'On: a simpler model that usually predicts better.',
    "Yanıtla ne yapmak istediğiniz: maksimize, minimize veya belirli bir hedef değer. 'Yok' seçilen yanıt optimizasyona katılmaz.":
        "What you want to do with the response: maximise, minimise or a specific target value. A response set to 'None' does not take part in the optimisation.",
    'Her önemli yanıt için bir amaç seçin.':
        'Choose a goal for every important response.',
    "Kabul edilebilir en düşük değer. Maksimize'de bunun altı 'başarısız' sayılır.":
        "The lowest acceptable value. For Maximise, anything below this counts as 'failed'.",
    'Maksimize: alt sınır < hedef. Seçince ölçümlerden önerilen bir değer yazılır.':
        'Maximise: lower limit < target. When you choose it, a value suggested from the measurements is filled in.',
    'Ulaşmak istediğiniz değer: bu değere ulaşan yanıt tam puan alır.':
        'The value you want to reach: a response that reaches this value gets the full score.',
    'Gerçekçi bir değer (ölçülen aralığa yakın).':
        'A realistic value (close to the measured range).',
    "Kabul edilebilir en yüksek değer. Minimize'de bunun üstü 'başarısız' sayılır.":
        "The highest acceptable value. For Minimise, anything above this counts as 'failed'.",
    'Minimize: hedef < üst sınır.':
        'Minimise: target < upper limit.',
    'Yanıtın toplam istenebilirlikteki önemi (diğer yanıtlara göre).':
        'The importance of the response in the overall desirability (relative to the other responses).',
    '1 (eşit önem). Daha önemli yanıta 2-5 verin.':
        '1 (equal importance). Give 2-5 to a more important response.',
    'İşaretli yanıt sınırların dışına çıkarsa optimum kabul edilmez; hata olasılığında da bu yanıtlar sayılır.':
        'If a ticked response falls outside its limits the optimum is not accepted; these responses are also counted in the probability of failure.',
    'Güvenlik veya şartname yanıtları için işaretleyin.':
        'Tick it for safety or specification responses.',
    'Tüm hedeflerin ne kadar karşılandığının tek bir sayıyla özeti (uzaklık ölçeği).':
        'A single-number summary of how well all goals are met (a distance scale).',
    "0'a yakın: hedefler karşılanıyor. -100: sınırda. Daha düşük: en az bir yanıt sınırın dışında.":
        'Close to 0: the goals are met. -100: at the limit. Lower: at least one response is outside its limits.',
    'Faktörler ayarlandığı değerden biraz saparsa (Monte Carlo) bir yanıtın sınırların dışına çıkma olasılığı.':
        'The probability that a response falls outside its limits if the factors deviate a little from the value they are set to (Monte Carlo).',
    "%1'in altı çok iyi, %5'in altı genellikle kabul edilir.":
        'Below 1% is very good, below 5% is usually accepted.',
    'Optimumda faktörlere rastgele sapmalar verilip yanıtlar binlerce kez tahmin edilir; sınır dışına çıkanların oranı hata olasılığıdır.':
        'At the optimum the factors are given random deviations and the responses are predicted thousands of times; the share that falls outside the limits is the probability of failure.',
    'Simülasyon sayısı':
        'Number of simulations',
    "Monte Carlo'da denenen rastgele nokta sayısı.":
        'The number of random points tried in Monte Carlo.',
    '10 000 (daha fazlası daha kesin ama daha yavaş).':
        '10,000 (more is more precise but slower).',
    'Tohum (Monte Carlo)':
        'Seed (Monte Carlo)',
    'Aynı tohum aynı simülasyonu verir.':
        'The same seed gives the same simulation.',
    'Değiştirmeyin.':
        'Do not change it.',
    'Tahminlere modelin artık hatası kadar rastgele gürültü eklenir (ölçüm tekrarlanabilirliği).':
        'Random noise equal to the residual error of the model is added to the predictions (measurement reproducibility).',
    'Açık: gerçekçi hata olasılığı.':
        'On: a realistic probability of failure.',
    'Faktörün optimum ayar etrafında nasıl sapacağı. Sabit: sapma yok. Normal: standart sapma ile. Düzgün/Üçgen: ± yarı genişlik içinde.':
        'How the factor deviates around the optimum setting. Fixed: no deviation. Normal: with a standard deviation. Uniform/Triangular: within ± half-width.',
    'Cihazınızın ayar hassasiyeti (ör. sıcaklık ±1 °C → Normal, sd 0,5).':
        'The setting precision of your instrument (e.g. temperature ±1 °C → Normal, sd 0.5).',
    'Normal için standart sapma (sd), Düzgün/Üçgen için yarı genişlik; faktörün kendi biriminde.':
        "The standard deviation (sd) for Normal, the half-width for Uniform/Triangular; in the factor's own unit.",
    'Gerçek ayar hassasiyeti; bilmiyorsanız küçük bir değer.':
        'The real setting precision; a small value if you do not know it.',
    'Alt sınır (faktör)':
        'Lower limit (factor)',
    'Optimizasyonun bu faktör için arayacağı en düşük değer.':
        'The lowest value the optimisation will search for this factor.',
    'Boş: tasarım aralığı.':
        'Empty: the design range.',
    'Üst sınır (faktör)':
        'Upper limit (factor)',
    'Optimizasyonun bu faktör için arayacağı en yüksek değer.':
        'The highest value the optimisation will search for this factor.',
    'Faktörü bu değerde sabitler; optimizasyon onu değiştirmez.':
        'Fixes the factor at this value; the optimisation does not change it.',
    "Kategorik faktörde seviye adı (ör. 'A').":
        "For a categorical factor, the level name (e.g. 'A').",
    'Seçilen iki faktör üzerinde, her noktada kaç hedefin karşılandığı. Yeşil: tüm hedefler; mavi: bazıları; kırmızı: hiçbiri.':
        'Over the two selected factors, how many goals are met at each point. Green: all goals; blue: some; red: none.',
    'Geniş bir yeşil bölge: süreç sapmalara karşı dayanıklıdır.':
        'A wide green region: the process is robust against deviations.',
    'Süren hesaplamayı durdurur. Proje, hesaplama başlamadan önceki hâliyle kalır; yarım kalan sonuç kullanılmaz.':
        'Stops the running calculation. The project stays as it was before the calculation started; a half-finished result is not used.',
    'Kısayol: Esc (hesaplama sürerken).':
        'Shortcut: Esc (while a calculation is running).',
    'Seçili yanıt hücrelerinin deneylerini yalnızca o yanıtın modelinden çıkarır (yanıta özel hariç tutma); hücre üstü çizili ve gri görünür, diğer yanıtların modelleri deneyi kullanmaya devam eder. Seçili hücrelerin hepsi zaten hariçse yeniden dahil eder. Tüm yanıtlar için: Dahil/Hariç sütunu.':
        'Removes the runs of the selected response cells only from the model of that response (response-specific exclusion); the cell is shown struck through and grey, the models of the other responses keep using the run. If all the selected cells are already excluded it includes them again. For all responses: the Include/Exclude column.',
    'Yalnızca o yanıtta hatalı olduğu bilinen ölçümler için kullanın.':
        'Use it only for measurements known to be faulty in that response.',
    'Formül (türetilmiş yanıt)':
        'Formula (derived response)',
    'Yanıt ölçülmez, diğer sütunlardan hesaplanır: sayılar, faktör ve yanıt adları, + - * / ve parantez. Boşluk içeren adı köşeli parantezle yazın: [Verim] / [Saflık] * 100. Çalışma tablosundaki sütun salt okunurdur ve bir ölçüm değişince kendiliğinden güncellenir. Formülü silerseniz sütun, son değerleriyle ölçülen bir yanıta döner.':
        'The response is not measured, it is calculated from other columns: numbers, factor and response names, + - * / and parentheses. Write a name that contains a space in square brackets: [Yield] / [Purity] * 100. The column in the worksheet is read-only and updates by itself when a measurement changes. If you delete the formula the column returns to a measured response with its last values.',
    'Yalnızca nicel faktörler ve yanıtlar; nitel faktör ve döngü (yanıtın kendisine dayanması) kullanılamaz.':
        'Only quantitative factors and responses; a qualitative factor and a cycle (a response depending on itself) cannot be used.',
    'Üst değer alt değerden büyük olmalı.':
        'The high value must be greater than the low value.',
    'Faktör adları benzersiz olmalı.':
        'Factor names must be unique.',
    'Bu tasarım türü yalnızca sürekli faktörlerle çalışır; kategorik faktör için tam/kesirli faktöriyel, Plackett-Burman veya D-optimal seçin.':
        'This design type works only with continuous factors; for a categorical factor choose full/fractional factorial, Plackett-Burman or D-optimal.',
    "Bu tasarım iki seviyelidir; 2'den fazla seviyeli nitel faktör için tam faktöriyel veya D-optimal seçin.":
        'This design has two levels; for a qualitative factor of more than 2 levels choose full factorial or D-optimal.',
    'Tam faktöriyelde nitel faktör kendi seviye sayısıyla yer alır.':
        'In a full factorial a qualitative factor takes part with its own number of levels.',
    'Nitel faktörün en az 2 seviyesi olmalı (en çok 50).':
        'A qualitative factor must have at least 2 levels (at most 50).',
    'Nitel faktörün seviyeleri birbirinden farklı olmalı.':
        'The levels of a qualitative factor must differ from each other.',
    "Nitel faktörlerin seviye kombinasyonu çok fazla: bazı nitel faktörleri Optimizasyon'da 'Sabit' sütunuyla bir seviyeye sabitleyin.":
        "The number of level combinations of the qualitative factors is too high: fix some qualitative factors to one level with the 'Held' column in Optimisation.",
    'Nitel faktör yalnızca seviyelerinden birine sabitlenebilir.':
        'A qualitative factor can only be held at one of its levels.',
    'Nitel faktörün değeri seviyelerinden biri değil.':
        'The value of the qualitative factor is not one of its levels.',
    'Deney sayısı model terim sayısından az olamaz; deney sayısını artırın veya daha basit bir model seçin.':
        'The number of runs cannot be smaller than the number of model terms; increase the number of runs or choose a simpler model.',
    'Merkezi kompozit tasarım en az 2 faktör gerektirir.':
        'A central composite design needs at least 2 factors.',
    'Box-Behnken tasarımı en az 3 faktör gerektirir.':
        'A Box-Behnken design needs at least 3 factors.',
    "Kesirli faktöriyel bu faktör sayısı ve üreteç sayısı (p) ile oluşturulamıyor; p'yi küçültün.":
        'A fractional factorial cannot be built with this number of factors and generators (p); reduce p.',
    'Plackett-Burman tasarımı bu faktör / deney sayısıyla oluşturulamıyor.':
        'A Plackett-Burman design cannot be built with this number of factors / runs.',
    'Kısıtlar tüm aday noktaları dışarıda bırakıyor.':
        'The constraints leave out all candidate points.',
    'Bu tasarımın bazı deneyleri kısıtların dışında kalıyor; klasik tasarımlar deneylerini kaydıramaz. Kısıtlı bölge için D-Optimal (veya I-Optimal) seçin.':
        'Some runs of this design fall outside the constraints; classical designs cannot shift their runs. Choose D-Optimal (or I-Optimal) for the constrained region.',
    'Kısıtlar, optimizasyon sınırları içinde hiçbir faktör ayarına izin vermiyor; kısıtları veya alt/üst sınırları gevşetin.':
        'The constraints allow no factor setting within the optimisation limits; relax the constraints or the lower/upper limits.',
    'Bir kısıt faktör aralıkları içinde hiçbir noktada sağlanamıyor; katsayıları veya sınırı düzeltin.':
        'A constraint cannot be satisfied at any point within the factor ranges; correct the coefficients or the limit.',
    'Eşitlik kısıtı (=) desteklenmiyor: deney bölgesini hacimsiz bırakır ve üzerinde hiçbir model tahmin edilemez. Faktörü sabit tutun veya aralarında küçük bir fark olan bir ≤ ve bir ≥ kısıtı girin.':
        'An equality constraint (=) is not supported: it leaves the experimental region without volume and no model can be estimated on it. Hold the factor fixed or enter a ≤ and a ≥ constraint with a small difference between them.',
    'Nitel faktör bir kısıtta kullanılamaz.':
        'A qualitative factor cannot be used in a constraint.',
    'Kısıtta tanımlı olmayan bir faktör var.':
        'A constraint has a factor that is not defined.',
    'Kısıtta en az bir faktörün katsayısı sıfırdan farklı olmalı.':
        'In a constraint at least one factor must have a non-zero coefficient.',
    'Çok fazla kısıt: en çok 20 kısıt girilebilir.':
        'Too many constraints: at most 20 constraints can be entered.',
    "Kısıtlı bölge, faktör aralıklarına göre bu model için çok küçük: aday noktalar her terimi tahmin edebiliyor, ancak tahmin çok kararsız olur (kodlu bilgi matrisinin koşul sayısı 1e5'i aşıyor). Faktörlerin alt/üst değerlerini kısıtlı bölgeye doğru daraltın veya daha basit bir model seçin.":
        'The constrained region is too small for this model relative to the factor ranges: the candidate points can estimate every term, but the estimate would be very unstable (the condition number of the coded information matrix exceeds 1e5). Narrow the low/high values of the factors towards the constrained region or choose a simpler model.',
    'Kısıtlı bölge bu modeli desteklemiyor: kısıtların bıraktığı alanda bazı model terimleri tahmin edilemez. Daha basit bir model seçin veya kısıtları gevşetin.':
        'The constrained region does not support this model: some model terms cannot be estimated in the area the constraints leave. Choose a simpler model or relax the constraints.',
    'Bir ayar izin verilen en büyük değeri aşıyor (deney, merkez noktası, tekrar, aday nokta veya Monte Carlo örnek sayısı). Değeri küçültün veya daha az faktör / seviye kullanın.':
        'A setting exceeds the largest allowed value (runs, centre points, replicates, candidate points or the number of Monte Carlo samples). Reduce the value or use fewer factors / levels.',
    'Bu tasarım çok fazla deney gerektiriyor; sihirbaz bu kadar büyük tasarımları önermez.':
        'This design needs too many runs; the wizard does not recommend designs this large.',
    'Bir ayarın türü yanlış (ör. sayı yerine metin).':
        'A setting has the wrong type (e.g. text instead of a number).',
    'PLS: yanıtla ilişkili X varyansı kalmadı; daha az bileşen veya MLR deneyin.':
        'PLS: no X variance related to the response is left; try fewer components or MLR.',
    'Matris tekil: tasarım bu modeli tahmin etmeye yetmiyor. Daha basit bir model veya daha fazla deney seçin.':
        'The matrix is singular: the design is not enough to estimate this model. Choose a simpler model or more runs.',
    'Bu yanıt için en az 2 ölçüm gerekli.':
        'At least 2 measurements are needed for this response.',
    'Maksimize hedefi için alt sınır hedef değerden küçük olmalı.':
        'For a Maximise goal the lower limit must be smaller than the target value.',
    'Minimize hedefi için hedef değer üst sınırdan küçük olmalı.':
        'For a Minimise goal the target value must be smaller than the upper limit.',
    'Hedef türü için alt sınır üst sınırdan küçük olmalı.':
        'For a Target goal the lower limit must be smaller than the upper limit.',
    'Hedef değer alt ve üst sınırın arasında olmalı.':
        'The target value must lie between the lower and upper limit.',
    'Ağırlık pozitif olmalı.':
        'The weight must be positive.',
    'Çalışma tablosunda kategorik faktör için tanımsız bir seviye var.':
        'The worksheet has an undefined level for a categorical factor.',
    'Üçgen dağılımda ayar noktası sınırların içinde olmalı.':
        'In a triangular distribution the set point must lie within the limits.',
    'PLS için model sabit terim ve en az bir başka terim içermeli.':
        'For PLS the model must contain the constant term and at least one other term.',
    'PLS için yanıtın ölçümleri değişken olmalı: bütün değerleri aynı olan (sabit) bir yanıt PLS ile uydurulamaz. Bu yanıt için MLR seçin veya ölçümleri kontrol edin.':
        'For PLS the response must vary: a response whose values are all the same (constant) cannot be fitted with PLS. Choose MLR for this response or check the measurements.',
    "Nitel faktör '{0}' Monte Carlo'da yalnızca 'Sabit' dağılım alabilir; seviyeler arasında sapma tanımlı değildir. Optimizasyon sayfasında bu faktörün dağılımını 'Sabit' yapın.":
        "The qualitative factor '{0}' can only have a 'Fixed' distribution in Monte Carlo; spread between levels is not defined. Set the distribution of this factor to 'Fixed' in the Optimisation page.",
    'Bellek yetersiz: daha küçük bir hesaplama deneyin.':
        'Out of memory: try a smaller calculation.',
    'Kek tarifi':
        'Cake recipe',
    'Gıda: şeker, fırın sıcaklığı ve süre; kabarma, nem ve tat.':
        'Food: sugar, oven temperature and time; rise, moisture and taste.',
    'Kimyasal sentez':
        'Chemical synthesis',
    'Laboratuvar: sıcaklık, pH, katalizör ve süre; verim ve saflık.':
        'Laboratory: temperature, pH, catalyst and time; yield and purity.',
    '3B baskı':
        '3D printing',
    'Üretim: nozul sıcaklığı, hız ve katman; dayanım ve ölçü hatası.':
        'Manufacturing: nozzle temperature, speed and layer; strength and dimensional error.',
    'Kahve demleme':
        'Coffee brewing',
    'İçecek: öğütme, su sıcaklığı, süre ve oran; TDS ve acılık.':
        'Beverage: grind, water temperature, time and ratio; TDS and bitterness.',
    '<p>Kaydedilmiş bir {APP_NAME} projesini (.doeproj) açar.</p>':
        '<p>Opens a saved {APP_NAME} project (.doeproj).</p>',
    '<p><b>{title}</b></p><p>{meaning}</p><p><b>İyi değer:</b> {good}</p>':
        '<p><b>{title}</b></p><p>{meaning}</p><p><b>Good value:</b> {good}</p>',
    'Beklenmeyen bir hata oluştu ({0}).\n\nAyrıntı: {text}':
        'An unexpected error occurred ({0}).\n\nDetails: {text}',
    'içe aktarıldı ({0})':
        'imported ({0})',
    'Frac Fac':
        'Frac Fac',
    'Sayısal hata: matris tekil veya kötü koşullu. Tasarım bu modeli tahmin etmeye yetmiyor olabilir.\n\nAyrıntı: {text}':
        'Numerical error: the matrix is singular or ill-conditioned. The design may not be enough to estimate this model.\n\nDetails: {text}',
    'Hesaplama yapılamadı.\n\nAyrıntı (motor): {text}':
        'The calculation could not be done.\n\nDetails (engine): {text}',
    'Nitel ({n_levels} seviye)':
        'Qualitative ({n_levels} levels)',
    '{explanation}\n\nAyrıntı (motor): {text}':
        '{explanation}\n\nDetails (engine): {text}',
    'Toplam deney':
        'Total runs',
    'Tasarım deneyi':
        'Design runs',
    'Güç (%)':
        'Power (%)',
    'Tasarım türü (teknik kısaltma).':
        'The design type (technical abbreviation).',
    'Tasarımın tahmin edeceği model.':
        'The model the design will estimate.',
    'Merkez noktaları ve tekrarlar dahil deney sayısı.':
        'The number of runs including centre points and replicates.',
    'Merkez noktaları hariç deney sayısı.':
        'The number of runs excluding centre points.',
    'Artık serbestlik derecesi (deney sayısı - model terimi sayısı): en az 1, tercihen 5 veya fazlası.':
        'Residual degrees of freedom (number of runs - number of model terms): at least 1, preferably 5 or more.',
    'Ortalama tahmin varyansı (I-kriteri): küçük olması iyi.':
        'Average prediction variance (I-criterion): small is good.',
    "Tasarım matrisinin koşul sayısı: 1'e yakın en iyisi, 10'un altı iyi.":
        'The condition number of the design matrix: close to 1 is best, below 10 is good.',
    'Adımlar: tamamlanan adımlara tıklayarak geri dönebilirsiniz.':
        'Steps: you can go back by clicking the completed steps.',
    '< Geri':
        '< Back',
    'İleri >':
        'Next >',
    'Bitir':
        'Finish',
    'Yardım':
        'Help',
    "Bu projede ölçülmüş yanıtlar var: Bitir'e bastığınızda yeni tasarım çalışma tablosunun yerini alır ve ölçümler silinir (Düzen → Geri al ile geri alınabilir).":
        'This project has measured responses: when you press Finish the new design replaces the worksheet and the measurements are deleted (can be undone with Edit → Undo).',
    'Deney bölgesine kısıt koy':
        'Add a constraint to the experimental region',
    '<p>Faktör kombinasyonlarına doğrusal kısıt koyar (ör. Sıcaklık + Süre ≤ 100). D-Optimal tasarım yalnızca kısıtlara uyan noktaları seçer; deneylerinden biri kısıt dışında kalan klasik tasarımlar kullanılamaz.</p>':
        '<p>Puts a linear constraint on the factor combinations (e.g. Temperature + Time ≤ 100). A D-Optimal design selects only points that satisfy the constraints; classical designs with a run outside the constraints cannot be used.</p>',
    'Sınırsız':
        'Unlimited',
    "Bu sayıdan fazla deney gerektiren tasarımlar 'Kriter karşılanmadı' grubuna gider.":
        "Designs that need more runs than this go to the 'Criterion not met' group.",
    "Artık serbestlik derecesi bundan küçük olan tasarımlar 'Kriter karşılanmadı' grubuna gider.":
        "Designs whose residual degrees of freedom are smaller than this go to the 'Criterion not met' group.",
    'Maks. deney:':
        'Max. runs:',
    'Min. SD:':
        'Min. DF:',
    'Min. güç:':
        'Min. power:',
    'Tüm faktörlerin orta değerinde tekrarlanan deneyler; tekrarlanabilirliği ve eğriliği ölçer (en az 3 önerilir).':
        'Runs repeated at the middle value of all factors; they measure reproducibility and curvature (at least 3 recommended).',
    'Tüm tasarımın kaç kez tekrarlanacağı (1 = tekrar yok).':
        'How many times the whole design is repeated (1 = no replicates).',
    'Amaca göre':
        'By objective',
    'Tasarımların hangi model için karşılaştırılacağı. Varsayılan: tarama ve sağlamlıkta doğrusal, karakterizasyonda etkileşimli, optimizasyonda kuadratik.':
        'The model the designs are compared for. Default: linear for screening and robustness, interaction for characterisation, quadratic for optimisation.',
    'Merkez noktası:':
        'Centre points:',
    'Tasarım tekrarı:':
        'Design replicates:',
    'Modeli düzenle:':
        'Edit model:',
    'Tasarımlar hesaplanıyor...':
        'Calculating the designs...',
    'Yeniden hesapla':
        'Recalculate',
    'Bir amaç seçin.':
        'Choose an objective.',
    'Tasarımlar karşılaştırılıyor...':
        'Comparing the designs...',
    'Tasarımlar karşılaştırılamadı':
        'The designs could not be compared',
    'Ne tür bir tasarım yapmak istiyorsunuz?':
        'What kind of design do you want to make?',
    'Filtre':
        'Filter',
    "<p>Gücü (en küçük terim gücü) bu yüzdeden düşük olan tasarımlar 'Kriter karşılanmadı' grubuna gider.</p>":
        "<p>Designs whose power (the power of the weakest term) is below this percentage go to the 'Criterion not met' group.</p>",
    'Tasarım seçenekleri':
        'Design options',
    'Toplam deney:':
        'Total runs:',
    'Model SD:':
        'Model DF:',
    'Artık SD:':
        'Residual DF:',
    'Uyum eksikliği SD:':
        'Lack-of-fit DF:',
    'Saf hata SD:':
        'Pure error DF:',
    'Bir amaç seçin: seçiminiz önerilen model ve tasarımları belirler.':
        'Choose an objective: your choice determines the recommended model and designs.',
    'Tasarımdaki deney':
        'Runs in the design',
    'Tasarım tekrarı':
        'Design replicates',
    'N = toplam deney':
        'N = total runs',
    'Faktör sayısı':
        'Number of factors',
    'Yanıt sayısı':
        'Number of responses',
    'Serbestlik dereceleri':
        'Degrees of freedom',
    'Saf hata':
        'Pure error',
    'Sihirbazda yaptığınız değişiklikler kaydedilmeden kapatılacak. Sihirbaz kapatılsın mı?':
        'The changes you made in the wizard will be closed without saving. Close the wizard?',
    "En az bir yanıt tanımlayın ('Ekle...' satırına adını yazın veya Yeni...).":
        "Define at least one response (type its name in the 'Add...' row or New...).",
    'Uygulanamaz: ':
        'Not applicable: ',
    'Bir tasarım seçin.':
        'Choose a design.',
    '  Kriter karşılanmadı: ':
        '  Criterion not met: ',
    'Kriter karşılanmadı: ':
        'Criterion not met: ',
    'Listeden bir tasarım seçin.':
        'Choose a design from the list.',
    'Tasarımlar hâlâ hesaplanıyor.':
        'The designs are still being calculated.',
    'Kısıt nedeniyle uygulanamaz: ':
        'Not applicable because of a constraint: ',
    '%{n:.2f}':
        '{n:.2f}%',
    'Model grafiği':
        'Model chart',
    'Henüz uydurulmuş bir model yok. Ölçümleri girdikten sonra modeli uydurun: kontur, yüzey ve Pareto grafiği burada görünür. Tabloyu değiştirmek modeli siler.':
        'There is no fitted model yet. Enter the measurements, then fit the model: the contour, surface and Pareto charts appear here. Changing the table deletes the model.',
    '<p>Tüm yanıtlar için modeli uydurur (Analiz sayfasındaki düğmeyle aynı işlem).</p>':
        '<p>Fits the model for all responses (the same action as the button on the Analysis page).</p>',
    '<p>Tahmin edilen yanıtın kontur grafiği (ilk iki sürekli faktör).</p>':
        '<p>Contour plot of the predicted response (the first two continuous factors).</p>',
    '<p>Tahmin edilen yanıt yüzeyi (ilk iki sürekli faktör).</p>':
        '<p>Surface of the predicted response (the first two continuous factors).</p>',
    '<p>Modeldeki terimlerin standartlaştırılmış etkileri.</p>':
        '<p>Standardised effects of the model terms.</p>',
    'Yüzey':
        'Surface',
    'İstatistikler, her yanıtın modelinde kullanılan (dahil edilen) deneylerin sayısal değerleri üzerinden hesaplanır; süzgeç ve arama burada uygulanmaz.':
        "The statistics are computed over the numeric values of the runs each response's model uses (included runs); the filter and the search do not apply here.",
    '{} / {} deney · {} faktör · {} yanıt':
        '{} / {} runs · {} factors · {} responses',
    '<p>Deneyleri standart sırada, düzenlenebilir tablo olarak gösterir.</p>':
        '<p>Shows the runs in standard order as an editable table.</p>',
    '<p>Aynı tablo; yanıt hücreleri o yanıtın en düşük-en yüksek aralığında renk basamağıyla boyanır.</p>':
        "<p>The same table; response cells are coloured in a step of that response's lowest-to-highest range.</p>",
    '<p>Her yanıt için n, eksik, ortalama, standart sapma, en küçük, ortanca ve en büyük değer.</p>':
        '<p>For each response: n, missing, mean, standard deviation, minimum, median and maximum.</p>',
    '<p>Aynı tablo; deneyler yapılacakları (Çalışma Sırası) sırayla dizilir.</p>':
        '<p>The same table; the runs are listed in the order they are to be performed (Run order).</p>',
    'Tamamlandı':
        'Completed',
    'Eksik':
        'Incomplete',
    'Bekliyor':
        'Pending',
    'Tüm yanıtlar girilmiş':
        'All responses entered',
    'Bazı yanıtlar girilmemiş':
        'Some responses missing',
    'Henüz ölçüm girilmemiş':
        'No measurement entered yet',
    'n':
        'n',
    'Ortalama':
        'Mean',
    'Std. sapma':
        'Std. dev.',
    'En küçük':
        'Minimum',
    'Ortanca':
        'Median',
    'En büyük':
        'Maximum',
    'Veri Tablosu':
        'Data Table',
    'Isı Haritası':
        'Heatmap',
    'İstatistik':
        'Statistics',
    '<p>Her yanıtın hücreleri, o yanıtın en düşük ve en yüksek değeri arasında beş eşit basamağa bölünür.</p>':
        "<p>The cells of each response are divided into five equal steps between that response's lowest and highest value.</p>",
    'Düşük':
        'Low',
    'Yüksek':
        'High',
    '(her yanıtın kendi en düşük-en yüksek aralığı)':
        "(each response's own lowest-to-highest range)",
    'Deney İlerlemesi':
        'Run progress',
    '<p>Tüm yanıtları girilmiş deneylerin toplam deneye oranı.</p>':
        '<p>The share of runs with all responses entered.</p>',
    'Ara: deney, faktör, değer...':
        'Search: run, factor, value...',
    '<p>Görünen hücrelerde, deney türünde ve durumda arar (büyük/küçük harf fark etmez).</p>':
        '<p>Searches the shown cells, the run type and the status (case does not matter).</p>',
    '<p>Deneyleri türüne, durumuna ve Dahil/Hariç değerine göre süzer.</p>':
        '<p>Filters the runs by type, status and Include/Exclude.</p>',
    'Sütunlar':
        'Columns',
    '<p>Sütunları gösterir veya gizler; kodlanmış faktör değerlerini ekler.</p>':
        '<p>Shows or hides columns; adds the coded factor values.</p>',
    'Grafik paneli':
        'Chart panel',
    '<p>Tablonun yanındaki model grafiği panelini açar veya kapatır. Dar pencerelerde panel kendiliğinden gizlenir.</p>':
        '<p>Opens or closes the model chart panel beside the table. In a narrow window the panel hides itself.</p>',
    'Kodlanmış değerler':
        'Coded values',
    'Her faktörün yanına -1...+1 kodlu değerini salt okunur sütun olarak ekler.':
        "Adds each factor's -1...+1 coded value beside it as a read-only column.",
    'Kodlanmış değer (-1 ile +1 arası), salt okunur.':
        'Coded value (between -1 and +1), read-only.',
    'Tamamlanan':
        'Completed',
    'Bekleyen':
        'Pending',
    'Kodlanmış değer sütunları salt okunurdur. Yapıştırmak için Deney Adı, Dahil/Hariç, bir faktör veya bir yanıt sütununda bir hücre seçin.':
        'Coded-value columns are read-only. To paste, select a cell in Run name, Include/Exclude, a factor or a response column.',
    '{done} / {total} (%{pct})':
        '{done} / {total} ({pct}%)',
    'Durum: {0}':
        'Status: {0}',
    'Yalnızca {0}':
        'Only {0}',
    'Süzgeçleri temizle':
        'Clear filters',
    '{0} (kod)':
        '{0} (coded)',
    '{0}: kodlanmış değer (-1 ile +1 arası), salt okunur.':
        '{0}: coded value (between -1 and +1), read-only.',
    '3B':
        '3D',
    'Amaç ve sınırlar tamam.':
        'Goal and limits are set.',
    'Amaç veya sınırlar eksik: optimizasyona girmez.':
        'Goal or limits missing: it is not part of the optimisation.',
    'Amaç yok: eğri çizilmez.':
        'No goal: no curve is drawn.',
    'Boş: ölçülen yanıt. Dolu: hesaplanan sütun (ör. [A] / [B]).':
        'Empty: a measured response. Filled: a computed column (e.g. [A] / [B]).',
    'Bu faktörü siler (Düzen → Geri al ile geri gelir).':
        'Deletes this factor (Edit → Undo brings it back).',
    'Bu faktörün bir kopyasını ekler.':
        'Adds a copy of this factor.',
    'Bu yanıtı siler (Düzen → Geri al ile geri gelir).':
        'Deletes this response (Edit → Undo brings it back).',
    'Bu yanıtın bir kopyasını ekler (amaç ve sınırlarıyla).':
        'Adds a copy of this response (with its goal and limits).',
    'Eğri için bir amaç seçip Min, Hedef ve Maks yazın.':
        'Pick a goal and enter Min, Target and Max to draw the curve.',
    'Görünüm':
        'View',
    'Henüz tasarım yok: önce bir tasarım oluşturun.':
        'No design yet: create a design first.',
    'Her öğe bir kart: alanlar, aralık şeridi ve grafik.':
        'One card per item: fields, range strip and chart.',
    'Kart Görünümü':
        'Card view',
    'Kritik yanıt sınırların dışına çıkarsa optimum kabul edilmez.':
        'If a critical response leaves its limits the optimum is not accepted.',
    'Listenin sonuna yeni bir faktör ekler.':
        'Adds a new factor at the end of the list.',
    'Listenin sonuna yeni bir yanıt ekler.':
        'Adds a new response at the end of the list.',
    "Merkez, Min ile Maks'ın ortasıdır (kodlanmış 0).":
        'The centre is halfway between Min and Max (coded 0).',
    'Nicel: sayısal aralık. Nitel: adlandırılmış seviyeler.':
        'Quantitative: a numeric range. Qualitative: named levels.',
    'Noktaların 3B görünümü veya iki eksenli düzlemi.':
        'The points in 3D or in a two-axis plane.',
    'Optimizasyonda yanıtla ne yapılacağı.':
        'What the optimisation does with the response.',
    'Seviyeler':
        'Levels',
    'Seviyeleri virgülle ayırarak yazın (ör. A, B, C).':
        'Separate the levels with commas (e.g. A, B, C).',
    'Tablo Görünümü':
        'Table view',
    'Tablo tarzı düzenleme (Excel gibi).':
        'Spreadsheet-style editing.',
    'Tasarım uzayı':
        'Design space',
    'X ekseni':
        'X axis',
    'Y ekseni':
        'Y axis',
    'Z ekseni':
        'Z axis',
    'Yeni faktör':
        'New factor',
    'Yeni yanıt':
        'New response',
    'Çoğalt':
        'Duplicate',
    'α (eksen)':
        'α (axial)',
    'Tasarla. Analiz et. Optimize et.':
        'Design. Analyze. Optimize.',
    # --- "Canlı" start page and header band (2.8) ---
    '{APP_NAME} ile deney tasarlayın':
        'Design experiments with {APP_NAME}',
    'Faktörlerinizi tanımlayın, deney planını kurun, ölçümleri girin ve modelin gösterdiği en iyi ayarlara ulaşın.':
        'Define your factors, build the design, enter the measurements and reach the best settings the model points to.',
    'Deney Şablonları':
        'Experiment templates',
    'Analiz ve Sonuçlar':
        'Analysis and results',
    'Tahmin edilen yanıtın kontur haritası.':
        'Contour map of the predicted response.',
    'Tahmin edilen yanıtın üç boyutlu yüzeyi.':
        'Three-dimensional surface of the predicted response.',
    'Etkilerin büyüklük sırası ve anlamlılık sınırı.':
        'The effects by size, with the significance limit.',
    'Bulunan en iyi ayar ve istenebilirlik değerleri.':
        'The best setting found and its desirability values.',
    'Faktörler ve Yanıtlar':
        'Factors and responses',
    'Sembol':
        'Symbol',
    'Seviye / Aralık':
        'Levels / range',
    'Henüz faktör ve yanıt yok. Bir şablona tıklayın: sihirbaz sizi tanımlama adımından geçirir.':
        'No factors or responses yet. Click a template: the wizard takes you through the definition step.',
    '{} düzey':
        '{} levels',
    'dd.MM.yyyy HH:mm':
        'yyyy-MM-dd HH:mm',
    'Bu proje için işlemler':
        'Actions for this project',
    'Listeden kaldır':
        'Remove from the list',
    'En iyi ayar bulundu':
        'Best setting found',
    'Model uyarıları':
        'Model warnings',
    'Uydurulan modellerle ilgili uyarıları gösterir (Analiz menüsü).':
        'Shows the warnings about the fitted models (Analysis menu).',
    'Model uyarısı yok.':
        'No model warnings.',
    '<h2>{0} {1}</h2><p><i>{2}</i></p><p>Deney tasarımı (DoE) için masaüstü uygulaması. Akademisyenler ve öğrenciler için ücretsiz ve açık kaynaklıdır.</p><p><b>Neler yapar?</b></p><ul><li><b>Tasarım:</b> tam ve kesirli faktöriyel, Plackett-Burman, merkezi kompozit (CCD), Box-Behnken, D- ve I-optimal; nitel faktörler ve doğrusal kısıtlar.</li><li><b>Analiz:</b> MLR / PLS ile model uydurma, çapraz doğrulama (R2, Q2), ANOVA, katsayılar ve tanı grafikleri.</li><li><b>Optimizasyon:</b> istenebilirlik tabanlı en iyi ayar, sweet spot ve Monte Carlo ile hata olasılığı.</li><li><b>Rapor:</b> HTML ve PDF; tablolar Excel / CSV olarak içe ve dışa aktarılır.</li></ul><p><b>Geliştiren:</b> {3}</p><table>{4}</table><p><b>Kaynak kodu:</b> {5}<br><b>Lisans:</b> {6} — Copyright (c) {7} {3}</p><p><b>Atıf:</b> {8}</p><p><b>Yöntem:</b> hesaplamaların tamamı, yayımlanmış DoE literatüründen yazılmış açık kaynaklı <code>doe</code> motoruyla yapılır; komut satırı aracı (<code>python -m doe</code>) aynı sonuçları üretir.</p><p><b>Bileşenler:</b> {9}</p>':
        '<h2>{0} {1}</h2><p><i>{2}</i></p><p>Desktop application for design of experiments (DoE). Free and open source, for academics and students.</p><p><b>What does it do?</b></p><ul><li><b>Design:</b> full and fractional factorial, Plackett-Burman, central composite (CCD), Box-Behnken, D- and I-optimal; qualitative factors and linear constraints.</li><li><b>Analysis:</b> model fitting with MLR / PLS, cross-validation (R2, Q2), ANOVA, coefficients and diagnostic plots.</li><li><b>Optimisation:</b> the best setting by desirability, the sweet spot and the probability of failure by Monte Carlo.</li><li><b>Report:</b> HTML and PDF; tables are imported and exported as Excel / CSV.</li></ul><p><b>Developed by:</b> {3}</p><table>{4}</table><p><b>Source code:</b> {5}<br><b>Licence:</b> {6} — Copyright (c) {7} {3}</p><p><b>Citation:</b> {8}</p><p><b>Method:</b> all calculations are done by the open-source <code>doe</code> engine, written from the published DoE literature; the command-line tool (<code>python -m doe</code>) produces the same results.</p><p><b>Components:</b> {9}</p>',
    '<p>Başlangıç ekranı projenizin giriş sayfasıdır. Karşılama bandının altındaki <b>Hızlı Başlangıç</b> panelinde <b>Yeni tasarım (sihirbaz)</b> amaç, yanıtlar, faktörler ve tasarım seçimini adım adım sorar, sonunda çalışma tablosu açılır. <b>Proje aç</b> kayıtlı bir projeyi, <b>Örnek proje</b> hazır bir kimyasal reaksiyon örneğini yükler. Yanındaki <b>Son kullanılan projeler</b> listesinde bir proje çift tıklanarak açılır.</p><p><b>Deney Şablonları</b> panelindeki üç kart (Tam Faktöriyel, Box-Behnken, Merkezi Bileşik) tasarımı hemen oluşturur; faktör ve yanıt yoksa sihirbaz açılır. Yanındaki <b>Faktörler ve Yanıtlar</b> tablosu açık projenin faktörlerini ve yanıtlarını listeler.</p><p>Projede çalışma tablosu olduğunda <b>Analiz ve Sonuçlar</b> bölümü görünür: model uydurulduktan sonra kontur, yüzey ve Pareto grafikleri ile optimizasyon özeti yan yana çizilir, altlarında çalışma tablosunun ilk satırları yer alır. Sayfanın sonunda yapay verili örnek projeler ve <b>Nasıl çalışır?</b> adımları bulunur.</p><p>Soldaki proje ağacından Faktörler, Yanıtlar, Çalışma tablosu, Analiz, Optimizasyon ve Notlar sayfalarına ulaşılır. Geliştirici, lisans ve sürüm bilgileri menü çubuğundaki <b>Hakkında</b> düğmesindedir. Ctrl+Z son değişikliği geri alır.</p>':
        '<p>The start screen is your project’s entry page. In the <b>Quick Start</b> panel below the welcome banner, <b>New design (wizard)</b> asks for the objective, responses, factors and design choice step by step, and the worksheet opens at the end. <b>Open project</b> loads a saved project, <b>Example project</b> a ready chemical reaction example. In the <b>Recent projects</b> list beside it, a double-click opens a project.</p><p>The three cards in the <b>Experiment templates</b> panel (Full Factorial, Box-Behnken, Central Composite) create the design at once; if there are no factors and responses yet, the wizard opens. The <b>Factors and responses</b> table beside it lists the factors and responses of the open project.</p><p>Once the project has a worksheet, the <b>Analysis and results</b> section appears: after a model is fitted, the contour, surface and Pareto charts and the optimisation summary are drawn side by side, with the first rows of the worksheet below them. The example projects with synthetic data and the <b>How does it work?</b> steps are at the end of the page.</p><p>From the project tree on the left you reach the Factors, Responses, Worksheet, Analysis, Optimisation and Notes pages. Developer, licence and version details are under <b>About</b> on the menu bar. Ctrl+Z undoes the last change.</p>',
    'Projeler':
        'Projects',
    "\n<h2>Hızlı başlangıç</h2>\n<ol>\n<li><b>Örnek proje</b>: başlangıç ekranındaki <i>Örnek proje</i> kutusu 3 faktörlü kimyasal reaksiyon örneğini\nyükler; tasarım ve (simüle) ölçümler hazırdır. Doğrudan <b>Analiz</b> ve <b>Optimizasyon</b> sayfalarına\ngeçebilirsiniz.</li>\n<li><b>Yeni tasarım (sihirbaz)</b>: 5 adım. <b>Amaç</b> (tarama, karakterizasyon, optimizasyon, sağlamlık),\n<b>Yanıtlar</b> (ad, birim, hedef), <b>Faktörler</b> (ad, birim, nicel/nitel, ayarlar ör. 40 – 60),\n<b>Tasarım seç</b> (önerilen tasarım seçili gelir; deney sayısı, SD, I-optimallik ve koşul sayısı\nkarşılaştırılır) ve <b>Özet</b>. <b>Bitir</b> çalışma tablosunu oluşturur.</li>\n<li><b>Çalışma Tablosu</b>: deneyleri <i>Çalışma Sırası</i>na göre yapın ve ölçümleri yeşil başlıklı yanıt\nsütunlarına girin. Bir deneyi <i>Dahil/Hariç</i> sütunundan <b>Hariç</b> yaparsanız modele katılmaz.\nExcel'den kopyala-yapıştır (Ctrl+V), .xlsx/.csv içe ve dışa aktarma desteklenir.</li>\n<li><b>Analiz</b>: <b>Modeli uydur</b>. R2 (uyum), Q2 (tahmin gücü), model geçerliliği ve tekrarlanabilirlik\nçubukları; katsayı grafiği, gözlenen-tahmin ve artık grafikleri ile ANOVA tablosu gösterilir.</li>\n<li><b>Optimizasyon</b>: her yanıt için hedef (maksimize / minimize / hedef değer) ve sınırları girin,\n<b>Optimize et</b>'e basın. En iyi ayarlar, tahminler, istenebilirlik ve hata olasılığı ile\nseçtiğiniz iki faktör için kontur grafiği gösterilir.</li>\n</ol>\n<p>Projeyi <i>Dosya &rarr; Kaydet</i> ile <b>.doeproj</b> uzantılı bir dosya olarak saklayın;\n<i>Rapor &rarr; Rapor oluştur</i> (Ctrl+R) sonuçları HTML veya PDF rapor olarak kaydeder.</p>\n<p>Proje sayfalarının altındaki <b>Sonraki adım</b> satırı sırada ne olduğunu söyler. Bir değerin üzerine gelince\nne anlama geldiği görünür; üst banttaki <b>?</b> düğmesi veya F1 açık sayfanın yardımını açar. Ctrl+Z son\ndeğişikliği geri alır.</p>\n":
        '\n<h2>Quick start</h2>\n<ol>\n<li><b>Example project</b>: the <i>Example project</i> box on the start screen loads the 3-factor\nchemical reaction example; the design and (simulated) measurements are ready. You can go straight to\nthe <b>Analysis</b> and <b>Optimisation</b> pages.</li>\n<li><b>New design (wizard)</b>: 5 steps. <b>Objective</b> (screening, characterisation, optimisation, robustness),\n<b>Responses</b> (name, unit, goal), <b>Factors</b> (name, unit, quantitative/qualitative, settings e.g. 40 – 60),\n<b>Choose design</b> (the recommended design comes selected; the number of runs, DF, I-optimality and condition\nnumber are compared) and <b>Summary</b>. <b>Finish</b> creates the worksheet.</li>\n<li><b>Worksheet</b>: do the runs in the <i>Run Order</i> and enter the measurements in the green-headed response\ncolumns. A run set to <b>Exclude</b> in the <i>Include/Exclude</i> column does not take part in the model.\nCopy-paste from Excel (Ctrl+V) and .xlsx/.csv import and export are supported.</li>\n<li><b>Analysis</b>: <b>Fit model</b>. The R2 (fit), Q2 (predictive power), model validity and reproducibility\nbars; the coefficient chart, observed-predicted and residual charts and the ANOVA table are shown.</li>\n<li><b>Optimisation</b>: enter the goal (maximise / minimise / target value) and the limits for each response,\npress <b>Optimise</b>. The best settings, predictions, desirability and probability of failure are shown,\nwith a contour plot for two factors of your choice.</li>\n</ol>\n<p>Save the project with <i>File &rarr; Save</i> as a file with the <b>.doeproj</b> extension;\n<i>Report &rarr; Create report</i> (Ctrl+R) saves the results as an HTML or PDF report.</p>\n<p>The <b>Next step</b> line at the bottom of the project pages tells you what comes next. Hover over a\nvalue to see what it means; the <b>?</b> button on the top band or F1 opens the help of the open page.\nCtrl+Z undoes the last change.</p>\n',
    "<p>Her yanıt için bir <b>amaç</b> seçin (maksimize / minimize / hedef). Seçince ölçülen değerlerden önerilen sınırlar yazılır; isterseniz değiştirin. Ardından <b>Optimize et</b>'e basın.</p><p><b>Toplam istenebilirlik</b> 0'a yakınsa tüm hedefler karşılanıyor demektir. <b>Hata olasılığı</b>, faktörler biraz saparsa sonucun sınır dışına çıkma olasılığıdır.</p><p><b>Sweet spot</b> sekmesi, seçtiğiniz iki faktör üzerinde tüm hedeflerin karşılandığı bölgeyi yeşil gösterir. Araç çubuğundaki <b>Rapor</b> düğmesi (Ctrl+R) sonuçları HTML veya PDF olarak kaydeder.</p>":
        '<p>Choose a <b>goal</b> for each response (maximise / minimise / target). When you do, suggested limits are filled in from the measured values; change them if you wish. Then press <b>Optimise</b>.</p><p>If the <b>overall desirability</b> is close to 0, all goals are met. The <b>probability of failure</b> is the probability that the result falls outside the limits if the factors deviate a little.</p><p>The <b>Sweet spot</b> tab shows in green the region where all goals are met over two factors of your choice. The <b>Report</b> button on the toolbar (Ctrl+R) saves the results as HTML or PDF.</p>',
    '<p><b>Üçüncü taraf lisansları:</b> Qt (LGPL) ve diğer bileşenlerin lisans metinleri kurulum klasöründeki <code>{0}</code> dosyasındadır.</p>':
        '<p><b>Third-party licences:</b> the licence texts of Qt (LGPL) and the other components are in <code>{0}</code> in the installation folder.</p>',
    'Otomatik':
        'Automatic',
    'D-Optimal tasarımın deney sayısı (merkez noktaları hariç). Otomatik: model terimi sayısı + 3. Model terimi sayısından az olamaz; eşitse tasarım doymuştur.':
        'Number of runs of the D-Optimal design (centre points excluded). Automatic: number of model terms + 3. It cannot be less than the number of model terms; if it is equal, the design is saturated.',
    "Plackett-Burman tasarımının deney sayısı (4'ün katı). En küçük: faktör sayısından fazla deneyi olan en küçük boyut; büyük boyut artık serbestlik derecesi bırakır.":
        'Number of runs of the Plackett-Burman design (a multiple of 4). Smallest: the smallest size with more runs than factors; a larger size leaves residual degrees of freedom.',
    '{n} deney':
        '{n} runs',
    'D-Optimal deney:':
        'D-Optimal runs:',
    'Plackett-Burman deney:':
        'Plackett-Burman runs:',
    'Yanıt formüllerini düzeltin (Yanıtlar adımı):':
        'Correct the response formulas (Responses step):',
    'Doymuş tasarım: ':
        'Saturated design: ',
    'Bu tasarım yine de oluşturulsun mu?':
        'Create this design anyway?',
    'deney sayısı model terim sayısından az':
        'fewer runs than model terms',
    'deney sayısı bu kadar faktör için çok küçük':
        'too few runs for this many factors',
    'Model, kayıtlı veri ve ayarlarla yeniden uyduruldu.':
        'Model refitted from the saved data and settings.',
    'Model ve optimum, kayıtlı veri ve ayarlarla yeniden hesaplandı.':
        'Model and optimum recomputed from the saved data and settings.',
    'Model uyarıları var: Analiz sayfasında veya uyarı simgesinde okuyun.':
        'There are model warnings: read them on the Analysis page or behind the warning icon.',
    "Kayıtlı model yeniden uydurulamadı; Analiz sayfasında 'Modeli uydur' ile deneyin.":
        "The saved model could not be refitted; try 'Fit model' on the Analysis page.",
    "{name} (Maksimize): 'Alt sınır' ve 'Hedef' girin; alt sınır hedeften küçük olmalı.":
        "{name} (Maximise): enter the 'Lower limit' and the 'Target'; the lower limit must be below the target.",
    "{name} (Minimize): 'Hedef' ve 'Üst sınır' girin; hedef üst sınırdan küçük olmalı.":
        "{name} (Minimise): enter the 'Target' and the 'Upper limit'; the target must be below the upper limit.",
    "{name} (Hedef): 'Alt sınır' ve 'Üst sınır' girin; alt sınır < hedef < üst sınır olmalı.":
        "{name} (Target): enter the 'Lower limit' and the 'Upper limit'; lower limit < target < upper limit.",
    "Sınırları bu sayfadaki 'Yanıt hedefleri' tablosuna veya Yanıtlar sayfasına girin.":
        "Enter the limits in the 'Response goals' table on this page or on the Responses page.",
}
