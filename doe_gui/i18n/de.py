# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Fırat Tekmanlı
"""German catalogue: Turkish source text -> German."""

STRINGS = {
    'Bana bir kahve ısmarla':
        'Spendiere mir einen Kaffee',
    'Kapat':
        'Schließen',
    '{0} hakkında':
        'Über {0}',
    'Yükleniyor...':
        'Wird geladen...',
    'Proje açılamadı':
        'Das Projekt konnte nicht geöffnet werden',
    'Sürüm {__version__}':
        'Version {__version__}',
    '{APP_NAME} - beklenmeyen hata':
        '{APP_NAME} - unerwarteter Fehler',
    '\n\nAyrıntılar günlük dosyasına yazıldı:\n{0}':
        '\n\nEinzelheiten wurden in die Protokolldatei geschrieben:\n{0}',
    'Normal yüzdelik (z)':
        'Normalquantil (z)',
    'Uyum özeti (Summary of fit)':
        'Anpassungsübersicht (Summary of fit)',
    'Ölçekli katsayı':
        'Skalierter Koeffizient',
    'Katsayılar: {} (%95 GA)':
        'Koeffizienten: {} (95 %-KI)',
    'Tahmin edilen':
        'Vorhergesagt',
    'Gözlenen':
        'Beobachtet',
    'Standartlaştırılmış artık':
        'Standardisiertes Residuum',
    'Artıkların normal olasılık grafiği: {}':
        'Normalverteilungsdiagramm der Residuen: {}',
    'Hiçbir hedef karşılanmıyor':
        'Kein Ziel wird erreicht',
    'Arzu edilirlik: {}':
        'Erwünschtheit: {}',
    'Arzu edilirlik (d)':
        'Erwünschtheit (d)',
    'Tasarım uzayı (kodlanmış)':
        'Designraum (kodiert)',
    'Pareto: {}':
        'Pareto: {}',
    'Henüz veri yok':
        'Noch keine Daten',
    'Model geçerliliği':
        'Modellgültigkeit',
    'Tekrarlanabilirlik':
        'Reproduzierbarkeit',
    'Modelde yalnızca sabit terim var':
        'Das Modell enthält nur den konstanten Term',
    'Yanıt sabit: artıklar yalnızca yuvarlama gürültüsü, grafik çizilmedi':
        'Antwort ist konstant: die Residuen sind nur Rundungsrauschen, kein Diagramm gezeichnet',
    'Gözlenen - tahmin: {}':
        'Beobachtet - vorhergesagt: {}',
    'Tüm hedefler karşılanıyor ({n_goals} / {n_goals}): sweet spot':
        'Alle Ziele werden erreicht ({n_goals} / {n_goals}): Sweet Spot',
    'Optimum':
        'Optimum',
    'Bazı hedefler karşılanıyor ({0} / {n_goals})':
        'Einige Ziele werden erreicht ({0} / {n_goals})',
    'geçersiz bir terim var':
        'ein ungültiger Term',
    'Örnek: Kimyasal reaksiyon (3 faktör)':
        'Beispiel: Chemische Reaktion (3 Faktoren)',
    'Sıcaklık, süre ve katalizör miktarının verim (Yield) ve safsızlık (Impurity) üzerindeki etkisi. Yanıtlar examples/make_responses.py ile simüle edilmiştir.':
        'Einfluss von Temperatur, Zeit und Katalysatormenge auf die Ausbeute (Yield) und die Verunreinigung (Impurity). Die Antworten wurden mit examples/make_responses.py simuliert.',
    "'-1' (sabit terim yok) ile sabit terim birlikte seçilmiş":
        "'-1' (kein konstanter Term) wurde zusammen mit dem konstanten Term gewählt",
    'alt sınırı':
        'untere Grenze',
    'üst sınırı':
        'obere Grenze',
    'sabit değeri':
        'fester Wert',
    'Çalışma tablosu boş: önce Yeni tasarım sihirbazıyla bir tasarım oluşturun veya bir tablo içe aktarın.':
        'Die Versuchstabelle ist leer: Erzeugen Sie zuerst mit dem Assistenten für neue Versuchspläne einen Versuchsplan oder importieren Sie eine Tabelle.',
    "Tüm deneyler 'Hariç' işaretli: en az bir deneyi 'Dahil' yapın.":
        "Alle Versuche sind als 'Ausschließen' markiert: Markieren Sie mindestens einen Versuch als 'Einbeziehen'.",
    "'{resp}' yanıtının modeli geçersiz: {reason}. Analiz sayfasında 'Modeli düzenle' ile terimleri yeniden seçin.":
        "Das Modell der Antwort '{resp}' ist ungültig: {reason}. Wählen Sie die Terme im Analysefenster über 'Modell bearbeiten' neu aus.",
    'Uydurulacak veri yok: en az bir yanıt sütununa en az 2 sayısal değer girin.':
        'Keine Daten zum Anpassen: Tragen Sie in mindestens einer Antwortspalte mindestens 2 numerische Werte ein.',
    'Sabit':
        'Konstant',
    ' Sütunu boş kaldı; formülü Yanıtlar sayfasında düzeltin.':
        ' Die Spalte blieb leer; korrigieren Sie die Formel auf der Seite Antworten.',
    'En az bir yanıt için bir hedef (maksimize / minimize / hedef) seçin.':
        'Wählen Sie für mindestens eine Antwort ein Ziel (maximieren / minimieren / Zielwert).',
    'Optimizasyon sınırları: bir faktörün alt sınırı üst sınırından büyük.':
        'Optimierungsgrenzen: Die untere Grenze eines Faktors ist größer als seine obere Grenze.',
    'Kontur grafiği için iki farklı faktör seçin.':
        'Wählen Sie für das Konturdiagramm zwei verschiedene Faktoren.',
    'Kontur grafiği yalnızca sürekli faktörlerle çizilebilir.':
        'Das Konturdiagramm kann nur mit kontinuierlichen Faktoren gezeichnet werden.',
    'Sweet spot grafiği için iki farklı faktör seçin.':
        'Wählen Sie für das Sweet-Spot-Diagramm zwei verschiedene Faktoren.',
    'Sweet spot grafiği yalnızca sürekli faktörlerle çizilebilir.':
        'Das Sweet-Spot-Diagramm kann nur mit kontinuierlichen Faktoren gezeichnet werden.',
    'Kısıtlar kullanılamıyor:\n':
        'Nebenbedingungen sind nicht verwendbar:\n',
    'sınırda':
        'an der Grenze',
    'Seçilen model ({model}, {terms} terim) bu tasarımla tahmin edilemez: tasarımda yalnızca {pts} farklı nokta var veya bazı terimler birbirinden ayırt edilemiyor (örneğin 2 seviyeli bir tasarımda kare terimleri). Daha basit bir model seçin ya da CCD/Box-Behnken gibi 3 seviyeli bir tasarım kullanın.':
        'Das gewählte Modell ({model}, {terms} Terme) lässt sich mit diesem Versuchsplan nicht schätzen: Der Plan hat nur {pts} verschiedene Punkte, oder einige Terme sind nicht voneinander zu unterscheiden (z. B. quadratische Terme bei einem Plan mit 2 Stufen). Wählen Sie ein einfacheres Modell oder einen Plan mit 3 Stufen wie CCD/Box-Behnken.',
    '{k} faktör var: önce önemli faktörleri ayıklamak için Plackett-Burman tarama tasarımı (doğrusal model) önerilir.':
        'Bei {k} Faktoren: Zum Aussieben der wichtigen Faktoren wird zuerst ein Plackett-Burman-Screening-Plan (lineares Modell) empfohlen.',
    'Örnek yanıtlar üretilemedi.':
        'Beispielantworten konnten nicht erzeugt werden.',
    'içinde':
        'innerhalb',
    'dışında':
        'außerhalb',
    ' ve {0} hücre daha':
        ' und {0} weitere Zellen',
    '{name}: {0} hücre sayı değil ve modele katılmadı ({listed}{more}). Ölçülen değeri sayı olarak yazın; notları Notlar sayfasına taşıyın.':
        '{name}: {0} Zellen sind keine Zahl und gingen nicht in das Modell ein ({listed}{more}). Tragen Sie den Messwert als Zahl ein; verschieben Sie Anmerkungen in das Fenster Notizen.',
    'Kategorik faktör var: ':
        'Es gibt qualitative Faktoren: ',
    '{k} sürekli faktör için merkezi kompozit tasarım (CCF, kuadratik model, 3 merkez noktası) önerilir: optimum aramak için standart seçimdir.':
        'Für {k} kontinuierliche Faktoren wird ein zentral zusammengesetzter Plan empfohlen (CCF, quadratisches Modell, 3 Zentralpunkte): die Standardwahl für die Suche nach dem Optimum.',
    'Örnek simülasyon betiği bulunamadı: {script}':
        'Das Beispiel-Simulationsskript wurde nicht gefunden: {script}',
    'satır {i}: {0!r}':
        'Zeile {i}: {0!r}',
    '{name}: model {terms} terim içeriyor, ancak veriler yalnızca {0} tanesini ayırt edebiliyor ({pts} farklı deney noktası). Katsayılar, Q2 ve optimizasyon güvenilmez: daha basit bir model seçin (ör. 2 seviyeli tasarımda kuadratik yerine etkileşimli) veya tasarımı yanıt yüzeyi tasarımıyla (CCD) genişletin.':
        '{name}: Das Modell enthält {terms} Terme, die Daten können aber nur {0} davon unterscheiden ({pts} verschiedene Versuchspunkte). Koeffizienten, Q2 und Optimierung sind unzuverlässig: Wählen Sie ein einfacheres Modell (z. B. bei einem Plan mit 2 Stufen Wechselwirkungen statt quadratischer Terme) oder erweitern Sie den Plan zu einem Antwortflächenplan (CCD).',
    'D-optimal tasarım, kuadratik model, {runs} deney + 3 merkez noktası önerilir.':
        'Empfohlen: D-optimaler Plan, quadratisches Modell, {runs} Versuche + 3 Zentralpunkte.',
    "'{name}' yanıtı için model yok: önce bu yanıta veri girip modeli uydurun.":
        "Für die Antwort '{name}' gibt es kein Modell: Tragen Sie zuerst Daten für diese Antwort ein und passen Sie das Modell an.",
    "Optimizasyon: '{name}' faktörünün {0} sayı değil ({v!r}).":
        "Optimierung: Der Wert {0} des Faktors '{name}' ist keine Zahl ({v!r}).",
    'Örnek dosyası bulunamadı: {path}':
        'Die Beispieldatei wurde nicht gefunden: {path}',
    "'{0}' teriminde artık olmayan bir faktör var ('{1}'; faktör silinmiş veya adı değiştirilmiş olabilir)":
        "Der Term '{0}' enthält einen Faktor, den es nicht mehr gibt ('{1}'; der Faktor wurde möglicherweise gelöscht oder umbenannt)",
    "'{0}' terimi geçersiz (nitel bir faktörün karesi veya kübikten yüksek bir terim)":
        "Der Term '{0}' ist ungültig (Quadrat eines qualitativen Faktors oder ein Term höher als kubisch)",
    '{name}: artık serbestlik derecesi yok (deney sayısı = terim sayısı); Q2, ANOVA ve güven aralıkları hesaplanamaz. Daha fazla deney veya daha basit bir model gerekir.':
        '{name}: Keine Residuen-Freiheitsgrade (Anzahl Versuche = Anzahl Terme); Q2, ANOVA und Konfidenzintervalle lassen sich nicht berechnen. Es sind mehr Versuche oder ein einfacheres Modell nötig.',
    '{k} faktör için: ':
        'Bei {k} Faktoren: ',
    "Optimizasyon: '{name}' için sabit değer şu seviyelerden biri olmalı: {0} ({fx!r}).":
        "Optimierung: Der feste Wert für '{name}' muss eine dieser Stufen sein: {0} ({fx!r}).",
    "'{name}' için değer şu seviyelerden biri olmalı: {0} ({v!r}).":
        "Der Wert für '{name}' muss eine dieser Stufen sein: {0} ({v!r}).",
    "'{name}' için girilen değer sayı değil ({v!r}).":
        "Der eingetragene Wert für '{name}' ist keine Zahl ({v!r}).",
    "Çalışma tablosu satır {i}: '{0}' faktörünün değeri ({1}) seviyelerinden biri değil: {2}.":
        "Versuchstabelle, Zeile {i}: Der Wert ({1}) des Faktors '{0}' ist keine seiner Stufen: {2}.",
    'boş':
        'leer',
    "Çalışma tablosu satır {i}: '{0}' faktörünün değeri eksik veya sayı değil.":
        "Versuchstabelle, Zeile {i}: Der Wert des Faktors '{0}' fehlt oder ist keine Zahl.",
    '{name}: Q2 tanımsız. Birini dışarıda bırakma (LOO) çapraz doğrulamasında kaldıracı 1 olan bir deney var: o deney bir model terimini tek başına belirliyor, dışarıda bırakılınca kalan deneylerden tahmin edilemiyor, bu yüzden Q2 hesaplanamaz. R2 ve katsayılar geçerli. Q2 için o bölgeye deney ekleyin veya daha basit bir model seçin.':
        '{name}: Q2 ist nicht definiert. Bei der Kreuzvalidierung mit Leave-one-out gibt es einen Versuch mit Hebelwert 1: Er bestimmt allein einen Modellterm und lässt sich, wenn er weggelassen wird, aus den übrigen Versuchen nicht vorhersagen; daher ist Q2 nicht berechenbar. R2 und die Koeffizienten sind gültig. Fügen Sie für Q2 in diesem Bereich einen Versuch hinzu oder wählen Sie ein einfacheres Modell.',
    "Monte Carlo: '{n}' dağılımı için parametre negatif olmayan bir sayı olmalı ({0!r}).":
        "Monte Carlo: Der Parameter der Verteilung '{n}' muss eine nichtnegative Zahl sein ({0!r}).",
    'Ekle...':
        'Hinzufügen...',
    'Nicel':
        'Quantitativ',
    'Nitel':
        'Qualitativ',
    'Gerekli':
        'Erforderlich',
    'Kritik':
        'Kritisch',
    'Yok':
        'Keine',
    'Maksimize':
        'Maximieren',
    'Minimize':
        'Minimieren',
    'Hedef':
        'Zielwert',
    '<p><b>Ad</b>: faktörün adı (ör. Sıcaklık). Grafiklerde ve raporda bu ad görünür.</p>':
        '<p><b>Name</b>: Name des Faktors (z. B. Temperatur). Dieser Name erscheint in den Diagrammen und im Bericht.</p>',
    '<p><b>Kısaltma</b>: kısa ad (ör. Temp). Boş bırakılırsa adın ilk harfleri kullanılır.</p>':
        '<p><b>Kürzel</b>: Kurzname (z. B. Temp). Bleibt das Feld leer, werden die ersten Buchstaben des Namens verwendet.</p>',
    '<p><b>Birim</b>: ör. °C, dk, g. İsteğe bağlı ama raporu okunur kılar.</p>':
        '<p><b>Einheit</b>: z. B. °C, min, g. Optional, macht den Bericht aber besser lesbar.</p>',
    '<p><b>Tür</b>: <b>Nicel</b> faktör sayısal bir aralıkta ayarlanır (sıcaklık, süre). <b>Nitel</b> faktörün iki veya daha fazla adlandırılmış seviyesi vardır (tedarikçi A / B / C).</p>':
        '<p><b>Typ</b>: Ein <b>quantitativer</b> Faktor wird in einem numerischen Bereich eingestellt (Temperatur, Zeit). Ein <b>qualitativer</b> Faktor hat zwei oder mehr benannte Stufen (Lieferant A / B / C).</p>',
    '<p><b>Ayarlar</b>: nicel faktörde alt ve üst değer, ör. <b>40 – 60</b> veya <b>2,5 - 4</b>; nitel faktörde seviyeler virgülle ayrılarak, ör. <b>A, B</b> veya <b>Su, Etanol, Aseton</b>.</p>':
        '<p><b>Einstellungen</b>: bei einem quantitativen Faktor der untere und der obere Wert, z. B. <b>40 – 60</b> oder <b>2.5 - 4</b>; bei einem qualitativen Faktor die durch Kommas getrennten Stufen, z. B. <b>A, B</b> oder <b>Wasser, Ethanol, Aceton</b>.</p>',
    '<p><b>Ad</b>: ölçtüğünüz sonucun adı (ör. Verim).</p>':
        '<p><b>Name</b>: Name der gemessenen Größe (z. B. Ausbeute).</p>',
    '<p><b>Kısaltma</b>: kısa ad (ör. Ni%).</p>':
        '<p><b>Kürzel</b>: Kurzname (z. B. Ni%).</p>',
    '<p><b>Birim</b>: ör. %, mg/L. İsteğe bağlı.</p>':
        '<p><b>Einheit</b>: z. B. %, mg/L. Optional.</p>',
    '<p><b>Koşul</b>: <b>Kritik</b> yanıt sınırların dışına çıkarsa optimum kabul edilmez.</p>':
        '<p><b>Bedingung</b>: Liegt eine <b>kritische</b> Antwort außerhalb der Grenzen, gilt das Optimum nicht als gültig.</p>',
    '<p><b>Amaç</b>: optimizasyonda yanıtla ne yapılacağı (maksimize, minimize, hedef değer).</p>':
        '<p><b>Ziel</b>: Was die Optimierung mit der Antwort tun soll (maximieren, minimieren, Zielwert).</p>',
    '<p><b>Min</b>: kabul edilebilir en düşük değer.</p>':
        '<p><b>Min</b>: kleinster zulässiger Wert.</p>',
    '<p><b>Hedef</b>: ulaşmak istediğiniz değer.</p>':
        '<p><b>Zielwert</b>: der Wert, den Sie erreichen möchten.</p>',
    '<p><b>Maks</b>: kabul edilebilir en yüksek değer.</p>':
        '<p><b>Max</b>: größter zulässiger Wert.</p>',
    'tablo düzenleme':
        'Tabellenbearbeitung',
    'Öğe':
        'Element',
    'Tablo güncellendi':
        'Tabelle aktualisiert',
    'öğe':
        'Element',
    'Faktörler':
        'Faktoren',
    'faktör düzenleme':
        'Faktorbearbeitung',
    'Faktör':
        'Faktor',
    'Faktör değişikliği':
        'Faktoränderung',
    'faktör':
        'Faktor',
    'Yanıtlar':
        'Antworten',
    'yanıt düzenleme':
        'Antwortbearbeitung',
    'Yanıt':
        'Antwort',
    'yanıt':
        'Antwort',
    'kısıt düzenleme':
        'Nebenbedingungen bearbeiten',
    'Ad':
        'Name',
    'Kısaltma':
        'Kürzel',
    'Birim':
        'Einheit',
    'Tür':
        'Typ',
    'Ayarlar':
        'Einstellungen',
    'Koşul':
        'Bedingung',
    'Amaç':
        'Ziel',
    'Min':
        'Min',
    'Maks':
        'Max',
    'Formül':
        'Formel',
    'Yeni...':
        'Neu...',
    'Düzenle...':
        'Bearbeiten...',
    'Sil':
        'Löschen',
    'Yeni bir satır eklemek için buraya adı yazın.':
        'Geben Sie hier einen Namen ein, um eine neue Zeile hinzuzufügen.',
    'Seçili satırları siler.':
        'Löscht die ausgewählten Zeilen.',
    'Seçili hücreyi düzenler (çift tıklamakla aynı).':
        'Bearbeitet die ausgewählte Zelle (wie ein Doppelklick).',
    'Her satır bir kısıt: katsayı × faktör toplamı ≤ (veya ≥) sınır, gerçek birimlerle. Boş katsayı sıfırdır.':
        'Jede Zeile ist eine Nebenbedingung: Summe aus Koeffizient × Faktor ≤ (oder ≥) Grenze, in realen Einheiten. Ein leerer Koeffizient ist null.',
    'Kısıt ekle':
        'Nebenbedingung hinzufügen',
    'Kısıtı sil':
        'Nebenbedingung löschen',
    'Yeni bir doğrusal kısıt satırı ekler.':
        'Fügt eine neue Zeile für eine lineare Nebenbedingung hinzu.',
    'Seçili kısıtları siler.':
        'Löscht die ausgewählten Nebenbedingungen.',
    'Silmek için önce tabloda bir satır seçin.':
        'Wählen Sie zum Löschen zuerst eine Zeile in der Tabelle aus.',
    'Düzenlemek için önce tabloda bir hücre seçin.':
        'Wählen Sie zum Bearbeiten zuerst eine Zelle in der Tabelle aus.',
    'Geçersiz değer':
        'Ungültiger Wert',
    'Ad kullanılamaz':
        'Name nicht verwendbar',
    'Formül kullanılamaz':
        'Formel nicht verwendbar',
    'Silmek için önce tabloda bir kısıt seçin.':
        'Wählen Sie zum Löschen zuerst eine Nebenbedingung in der Tabelle aus.',
    "Ayarları '40 – 60' biçiminde yazın (alt – üst); girilen: '{text}'.":
        "Schreiben Sie die Einstellungen in der Form '40 – 60' (untere – obere Grenze); eingegeben: '{text}'.",
    "Alt ve üst değeri yazın (ör. 40 – 60); girilen: '{text}'.":
        "Geben Sie den unteren und den oberen Wert ein (z. B. 40 – 60); eingegeben: '{text}'.",
    "'{name}' ayrılmış bir sütun adı; başka bir ad seçin.":
        "'{name}' ist ein reservierter Spaltenname; wählen Sie einen anderen Namen.",
    "'{name}' adı bir {other_kind} için kullanılıyor. Faktör ve yanıt adları birbirinden farklı olmalı; başka bir ad seçin.":
        "Der Name '{name}' ist bereits vergeben ({other_kind}). Faktor- und Antwortnamen müssen sich unterscheiden; wählen Sie einen anderen Namen.",
    "'{name}' adı başka bir {kind} için kullanılıyor; başka bir ad seçin.":
        "Der Name '{name}' ist bereits vergeben ({kind}); wählen Sie einen anderen Namen.",
    "'{name}' adı, '{twin}' {twin_kind} adından yalnızca büyük/küçük harf veya Türkçe harflerle ayrılıyor; bu ikisi aynı ad sayılır. Başka bir ad seçin.":
        "Der Name '{name}' unterscheidet sich vom Namen '{twin}' ({twin_kind}) nur in Groß-/Kleinschreibung oder türkischen Buchstaben; beide gelten als derselbe Name. Wählen Sie einen anderen Namen.",
    "'{name}' formülü kullanılamaz: {0}. Eski formül ({1}) geri yazıldı.":
        "Die Formel von '{name}' ist nicht verwendbar: {0}. Die alte Formel ({1}) wurde wiederhergestellt.",
    'yok':
        'keine',
    'İşaret':
        'Markierung',
    'Sınır':
        'Grenze',
    'Kısıt':
        'Nebenbedingung',
    'Kısıtlar: {0}':
        'Nebenbedingungen: {0}',
    'Kısıt için önce en az bir nicel faktör tanımlayın.':
        'Definieren Sie für eine Nebenbedingung zuerst mindestens einen quantitativen Faktor.',
    "Nitel faktörün en az iki seviyesini virgülle ayırarak yazın (ör. A, B, C); girilen: '{text}'.":
        "Schreiben Sie mindestens zwei Stufen des qualitativen Faktors durch Kommas getrennt (z. B. A, B, C); eingegeben: '{text}'.",
    'Nitel faktör en çok {MAX_LEVELS} seviye alabilir; girilen: {0}.':
        'Ein qualitativer Faktor kann höchstens {MAX_LEVELS} Stufen haben; eingegeben: {0}.',
    "Nitel faktörün seviyeleri birbirinden farklı olmalı; girilen: '{text}'.":
        "Die Stufen eines qualitativen Faktors müssen voneinander verschieden sein; eingegeben: '{text}'.",
    "Ayarlar sayı olmalı (ör. 2,5 – 4); girilen: '{text}'.":
        "Die Einstellungen müssen Zahlen sein (z. B. 2.5 – 4); eingegeben: '{text}'.",
    "{0} adı boş bırakılamaz; eski ad ('{before}') geri yazıldı. Silmek için satırı seçip 'Sil' düğmesini kullanın.":
        "Der Name ({0}) darf nicht leer sein; der alte Name ('{before}') wurde wiederhergestellt. Wählen Sie zum Löschen die Zeile aus und verwenden Sie die Schaltfläche 'Löschen'.",
    "'{resp}' modelinden nitel faktörün kare (üs) terimleri çıkarıldı: {0}. Nitel bir faktörün karesi tahmin edilemez.":
        "Aus dem Modell von '{resp}' wurden die quadratischen (Potenz-)Terme qualitativer Faktoren entfernt: {0}. Das Quadrat eines qualitativen Faktors lässt sich nicht schätzen.",
    "'{name}' formülü silinmiş bir adı kullanıyordu ({0}); bu ad artık yeni bir faktöre veya yanıta ait ve formül onun değerlerini kullanıyor. İstemediyseniz formülü Yanıtlar sayfasında düzeltin.":
        "Die Formel von '{name}' verwendete einen gelöschten Namen ({0}); dieser Name gehört jetzt zu einem neuen Faktor oder einer neuen Antwort, und die Formel nutzt deren Werte. Falls das nicht gewollt ist, korrigieren Sie die Formel auf der Seite Antworten.",
    "'{name}' faktörünün seviyeleri yeniden adlandırıldı ({pairs}); çalışma tablosunda {n} hücre yeni adı aldı. Geri almak için Düzen → Geri al.":
        "Die Stufen des Faktors '{name}' wurden umbenannt ({pairs}); in der Versuchstabelle haben {n} Zellen den neuen Namen erhalten. Zum Rückgängigmachen: Bearbeiten → Rückgängig.",
    'En çok {MAX_CONSTRAINTS} kısıt girilebilir.':
        'Es können höchstens {MAX_CONSTRAINTS} Nebenbedingungen eingegeben werden.',
    "'{name}': çalışma tablosundaki şu değerler hiçbir seviyeye uymuyor: {0}. Bu hücreleri seviyelerden biriyle düzeltin.":
        "'{name}': Diese Werte in der Versuchstabelle passen zu keiner Stufe: {0}. Korrigieren Sie diese Zellen mit einer der Stufen.",
    "{0}: '{text}' bir sayı değil.":
        "{0}: '{text}' ist keine Zahl.",
    "'{0}' bir sayı değil.":
        "'{0}' ist keine Zahl.",
    "'{name}': çalışma tablosundaki şu değerler sayı değil: {0}. Bu hücrelere sayı girin.":
        "'{name}': Diese Werte in der Versuchstabelle sind keine Zahlen: {0}. Tragen Sie in diese Zellen Zahlen ein.",
    '{APP_NAME} projesi (*{FILE_SUFFIX});;Tüm dosyalar (*)':
        '{APP_NAME}-Projekt (*{FILE_SUFFIX});;Alle Dateien (*)',
    'İptal':
        'Abbrechen',
    '&Yeni tasarım (sihirbaz)...':
        '&Neuer Versuchsplan (Assistent)...',
    '&Aç...':
        '&Öffnen...',
    '&Kaydet':
        '&Speichern',
    'Örnek projeyi aç':
        'Beispielprojekt öffnen',
    'Son kullanılanlar':
        'Zuletzt verwendet',
    'Geri al':
        'Rückgängig',
    'Yinele':
        'Wiederholen',
    'Tasarım sihirbazı (bu projeyi düzenle)...':
        'Versuchsplan-Assistent (dieses Projekt bearbeiten)...',
    'Deney bölgesi kısıtı ekle':
        'Nebenbedingung für den Versuchsraum hinzufügen',
    'Modeli uydur':
        'Modell anpassen',
    'Optimize et':
        'Optimieren',
    'Rapor oluştur (HTML / PDF)...':
        'Bericht erstellen (HTML / PDF)...',
    'Komut ara':
        'Befehl suchen',
    'Bu sayfa için yardım':
        'Hilfe zu dieser Seite',
    'Araç çubuğu':
        'Symbolleiste',
    'Yeni bir deney tasarımı: sihirbaz amaç, yanıtlar, faktörler ve tasarım seçimini sorar (Ctrl+N).':
        'Ein neuer Versuchsplan: Der Assistent fragt nach Ziel, Antworten, Faktoren und Planwahl (Strg+N).',
    'Kayıtlı bir projeyi (.doeproj) aç (Ctrl+O).':
        'Ein gespeichertes Projekt (.doeproj) öffnen (Strg+O).',
    'Projeyi kaydet (Ctrl+S).':
        'Das Projekt speichern (Strg+S).',
    'Rapor oluştur (HTML / PDF, Ctrl+R).':
        'Bericht erstellen (HTML / PDF, Strg+R).',
    'Sonuçlar hazır: raporu oluşturun (HTML / PDF) ve projeyi kaydedin (Ctrl+S).':
        'Die Ergebnisse sind fertig: Erstellen Sie den Bericht (HTML / PDF) und speichern Sie das Projekt (Strg+S).',
    'Rapor oluştur...':
        'Bericht erstellen...',
    'Rapor için önce geçerli faktörler tanımlayın (Yeni tasarım sihirbazı).':
        'Definieren Sie für den Bericht zuerst gültige Faktoren (Assistent für neue Versuchspläne).',
    'Rapor oluştur':
        'Bericht erstellen',
    'PDF belgesi (*.pdf);;Web sayfası (*.html)':
        'PDF-Dokument (*.pdf);;Webseite (*.html)',
    'Rapor hazırlanıyor...':
        'Der Bericht wird vorbereitet...',
    'Adsız':
        'Unbenannt',
    'Geri alındı':
        'Rückgängig gemacht',
    'Yinelendi':
        'Wiederholt',
    'Değişiklikleri kaydetmek istiyor musunuz?':
        'Möchten Sie die Änderungen speichern?',
    'Kaydet':
        'Speichern',
    'Kaydetme':
        'Nicht speichern',
    'Tasarım sihirbazı':
        'Versuchsplan-Assistent',
    'Tasarım oluşturuluyor...':
        'Der Versuchsplan wird erzeugt...',
    "Yeni proje: 'Yeni tasarım (sihirbaz)' ile başlayın.":
        "Neues Projekt: Beginnen Sie mit 'Neuer Versuchsplan (Assistent)'.",
    'Proje aç':
        'Projekt öffnen',
    'Projeyi kaydet':
        'Projekt speichern',
    'Örnek proje yüklendi: tasarım ve simüle ölçümler hazır. Analiz sayfasına geçebilirsiniz.':
        'Beispielprojekt geladen: Versuchsplan und simulierte Messwerte sind fertig. Sie können zum Analysefenster wechseln.',
    'Hızlı başlangıç':
        'Schnellstart',
    'Farklı kaydet...':
        'Speichern unter...',
    'Çı&kış':
        '&Beenden',
    'Hakkında':
        'Info',
    'Yeni tasarım':
        'Neuer Versuchsplan',
    'Aç':
        'Öffnen',
    'Analiz':
        'Analyse',
    'Optimizasyon':
        'Optimierung',
    'Rapor':
        'Bericht',
    '(boş)':
        '(leer)',
    'Yeni tasarım sihirbazını başlatın: amaç, yanıtlar, faktörler ve tasarım adım adım seçilir.':
        'Starten Sie den Assistenten für neue Versuchspläne: Ziel, Antworten, Faktoren und Plan werden Schritt für Schritt gewählt.',
    'Yeni tasarım sihirbazı →':
        'Assistent für neue Versuchspläne →',
    'Faktör tablosunun altındaki kırmızı uyarıları düzeltin.':
        'Beheben Sie die roten Hinweise unter der Faktortabelle.',
    'Yanıtlar sayfasında ölçeceğiniz sonuçları tanımlayın (veya sihirbazı kullanın).':
        'Definieren Sie auf der Seite Antworten die Ergebnisse, die Sie messen werden (oder nutzen Sie den Assistenten).',
    'Yanıt tablosunun altındaki kırmızı uyarıları düzeltin.':
        'Beheben Sie die roten Hinweise unter der Antworttabelle.',
    "Tasarım sihirbazında bir tasarım seçip 'Bitir'e basın: çalışma tablosu oluşturulur.":
        "Wählen Sie im Versuchsplan-Assistenten einen Plan und klicken Sie auf 'Fertigstellen': Die Versuchstabelle wird erzeugt.",
    'Tasarım sihirbazı →':
        'Versuchsplan-Assistent →',
    "Deneyleri Çalışma Sırası'na göre yapın ve ölçtüğünüz değerleri çalışma tablosunun yeşil başlıklı yanıt sütunlarına girin (eksikler boş kalabilir).":
        'Führen Sie die Versuche in der Reihenfolge der Spalte Versuchsfolge durch und tragen Sie die gemessenen Werte in die Antwortspalten mit grünem Kopf der Versuchstabelle ein (fehlende dürfen leer bleiben).',
    "Analiz sayfasında 'Modeli uydur' düğmesine basın.":
        "Klicken Sie im Analysefenster auf 'Modell anpassen'.",
    'Optimizasyon sayfasında en az bir yanıt için amaç seçin (Maksimize / Minimize / Hedef).':
        'Wählen Sie im Optimierungsfenster für mindestens eine Antwort ein Ziel (Maximieren / Minimieren / Zielwert).',
    "Optimizasyon sayfasında 'Optimize et' düğmesine basın.":
        "Klicken Sie im Optimierungsfenster auf 'Optimieren'.",
    'Rapor oluşturulamadı':
        'Der Bericht konnte nicht erstellt werden',
    'rapor':
        'Bericht',
    'Rapor dosyası yazılıyor...':
        'Die Berichtsdatei wird geschrieben...',
    'Bir hesaplama sürüyor; bitmesini bekleyin.':
        'Eine Berechnung läuft; warten Sie, bis sie fertig ist.',
    'Bir hesaplama sürüyor. Bitince yeniden deneyin.':
        'Eine Berechnung läuft. Versuchen Sie es erneut, wenn sie fertig ist.',
    'değişiklik':
        'Änderung',
    'Kısıt eklenemedi':
        'Die Nebenbedingung konnte nicht hinzugefügt werden',
    'proje':
        'Projekt',
    'Hesaplama sürerken proje değişti; sonuç kullanılmadı. Lütfen yeniden çalıştırın.':
        'Das Projekt hat sich während der Berechnung geändert; das Ergebnis wurde nicht verwendet. Bitte starten Sie sie erneut.',
    'Hesaplama sürerken proje değişti; sonuç kullanılmadı.':
        'Das Projekt hat sich während der Berechnung geändert; das Ergebnis wurde nicht verwendet.',
    'Onay':
        'Bestätigung',
    'Soru':
        'Frage',
    "'{0}' projesinde kaydedilmemiş değişiklikler var.":
        "Das Projekt '{0}' enthält nicht gespeicherte Änderungen.",
    'Tasarım oluşturulamadı':
        'Der Versuchsplan konnte nicht erzeugt werden',
    'Proje açıldı: {path}':
        'Projekt geöffnet: {path}',
    'Kaydedilmedi: dosya başka bir yerde değiştirilmiş.':
        'Nicht gespeichert: Die Datei wurde an anderer Stelle geändert.',
    'Proje kaydedilemedi':
        'Das Projekt konnte nicht gespeichert werden',
    'Kaydedildi: {path}':
        'Gespeichert: {path}',
    'Örnek proje açılamadı':
        'Das Beispielprojekt konnte nicht geöffnet werden',
    'Rapor kaydedildi: {path}':
        'Bericht gespeichert: {path}',
    'Proje dosyası, siz açtıktan veya son kaydettikten sonra başka bir pencere ya da program tarafından değiştirildi:\n{0}\n\nÜzerine yazarsanız oradaki değişiklikler kaybolur. Projeyi başka bir adla kaydedebilirsiniz.':
        'Die Projektdatei wurde, nachdem Sie sie geöffnet oder zuletzt gespeichert haben, von einem anderen Fenster oder Programm geändert:\n{0}\n\nWenn Sie sie überschreiben, gehen die dortigen Änderungen verloren. Sie können das Projekt unter einem anderen Namen speichern.',
    'Üzerine yaz':
        'Überschreiben',
    'Vazgeç':
        'Verwerfen',
    '{0} sayfasını aç →':
        'Seite {0} öffnen →',
    '{0} - rapor':
        '{0} - Bericht',
    "Tasarım oluşturuldu: {0} deney. Deneyleri Çalışma Sırası'na göre yapın.":
        'Versuchsplan erzeugt: {0} Versuche. Führen Sie die Versuche in der Reihenfolge der Versuchsfolge durch.',
    "Her yanıt için regresyon modeli uydurulur. R2 uyumu, Q2 tahmin gücünü gösterir (ikisi de 1'e yakın ve aralarındaki fark 0,3'ten küçük olmalı). Model geçerliliği 0,25'in, tekrarlanabilirlik 0,5'in üzerinde olmalıdır.":
        'Für jede Antwort wird ein Regressionsmodell angepasst. R2 zeigt die Anpassung, Q2 die Vorhersagekraft (beide sollten nahe 1 liegen, ihre Differenz kleiner als 0.3 sein). Die Modellgültigkeit sollte über 0.25, die Reproduzierbarkeit über 0.5 liegen.',
    'Toplam (düzeltilmiş)':
        'Gesamt (korrigiert)',
    'Regresyon':
        'Regression',
    'Artık':
        'Residuum',
    'Uyum eksikliği':
        'Anpassungsmangel',
    'Saf hata (tekrarlar)':
        'Reiner Fehler (Wiederholungen)',
    'Önce Faktörler sayfasında geçerli faktörler tanımlayın.':
        'Definieren Sie zuerst auf der Seite Faktoren gültige Faktoren.',
    "Çalışma tablosu boş: önce Tasarım sayfasında 'Oluştur'a basın.":
        "Die Versuchstabelle ist leer: Klicken Sie zuerst auf der Seite Versuchsplan auf 'Erzeugen'.",
    "Çalışma Tablosu'nda en az bir yanıta en az 2 ölçüm girin.":
        'Tragen Sie in der Versuchstabelle für mindestens eine Antwort mindestens 2 Messwerte ein.',
    'Önce geçerli faktörler tanımlayın.':
        'Definieren Sie zuerst gültige Faktoren.',
    'Önce en az bir yanıt tanımlayın.':
        'Definieren Sie zuerst mindestens eine Antwort.',
    'Modeli incelt':
        'Modell reduzieren',
    'Modeli düzenle...':
        'Modell bearbeiten...',
    'Her yanıt için regresyon modelini uydurur.':
        'Passt das Regressionsmodell für jede Antwort an.',
    'Her yanıt için modelde kalacak terimleri seçin (elle model inceltme).':
        'Wählen Sie für jede Antwort die Terme, die im Modell bleiben sollen (manuelle Modellreduktion).',
    'model ayarı':
        'Modelleinstellung',
    'Model uyduruluyor...':
        'Das Modell wird angepasst...',
    'Model uydurulamadı':
        'Das Modell konnte nicht angepasst werden',
    "Model henüz uydurulmadı: 'Modeli uydur' düğmesine basın.":
        "Das Modell wurde noch nicht angepasst: Klicken Sie auf 'Modell anpassen'.",
    'Grafik':
        'Diagramm',
    'Model:':
        'Modell:',
    'Yöntem:':
        'Methode:',
    'Çapraz doğrulama:':
        'Kreuzvalidierung:',
    'Grup:':
        'Gruppe:',
    'Gösterilen yanıt:':
        'Angezeigte Antwort:',
    'Yanıt yüzeyi':
        'Antwortfläche',
    'Kontur':
        'Kontur',
    'Pareto':
        'Pareto',
    'Gözlenen - tahmin':
        'Beobachtet - vorhergesagt',
    'Katsayılar':
        'Koeffizienten',
    'Uyum özeti':
        'Anpassungsübersicht',
    'Artıkların normal olasılık grafiği':
        'Normalverteilungsdiagramm der Residuen',
    'Özet tablosu':
        'Übersichtstabelle',
    'Model inceltme':
        'Modellreduktion',
    'Modeli düzenle':
        'Modell bearbeiten',
    'Model uyarısı':
        'Modellhinweis',
    'R2 düz.':
        'R2 korr.',
    'Terim':
        'Term',
    'Artık serb. d.':
        'Resid.-FG',
    'Artık std. sapma':
        'Resid.-Std.-Abw.',
    'Koşul sayısı':
        'Konditionszahl',
    'Yöntem':
        'Methode',
    'Kaynak':
        'Quelle',
    'Serbestlik derecesi':
        'Freiheitsgrade',
    'Kareler toplamı':
        'Quadratsumme',
    'Kareler ortalaması':
        'Mittleres Quadrat',
    'Katsayı':
        'Koeffizient',
    'Std. hata':
        'Std.-Fehler',
    '%95 GA alt':
        '95 %-KI unten',
    '%95 GA üst':
        '95 %-KI oben',
    'Çıkarılan terim':
        'Entfernter Term',
    'Kalan terim':
        'Verbleibender Term',
    ". Diğerleri 'Model:' ayarını kullanır.":
        ". Die übrigen verwenden die Einstellung 'Modell:'.",
    'Model uyduruldu: ':
        'Modell angepasst: ',
    'Veri olmadığı için modellenmedi (en az 2 ölçüm gerekir): ':
        'Mangels Daten nicht modelliert (mindestens 2 Messwerte nötig): ',
    'İnceltme kapalı':
        'Reduktion aus',
    'Grafik çizilemedi':
        'Das Diagramm konnte nicht gezeichnet werden',
    'Kendi modeli olan yanıtlar: ':
        'Antworten mit eigenem Modell: ',
    'Deney sayısı ({runs}) model terim sayısına ({terms}) eşit veya daha az: artık serbestlik derecesi kalmıyor, model sınanamaz ve çapraz doğrulanamaz. Model terimi sayısını azaltın veya deney ekleyin.':
        'Die Versuchszahl ({runs}) ist nicht größer als die Zahl der Modellterme ({terms}): Es bleiben keine Residuen-Freiheitsgrade, das Modell lässt sich weder testen noch kreuzvalidieren. Verringern Sie die Zahl der Modellterme oder ergänzen Sie Versuche.',
    '{name}: model doymuş (artık serbestlik derecesi yok), bu yüzden terim çıkarma (inceltme) yapılmadı ve tüm terimler korundu. R2 = 1 bu durumda bir anlam taşımaz.':
        '{name}: Das Modell ist gesättigt (keine Residuen-Freiheitsgrade), daher wurden keine Terme entfernt (keine Verfeinerung) und alle Terme beibehalten. R2 = 1 hat hier keine Aussagekraft.',
    '(tam model, doymuş: inceltme yapılmadı)':
        '(Vollmodell, gesättigt: nicht verfeinert)',
    '(tam model)':
        '(volles Modell)',
    '{label}: yanıt yüzeyi':
        '{label}: Antwortfläche',
    '{label}: tahmin kontur grafiği':
        '{label}: Konturdiagramm der Vorhersage',
    ' (veri yok, atlandı: {0})':
        ' (keine Daten, übersprungen: {0})',
    ' ({0} bileşen)':
        ' ({0} Komponenten)',
    'Evet':
        'Ja',
    'Hayır':
        'Nein',
    'Bu sayfa için kısa yardım (F1)':
        'Kurzhilfe zu dieser Seite (F1)',
    'Yardımı kapat':
        'Hilfe schließen',
    'Sonraki adım: ':
        'Nächster Schritt: ',
    '<p><b>Şu an kullanılamaz:</b> {0}</p>':
        '<p><b>Derzeit nicht verfügbar:</b> {0}</p>',
    'İncelediğiniz değişkenler. Ayarlar sütununa nicel faktör için alt ve üst değeri (ör. 40 – 60), nitel faktör için seviyeleri virgülle ayırarak (ör. A, B, C) yazın. Ondalık ayırıcı olarak virgül veya nokta kullanılabilir.':
        'Die Variablen, die Sie untersuchen. Tragen Sie in die Spalte Einstellungen bei einem quantitativen Faktor den unteren und den oberen Wert ein (z. B. 40 – 60), bei einem qualitativen Faktor die durch Kommas getrennten Stufen (z. B. A, B, C). Als Dezimaltrennzeichen sind Komma oder Punkt erlaubt.',
    'Ölçeceğiniz sonuçlar (ör. verim, safsızlık). Her yanıt çalışma tablosunda yeşil başlıklı bir sütun olur; Amaç, Min, Hedef ve Maks optimizasyonda kullanılır.':
        'Die Ergebnisse, die Sie messen werden (z. B. Ausbeute, Verunreinigung). Jede Antwort wird in der Versuchstabelle zu einer Spalte mit grünem Kopf; Ziel, Min, Zielwert und Max werden in der Optimierung verwendet.',
    'Kısıtlar (deney bölgesi)':
        'Nebenbedingungen (Versuchsraum)',
    'Terimler:':
        'Terme:',
    'Sabit terim':
        'Konstante',
    'Sabit terim (1)':
        'Konstanter Term (1)',
    'Modelde sabit terim olsun mu? Neredeyse her zaman açık kalmalıdır.':
        'Soll das Modell einen konstanten Term enthalten? Er sollte fast immer eingeschaltet bleiben.',
    'Tümünü seç':
        'Alle auswählen',
    'Bu yanıt için listedeki bütün terimleri seçer.':
        'Wählt für diese Antwort alle Terme der Liste aus.',
    'Yalnızca ana etkiler':
        'Nur Haupteffekte',
    'Bu yanıt için yalnızca faktörlerin kendisini (doğrusal model) seçer.':
        'Wählt für diese Antwort nur die Faktoren selbst (lineares Modell) aus.',
    'Tümünü geri al':
        'Alles zurücksetzen',
    'Tamam':
        'OK',
    'Yanıt:':
        'Antwort:',
    '⚠ Yalnızca sabit terim seçili: model ortalamayı tahmin eder.':
        '⚠ Nur der konstante Term ist ausgewählt: Das Modell schätzt den Mittelwert.',
    "Model terimleri değişti: 'Modeli uydur' ile yeniden uydurun.":
        "Die Modellterme haben sich geändert: Passen Sie mit 'Modell anpassen' erneut an.",
    "Bütün yanıtları 'Model:' ayarındaki modele döndürür ({0}).":
        "Setzt alle Antworten auf das Modell der Einstellung 'Modell:' zurück ({0}).",
    'Seçili terim: {n} (sabit dahil) · dahil edilen deney: {runs}':
        'Ausgewählte Terme: {n} (einschließlich Konstante) · einbezogene Versuche: {runs}',
    'Terimler: {0}':
        'Terme: {0}',
    '⚠ Hiyerarşi bozuk: {shown} modelde yok. Genellikle alt terimler de seçilmelidir.':
        '⚠ Die Hierarchie ist verletzt: {shown} fehlt im Modell. Meist sollten auch die untergeordneten Terme gewählt werden.',
    '⚠ Terim sayısı ({n}) dahil deney sayısından ({runs}) küçük olmalı.':
        '⚠ Die Anzahl der Terme ({n}) muss kleiner sein als die Anzahl der einbezogenen Versuche ({runs}).',
    '{t} için {m}':
        '{m} für {t}',
    'Notlar':
        'Notizen',
    'Projenin adı ve açıklaması (amaç, malzeme, ölçüm yöntemi) ve projenin genel durumu.':
        'Name und Beschreibung des Projekts (Ziel, Material, Messverfahren) sowie der allgemeine Stand des Projekts.',
    'Proje bilgileri':
        'Projektinformationen',
    'Örn. Reaksiyon verimi optimizasyonu':
        'z. B. Optimierung der Reaktionsausbeute',
    'Amaç, malzeme, ölçüm yöntemi gibi notlar...':
        'Notizen zu Ziel, Material, Messverfahren usw...',
    'Proje adı':
        'Projektname',
    'Açıklama':
        'Beschreibung',
    'Dosya':
        'Datei',
    'Genel bakış':
        'Überblick',
    'proje adı':
        'Projektname',
    'açıklama':
        'Beschreibung',
    'Henüz kaydedilmedi':
        'Ungespeichert',
    '<b>Tasarım:</b> henüz oluşturulmadı':
        '<b>Versuchsplan:</b> noch nicht erzeugt',
    '<b>Faktörler ({0}):</b> ':
        '<b>Faktoren ({0}):</b> ',
    '<b>Yanıtlar ({0}):</b> ':
        '<b>Antworten ({0}):</b> ',
    '<b>Amaç:</b> {0}':
        '<b>Ziel:</b> {0}',
    '<b>Tasarım:</b> {0}, {1} deney':
        '<b>Versuchsplan:</b> {0}, {1} Versuche',
    '<b>Girilen ölçümler:</b> {filled}':
        '<b>Eingetragene Messwerte:</b> {filled}',
    '<b>Model:</b> uyduruldu (':
        '<b>Modell:</b> angepasst (',
    '<b>Optimizasyon:</b> toplam istenebilirlik {d}':
        '<b>Optimierung:</b> Gesamtwünschbarkeit {d}',
    '<b>Hariç tutulan deney:</b> {excluded}':
        '<b>Ausgeschlossene Versuche:</b> {excluded}',
    "Nitel bir faktörün Monte Carlo dağılımı her zaman 'Sabit': seviyeler arasında sapma tanımlı değildir. Sapmayı nicel faktörlere girin.":
        "Die Monte-Carlo-Verteilung eines qualitativen Faktors ist immer 'Konstant': Zwischen Stufen ist keine Streuung definiert. Geben Sie die Streuung bei den quantitativen Faktoren ein.",
    'Alt sınır':
        'Untere Grenze',
    'Üst sınır':
        'Obere Grenze',
    'Ağırlık':
        'Gewichtung',
    'MC dağılımı':
        'MC-Verteilung',
    'Parametre':
        'Parameter',
    'Sabit tutulan faktör':
        'Konstant gehaltener Faktor',
    'Değer (boş = optimum)':
        'Wert (leer = Optimum)',
    'Her yanıt için hedefi ve kabul sınırlarını girin. Maksimize: alt sınır < hedef; minimize: hedef < üst sınır; hedef: alt < hedef < üst. Hata olasılığı, faktörlerdeki sapmalarla (Monte Carlo) bir yanıtın sınırların dışına çıkma olasılığıdır.':
        'Geben Sie für jede Antwort das Ziel und die Akzeptanzgrenzen ein. Maximieren: untere Grenze < Ziel; minimieren: Ziel < obere Grenze; Zielwert: untere < Ziel < obere. Die Fehlerwahrscheinlichkeit ist die Wahrscheinlichkeit, dass eine Antwort bei Streuungen der Faktoren (Monte Carlo) außerhalb der Grenzen liegt.',
    "Hedefler tablosunun 'Amaç' sütununda en az bir yanıt için Maksimize, Minimize veya Hedef seçin.":
        "Wählen Sie in der Spalte 'Ziel' der Zieltabelle für mindestens eine Antwort Maximieren, Minimieren oder Zielwert.",
    'Yanıt hedefleri':
        'Antwortziele',
    'Faktör sınırları ve Monte Carlo dağılımları (boş sınır = tasarım aralığı)':
        'Faktorgrenzen und Monte-Carlo-Verteilungen (leere Grenze = Bereich des Versuchsplans)',
    'Hata olasılığını hesapla (Monte Carlo)':
        'Fehlerwahrscheinlichkeit berechnen (Monte Carlo)',
    'Artık gürültüsünü ekle':
        'Mit Residualrauschen',
    '<p>Grafikte görünmeyen faktörlerin değeri. Boş bırakılırsa optimum (henüz optimizasyon yoksa tasarımın merkezi) kullanılır.</p>':
        '<p>Der Wert der Faktoren, die im Diagramm nicht erscheinen. Bleibt das Feld leer, wird das Optimum verwendet (ohne Optimierung die Mitte des Versuchsplans).</p>',
    'Kontur grafiği':
        'Konturdiagramm',
    'Sweet spot':
        'Sweet Spot',
    'En iyi faktör ayarlarını arar (çok başlangıçlı) ve hata olasılığını hesaplar.':
        'Sucht die besten Faktoreinstellungen (mit mehreren Startpunkten) und berechnet die Fehlerwahrscheinlichkeit.',
    'yanıt hedefi':
        'Antwortziel',
    'Geçersiz hedef değeri':
        'Ungültiger Zielwert',
    'faktör sınırı / dağılımı':
        'Faktorgrenze / Verteilung',
    'Geçersiz faktör değeri':
        'Ungültiger Faktorwert',
    'Monte Carlo ayarı':
        'Monte-Carlo-Einstellung',
    'sabit tutulan değer':
        'konstant gehaltener Wert',
    'Optimizasyon çalışıyor...':
        'Die Optimierung läuft...',
    'Optimizasyon başarısız':
        'Die Optimierung ist fehlgeschlagen',
    'Sweet spot: karşılanan hedef sayısı':
        'Sweet Spot: Anzahl erreichter Ziele',
    'optimumda':
        'im Optimum',
    'tasarım merkezinde':
        'in der Mitte des Versuchsplans',
    'Simülasyon sayısı:':
        'Anzahl Simulationen:',
    'Tohum:':
        'Startwert:',
    'X ekseni:':
        'X-Achse:',
    'Y ekseni:':
        'Y-Achse:',
    'Kırmızı işaretli hücrelere sayı girin; bu değerlerle optimizasyon yapılamaz.':
        'Tragen Sie in die rot markierten Zellen Zahlen ein; mit diesen Werten ist keine Optimierung möglich.',
    'Hesaplanmadı (Monte Carlo kapalı).':
        'Nicht berechnet (Monte Carlo aus).',
    '{name} (formülden)':
        '{name} (aus Formel)',
    'Alt':
        'Untere',
    'Üst':
        'Obere',
    'En iyi ayar':
        'Einstellung',
    'Tahmin':
        'Vorhersage',
    'Puan':
        'Wert',
    'Kısıtlar optimumda: ':
        'Nebenbedingungen im Optimum: ',
    'Kontur grafiği için iki farklı sürekli faktör seçin.':
        'Wählen Sie für das Konturdiagramm zwei verschiedene kontinuierliche Faktoren.',
    'Sweet spot için önce Analiz sayfasında modeli uydurun.':
        'Passen Sie für den Sweet Spot zuerst auf der Seite Analyse das Modell an.',
    'Sweet spot için hedefler tablosunda en az bir amaç seçin.':
        'Wählen Sie für den Sweet Spot in der Zieltabelle mindestens ein Ziel.',
    'Sweet spot için iki farklı sürekli faktör seçin.':
        'Wählen Sie für den Sweet Spot zwei verschiedene kontinuierliche Faktoren.',
    '. Sabit sütunu boşsa optimizasyon her seviyeyi dener; bir seviye yazarak sabitleyin.</p>':
        '. Ist die Spalte Konstant leer, probiert die Optimierung jede Stufe; legen Sie sie durch Eingabe einer Stufe fest.</p>',
    'Şu hücreler sayı olmalı (kırmızı işaretlendi):\n':
        'Diese Zellen müssen Zahlen sein (rot markiert):\n',
    'Kontur grafiği çizilemedi':
        'Das Konturdiagramm konnte nicht gezeichnet werden',
    '<p>Nitel faktör. Seviyeler: ':
        '<p>Qualitativer Faktor. Stufen: ',
    '; kısıt dışı: %{0:.2f}':
        '; außerhalb der Nebenbedingungen: {0:.2f} %',
    '± %{0:.2f}; {1} simülasyon; {per}':
        '± {0:.2f} %; {1} Simulationen; {per}',
    "'{resp}' için model yok.":
        "Für '{resp}' gibt es kein Modell.",
    '{0}: tahmin kontur grafiği':
        '{0}: Konturdiagramm der Vorhersage',
    'Diğer faktörler optimumda sabit: ':
        'Die übrigen Faktoren sind im Optimum konstant: ',
    'Sweet spot çizilemedi:\n':
        'Der Sweet Spot konnte nicht gezeichnet werden:\n',
    '{name}: {0} dağılımı için parametreye pozitif bir değer girin.':
        '{name}: Geben Sie für die Verteilung {0} einen positiven Parameterwert ein.',
    'Diğer faktörler (boş olanlar {where}): ':
        'Übrige Faktoren (leere Felder werden {where} gesetzt): ',
    'Deney No':
        'Versuchs-Nr.',
    'Deney Adı':
        'Versuchsname',
    'Çalışma Sırası':
        'Versuchsfolge',
    'Dahil/Hariç':
        'Einbeziehen/Ausschließen',
    'Dahil':
        'Einbeziehen',
    'Hariç':
        'Ausschließen',
    '<p><b>Deney No</b>: tasarımdaki standart sıra.</p>':
        '<p><b>Versuchs-Nr.</b>: Standardreihenfolge im Versuchsplan.</p>',
    '<p><b>Deney Adı</b>: deneyin adı (N1, N2, ...); değiştirebilirsiniz.</p>':
        '<p><b>Versuchsname</b>: Name des Versuchs (N1, N2, ...); Sie können ihn ändern.</p>',
    '<p><b>Çalışma Sırası</b>: deneyleri bu (rastgele) sırayla yapın.</p>':
        '<p><b>Versuchsfolge</b>: Führen Sie die Versuche in dieser (zufälligen) Reihenfolge durch.</p>',
    '<p><b>Dahil/Hariç</b>: <b>Hariç</b> seçilen deney gri görünür ve modele katılmaz (ör. hatalı bir ölçüm).</p>':
        '<p><b>Einbeziehen/Ausschließen</b>: Ein auf <b>Ausschließen</b> gesetzter Versuch erscheint grau und geht nicht in das Modell ein (z. B. eine fehlerhafte Messung).</p>',
    'Çalışma Tablosu':
        'Versuchstabelle',
    "Deneyleri Çalışma Sırası'na göre yapın ve ölçtüğünüz değerleri yeşil başlıklı yanıt sütunlarına girin. Excel'den hücre kopyalayıp Ctrl+V ile yapıştırabilirsiniz.":
        'Führen Sie die Versuche in der Reihenfolge der Spalte Versuchsfolge durch und tragen Sie die gemessenen Werte in die Antwortspalten mit grünem Kopf ein. Sie können Zellen aus Excel kopieren und mit Strg+V einfügen.',
    'Örnek ölçümleri simüle et':
        'Beispielmesswerte simulieren',
    'Yalnızca örnek projede: examples/make_responses.py ile yanıtları doldurur.':
        'Nur im Beispielprojekt: Füllt die Antworten mit examples/make_responses.py.',
    'Yanıttan hariç tut / dahil et':
        'Von der Antwort ausschließen / einbeziehen',
    'hücre düzenleme':
        'Zellbearbeitung',
    'yapıştırma':
        'Einfügen',
    'hücreleri temizleme':
        'Zellen leeren',
    'Tablo içe aktar':
        'Tabelle importieren',
    'Excel veya CSV (*.xlsx *.csv);;Tüm dosyalar (*)':
        'Excel oder CSV (*.xlsx *.csv);;Alle Dateien (*)',
    'Tablo dışa aktar':
        'Tabelle exportieren',
    'Excel (*.xlsx);;CSV (*.csv)':
        'Excel (*.xlsx);;CSV (*.csv)',
    'örnek ölçüm simülasyonu':
        'Simulation von Beispielmesswerten',
    'İçe aktar (Excel/CSV)...':
        'Importieren (Excel/CSV)...',
    'Dışa aktar (Excel/CSV)...':
        'Exportieren (Excel/CSV)...',
    'Kopyala':
        'Kopieren',
    'Yapıştır':
        'Einfügen',
    'Tablo boş: Yeni tasarım sihirbazıyla bir tasarım oluşturun veya bir Excel/CSV dosyası içe aktarın.':
        'Die Tabelle ist leer: Erzeugen Sie mit dem Versuchsplan-Assistenten einen Versuchsplan oder importieren Sie eine Excel/CSV-Datei.',
    'Formülle hesaplanan sütun':
        'Per Formel berechnete Spalte',
    'Yapıştırma':
        'Einfügen',
    'Yanıttan hariç tut':
        'Von der Antwort ausschließen',
    'Önce bir yanıt sütununda (yeşil başlık) bir veya daha fazla hücre seçin. Deneyi tüm yanıtlardan çıkarmak için Dahil/Hariç sütununu kullanın.':
        'Wählen Sie zuerst in einer Antwortspalte (grüner Kopf) eine oder mehrere Zellen aus. Um den Versuch von allen Antworten auszunehmen, verwenden Sie die Spalte Einbeziehen/Ausschließen.',
    'yanıttan hariç tutma':
        'Ausschluss von der Antwort',
    'yanıta yeniden dahil etme':
        'Wiedereinbeziehung in die Antwort',
    'içe aktarma':
        'Import',
    'İçe aktarma notu':
        'Importhinweis',
    'tablo':
        'Tabelle',
    ' Yalnızca bir yanıttan hariç değer: {per_response}.':
        ' Nur von einer Antwort ausgeschlossene Werte: {per_response}.',
    'Bazı hücreler alınamadı:\n':
        'Einige Zellen konnten nicht übernommen werden:\n',
    'İçe aktarma başarısız':
        'Der Import ist fehlgeschlagen',
    '{n} satır içe aktarıldı.':
        '{n} Zeilen importiert.',
    'Dışa aktarma başarısız':
        'Der Export ist fehlgeschlagen',
    'Tablo kaydedildi: {path}':
        'Tabelle gespeichert: {path}',
    'Simülasyon başarısız':
        'Die Simulation ist fehlgeschlagen',
    'Tür: {0}':
        'Typ: {0}',
    '{text} Girilen ölçümler: {filled}':
        '{text} Eingetragene Messwerte: {filled}',
    "'{col}' için seviye şunlardan biri olmalı: {0}.":
        "Die Stufe für '{col}' muss eine der folgenden sein: {0}.",
    "'{text}' bir sayı değil ({col}).":
        "'{text}' ist keine Zahl ({col}).",
    "'{0}' türetilmiş bir yanıt: değerleri formülden hesaplanır ve elle girilemez. Formülü Yanıtlar sayfasında değiştirin.":
        "'{0}' ist eine abgeleitete Antwort: Ihre Werte werden aus der Formel berechnet und können nicht von Hand eingetragen werden. Ändern Sie die Formel auf der Seite Antworten.",
    "'{0}' sütunu tasarımdan gelir ve değiştirilemez. Yapıştırmak için Deney Adı, Dahil/Hariç, bir faktör veya bir yanıt sütununda bir hücre seçin.":
        "Die Spalte '{0}' stammt aus dem Versuchsplan und kann nicht geändert werden. Wählen Sie zum Einfügen eine Zelle in der Spalte Versuchsname, Einbeziehen/Ausschließen, eines Faktors oder einer Antwort.",
    '{outside} hücre tablonun dışında kaldığı için alınmadı.':
        '{outside} Zellen wurden nicht übernommen, weil sie außerhalb der Tabelle liegen.',
    '{locked} hücre Deney No / Çalışma Sırası sütununa denk geldiği için alınmadı (bu sütunlar değiştirilemez).':
        '{locked} Zellen wurden nicht übernommen, weil sie auf die Spalte Versuchs-Nr. / Versuchsfolge fallen (diese Spalten sind nicht änderbar).',
    '{computed} hücre formülle hesaplanan (türetilmiş) bir yanıt sütununa denk geldiği için alınmadı.':
        '{computed} Zellen wurden nicht übernommen, weil sie auf eine per Formel berechnete (abgeleitete) Antwortspalte fallen.',
    'Önce faktör ve yanıt tanımlarını düzeltin:\n':
        'Korrigieren Sie zuerst die Definitionen von Faktoren und Antworten:\n',
    'İçe aktarılan tablo mevcut çalışma tablosunun yerini alacak. Devam edilsin mi?':
        'Die importierte Tabelle ersetzt die aktuelle Versuchstabelle. Fortfahren?',
    "Bu deney yalnızca '{col}' yanıtının modelinden hariç (diğer yanıtlar kullanır).":
        "Dieser Versuch ist nur vom Modell der Antwort '{col}' ausgeschlossen (die anderen Antworten verwenden ihn).",
    'Formülle hesaplanır, düzenlenemez: {0}':
        'Per Formel berechnet, nicht bearbeitbar: {0}',
    '{0}: türetilmiş yanıt, formülle hesaplanır (salt okunur): {1}':
        '{0}: abgeleitete Antwort, per Formel berechnet (schreibgeschützt): {1}',
    ' ({excluded} hariç)':
        ' ({excluded} ausgeschlossen)',
    "Dahil/Hariç değeri anlaşılamadı ('{0}'); Dahil/Hariç, evet/hayır, yes/no veya 1/0 yazın.":
        "Der Wert für Einbeziehen/Ausschließen wurde nicht verstanden ('{0}'); schreiben Sie yes/no, incl/excl oder 1/0.",
    'Satır {0}: {err}':
        'Zeile {0}: {err}',
    'Tercihler':
        'Voreinstellungen',
    '&Tercihler...':
        '&Voreinstellungen...',
    'Dil':
        'Sprache',
    'Tema':
        'Farbschema',
    'Varsayılan proje klasörü':
        'Standard-Projektordner',
    'Başlangıç ipucunu göster':
        'Starttipp anzeigen',
    'Listeyi temizle':
        'Liste leeren',
    'Gözat...':
        'Durchsuchen...',
    'Son kullanılan klasör':
        'Letzter Ordner',
    'Aç ve Kaydet pencereleri bu klasörde başlar. Boşsa son kullanılan klasör kullanılır.':
        'Die Fenster Öffnen und Speichern beginnen in diesem Ordner. Ist das Feld leer, wird der zuletzt verwendete Ordner genutzt.',
    'Arayüz dili. Değişiklik uygulamanın yeniden başlatılmasıyla geçerli olur.':
        'Sprache der Oberfläche. Eine Änderung wird mit einem Neustart der Anwendung wirksam.',
    'Dil değişikliği uygulamanın yeniden başlatılmasıyla geçerli olur.':
        'Die Sprachänderung wird mit einem Neustart der Anwendung wirksam.',
    'Şimdi yeniden başlat':
        'Jetzt neu starten',
    'Bu klasör yok: {path}':
        'Dieser Ordner existiert nicht: {path}',
    '{n} kayıt':
        'Einträge: {n}',
    'Uygula':
        'Übernehmen',
    'dosya':
        'Datei',
    'geçersiz içerik':
        'ungültiger Inhalt',
    'kısıtlar bir liste olmalı':
        'Nebenbedingungen müssen eine Liste sein',
    'metin olmalı':
        'muss ein Text sein',
    'true/false olmalı':
        'muss true/false sein',
    'tasarım ayarı':
        'Versuchsplan-Einstellung',
    "'randomize' true/false olmalı":
        "'randomize' muss true/false sein",
    'bir nesne olmalı':
        'muss ein Objekt sein',
    "'resolution' sayı olmalı":
        "'resolution' muss eine Zahl sein",
    "'refine' true/false olmalı":
        "'refine' muss true/false sein",
    "'refine_tolerance' sayı olmalı":
        "'refine_tolerance' muss eine Zahl sein",
    "'models' bir nesne olmalı":
        "'models' muss ein Objekt sein",
    'optimizasyon':
        'Optimierung',
    "'limits' bir nesne olmalı":
        "'limits' muss ein Objekt sein",
    "'held' bir nesne olmalı":
        "'held' muss ein Objekt sein",
    "'distributions' bir nesne olmalı":
        "'distributions' muss ein Objekt sein",
    'formül geçersiz':
        'Formel ungültig',
    'Yeni proje':
        'Neues Projekt',
    'yazılamadı':
        'geschrieben',
    'okunamadı':
        'gelesen',
    'kullanılamadı':
        'verwendet',
    "dosya salt okunur, başka bir programda (örneğin Excel'de) açık ya da bu klasöre yazma izniniz yok":
        'Die Datei ist schreibgeschützt, in einem anderen Programm (z. B. Excel) geöffnet, oder Sie haben keine Schreibberechtigung für diesen Ordner',
    'erişim izni yok ya da dosya başka bir programda açık':
        'Kein Zugriff, oder die Datei ist in einem anderen Programm geöffnet',
    "'coefficients' bir nesne olmalı":
        "'coefficients' muss ein Objekt sein",
    "'rhs' sayı olmalı":
        "'rhs' muss eine Zahl sein",
    'bir liste olmalı':
        'muss eine Liste sein',
    'adı metin olmalı':
        'Name muss ein Text sein',
    'birimi metin olmalı':
        'Einheit muss ein Text sein',
    'kısaltması metin olmalı':
        'Kürzel muss ein Text sein',
    'türü metin olmalı':
        'Typ muss ein Text sein',
    "'derived' true/false olmalı":
        "'derived' muss true/false sein",
    "formülü ('formula') metin olmalı":
        "Formel ('formula') muss ein Text sein",
    "'include' true/false olmalı":
        "'include' muss true/false sein",
    "'exp_name' metin olmalı":
        "'exp_name' muss ein Text sein",
    "'excluded_for' bir liste olmalı":
        "'excluded_for' muss eine Liste sein",
    "'critical' true/false olmalı":
        "'critical' muss true/false sein",
    "'goal' metin olmalı":
        "'goal' muss ein Text sein",
    'eksik alan':
        'Feld fehlt',
    'yanlış veri türü':
        'falscher Datentyp',
    'geçersiz değer':
        'ungültiger Wert',
    'eksik öğe':
        'Element fehlt',
    'yanlış yapı':
        'falsche Struktur',
    'çok büyük sayı':
        'Zahl zu groß',
    'Proje dosyası bozuk: {where} {what}.':
        'Die Projektdatei ist beschädigt: {where} {what}.',
    'kısıt {i}':
        'Nebenbedingung {i}:',
    'çok fazla katsayı içeriyor':
        'enthält zu viele Koeffizienten',
    'katsayı adı metin olmalı':
        'Koeffizientenname muss ein Text sein',
    "'rhs' sonlu bir sayı olmalı":
        "'rhs' muss eine endliche Zahl sein",
    "'type' '<=' veya '>=' olmalı":
        "'type' muss '<=' oder '>=' sein",
    'tanınmayan alan içeriyor':
        'enthält ein unbekanntes Feld',
    'faktör {i}':
        'Faktor {i}:',
    "adı ('name') yok":
        "Name ('name') fehlt",
    "seviyeleri ('levels') bir liste olmalı":
        "Stufen ('levels') müssen eine Liste sein",
    'yanıt {i}':
        'Antwort {i}:',
    'çalışma tablosu satır {i}':
        'Versuchstabelle, Zeile {i}:',
    "'excluded_for' çok uzun":
        "'excluded_for' ist zu lang",
    "'excluded_for' yanıt adlarından oluşmalı":
        "'excluded_for' muss aus Antwortnamen bestehen",
    "'{name}' hedefi":
        "Ziel von '{name}'",
    'formül boş':
        'Formel ist leer',
    'parantezler veya eksi işaretleri çok derin iç içe':
        'Klammern oder Minuszeichen sind zu tief verschachtelt',
    'En az bir faktör tanımlayın.':
        'Definieren Sie mindestens einen Faktor.',
    "Proje dosyası bozuk: 'format_version' bir tam sayı olmalı.":
        "Die Projektdatei ist beschädigt: 'format_version' muss eine ganze Zahl sein.",
    'tasarım türü':
        'Versuchsplantyp',
    'deney amacı':
        'Versuchsziel',
    'tasarım modeli':
        'Versuchsplan-Modell',
    'CCD türü':
        'CCD-Typ',
    'uydurma yöntemi':
        'Anpassungsmethode',
    'çapraz doğrulama':
        'Kreuzvalidierung',
    'istenebilirlik şeması':
        'Wünschbarkeitsschema',
    'sınır yöntemi':
        'Grenzenverfahren',
    'Proje dosyası bozuk: faktör, yanıt veya tablo satırı biçimi hatalı.':
        'Die Projektdatei ist beschädigt: Das Format eines Faktors, einer Antwort oder einer Tabellenzeile ist fehlerhaft.',
    'Bu bir klasör, dosya değil: {shown}. Bir dosya seçin.':
        'Das ist ein Ordner, keine Datei: {shown}. Wählen Sie eine Datei.',
    'Dosya {verb}: {shown}.\nNedeni: {why}.':
        'Die Datei konnte nicht {verb} werden: {shown}.\nGrund: {why}.',
    'Dosya bulunamadı: {shown}':
        'Datei nicht gefunden: {shown}',
    'Dosya {verb}: {shown}.\nDiskte yeterli boş yer yok.':
        'Die Datei konnte nicht {verb} werden: {shown}.\nAuf dem Datenträger ist nicht genügend freier Speicherplatz vorhanden.',
    'Dosya {verb}: {shown}.\nDosya adı geçersiz (Windows şu karakterleri kabul etmez: {0}).':
        'Die Datei konnte nicht {verb} werden: {shown}.\nDer Dateiname ist ungültig (Windows akzeptiert diese Zeichen nicht: {0}).',
    'Dosya {verb}: {shown}.\nİşletim sistemi işlemi reddetti':
        'Die Datei konnte nicht {verb} werden: {shown}.\nDas Betriebssystem hat den Vorgang verweigert',
    '{0} kısıt içeriyor, en çok {MAX_CONSTRAINTS} olabilir':
        'enthält {0} Nebenbedingungen, höchstens {MAX_CONSTRAINTS} sind erlaubt',
    'seviyeleri sayı veya metin olmalı':
        'Stufen müssen Zahlen oder Texte sein',
    "'{k}' metin olmalı":
        "'{k}' muss ein Text sein",
    "'{k}' bir nesne olmalı":
        "'{k}' muss ein Objekt sein",
    "tasarım değerlendirmesi '{k}' sayı olmalı":
        "Versuchsplan-Bewertung '{k}' muss eine Zahl sein",
    "'{name}' terimleri bir liste olmalı":
        "Terme von '{name}' müssen eine Liste sein",
    "'{name}' sınırları":
        "Grenzen von '{name}'",
    "'{name}' sabit değeri":
        "Fester Wert von '{name}'",
    "'{k}' true/false olmalı":
        "'{k}' muss true/false sein",
    "'{name}' dağılımı":
        "Verteilung von '{name}'",
    "'{name}' formülü: {problem}.":
        "Formel von '{name}': {problem}.",
    'Proje dosyası okunamadı: dosya bozuk veya JSON değil.':
        'Die Projektdatei konnte nicht gelesen werden: Die Datei ist beschädigt oder kein JSON.',
    'Dosya {verb}: {shown}.\nKlasör veya sürücü bulunamadı (sürücü takılı değil ya da klasör silinmiş olabilir). Başka bir klasör seçin.':
        'Die Datei konnte nicht {verb} werden: {shown}.\nDer Ordner oder das Laufwerk wurde nicht gefunden (das Laufwerk ist möglicherweise nicht verbunden oder der Ordner wurde gelöscht). Wählen Sie einen anderen Ordner.',
    ' (hata kodu {code}).':
        ' (Fehlercode {code}).',
    "'{key}' bir tam sayı olmalı (bulunan: {v!r})":
        "'{key}' muss eine ganze Zahl sein (gefunden: {v!r})",
    "'{0}' katsayısı sayı olmalı":
        "Koeffizient '{0}' muss eine Zahl sein",
    "'{k}' sayı veya metin olmalı":
        "'{k}' muss eine Zahl oder ein Text sein",
    'formülü {MAX_FORMULA} karakterden uzun':
        'Formel ist länger als {MAX_FORMULA} Zeichen',
    "'{0}' modelinde {1} terim var, en çok {MAX_TERMS} olabilir":
        "Das Modell von '{0}' hat {1} Terme, erlaubt sind höchstens {MAX_TERMS}",
    "'{name}' terimleri metin olmalı":
        "Terme von '{name}' müssen Texte sein",
    "'{k}' sayı olmalı":
        "'{k}' muss eine Zahl sein",
    "'{0}' sabit değeri":
        "Fester Wert von '{0}'",
    '{MAX_HELD_TEXT} karakterden uzun':
        'länger als {MAX_HELD_TEXT} Zeichen',
    'formül {MAX_FORMULA} karakterden uzun':
        'Formel ist länger als {MAX_FORMULA} Zeichen',
    "formül okunamadı ('{d}' kısmında); yalnızca sayılar, adlar, + - * / ve parantez kullanılabilir":
        "Die Formel konnte nicht gelesen werden (bei '{d}'); erlaubt sind nur Zahlen, Namen, + - * / und Klammern",
    "'{d}' bir faktör veya yanıt değil":
        "'{d}' ist kein Faktor und keine Antwort",
    "'{d}' nitel bir faktör; formülde yalnızca sayısal değerler kullanılabilir":
        "'{d}' ist ein qualitativer Faktor; in der Formel sind nur numerische Werte erlaubt",
    "formül '{d}' üzerinden kendisine dayanıyor (döngü)":
        "Die Formel hängt über '{d}' von sich selbst ab (Zyklus)",
    "formülü hatalı olan türetilmiş yanıtı ('{d}') kullanıyor":
        "Die Formel verwendet die abgeleitete Antwort ('{d}'), deren Formel fehlerhaft ist",
    'Faktör {i}':
        'Faktor {i}',
    'Yanıt {i}':
        'Antwort {i}',
    'Bu dosya bir {APP_NAME} proje dosyası (.doeproj) değil.':
        'Diese Datei ist keine {APP_NAME}-Projektdatei (.doeproj).',
    'Bu proje daha yeni bir {APP_NAME} sürümüyle kaydedilmiş.':
        'Dieses Projekt wurde mit einer neueren Version von {APP_NAME} gespeichert.',
    "'{0}': binlik ve ondalık ayırıcı belirsiz; 1234,5 veya 1.234,5 biçiminde yazın.":
        "'{0}': Tausender- und Dezimaltrennzeichen sind nicht eindeutig; schreiben Sie 1234.5 oder 1,234.5.",
    "'{0}' katsayısı sonlu bir sayı olmalı":
        "Koeffizient '{0}' muss eine endliche Zahl sein",
    '{0} seviye içeriyor, en çok {MAX_LEVELS} olabilir':
        'enthält {0} Stufen, höchstens {MAX_LEVELS} sind erlaubt',
    "'{k}' değeri sayı, metin veya boş olmalı":
        "Wert '{k}' muss eine Zahl, ein Text oder leer sein",
    '{where}: ad boş olamaz.':
        '{where}: Der Name darf nicht leer sein.',
    'Kısıt {i}: tanımlı olmayan faktör: {0}.':
        'Nebenbedingung {i}: nicht definierter Faktor: {0}.',
    'Kısıt {i}: nitel faktör kısıtta kullanılamaz: {0}.':
        'Nebenbedingung {i}: Ein qualitativer Faktor kann in einer Nebenbedingung nicht verwendet werden: {0}.',
    'Kısıt {i}: en az bir faktörün katsayısı sıfırdan farklı olmalı.':
        'Nebenbedingung {i}: Der Koeffizient mindestens eines Faktors muss von null verschieden sein.',
    'Proje dosyası bozuk veya eksik bilgi içeriyor ({0}).':
        'Die Projektdatei ist beschädigt oder enthält unvollständige Angaben ({0}).',
    "'{name}' hedef türü":
        "Zieltyp von '{name}'",
    "'{0}' faktör türü":
        "Faktortyp von '{0}'",
    'Proje dosyasında geçersiz {label}: {value!r}. Geçerli değerler: {0}.':
        'Ungültiger Wert für {label} in der Projektdatei: {value!r}. Gültige Werte: {0}.',
    "'{0}' modelinde çok uzun veya {MAX_DEGREE}. dereceden yüksek (kübikten büyük) ya da üssü geçersiz bir terim var":
        "Das Modell von '{0}' enthält einen Term, der zu lang ist, einen höheren Grad als {MAX_DEGREE} hat (über kubisch) oder dessen Exponent ungültig ist",
    "{where}: '{name}' ayrılmış bir sütun adı, başka bir ad seçin.":
        "{where}: '{name}' ist ein reservierter Spaltenname, wählen Sie einen anderen Namen.",
    '{where}: nitel faktörün en az iki seviyesini girin (boş seviye olamaz).':
        '{where}: Geben Sie mindestens zwei Stufen des qualitativen Faktors ein (keine leere Stufe).',
    '{where}: alt ve üst değeri girin.':
        '{where}: Geben Sie den unteren und den oberen Wert ein.',
    "{where}: ad '*', '^' veya ',' içeremez.":
        "{where}: Der Name darf kein '*', '^' oder ',' enthalten.",
    '{where}: seviyeler birbirinden farklı olmalı.':
        '{where}: Die Stufen müssen voneinander verschieden sein.',
    '{where}: alt ve üst değer sayı olmalı.':
        '{where}: Der untere und der obere Wert müssen Zahlen sein.',
    '{where}: üst değer alt değerden büyük olmalı.':
        '{where}: Der obere Wert muss größer als der untere sein.',
    '{where}: bu ad bir faktörde veya başka bir yanıtta kullanılmış.':
        '{where}: Dieser Name wird bereits für einen Faktor oder eine andere Antwort verwendet.',
    '{where}: bu ad birden fazla kez kullanılmış.':
        '{where}: Dieser Name wird mehrfach verwendet.',
    '{where}: en çok {MAX_LEVELS} seviye girilebilir.':
        '{where}: Es können höchstens {MAX_LEVELS} Stufen eingegeben werden.',
    '<span class="bad">zayıf</span>':
        '<span class="bad">schwach</span>',
    '<h2>Özet</h2>':
        '<h2>Zusammenfassung</h2>',
    '<h2>Faktörler ve yanıtlar</h2>':
        '<h2>Faktoren und Antworten</h2>',
    '<h2>Tasarım</h2>':
        '<h2>Versuchsplan</h2>',
    '<h2>Analiz</h2>':
        '<h2>Analyse</h2>',
    '<h2>Optimizasyon</h2>':
        '<h2>Optimierung</h2>',
    'Tasarım':
        'Versuchsplan',
    '<h3>Model kalitesi</h3>':
        '<h3>Modellgüte</h3>',
    '<h3>Kısıtlar (deney bölgesi)</h3>':
        '<h3>Nebenbedingungen (Versuchsraum)</h3>',
    '<h3>Tasarım değerlendirmesi</h3>':
        '<h3>Bewertung des Versuchsplans</h3>',
    '<h2>Çalışma tablosu</h2>':
        '<h2>Versuchstabelle</h2>',
    '<h3>En iyi ayarlar</h3>':
        '<h3>Beste Einstellungen</h3>',
    'Sayfa {index} / {pages}':
        'Seite {index} / {pages}',
    'Toplam istenebilirlik':
        'Gesamtwünschbarkeit',
    'Konu':
        'Thema',
    'Değer':
        'Wert',
    'Model henüz uydurulmadı.':
        'Das Modell wurde noch nicht angepasst.',
    'Alt değer / Seviyeler':
        'Unterer Wert / Stufen',
    'Üst değer':
        'Oberer Wert',
    'Ölçüm sayısı':
        'Anzahl Messwerte',
    'Kısıtlar gerçek birimlerle yazılır; tasarım ve optimum bu bölgenin içinde kalır.':
        'Nebenbedingungen werden in realen Einheiten geschrieben; Versuchsplan und Optimum bleiben innerhalb dieses Bereichs.',
    'Model':
        'Modell',
    'Merkez noktası':
        'Zentralpunkt',
    'Tekrar sayısı':
        'Anzahl Wiederholungen',
    'Rastgele sıra':
        'Zufällige Reihenfolge',
    'Tasarım henüz oluşturulmadı.':
        'Der Versuchsplan wurde noch nicht erzeugt.',
    "Model henüz uydurulmadı: Analiz sayfasında 'Modeli uydur' düğmesine basın.":
        "Das Modell wurde noch nicht angepasst: Klicken Sie auf der Seite Analyse auf 'Modell anpassen'.",
    'Hiçbir yanıt için amaç seçilmedi.':
        'Für keine Antwort wurde ein Ziel gewählt.',
    '<h3>Hata olasılığı (Monte Carlo)</h3>':
        '<h3>Fehlerwahrscheinlichkeit (Monte Carlo)</h3>',
    '<h3>Sweet spot</h3>':
        '<h3>Sweet Spot</h3>',
    'Oluşturulma: {0:%d.%m.%Y %H:%M}   ·   {APP_NAME} {__version__}':
        'Erstellt: {0:%d.%m.%Y %H:%M}   ·   {APP_NAME} {__version__}',
    'henüz oluşturulmadı':
        'noch nicht erzeugt',
    'Hata olasılığı':
        'Fehlerwahrscheinlichkeit',
    'No':
        'Nr.',
    'Optimumdaki değer':
        'Wert im Optimum',
    'Durum':
        'Status',
    'Ayar':
        'Einstellung',
    'Ölçüt':
        'Kriterium',
    '<table class="t" cellspacing="0" cellpadding="3"><tr><th>Değerlendirme</th><th>R2 ≥ 0,5</th><th>Q2 ≥ 0,5</th><th>Geçerlilik ≥ 0,25</th><th>Tekrarlanabilirlik ≥ 0,5</th></tr>':
        '<table class="t" cellspacing="0" cellpadding="3"><tr><th>Bewertung</th><th>R2 ≥ 0.5</th><th>Q2 ≥ 0.5</th><th>Gültigkeit ≥ 0.25</th><th>Reproduzierbarkeit ≥ 0.5</th></tr>',
    'Hata olasılığı hesaplanmadı (Monte Carlo kapalı).':
        'Die Fehlerwahrscheinlichkeit wurde nicht berechnet (Monte Carlo aus).',
    'Kontur ve sweet spot grafikleri için en az iki sürekli faktör gerekir.':
        'Für die Konturdiagramme und den Sweet Spot sind mindestens zwei kontinuierliche Faktoren nötig.',
    "Optimizasyon henüz çalıştırılmadı: Optimizasyon sayfasında 'Optimize et' düğmesine basın.":
        "Die Optimierung wurde noch nicht ausgeführt: Klicken Sie auf der Seite Optimierung auf 'Optimieren'.",
    'Adsız proje':
        'Unbenanntes Projekt',
    '{0}, {1} deney':
        '{0}, {1} Versuche',
    'Deney sayısı':
        'Anzahl Versuche',
    'Model terimi sayısı':
        'Anzahl Modellterme',
    'D-verimlilik (%)':
        'D-Effizienz (%)',
    'G-verimlilik (%)':
        'G-Effizienz (%)',
    'Ort. tahmin varyansı':
        'Mittlere Vorhersagevarianz',
    'Çözünürlük':
        'Auflösung',
    'Model: {0}; yöntem: {1}; çapraz doğrulama: {2}; inceltme: {3}.':
        'Modell: {0}; Methode: {1}; Kreuzvalidierung: {2}; Reduktion: {3}.',
    'açık':
        'ein',
    'kapalı':
        'aus',
    'Veri olmadığı için modellenmedi: ':
        'Mangels Daten nicht modelliert: ',
    'Toplam istenebilirlik: {0:.2f} (0 = tüm hedefler karşılandı, -100 = sınırda, daha düşük = sınır dışında).':
        'Gesamtwünschbarkeit: {0:.2f} (0 = alle Ziele erreicht, -100 = an der Grenze, niedriger = außerhalb der Grenzen).',
    'Sınır dışına çıkma olasılığı (%)':
        'Wahrscheinlichkeit, außerhalb der Grenzen zu liegen (%)',
    'Rapor dosyası yazılamadı: {path}\nDosya başka bir programda açık olabilir veya klasöre yazma izniniz yok.':
        'Die Berichtsdatei konnte nicht geschrieben werden: {path}\nDie Datei ist möglicherweise in einem anderen Programm geöffnet, oder Sie haben keine Schreibberechtigung für den Ordner.',
    '{0}, {1} deney (içe aktarılmış tablo)':
        '{0}, {1} Versuche (importierte Tabelle)',
    "Çalışma tablosunun ilk {REPORT_ROWS} deneyi gösterildi (toplam {0}). Tablonun tamamı için Çalışma Tablosu sayfasında 'Dışa aktar (Excel/CSV)' kullanın.":
        "Es werden die ersten {REPORT_ROWS} Versuche der Versuchstabelle gezeigt (insgesamt {0}). Für die vollständige Tabelle verwenden Sie auf der Seite Versuchstabelle 'Exportieren (Excel/CSV)'.",
    "{excluded} deney 'Hariç' işaretli: modele katılmadı.":
        "{excluded} Versuche sind als 'Ausschließen' markiert: Sie gingen nicht in das Modell ein.",
    '<h3>Kontur grafiği: {0}</h3>':
        '<h3>Konturdiagramm: {0}</h3>',
    'yok (yalnızca artık gürültüsü)':
        'keine (nur Residualrauschen)',
    'Kısıt dışına düşen simülasyonların oranı: %{0:.2f} (bu simülasyonlar hata sayıldı).':
        'Anteil der Simulationen außerhalb der Nebenbedingungen: {0:.2f} % (diese Simulationen wurden als Fehler gezählt).',
    "Tüm hedeflerin karşılandığı bölge, çizilen alanın %{share:.1f}'i.":
        'Der Bereich, in dem alle Ziele erreicht werden, macht {share:.1f} % der gezeichneten Fläche aus.',
    'Toplam: %{0:.2f} (± %{1:.2f}), {2} simülasyon. Faktör sapmaları: ':
        'Gesamt: {0:.2f} % (± {1:.2f} %), {2} Simulationen. Streuung der Faktoren: ',
    'Başlangıç':
        'Start',
    'Yeni tasarım\n(sihirbaz)':
        'Neuer Versuchsplan\n(Assistent)',
    'Proje aç...':
        'Projekt öffnen...',
    'Örnek proje':
        'Beispielprojekt',
    'Henüz kayıtlı proje yok. Kaydettiğiniz veya açtığınız projeler burada listelenir; açmak için çift tıklayın.':
        'Es gibt noch keine gespeicherten Projekte. Projekte, die Sie speichern oder öffnen, werden hier aufgelistet; zum Öffnen doppelklicken.',
    'Nasıl çalışır?':
        'Wie funktioniert es?',
    "CSV dosyasının karakter kodlaması tanınamadı (UTF-8, Windows-1254 veya Windows-1252 olmalı). Dosyayı Excel'de 'CSV UTF-8' olarak kaydedip yeniden deneyin.":
        "Die Zeichenkodierung der CSV-Datei wurde nicht erkannt (erwartet: UTF-8, Windows-1254 oder Windows-1252). Speichern Sie die Datei in Excel als 'CSV UTF-8' und versuchen Sie es erneut.",
    'Tabloda başlık satırı ve en az bir veri satırı olmalı.':
        'Die Tabelle muss eine Kopfzeile und mindestens eine Datenzeile enthalten.',
    "Excel dosyası açılamadı: {0}. Dosya bozuk ya da gerçek bir Excel (.xlsx) dosyası değil (örneğin uzantısı değiştirilmiş bir CSV). Excel'de açıp .xlsx olarak yeniden kaydedin veya CSV olarak içe aktarın.":
        'Die Excel-Datei konnte nicht geöffnet werden: {0}. Die Datei ist beschädigt oder keine echte Excel-Datei (.xlsx) (z. B. eine CSV mit geänderter Endung). Öffnen Sie sie in Excel und speichern Sie sie erneut als .xlsx, oder importieren Sie sie als CSV.',
    "Satır {n}: '{0}' değeri ({1!r}) bu nitel faktörün seviyelerinden biri değil: {shown}.\nDeğeri düzeltin veya Faktörler sayfasında seviyeyi ekleyin.":
        "Zeile {n}: Der Wert '{0}' ({1!r}) ist keine der Stufen dieses qualitativen Faktors: {shown}.\nKorrigieren Sie den Wert oder fügen Sie die Stufe auf der Seite Faktoren hinzu.",
    '.\nSütun başlıkları faktör adlarıyla aynı olmalı.':
        '.\nDie Spaltenköpfe müssen mit den Faktornamen übereinstimmen.',
    "Eski Excel biçimi (.xls) desteklenmiyor: {0}. Dosyayı Excel'de .xlsx veya CSV olarak kaydedip yeniden deneyin.":
        'Das alte Excel-Format (.xls) wird nicht unterstützt: {0}. Speichern Sie die Datei in Excel als .xlsx oder CSV und versuchen Sie es erneut.',
    'İçe aktarılan tabloda şu faktör sütunları yok: ':
        'In der importierten Tabelle fehlen diese Faktorspalten: ',
    "Satır {n}: '{0}' ({col}) değeri 1 veya daha büyük bir tam sayı olmalı (bulunan: {1!r}).\nSütunu düzeltin veya silin; boş bırakılırsa satır numarası kullanılır.":
        "Zeile {n}: Der Wert '{0}' ({col}) muss eine ganze Zahl ab 1 sein (gefunden: {1!r}).\nKorrigieren Sie die Spalte oder löschen Sie sie; bleibt sie leer, wird die Zeilennummer verwendet.",
    'Dosya bulunamadı: {path}':
        'Datei nicht gefunden: {path}',
    "Dosya okunamadı: {0}. Erişim izni yok veya dosya başka bir programda (örneğin Excel'de) açık.":
        'Die Datei konnte nicht gelesen werden: {0}. Kein Zugriff, oder die Datei ist in einem anderen Programm (z. B. Excel) geöffnet.',
    'Dosya okunamadı: {0}. Dosya bozuk veya desteklenmeyen bir biçimde.':
        'Die Datei konnte nicht gelesen werden: {0}. Die Datei ist beschädigt oder hat ein nicht unterstütztes Format.',
    "İçe aktarılan tabloda '{0}' ve '{h}' sütunları aynı sütunu ({key}) gösteriyor. Birini silin veya yeniden adlandırın.":
        "In der importierten Tabelle verweisen die Spalten '{0}' und '{h}' auf dieselbe Spalte ({key}). Löschen Sie eine davon oder benennen Sie sie um.",
    'Şu sütunlar hiçbir faktör veya yanıtla eşleşmedi ve alınmadı: ':
        'Diese Spalten passten zu keinem Faktor und keiner Antwort und wurden nicht übernommen: ',
    'Tabloda şu yanıt sütunları yok; boş bırakıldı: ':
        'In der Tabelle fehlen diese Antwortspalten; sie blieben leer: ',
    'Satır {n}: Dahil/Hariç değeri anlaşılamadı ({v!r}); 1/0, Dahil/Hariç veya Incl/Excl yazın.':
        'Zeile {n}: Der Wert für Einbeziehen/Ausschließen wurde nicht verstanden ({v!r}); schreiben Sie 1/0 oder Incl/Excl.',
    "Satır {n}: '{0}' değeri sayı değil ({v!r}).":
        "Zeile {n}: Der Wert '{0}' ist keine Zahl ({v!r}).",
    '{0}. sütun (başlıksız)':
        'Spalte {0} (ohne Kopf)',
    "Satır {n}: '{0}' nitel faktörünün hücresi boş. Her deney için seviyelerden birini girin: {shown}.":
        "Zeile {n}: Die Zelle des qualitativen Faktors '{0}' ist leer. Tragen Sie für jeden Versuch eine der Stufen ein: {shown}.",
    "Satır {n}: '{0}' faktörünün hücresi boş. Her deney için faktörün ayarını sayı olarak girin.":
        "Zeile {n}: Die Zelle des Faktors '{0}' ist leer. Tragen Sie für jeden Versuch die Einstellung des Faktors als Zahl ein.",
    "Satır {n}: '{0}' değeri sayı değil ({1!r}).":
        "Zeile {n}: Der Wert '{0}' ist keine Zahl ({1!r}).",
    '&Tema':
        '&Farbschema',
    'Komut ara (Ctrl+Q)':
        'Befehl suchen (Strg+Q)',
    'Menü komutlarını ara: yazın, listeden seçin, komut çalışsın (Ctrl+Q).':
        'Menübefehle suchen: eingeben, aus der Liste wählen, der Befehl wird ausgeführt (Strg+Q).',
    'Bu komut şu an kullanılamıyor.':
        'Dieser Befehl ist derzeit nicht verfügbar.',
    '&Kısayollar':
        '&Tastenkürzel',
    'Klavye kısayolları':
        'Tastenkürzel',
    'Kısayolu olan menü komutları listelenir; Ctrl+Q komut aramasını açar.':
        'Aufgelistet sind die Menübefehle mit Tastenkürzel; Strg+Q öffnet die Befehlssuche.',
    'Tasarım: {}':
        'Versuchsplan: {}',
    'Deney: {}':
        'Versuche: {}',
    '{}: R2 {} · R2 düz. {}':
        '{}: R2 {} · R2 korr. {}',
    'Model: -':
        'Modell: -',
    'Kaydedildi':
        'Gespeichert',
    '● Kaydedilmemiş değişiklik':
        '● Nicht gespeichert',
    'Hesaplama iptal edildi; proje değişmedi.':
        'Die Berechnung wurde abgebrochen; das Projekt blieb unverändert.',
    'İptal edilen hesaplama durduruluyor; birkaç saniye sonra yeniden deneyin.':
        'Die abgebrochene Berechnung wird beendet; versuchen Sie es in wenigen Sekunden erneut.',
    'İptal edilen hesaplama durduruluyor; durunca tasarım karşılaştırması kendiliğinden başlayacak.':
        'Die abgebrochene Berechnung wird beendet; danach startet der Planvergleich automatisch.',
    "Tasarım karşılaştırması iptal edildi. Listeyi hesaplamak için 'Yeniden hesapla' düğmesine basın.":
        "Der Planvergleich wurde abgebrochen. Klicken Sie auf 'Neu berechnen', um die Liste zu berechnen.",
    'Tasarım oluşturma iptal edildi; proje değişmedi.':
        'Die Planerzeugung wurde abgebrochen; das Projekt blieb unverändert.',
    'Kısıt dışı bölge (taralı)':
        'Bereich außerhalb der Nebenbedingungen (schraffiert)',
    'Taralı alan proje kısıtlarının dışında kalıyor (deney bölgesinin dışı); eksende olmayan faktörler sabit değerlerinde alındı.':
        'Die schraffierte Fläche liegt außerhalb der Projekt-Nebenbedingungen (außerhalb des Versuchsraums); Faktoren, die nicht auf den Achsen liegen, sind auf ihren festen Werten gehalten.',
    'Bu eksenler ve sabit değerlerle grafiğin tamamı kısıtların dışında kalıyor; sabit tutulan faktörlerin değerlerini kısıtlara uyacak şekilde değiştirin.':
        'Mit diesen Achsen und festen Werten liegt das gesamte Diagramm außerhalb der Nebenbedingungen; ändern Sie die Werte der konstant gehaltenen Faktoren so, dass sie die Nebenbedingungen einhalten.',
    'Kısıtlar geçersiz olduğu için kısıt dışı bölge gösterilmiyor: ':
        'Da die Nebenbedingungen ungültig sind, wird der Bereich außerhalb der Nebenbedingungen nicht angezeigt: ',
    'Fareyle sürükleyerek döndürün.':
        'Mit der Maus ziehen, um zu drehen.',
    'Fareyi grafiğin üzerinde gezdirin: o noktanın tahmini gösterilir.':
        'Fahren Sie mit der Maus über das Diagramm: Die Vorhersage an diesem Punkt wird angezeigt.',
    'Çubuk kritik çizgiyi aşarsa terim %5 düzeyinde anlamlıdır.':
        'Überschreitet der Balken die kritische Linie, ist der Term auf dem 5-%-Niveau signifikant.',
    'Diğer faktörler tasarım merkezinde sabit: ':
        'Die übrigen Faktoren sind in der Mitte des Versuchsplans konstant: ',
    'Yüzey ve kontur grafikleri için en az iki sürekli faktör gerekir.':
        'Für die Oberflächen- und Konturdiagramme sind mindestens zwei kontinuierliche Faktoren nötig.',
    "Bu model Pareto grafiği için gereken t değerlerini içermiyor (eski bir sürümle uydurulmuş): 'Modeli uydur' ile yeniden uydurun.":
        "Dieses Modell enthält die für das Pareto-Diagramm nötigen t-Werte nicht (es wurde mit einer älteren Version angepasst): Passen Sie es mit 'Modell anpassen' erneut an.",
    'Modelde yalnızca sabit terim var: Pareto grafiği çizilecek terim yok.':
        'Das Modell enthält nur den konstanten Term: Es gibt keinen Term für das Pareto-Diagramm.',
    'Kritik t = {}':
        'Kritisches t = {}',
    'Kritik t hesaplanamadı (artık serbestlik derecesi yok)':
        'Das kritische t konnte nicht berechnet werden (keine Residuen-Freiheitsgrade)',
    '+{} terim daha':
        '+{} weitere Terme',
    'Standartlaştırılmış etki |t|':
        'Standardisierter Effekt |t|',
    'Tahmin: {}':
        'Vorhersage: {}',
    'İstenebilirlik (0 - 1)':
        'Wünschbarkeit (0 - 1)',
    'Optimumda, 0 - 1 ölçeğinde: 1 = tüm hedefler tam karşılandı. Ham puan Optimizasyon sayfasındadır.':
        'Im Optimum, auf der Skala 0 - 1: 1 = alle Ziele vollständig erreicht. Der Rohwert steht auf der Seite Optimierung.',
    'İstenebilirlik (0 - 1 ölçeği): {} (1 tüm hedeflerin tam karşılandığı anlamına gelir).':
        'Wünschbarkeit (Skala 0 - 1): {} (1 bedeutet, dass alle Ziele vollständig erreicht sind).',
    'Aday nokta sınırı ({cap}) dolduğu için kısıtlı bölgenin {n} köşe noktası aday kümeye alınmadı.':
        'Da die Grenze für Kandidatenpunkte ({cap}) erreicht ist, wurden {n} Eckpunkte des eingeschränkten Bereichs nicht in die Kandidatenmenge aufgenommen.',
    'Kısıt sayısı bu faktör sayısı için çok yüksek: kısıtlı bölgenin köşe noktaları aday kümeye eklenmedi (sınır: {cap} denklem sistemi); tasarım ızgara ve kesim noktalarından seçildi.':
        'Die Zahl der Nebenbedingungen ist für diese Faktorzahl zu hoch: Die Eckpunkte des eingeschränkten Bereichs wurden nicht in die Kandidatenmenge aufgenommen (Grenze: {cap} Gleichungssysteme); der Plan wurde aus Gitter- und Schnittpunkten gewählt.',
    'Full Fac (karışık seviye)':
        'Full Fac (gemischte Stufen)',
    "<p>Soldan bir yanıt seçin, sağda o yanıtın modelinde kalacak terimleri işaretleyin. Her yanıtın kendi modeli olabilir. Anlamsız terimleri çıkarmak Q2'yi genellikle artırır; bir etkileşim veya kare terimi kalıyorsa ilgili ana etkiler de kalmalıdır. <b>Tümünü geri al</b> bütün yanıtları 'Model:' ayarına döndürür. Değişiklik Düzen → Geri al ile geri alınabilir.</p>":
        "<p>Wählen Sie links eine Antwort und markieren Sie rechts die Terme, die im Modell dieser Antwort bleiben sollen. Jede Antwort kann ein eigenes Modell haben. Das Entfernen unwichtiger Terme erhöht Q2 meist; bleibt eine Wechselwirkung oder ein quadratischer Term, sollten auch die zugehörigen Haupteffekte bleiben. <b>Alles zurücksetzen</b> setzt alle Antworten auf die Einstellung 'Modell:' zurück. Die Änderung lässt sich mit Bearbeiten → Rückgängig zurücknehmen.</p>",
    "<ol><li><b>Yeni tasarım</b> sihirbazında amacı, ölçeceğiniz yanıtları ve faktörleri tanımlayın, önerilen tasarımı seçin.</li><li><b>Çalışma tablosu</b> açılır: deneyleri Çalışma Sırası'na göre yapın ve sonuçları yeşil başlıklı yanıt sütunlarına girin.</li><li><b>Analiz</b> sayfasında modeli uydurun, <b>Optimizasyon</b> sayfasında en iyi ayarları bulun, <b>Rapor</b> ile kaydedin.</li></ol><p>Soldaki proje ağacından her sayfaya ulaşabilirsiniz. Ctrl+Z son değişikliği geri alır, F1 açık sayfanın yardımını gösterir.</p>":
        '<ol><li>Definieren Sie im Assistenten <b>Neuer Versuchsplan</b> das Ziel, die zu messenden Antworten und die Faktoren und wählen Sie den empfohlenen Plan.</li><li>Die <b>Versuchstabelle</b> öffnet sich: Führen Sie die Versuche in der Reihenfolge der Versuchsfolge durch und tragen Sie die Ergebnisse in die Antwortspalten mit grünem Kopf ein.</li><li>Passen Sie auf der Seite <b>Analyse</b> das Modell an, finden Sie auf der Seite <b>Optimierung</b> die besten Einstellungen und speichern Sie mit <b>Bericht</b>.</li></ol><p>Über den Projektbaum links erreichen Sie jede Seite. Strg+Z macht die letzte Änderung rückgängig, F1 zeigt die Hilfe der geöffneten Seite.</p>',
    'Hızlı Başlangıç':
        'Schnellstart',
    'İpucu':
        'Tipp',
    'Bir tasarım kartına tıklayın: faktörleriniz ve yanıtlarınız hazırsa tasarım hemen oluşturulur, değilse sihirbaz açılır. Soldaki ağaçtan her sayfaya ulaşabilir, Ctrl+Z ile son değişikliği geri alabilirsiniz.':
        'Klicken Sie auf eine Plankarte: Sind Ihre Faktoren und Antworten bereit, wird der Plan sofort erzeugt, sonst öffnet sich der Assistent. Über den Baum links erreichen Sie jede Seite, mit Strg+Z machen Sie die letzte Änderung rückgängig.',
    'Bu ipucunu Görünüm menüsünden yeniden gösterebilirsiniz.':
        'Diesen Tipp können Sie über das Menü Ansicht wieder anzeigen.',
    'Anladım':
        'Verstanden',
    'Seçili':
        'Ausgewählt',
    'Çalışma tablosunda girilmiş ölçümler var. Yeni tasarım tablonun yerini alacak ve ölçümler silinecek (Düzen → Geri al ile geri alınabilir). Devam edilsin mi?':
        'In der Versuchstabelle sind Messwerte eingetragen. Der neue Plan ersetzt die Tabelle, und die Messwerte werden gelöscht (mit Bearbeiten → Rückgängig wiederherstellbar). Fortfahren?',
    'Tasarımı oluşturur (Düzen > Geri al ile geri alınır). Faktör ve yanıt yoksa sihirbaz açılır.':
        'Erzeugt den Versuchsplan (mit Bearbeiten > Rückgängig rückgängig zu machen). Gibt es keine Faktoren und Antworten, öffnet sich der Assistent.',
    'Son kullanılan projeler':
        'Zuletzt verwendete Projekte',
    'Optimum sonuçları':
        'Optimierungsergebnisse',
    'Faktörlerin en iyi ayarı ve bu ayarda tahmin edilen yanıtlar.':
        'Die beste Einstellung der Faktoren und die bei dieser Einstellung vorhergesagten Antworten.',
    'Ham uzaklık puanı':
        'Roher Abstandswert',
    'Ham puan: 0 = tüm hedefler tam karşılandı, -100 = sınırda, daha düşük = sınır dışında.':
        'Rohwert: 0 = alle Ziele vollständig erreicht, -100 = an der Grenze, niedriger = außerhalb der Grenzen.',
    '0 - 1 ölçeği: aynı sonuç, 1 = tüm hedefler tam karşılandı.':
        'Skala 0 - 1: dasselbe Ergebnis, 1 = alle Ziele vollständig erreicht.',
    'En iyi faktör ayarları':
        'Beste Faktoreinstellungen',
    'Tahmin edilen yanıtlar':
        'Vorhergesagte Antworten',
    'Optimum: ham uzaklık puanı {}, istenebilirlik (0 - 1) {}':
        'Optimum: roher Abstandswert {}, Wünschbarkeit (0 - 1) {}',
    "Optimizasyon henüz çalıştırılmadı: 'Optimize et' düğmesine basın.":
        "Die Optimierung wurde noch nicht ausgeführt: Klicken Sie auf 'Optimieren'.",
    'Deney çalışma tablosu':
        'Versuchstabelle',
    '{} deney · {} faktör · {} yanıt':
        '{} Versuche · {} Faktoren · {} Antworten',
    'Adım {} / {}':
        'Schritt {} / {}',
    'Önizleme':
        'Vorschau',
    'Çalışma tablosu (ilk {} satır)':
        'Versuchstabelle (erste {} Zeilen)',
    'Optimizasyon özeti':
        'Optimierungsübersicht',
    '+{} satır daha (Çalışma Tablosu sayfasında)':
        '+{} weitere Zeilen (auf der Seite Versuchstabelle)',
    'Deney':
        'Versuch',
    'Önizleme grafiği çizilemedi.':
        'Das Vorschaudiagramm konnte nicht gezeichnet werden.',
    'Grafik için önce Analiz sayfasında modeli uydurun.':
        'Passen Sie für das Diagramm zuerst im Analysefenster das Modell an.',
    'Örnek projeler':
        'Beispielprojekte',
    'Yapay (tanıtım amaçlı) verilerle dört hazır proje. Proje arayüz dilinde açılır; model ve optimizasyon kendiliğinden hesaplanır.':
        'Vier fertige Projekte mit künstlichen (Demonstrations-)Daten. Das Projekt wird in der Sprache der Oberfläche geöffnet; Modell und Optimierung werden automatisch berechnet.',
    '{} faktör · {} deney · {}':
        '{} Faktoren · {} Versuche · {}',
    'Örnek projeyi arayüz dilinde açar (dosyası yoksa İngilizce açılır).':
        'Öffnet das Beispielprojekt in der Sprache der Oberfläche (gibt es keine Datei, wird es auf Englisch geöffnet).',
    'Yapay örnek veri: bu proje yalnızca tanıtım amaçlıdır; veriler gerçek bir deneyden alınmamıştır.':
        'Künstliche Beispieldaten: Dieses Projekt dient nur der Demonstration; die Daten stammen nicht aus einem echten Versuch.',
    'Örnek proje hesaplanıyor (model ve optimizasyon)...':
        'Das Beispielprojekt wird berechnet (Modell und Optimierung)...',
    'Örnek proje hazır: model ve optimizasyon hesaplandı. Kaydetmek isterseniz Farklı kaydet ile yeni bir dosya seçin.':
        "Beispielprojekt bereit: Modell und Optimierung sind berechnet. Möchten Sie speichern, wählen Sie mit 'Speichern unter' eine neue Datei.",
    'Örnek proje hesaplanamadı':
        'Das Beispielprojekt konnte nicht berechnet werden',
    'Sistem':
        'System',
    'Açık':
        'Hell',
    'Koyu':
        'Dunkel',
    "Windows'un uygulama modunu (açık / koyu) izler; uygulama açılırken okunur.":
        'Folgt dem App-Modus von Windows (hell / dunkel); wird beim Start der Anwendung gelesen.',
    'Açık renk tema: açık zemin, koyu yazı.':
        'Helles Farbschema: heller Hintergrund, dunkle Schrift.',
    'Koyu renk tema: koyu zemin, açık yazı.':
        'Dunkles Farbschema: dunkler Hintergrund, helle Schrift.',
    'Stüdyo':
        'Studio',
    'Stüdyo teması: sıcak antrasit zemin, fildişi yazı, bronz vurgu.':
        'Warmes Anthrazit-Farbschema: elfenbeinfarbene Schrift, Bronze-Akzente.',
    'Canlı':
        'Lebhaft',
    'Canlı tema: lavanta zemin, beyaz kartlar, mor başlık bandı ve canlı vurgular (varsayılan).':
        'Lebhaftes Farbschema: lavendelfarbener Hintergrund, weiße Karten, violettes Kopfband und kräftige Akzente (Standard).',
    '&Dosya':
        '&Datei',
    'Dü&zen':
        '&Bearbeiten',
    '&Tasarım':
        '&Versuchsplan',
    '&Analiz':
        '&Analyse',
    '&Optimizasyon':
        '&Optimierung',
    '&Rapor':
        'Be&richt',
    '&Görünüm':
        'A&nsicht',
    '&Yardım':
        '&Hilfe',
    'Komut':
        'Befehl',
    'Kısayol':
        'Tastenkürzel',
    'Tam faktöriyel':
        'Vollfaktoriell',
    'Kesirli faktöriyel':
        'Teilfaktoriell',
    'Merkezi kompozit (CCD)':
        'Zentral zusammengesetzt (CCD)',
    'Doğrusal':
        'Linear',
    'Etkileşimli':
        'Mit Wechselwirkungen',
    'Kuadratik':
        'Quadratisch',
    'CCF (yüzey merkezli)':
        'CCF (flächenzentriert)',
    'CCC (dairesel)':
        'CCC (kreisförmig)',
    'CCI (iç)':
        'CCI (innen)',
    'MLR (çoklu doğrusal regresyon)':
        'MLR (multiple lineare Regression)',
    'PLS (kısmi en küçük kareler)':
        'PLS (partielle kleinste Quadrate)',
    'Birini dışarıda bırak (LOO)':
        'Leave-one-out (LOO)',
    'k-katlı gruplar':
        'k-fache Gruppen',
    'Normal (sd)':
        'Normal (sd)',
    'Düzgün (±yarı genişlik)':
        'Gleichverteilt (± halbe Breite)',
    'Üçgen (±yarı genişlik)':
        'Dreieck (± halbe Breite)',
    'Faktöriyel':
        'Faktoriell',
    'Merkez':
        'Zentrum',
    'Eksenel':
        'Axial',
    'Kenar':
        'Rand',
    'Optimal':
        'Optimal',
    'Tarama':
        'Screening',
    'Kesir':
        'Teilplan',
    'İçe aktarılmış':
        'Importiert',
    'Nicel (sürekli)':
        'Quantitativ (kontinuierlich)',
    'Tasarım seç':
        'Plan wählen',
    'Özet':
        'Zusammenfassung',
    'Sistem karakterizasyonu':
        'Systemcharakterisierung',
    'Optimizasyon (RSM)':
        'Optimierung (RSM)',
    'Sağlamlık doğrulama':
        'Robustheitsprüfung',
    'Sağlamlık\ndoğrulama':
        'Robustheits-\nprüfung',
    'Tarama, bir araştırmanın ilk aşamasıdır: amaç önemli nicel faktörleri ayıklamak ve nitel faktörlerin en iyi ayarını bulmaktır. Tarama tasarımlarında varsayılan model doğrusaldır; isterseniz etkileşim terimleri eklenebilir.\nTarama, sistem karakterizasyonu veya optimizasyona geçmeden önce problemi sadeleştirir.':
        'Screening ist die erste Phase einer Untersuchung: Ziel ist es, die wichtigen quantitativen Faktoren auszusieben und die beste Einstellung der qualitativen Faktoren zu finden. Bei Screening-Plänen ist das Standardmodell linear; auf Wunsch können Wechselwirkungsterme hinzugefügt werden.\nScreening vereinfacht das Problem, bevor man zur Systemcharakterisierung oder Optimierung übergeht.',
    'Sistem karakterizasyonu, tüm iki faktörlü etkileşimleri içeren modellerle sistemin davranışını anlamayı hedefler. En etkili nicel faktörler ve nitel ayarlar incelenir; makul bir deney sayısı için tercihen altıdan az faktör. Elde edilen modeller ayar noktası kararlarında kullanılabilir.\nÖnce bir tarama tasarımı yapılması önerilir.':
        'Die Systemcharakterisierung zielt darauf ab, das Verhalten des Systems mit Modellen zu verstehen, die alle Zweifaktor-Wechselwirkungen enthalten. Untersucht werden die einflussreichsten quantitativen Faktoren und die qualitativen Einstellungen; für eine vertretbare Versuchszahl vorzugsweise weniger als sechs Faktoren. Die gewonnenen Modelle können für Entscheidungen über Einstellpunkte genutzt werden.\nEs wird empfohlen, zuvor einen Screening-Plan durchzuführen.',
    'Optimizasyon / yanıt yüzeyi yöntemi (RSM), kuadratik modellerle yanıtları optimize etmeyi veya çelişen hedefler arasında en iyi uzlaşmayı bulmayı amaçlar. Tasarım, optimizasyon ve tasarım uzayı için kullanılabilecek iyi tahmin modellerine odaklanır.\nBirden çok hedef birleştirilebilir (maksimize, minimize veya bir aralıkta tutma).\nOptimizasyon çalışmaları çoğunlukla iki ile beş nicel faktörle yapılır; nitel faktörlerin en iyi ayarı genellikle taramada belirlenmiştir.':
        'Optimierung / Antwortflächenmethode (RSM) zielt darauf ab, Antworten mit quadratischen Modellen zu optimieren oder den besten Kompromiss zwischen widersprüchlichen Zielen zu finden. Im Mittelpunkt stehen Versuchsplanung, Optimierung und gute Vorhersagemodelle, die für den Versuchsraum verwendet werden können.\nMehrere Ziele lassen sich kombinieren (maximieren, minimieren oder in einem Bereich halten).\nOptimierungsstudien arbeiten meist mit zwei bis fünf quantitativen Faktoren; die beste Einstellung der qualitativen Faktoren ist in der Regel schon im Screening bestimmt worden.',
    'Sağlamlık doğrulama, seçilmiş bir çalışma noktasında faktörlerdeki küçük sapmaların yanıtları şartname dışına çıkarıp çıkarmadığını sınar. Faktörler dar aralıklarda değiştirilir; doğrusal model ve az deneyli tasarımlar (Frac Fac Res III, Plackett-Burman) kullanılır.':
        'Die Robustheitsprüfung testet an einem gewählten Arbeitspunkt, ob kleine Streuungen der Faktoren die Antworten außerhalb der Spezifikation bringen. Die Faktoren werden in engen Bereichen variiert; es werden ein lineares Modell und Pläne mit wenigen Versuchen (Frac Fac Res III, Plackett-Burman) verwendet.',
    'Önerilen':
        'Empfohlen',
    'Alternatif':
        'Alternative',
    'Kriter karşılanmadı':
        'Kriterium nicht erfüllt',
    'Tam faktöriyel: seviyelerin tüm kombinasyonları (nicel faktör 2 seviyede, nitel faktör tüm seviyelerinde). Ana etkiler ve tüm etkileşimler birbirinden ayrı tahmin edilir.':
        'Vollfaktoriell: alle Kombinationen der Stufen (quantitative Faktoren auf 2 Stufen, qualitative Faktoren auf allen ihren Stufen). Haupteffekte und alle Wechselwirkungen werden voneinander getrennt geschätzt.',
    "Kesirli faktöriyel: tam faktöriyelin dengeli bir alt kümesi (iki seviye). Çözünürlük III'te ana etkiler iki faktörlü etkileşimlerle, IV'te etkileşimler kendi aralarında karışır. 2'den fazla seviyeli nitel faktörle kullanılamaz.":
        'Teilfaktoriell: ein ausgewogener Teil des Vollfaktoriellen (zwei Stufen). Bei Auflösung III vermischen sich Haupteffekte mit Zweifaktor-Wechselwirkungen, bei IV die Wechselwirkungen untereinander. Mit einem qualitativen Faktor mit mehr als 2 Stufen nicht verwendbar.',
    'Kesirli faktöriyel, çözünürlük V veya üstü: ana etkiler ve tüm iki faktörlü etkileşimler birbirinden ayrı (karışmasız) tahmin edilir.':
        'Teilfaktoriell, Auflösung V oder höher: Haupteffekte und alle Zweifaktor-Wechselwirkungen werden getrennt (unvermischt) geschätzt.',
    "Plackett-Burman: çok sayıda faktörden önemli olanları en az deneyle ayıklayan tarama tasarımı; yalnızca ana etkiler, iki seviye (2'den fazla seviyeli nitel faktörle kullanılamaz).":
        'Plackett-Burman: Screening-Plan, der aus vielen Faktoren die wichtigen mit möglichst wenigen Versuchen aussiebt; nur Haupteffekte, zwei Stufen (mit einem qualitativen Faktor mit mehr als 2 Stufen nicht verwendbar).',
    'D-Optimal: bilgisayarla seçilen tasarım; verilen deney sayısında katsayı belirsizliğini en aza indirir. Nitel faktörler, kısıtlı bölgeler ve sınırlı deney bütçesi için uygundur.':
        'D-Optimal: am Rechner gewählter Plan; bei vorgegebener Versuchszahl minimiert er die Unsicherheit der Koeffizienten. Geeignet für qualitative Faktoren, eingeschränkte Bereiche und ein begrenztes Versuchsbudget.',
    'CCF (yüzey merkezli kompozit): faktöriyel köşeler + küp yüzlerinde eksenel noktalar + merkez; her faktör 3 seviyede ve aralığın içinde kalır.':
        'CCF (flächenzentrierter zentral zusammengesetzter Plan): faktorielle Eckpunkte + axiale Punkte auf den Würfelflächen + Zentrum; jeder Faktor auf 3 Stufen und innerhalb des Bereichs.',
    'CCC (dairesel kompozit): eksenel noktalar küpün dışında (±α, dönüşlü); 5 seviye. Eksenel noktalar faktör aralığını aşar, bunun uygulanabilir olduğundan emin olun.':
        'CCC (kreisförmiger zentral zusammengesetzter Plan): axiale Punkte außerhalb des Würfels (±α, drehbar); 5 Stufen. Die axialen Punkte überschreiten den Faktorbereich; stellen Sie sicher, dass dies machbar ist.',
    'BBD (Box-Behnken): her faktör 3 seviyede, köşe noktaları yok; uç kombinasyonlardan kaçınır. En az 3 faktör gerekir.':
        'BBD (Box-Behnken): jeder Faktor auf 3 Stufen, keine Eckpunkte; vermeidet extreme Kombinationen. Es sind mindestens 3 Faktoren nötig.',
    'Full Fac (2 seviye)':
        'Full Fac (2 Stufen)',
    'uygulanamaz':
        'nicht anwendbar',
    '<p><b>Amaç</b>: çalışmanızın amacını seçin. Seçime göre önerilen model ve tasarımlar değişir: tarama (doğrusal), sistem karakterizasyonu (etkileşimli), optimizasyon (kuadratik), sağlamlık (doğrulama).</p>':
        '<p><b>Ziel</b>: Wählen Sie das Ziel Ihrer Untersuchung. Je nach Wahl ändern sich das empfohlene Modell und die Pläne: Screening (linear), Systemcharakterisierung (mit Wechselwirkungen), Optimierung (quadratisch), Robustheit (Prüfung).</p>',
    "<p><b>Yanıtlar</b>: ölçeceğiniz sonuçları girin. 'Ekle...' satırına ad yazmak veya <b>Yeni...</b> yeni bir yanıt ekler. Amaç, Min, Hedef ve Maks optimizasyonda kullanılır; sonra da değiştirilebilir.</p>":
        "<p><b>Antworten</b>: Geben Sie die Ergebnisse ein, die Sie messen werden. Ein Name in der Zeile 'Hinzufügen...' oder <b>Neu...</b> fügt eine neue Antwort hinzu. Ziel, Min, Zielwert und Max werden in der Optimierung verwendet und können später geändert werden.</p>",
    '<p><b>Faktörler</b>: değiştireceğiniz ayarları girin. Ayarlar sütununa nicel faktör için alt ve üst değeri (ör. 40 – 60), nitel faktör için en az iki seviyeyi virgülle ayırarak (ör. A, B, C) yazın.</p>':
        '<p><b>Faktoren</b>: Geben Sie die Einstellungen ein, die Sie verändern werden. Tragen Sie in die Spalte Einstellungen bei einem quantitativen Faktor den unteren und den oberen Wert (z. B. 40 – 60), bei einem qualitativen Faktor mindestens zwei durch Kommas getrennte Stufen (z. B. A, B, C) ein.</p>',
    "<p><b>Tasarım seç</b>: tablo, amacınıza uyan tasarımları karşılaştırır. <b>Önerilen</b> tasarım seçili gelir. <b>SD</b> artık serbestlik derecesidir (en az 1, tercihen 5+). <b>I-optimallik</b> ortalama tahmin varyansıdır (küçük iyi), <b>koşul sayısı</b> 1'e yakın olmalıdır. Sağdaki panelden merkez noktası ve modeli değiştirebilir, deney sayısına üst sınır koyabilirsiniz.</p>":
        '<p><b>Plan wählen</b>: Die Tabelle vergleicht die zu Ihrem Ziel passenden Pläne. Der <b>empfohlene</b> Plan ist vorausgewählt. <b>FG</b> sind die Residuen-Freiheitsgrade (mindestens 1, besser 5+). <b>I-Optimalität</b> ist die mittlere Vorhersagevarianz (klein ist gut), die <b>Konditionszahl</b> sollte nahe 1 liegen. Im Bereich rechts können Sie den Zentralpunkt und das Modell ändern und die Versuchszahl nach oben begrenzen.</p>',
    "<p><b>Özet</b>: seçimlerinizi kontrol edin ve <b>Bitir</b>'e basın. Çalışma tablosu açılır; deneyleri Çalışma Sırası sütunundaki sırayla yapın.</p>":
        '<p><b>Zusammenfassung</b>: Prüfen Sie Ihre Auswahl und klicken Sie auf <b>Fertigstellen</b>. Die Versuchstabelle öffnet sich; führen Sie die Versuche in der Reihenfolge der Spalte Versuchsfolge durch.</p>',
    '<p><b>Yeni tasarım</b>: sihirbaz amaç, yanıtlar, faktörler ve tasarım seçimi adımlarıyla sizi yönlendirir; sonunda çalışma tablosu hazır olur.</p>':
        '<p><b>Neuer Versuchsplan</b>: Der Assistent führt Sie durch die Schritte Ziel, Antworten, Faktoren und Planwahl; am Ende ist die Versuchstabelle fertig.</p>',
    '<p>Hazır bir örnek: 3 faktörlü kimyasal reaksiyon, tasarım ve (simüle) ölçümlerle. Analiz ve optimizasyonu denemek için.</p>':
        '<p>Ein fertiges Beispiel: chemische Reaktion mit 3 Faktoren, mit Versuchsplan und (simulierten) Messwerten. Zum Ausprobieren von Analyse und Optimierung.</p>',
    '<p>Projenize bir ad verin ve amaç, malzeme, ölçüm yöntemi gibi notları yazın. Genel bakış projenin durumunu özetler.</p>':
        '<p>Geben Sie Ihrem Projekt einen Namen und schreiben Sie Notizen wie Ziel, Material und Messverfahren. Der Überblick fasst den Stand des Projekts zusammen.</p>',
    '<p><b>Faktör</b>, deneyde değiştirdiğiniz ayardır (sıcaklık, süre, malzeme...).</p><p><b>Nicel</b> faktör için Ayarlar sütununa en düşük ve en yüksek değeri (ör. 40 – 60) girin. <b>Nitel</b> faktör (ör. tedarikçi A / B / C) için seviyelerin adlarını virgülle ayırarak yazın; iki veya daha fazla seviye olabilir.</p><p>Aralık ne kadar genişse etkiler o kadar net görünür; ama güvenli ve uygulanabilir sınırlar içinde kalın.</p><p><b>Kısıtlar</b>: bazı faktör kombinasyonları yapılamıyorsa (ör. yüksek sıcaklıkta uzun süre) <b>Tasarım → Deney bölgesi kısıtı ekle</b> ile doğrusal bir kısıt girin: her nicel faktörün katsayısı, ≤ veya ≥ ve sınır, gerçek birimlerle (ör. 1 × Sıcaklık + 2 × Süre ≤ 200); tablo bu sayfanın altında görünür. Kısıtlar tasarımı ve optimizasyonu birlikte sınırlar: D-Optimal tasarım yalnızca kısıtlara uyan noktaları seçer, klasik tasarımlar (CCD, faktöriyel...) bir deneyi kısıt dışında kalıyorsa kullanılamaz; optimum her zaman kısıtların içindedir.</p>':
        '<p>Ein <b>Faktor</b> ist eine Einstellung, die Sie im Versuch verändern (Temperatur, Zeit, Material...).</p><p>Tragen Sie bei einem <b>quantitativen</b> Faktor in die Spalte Einstellungen den kleinsten und den größten Wert ein (z. B. 40 – 60). Bei einem <b>qualitativen</b> Faktor (z. B. Lieferant A / B / C) schreiben Sie die Namen der Stufen durch Kommas getrennt; es können zwei oder mehr Stufen sein.</p><p>Je größer der Bereich, desto deutlicher zeigen sich die Effekte; bleiben Sie aber innerhalb sicherer und machbarer Grenzen.</p><p><b>Nebenbedingungen</b>: Lassen sich manche Faktorkombinationen nicht durchführen (z. B. lange Zeit bei hoher Temperatur), geben Sie über <b>Versuchsplan → Nebenbedingung für den Versuchsraum hinzufügen</b> eine lineare Nebenbedingung ein: den Koeffizienten jedes quantitativen Faktors, ≤ oder ≥ und eine Grenze, in realen Einheiten (z. B. 1 × Temperatur + 2 × Zeit ≤ 200); die Tabelle erscheint unter dieser Seite. Nebenbedingungen begrenzen Versuchsplan und Optimierung gemeinsam: Der D-optimale Plan wählt nur Punkte, die die Nebenbedingungen erfüllen; klassische Pläne (CCD, faktoriell...) sind nicht verwendbar, wenn ein Versuch außerhalb der Nebenbedingungen läge; das Optimum liegt immer innerhalb der Nebenbedingungen.</p>',
    '<p><b>Yanıt</b>, her deneyde ölçtüğünüz sonuçtur (verim, safsızlık, maliyet...). Her yanıt çalışma tablosunda yeşil başlıklı bir sütun olur. Amaç, Min, Hedef ve Maks optimizasyonda kullanılır.</p>':
        '<p>Eine <b>Antwort</b> ist ein Ergebnis, das Sie in jedem Versuch messen (Ausbeute, Verunreinigung, Kosten...). Jede Antwort wird in der Versuchstabelle zu einer Spalte mit grünem Kopf. Ziel, Min, Zielwert und Max werden in der Optimierung verwendet.</p>',
    "<p>Deneyleri <b>Çalışma Sırası</b> sütunundaki sırayla yapın ve sonuçları yeşil başlıklı yanıt sütunlarına yazın. Eksik ölçümleri boş bırakabilirsiniz. <b>Dahil/Hariç</b> sütununda <b>Hariç</b> seçilen deney gri görünür ve modele katılmaz. Bir ölçümü yalnızca kendi yanıtının modelinden çıkarmak için hücreyi seçip sağ tıklayın: <b>Yanıttan hariç tut / dahil et</b> (Ctrl+H); hücre üstü çizili görünür. Başlığı <b>=</b> ile başlayan sütun formülle hesaplanır (türetilmiş yanıt) ve elle değiştirilemez.</p><p>Excel'den kopyalayıp Ctrl+V ile yapıştırabilir, .xlsx/.csv içe ve dışa aktarabilirsiniz. Ctrl+Z son değişikliği geri alır, Ctrl+Y yineler.</p>":
        '<p>Führen Sie die Versuche in der Reihenfolge der Spalte <b>Versuchsfolge</b> durch und tragen Sie die Ergebnisse in die Antwortspalten mit grünem Kopf ein. Fehlende Messwerte dürfen leer bleiben. Ein Versuch, der in der Spalte <b>Einbeziehen/Ausschließen</b> auf <b>Ausschließen</b> gesetzt wird, erscheint grau und geht nicht in das Modell ein. Um einen Messwert nur aus dem Modell seiner eigenen Antwort herauszunehmen, wählen Sie die Zelle und klicken mit der rechten Maustaste: <b>Von der Antwort ausschließen / einbeziehen</b> (Strg+H); die Zelle erscheint durchgestrichen. Eine Spalte, deren Kopf mit <b>=</b> beginnt, wird per Formel berechnet (abgeleitete Antwort) und kann nicht von Hand geändert werden.</p><p>Sie können aus Excel kopieren und mit Strg+V einfügen sowie .xlsx/.csv importieren und exportieren. Strg+Z macht die letzte Änderung rückgängig, Strg+Y wiederholt sie.</p>',
    "<p>Her yanıt için bir regresyon modeli uydurulur. Dört çubuk modelin kalitesini gösterir:</p><ul><li><b>R2</b> (uyum): 1'e yakın olmalı.</li><li><b>Q2</b> (tahmin gücü): 0,5'in üzeri iyi; R2 ile farkı 0,3'ten küçük olmalı.</li><li><b>Model geçerliliği</b>: 0,25'in üzeri.</li><li><b>Tekrarlanabilirlik</b>: 0,5'in üzeri.</li></ul><p><b>Katsayı grafiği</b>: mavi çubuklar anlamlı etkilerdir (güven aralığı sıfırı içermiyor); gri olanlar gürültüden ayırt edilemez.</p>":
        '<p>Für jede Antwort wird ein Regressionsmodell angepasst. Vier Balken zeigen die Qualität des Modells:</p><ul><li><b>R2</b> (Anpassung): sollte nahe 1 liegen.</li><li><b>Q2</b> (Vorhersagekraft): über 0.5 ist gut; die Differenz zu R2 sollte kleiner als 0.3 sein.</li><li><b>Modellgültigkeit</b>: über 0.25.</li><li><b>Reproduzierbarkeit</b>: über 0.5.</li></ul><p><b>Koeffizientendiagramm</b>: Blaue Balken sind signifikante Effekte (das Konfidenzintervall enthält null nicht); graue lassen sich vom Rauschen nicht unterscheiden.</p>',
    'Tasarımın amacı':
        'Ziel des Versuchsplans',
    'Yanıtları tanımlayın':
        'Antworten definieren',
    'Faktörleri tanımlayın':
        'Faktoren definieren',
    'Model ve tasarım seçin':
        'Modell und Plan wählen',
    'Deneyin amacına göre uygun tasarım ailesi önerilir.':
        'Je nach Ziel des Versuchs wird eine passende Planfamilie empfohlen.',
    'Ölçeceğiniz yanıtları, birimlerini ve hedeflerini girin.':
        'Geben Sie die Antworten, die Sie messen werden, mit ihren Einheiten und Zielen ein.',
    'Değiştireceğiniz faktörleri ve sınırlarını girin.':
        'Geben Sie die Faktoren, die Sie verändern werden, und ihre Grenzen ein.',
    'Aday tasarımları karşılaştırın ve birini seçin.':
        'Vergleichen Sie die Kandidatenpläne und wählen Sie einen aus.',
    'Seçimi gözden geçirin; Bitir ile çalışma tablosu oluşturulur.':
        'Prüfen Sie die Auswahl; mit Fertigstellen wird die Versuchstabelle erzeugt.',
    'Grafikler':
        'Diagramme',
    'Yanıt yüzeyi, kontur, Pareto ve gözlenen - tahmin grafikleri.':
        'Antwortfläche, Kontur, Pareto und Beobachtet - vorhergesagt.',
    'Varyans analizi tablosu.':
        'Tabelle der Varianzanalyse.',
    'Katsayı grafiği ve tablosu.':
        'Koeffizientendiagramm und -tabelle.',
    'Tanı':
        'Diagnose',
    'Uyum özeti, artık grafiği, özet tablosu ve model inceltme geçmişi.':
        'Anpassungsübersicht, Residuendiagramm, Übersichtstabelle und Verlauf der Modellreduktion.',
    "2'den fazla seviyeli nitel faktörle kullanılamaz (iki seviyeli tasarım)":
        'mit einem qualitativen Faktor mit mehr als 2 Stufen nicht verwendbar (Plan mit zwei Stufen)',
    'nitel faktörle kullanılamaz':
        'mit einem qualitativen Faktor nicht verwendbar',
    'en az 3 faktör gerekir':
        'mindestens 3 Faktoren nötig',
    'en az 2 faktör gerekir':
        'mindestens 2 Faktoren nötig',
    'kısıt varken yalnızca D-Optimal kullanılabilir':
        'mit Nebenbedingungen ist nur D-Optimal verwendbar',
    'bazı deneyleri kısıtların dışında kalıyor (kısıtlı bölgede D-Optimal kullanın)':
        'einige Versuche liegen außerhalb der Nebenbedingungen (verwenden Sie D-Optimal im eingeschränkten Bereich)',
    'bu faktör sayısı için uygun kesir yok':
        'für diese Faktorzahl gibt es keinen passenden Teilplan',
    'aday nokta sayısı çok büyük':
        'die Zahl der Kandidatenpunkte ist zu groß',
    'deney sayısı çok büyük':
        'die Zahl der Versuche ist zu groß',
    'kısıtlı bölge faktör aralıklarına göre çok küçük (aralıkları daraltın)':
        'der eingeschränkte Bereich ist im Verhältnis zu den Faktorbereichen zu klein (verengen Sie die Bereiche)',
    'kısıtlı bölge bu modeli desteklemiyor':
        'der eingeschränkte Bereich trägt dieses Modell nicht',
    'model bu tasarımla tahmin edilemez':
        'das Modell ist mit diesem Plan nicht schätzbar',
    'artık serbestlik derecesi yetersiz':
        'unzureichende Residuen-Freiheitsgrade',
    'maks. deney sayısını aşıyor':
        'überschreitet die maximale Versuchszahl',
    'güç, istenen en düşük değerin altında':
        'Teststärke unter dem gewünschten Mindestwert',
    'Tam Faktöriyel':
        'Vollfaktoriell',
    'Her düzey birleşimi denenir; etkileşimleri açıkça ayırır.':
        'Jede Stufenkombination wird untersucht; Wechselwirkungen werden klar getrennt.',
    'Köşe noktası yok; 3 veya daha fazla faktörde ikinci derece model.':
        'Keine Eckpunkte; Modell zweiter Ordnung ab 3 Faktoren.',
    'Merkezi Bileşik':
        'Zentral zusammengesetzt',
    'Yüzey merkezli (CCF) ikinci derece model; optimizasyon için önerilir.':
        'Flächenzentriertes (CCF) Modell zweiter Ordnung; für die Optimierung empfohlen.',
    'Güç (%) - bizim tanımımız':
        'Teststärke (%) - unsere Definition',
    "Bir model katsayısı artık standart sapma kadar büyükse (kodlu birimde 1σ), iki yönlü t-testinin bu etkiyi α = 0,05 düzeyinde anlamlı bulma olasılığı. Sabit dışındaki terimlerin en küçüğü gösterilir; artık serbestlik derecesi yoksa '-'.":
        "Wenn ein Modellkoeffizient so groß ist wie die Residuen-Standardabweichung (1σ in kodierter Einheit), ist dies die Wahrscheinlichkeit, dass der zweiseitige t-Test diesen Effekt auf dem Niveau α = 0.05 als signifikant erkennt. Angezeigt wird der kleinste der Terme außer der Konstanten; ohne Residuen-Freiheitsgrade '-'.",
    '%80 veya üstü. Düşükse gerçek bir etki gözden kaçabilir: deney sayısını artırın.':
        '80 % oder mehr. Ist sie niedriger, kann ein echter Effekt übersehen werden: Erhöhen Sie die Versuchszahl.',
    'R2 (uyum)':
        'R2 (Anpassung)',
    'Modelin ölçülen değerlerdeki değişimin ne kadarını açıkladığı (0-1).':
        'Wie viel der Veränderung in den gemessenen Werten das Modell erklärt (0-1).',
    "1'e yakın. 0,5'in altı zayıf bir modeldir. Tek başına yeterli değildir: Q2'ye de bakın.":
        'Nahe 1. Unter 0.5 ist das Modell schwach. Allein nicht ausreichend: Beachten Sie auch Q2.',
    'R2 düzeltilmiş':
        'R2 korrigiert',
    'Terim sayısına göre düzeltilmiş R2; gereksiz terim eklemek onu düşürür.':
        'An die Zahl der Terme angepasstes R2; überflüssige Terme senken es.',
    "R2'ye yakın olmalı. R2'den çok düşükse modelde gereksiz terimler vardır.":
        'Sollte nahe bei R2 liegen. Liegt es weit darunter, enthält das Modell überflüssige Terme.',
    'Q2 (tahmin gücü)':
        'Q2 (Vorhersagekraft)',
    'Çapraz doğrulama ile ölçülür: model, görmediği bir deneyi ne kadar iyi tahmin ediyor (en fazla 1, negatif olabilir).':
        'Per Kreuzvalidierung gemessen: Wie gut sagt das Modell einen Versuch voraus, den es nicht gesehen hat (höchstens 1, kann negativ sein).',
    "0,5'in üzeri iyi, 0,9'un üzeri mükemmel. R2 ile farkı 0,2-0,3'ten küçük olmalı.":
        'Über 0.5 ist gut, über 0.9 ausgezeichnet. Die Differenz zu R2 sollte kleiner als 0.2-0.3 sein.',
    'Uyum eksikliği testine dayanır: modelin hatası, tekrar deneylerinin (saf hata) gösterdiği gürültüden büyük mü?':
        'Beruht auf dem Anpassungsmangel-Test: Ist der Modellfehler größer als das Rauschen, das die Wiederholungsversuche (reiner Fehler) zeigen?',
    "0,25'in üzeri. Altındaysa model bir şeyi kaçırıyor (eksik terim, aykırı değer). Tekrar deneyi yoksa hesaplanamaz.":
        'Über 0.25. Liegt es darunter, übersieht das Modell etwas (fehlender Term, Ausreißer). Ohne Wiederholungsversuche nicht berechenbar.',
    'Tekrar deneylerindeki (ör. merkez noktaları) dağılımın toplam değişime oranından hesaplanır: aynı ayarda ölçüm ne kadar aynı çıkıyor?':
        'Berechnet aus dem Anteil der Streuung der Wiederholungsversuche (z. B. Zentralpunkte) an der Gesamtvariation: Wie gleich fallen Messungen bei derselben Einstellung aus?',
    "0,5'in üzeri. Düşükse ölçüm gürültüsü büyüktür.":
        'Über 0.5. Ist sie niedriger, ist das Messrauschen groß.',
    'Modelin katsayı sayısı (sabit, ana etkiler, etkileşimler, kareler).':
        'Anzahl der Koeffizienten des Modells (Konstante, Haupteffekte, Wechselwirkungen, Quadrate).',
    'Deney sayısından küçük olmalı; en az 3-5 deney fazlası güvenilir bir model verir.':
        'Muss kleiner als die Versuchszahl sein; mindestens 3-5 Versuche mehr ergeben ein verlässliches Modell.',
    'Tasarımın model katsayılarını ne kadar kesin tahmin ettiğinin ölçüsü (ideal ortogonal tasarıma göre).':
        'Maß dafür, wie genau der Plan die Modellkoeffizienten schätzt (im Vergleich zum idealen orthogonalen Plan).',
    "Yüksek olması iyi; %50'nin üzeri genellikle yeterli.":
        'Hoch ist gut; über 50 % genügt meist.',
    'Deney bölgesindeki en kötü tahmin varyansının ideal değere oranı.':
        'Verhältnis der schlechtesten Vorhersagevarianz im Versuchsraum zum Idealwert.',
    "%50'nin üzeri iyi; düşükse bölgenin bir köşesinde tahminler belirsizdir.":
        'Über 50 % ist gut; ist es niedriger, sind die Vorhersagen in einer Ecke des Bereichs unsicher.',
    "Tasarım matrisinin ne kadar 'dengeli' olduğu; terimlerin birbirine karışma derecesi.":
        "Wie 'ausgewogen' die Planmatrix ist; der Grad, in dem sich Terme vermischen.",
    "1'e yakın en iyisi. 10'un altı iyi, 100'ün üstü sorunludur.":
        'Nahe 1 ist am besten. Unter 10 ist gut, über 100 problematisch.',
    'Ortalama tahmin varyansı':
        'Mittlere Vorhersagevarianz',
    'Deney bölgesi boyunca tahminlerin ortalama belirsizliği (hata varyansı biriminde).':
        'Mittlere Unsicherheit der Vorhersagen über den Versuchsraum (in der Einheit der Fehlervarianz).',
    'Küçük olması iyi; I-optimal tasarım bunu en aza indirir.':
        'Klein ist gut; der I-optimale Plan minimiert sie.',
    'Kesirli faktöriyelde hangi etkilerin birbirine karıştığını gösterir.':
        'Zeigt beim Teilfaktoriellen, welche Effekte sich vermischen.',
    'III: ana etkiler etkileşimlerle karışır; IV: ana etkiler temiz; V ve üstü: iki faktörlü etkileşimler de temiz.':
        'III: Haupteffekte vermischen sich mit Wechselwirkungen; IV: Haupteffekte sauber; V und höher: auch Zweifaktor-Wechselwirkungen sauber.',
    'Tasarım türü':
        'Plantyp',
    'Deney noktalarının nasıl seçileceği. Her türün açıklaması listede üzerine gelince görünür.':
        'Wie die Versuchspunkte gewählt werden. Die Beschreibung jedes Typs erscheint, wenn Sie in der Liste darüberfahren.',
    'Optimizasyon için CCD veya Box-Behnken; kategorik faktör varsa D-optimal; çok faktörlü tarama için kesirli faktöriyel veya Plackett-Burman.':
        'Für die Optimierung CCD oder Box-Behnken; bei qualitativen Faktoren D-optimal; für das Screening vieler Faktoren Teilfaktoriell oder Plackett-Burman.',
    'Doğrusal: yalnızca ana etkiler. Etkileşimli: + iki faktörlü etkileşimler. Kuadratik: + kare terimleri (eğrilik, optimum noktası).':
        'Linear: nur Haupteffekte. Mit Wechselwirkungen: + Zweifaktor-Wechselwirkungen. Quadratisch: + quadratische Terme (Krümmung, Optimum).',
    'Optimum aramak için kuadratik; tarama için doğrusal veya etkileşimli.':
        'Für die Suche nach dem Optimum quadratisch; für das Screening linear oder mit Wechselwirkungen.',
    'Eksenel (yıldız) noktaların yeri. CCF: küp yüzlerinde, 3 seviye. CCC: küpün dışında. CCI: küpün içine sığdırılmış.':
        'Lage der axialen (Stern-)Punkte. CCF: auf den Würfelflächen, 3 Stufen. CCC: außerhalb des Würfels. CCI: in den Würfel eingepasst.',
    'Faktör sınırları aşılamıyorsa CCF (en güvenli seçim).':
        'CCF, wenn die Faktorgrenzen nicht überschritten werden dürfen (sicherste Wahl).',
    'Üreteç sayısı (p)':
        'Anzahl der Generatoren (p)',
    'Kesirli faktöriyelde deney sayısı 2^(k-p) olur; p arttıkça deney azalır.':
        'Beim Teilfaktoriellen beträgt die Versuchszahl 2^(k-p); mit wachsendem p sinkt sie.',
    'Çözünürlük en az IV kalacak şekilde küçük p.':
        'Kleines p, sodass die Auflösung mindestens IV bleibt.',
    'Deney sayısı (Plackett-Burman)':
        'Anzahl der Versuche (Plackett-Burman)',
    "Tarama tasarımının deney sayısı (4'ün katı).":
        'Versuchszahl des Screening-Plans (ein Vielfaches von 4).',
    'Otomatik: faktör sayısından büyük en küçük boyut.':
        'Automatisch: die kleinste Größe, die über der Faktorzahl liegt.',
    'D/I-optimal tasarımda yapılacak deney sayısı.':
        'Anzahl der Versuche beim D-/I-optimalen Plan.',
    'Model terimi sayısından en az 3-5 fazla.':
        'Mindestens 3-5 mehr als die Zahl der Modellterme.',
    'Tüm faktörlerin orta değerinde tekrarlanan deneyler. Ölçüm gürültüsünü (tekrarlanabilirlik) ve eğriliği ölçmeye yarar.':
        'Wiederholte Versuche in der Mitte aller Faktoren. Dienen zur Messung von Messrauschen (Reproduzierbarkeit) und Krümmung.',
    '3 (en az 2). Merkez noktası olmadan model geçerliliği hesaplanamaz.':
        '3 (mindestens 2). Ohne Zentralpunkte ist die Modellgültigkeit nicht berechenbar.',
    'Tüm tasarımın kaç kez tekrarlanacağı; deney sayısı aynı oranda artar.':
        'Wie oft der gesamte Plan wiederholt wird; die Versuchszahl steigt im gleichen Verhältnis.',
    'Genellikle 1 (merkez noktaları tekrar görevini görür).':
        'Meist 1 (die Zentralpunkte übernehmen die Aufgabe der Wiederholung).',
    'Deney sırasını rastgele yap':
        'Versuchsreihenfolge randomisieren',
    'Deneyler rastgele sırayla yapılır; zamanla değişen etkiler (ısınma, malzeme partisi) sonuçlara karışmaz.':
        'Die Versuche werden in zufälliger Reihenfolge durchgeführt; zeitlich veränderliche Effekte (Aufwärmen, Materialcharge) vermischen sich nicht mit den Ergebnissen.',
    'Açık bırakın.':
        'Eingeschaltet lassen.',
    'Rastgele tohum':
        'Zufalls-Startwert',
    'Aynı tohum aynı rastgele sırayı / aynı tasarımı verir.':
        'Derselbe Startwert ergibt dieselbe zufällige Reihenfolge / denselben Plan.',
    'Herhangi bir sayı; tekrar üretilebilirlik için değiştirmeyin.':
        'Eine beliebige Zahl; ändern Sie sie nicht, wenn die Wiederholbarkeit wichtig ist.',
    'MLR: klasik çoklu doğrusal regresyon. PLS: yanıtlar ve terimler birbiriyle ilişkiliyse veya deney az ise daha kararlı.':
        'MLR: klassische multiple lineare Regression. PLS: stabiler, wenn Antworten und Terme zusammenhängen oder es wenige Versuche gibt.',
    'Tasarlanmış deneylerde MLR.':
        'MLR bei geplanten Versuchen.',
    'Çapraz doğrulama':
        'Kreuzvalidierung',
    "Q2'nin nasıl hesaplanacağı: her deney (LOO) veya her grup sırayla dışarıda bırakılıp kalanlardan tahmin edilir.":
        'Wie Q2 berechnet wird: Jeder Versuch (LOO) oder jede Gruppe wird der Reihe nach weggelassen und aus den übrigen vorhergesagt.',
    'LOO (birini dışarıda bırak) varsayılandır.':
        'LOO (Leave-one-out) ist die Voreinstellung.',
    'Grup sayısı':
        'Anzahl der Gruppen',
    'k-katlı çapraz doğrulamada deneylerin bölüneceği grup sayısı.':
        'Anzahl der Gruppen, in die die Versuche bei der k-fachen Kreuzvalidierung aufgeteilt werden.',
    "Q2'yi düşürmeyen (önemsiz) terimleri hiyerarşiye uyarak çıkarır.":
        'Entfernt (unwichtige) Terme, die Q2 nicht senken, unter Beachtung der Hierarchie.',
    'Açık: daha sade ve genellikle daha iyi tahmin eden bir model.':
        'Ein: ein schlankeres Modell, das meist besser vorhersagt.',
    "Yanıtla ne yapmak istediğiniz: maksimize, minimize veya belirli bir hedef değer. 'Yok' seçilen yanıt optimizasyona katılmaz.":
        "Was Sie mit der Antwort erreichen wollen: maximieren, minimieren oder einen bestimmten Zielwert. Eine Antwort mit 'Keine' geht nicht in die Optimierung ein.",
    'Her önemli yanıt için bir amaç seçin.':
        'Wählen Sie für jede wichtige Antwort ein Ziel.',
    "Kabul edilebilir en düşük değer. Maksimize'de bunun altı 'başarısız' sayılır.":
        "Kleinster zulässiger Wert. Beim Maximieren gilt alles darunter als 'fehlgeschlagen'.",
    'Maksimize: alt sınır < hedef. Seçince ölçümlerden önerilen bir değer yazılır.':
        'Maximieren: untere Grenze < Zielwert. Mit der Wahl wird ein aus den Messwerten vorgeschlagener Wert eingetragen.',
    'Ulaşmak istediğiniz değer: bu değere ulaşan yanıt tam puan alır.':
        'Der Wert, den Sie erreichen möchten: Eine Antwort, die ihn erreicht, erhält die volle Punktzahl.',
    'Gerçekçi bir değer (ölçülen aralığa yakın).':
        'Ein realistischer Wert (nahe dem gemessenen Bereich).',
    "Kabul edilebilir en yüksek değer. Minimize'de bunun üstü 'başarısız' sayılır.":
        "Größter zulässiger Wert. Beim Minimieren gilt alles darüber als 'fehlgeschlagen'.",
    'Minimize: hedef < üst sınır.':
        'Minimieren: Zielwert < obere Grenze.',
    'Yanıtın toplam istenebilirlikteki önemi (diğer yanıtlara göre).':
        'Gewicht der Antwort in der Gesamtwünschbarkeit (relativ zu den anderen Antworten).',
    '1 (eşit önem). Daha önemli yanıta 2-5 verin.':
        '1 (gleiche Bedeutung). Geben Sie einer wichtigeren Antwort 2-5.',
    'İşaretli yanıt sınırların dışına çıkarsa optimum kabul edilmez; hata olasılığında da bu yanıtlar sayılır.':
        'Liegt eine markierte Antwort außerhalb der Grenzen, gilt das Optimum nicht als gültig; diese Antworten zählen auch bei der Fehlerwahrscheinlichkeit.',
    'Güvenlik veya şartname yanıtları için işaretleyin.':
        'Markieren Sie Sicherheits- oder Spezifikationsantworten.',
    'Tüm hedeflerin ne kadar karşılandığının tek bir sayıyla özeti (uzaklık ölçeği).':
        'Eine einzige Zahl, die zusammenfasst, wie gut alle Ziele erreicht werden (Abstandsskala).',
    "0'a yakın: hedefler karşılanıyor. -100: sınırda. Daha düşük: en az bir yanıt sınırın dışında.":
        'Nahe 0: Die Ziele werden erreicht. -100: an der Grenze. Niedriger: mindestens eine Antwort liegt außerhalb der Grenzen.',
    'Faktörler ayarlandığı değerden biraz saparsa (Monte Carlo) bir yanıtın sınırların dışına çıkma olasılığı.':
        'Die Wahrscheinlichkeit, dass eine Antwort außerhalb der Grenzen liegt, wenn die Faktoren etwas vom eingestellten Wert abweichen (Monte Carlo).',
    "%1'in altı çok iyi, %5'in altı genellikle kabul edilir.":
        'Unter 1 % ist sehr gut, unter 5 % wird meist akzeptiert.',
    'Optimumda faktörlere rastgele sapmalar verilip yanıtlar binlerce kez tahmin edilir; sınır dışına çıkanların oranı hata olasılığıdır.':
        'Im Optimum werden die Faktoren zufällig gestreut und die Antworten tausendfach vorhergesagt; der Anteil derer außerhalb der Grenzen ist die Fehlerwahrscheinlichkeit.',
    'Simülasyon sayısı':
        'Anzahl Simulationen',
    "Monte Carlo'da denenen rastgele nokta sayısı.":
        'Anzahl der im Monte-Carlo-Verfahren erprobten Zufallspunkte.',
    '10 000 (daha fazlası daha kesin ama daha yavaş).':
        '10 000 (mehr ist genauer, aber langsamer).',
    'Tohum (Monte Carlo)':
        'Startwert (Monte Carlo)',
    'Aynı tohum aynı simülasyonu verir.':
        'Derselbe Startwert ergibt dieselbe Simulation.',
    'Değiştirmeyin.':
        'Nicht ändern.',
    'Tahminlere modelin artık hatası kadar rastgele gürültü eklenir (ölçüm tekrarlanabilirliği).':
        'Auf die Vorhersagen wird zufälliges Rauschen in Höhe des Residualfehlers des Modells addiert (Messreproduzierbarkeit).',
    'Açık: gerçekçi hata olasılığı.':
        'Ein: realistische Fehlerwahrscheinlichkeit.',
    'Faktörün optimum ayar etrafında nasıl sapacağı. Sabit: sapma yok. Normal: standart sapma ile. Düzgün/Üçgen: ± yarı genişlik içinde.':
        'Wie der Faktor um die optimale Einstellung streut. Konstant: keine Streuung. Normal: mit Standardabweichung. Gleichverteilt/Dreieck: innerhalb von ± halber Breite.',
    'Cihazınızın ayar hassasiyeti (ör. sıcaklık ±1 °C → Normal, sd 0,5).':
        'Die Einstellgenauigkeit Ihres Geräts (z. B. Temperatur ±1 °C → Normal, sd 0.5).',
    'Normal için standart sapma (sd), Düzgün/Üçgen için yarı genişlik; faktörün kendi biriminde.':
        'Standardabweichung (sd) für Normal, halbe Breite für Gleichverteilt/Dreieck; in der eigenen Einheit des Faktors.',
    'Gerçek ayar hassasiyeti; bilmiyorsanız küçük bir değer.':
        'Die tatsächliche Einstellgenauigkeit; wenn Sie sie nicht kennen, ein kleiner Wert.',
    'Alt sınır (faktör)':
        'Untere Grenze (Faktor)',
    'Optimizasyonun bu faktör için arayacağı en düşük değer.':
        'Der kleinste Wert, den die Optimierung für diesen Faktor sucht.',
    'Boş: tasarım aralığı.':
        'Leer: Bereich des Versuchsplans.',
    'Üst sınır (faktör)':
        'Obere Grenze (Faktor)',
    'Optimizasyonun bu faktör için arayacağı en yüksek değer.':
        'Der größte Wert, den die Optimierung für diesen Faktor sucht.',
    'Faktörü bu değerde sabitler; optimizasyon onu değiştirmez.':
        'Fixiert den Faktor auf diesen Wert; die Optimierung ändert ihn nicht.',
    "Kategorik faktörde seviye adı (ör. 'A').":
        "Bei einem qualitativen Faktor der Name der Stufe (z. B. 'A').",
    'Seçilen iki faktör üzerinde, her noktada kaç hedefin karşılandığı. Yeşil: tüm hedefler; mavi: bazıları; kırmızı: hiçbiri.':
        'Für die zwei gewählten Faktoren: Wie viele Ziele an jedem Punkt erreicht werden. Grün: alle Ziele; blau: einige; rot: keines.',
    'Geniş bir yeşil bölge: süreç sapmalara karşı dayanıklıdır.':
        'Ein breiter grüner Bereich: Der Prozess ist robust gegenüber Streuungen.',
    'Süren hesaplamayı durdurur. Proje, hesaplama başlamadan önceki hâliyle kalır; yarım kalan sonuç kullanılmaz.':
        'Bricht die laufende Berechnung ab. Das Projekt bleibt, wie es vor Beginn der Berechnung war; ein halbfertiges Ergebnis wird nicht verwendet.',
    'Kısayol: Esc (hesaplama sürerken).':
        'Tastenkürzel: Esc (während einer Berechnung).',
    'Seçili yanıt hücrelerinin deneylerini yalnızca o yanıtın modelinden çıkarır (yanıta özel hariç tutma); hücre üstü çizili ve gri görünür, diğer yanıtların modelleri deneyi kullanmaya devam eder. Seçili hücrelerin hepsi zaten hariçse yeniden dahil eder. Tüm yanıtlar için: Dahil/Hariç sütunu.':
        'Nimmt die Versuche der ausgewählten Antwortzellen nur aus dem Modell dieser Antwort heraus (antwortspezifischer Ausschluss); die Zelle erscheint durchgestrichen und grau, die Modelle der anderen Antworten verwenden den Versuch weiter. Sind alle ausgewählten Zellen bereits ausgeschlossen, werden sie wieder einbezogen. Für alle Antworten: die Spalte Einbeziehen/Ausschließen.',
    'Yalnızca o yanıtta hatalı olduğu bilinen ölçümler için kullanın.':
        'Nur für Messwerte verwenden, die bei dieser Antwort bekanntermaßen fehlerhaft sind.',
    'Formül (türetilmiş yanıt)':
        'Formel (abgeleitete Antwort)',
    'Yanıt ölçülmez, diğer sütunlardan hesaplanır: sayılar, faktör ve yanıt adları, + - * / ve parantez. Boşluk içeren adı köşeli parantezle yazın: [Verim] / [Saflık] * 100. Çalışma tablosundaki sütun salt okunurdur ve bir ölçüm değişince kendiliğinden güncellenir. Formülü silerseniz sütun, son değerleriyle ölçülen bir yanıta döner.':
        'Die Antwort wird nicht gemessen, sondern aus anderen Spalten berechnet: Zahlen, Faktor- und Antwortnamen, + - * / und Klammern. Einen Namen mit Leerzeichen schreiben Sie in eckigen Klammern: [Ausbeute] / [Reinheit] * 100. Die Spalte in der Versuchstabelle ist schreibgeschützt und aktualisiert sich automatisch, wenn sich ein Messwert ändert. Löschen Sie die Formel, wird die Spalte mit ihren letzten Werten wieder zu einer gemessenen Antwort.',
    'Yalnızca nicel faktörler ve yanıtlar; nitel faktör ve döngü (yanıtın kendisine dayanması) kullanılamaz.':
        'Nur quantitative Faktoren und Antworten; qualitative Faktoren und Zyklen (eine Antwort, die von sich selbst abhängt) sind nicht verwendbar.',
    'Üst değer alt değerden büyük olmalı.':
        'Der obere Wert muss größer als der untere sein.',
    'Faktör adları benzersiz olmalı.':
        'Faktornamen müssen eindeutig sein.',
    'Bu tasarım türü yalnızca sürekli faktörlerle çalışır; kategorik faktör için tam/kesirli faktöriyel, Plackett-Burman veya D-optimal seçin.':
        'Dieser Plantyp funktioniert nur mit kontinuierlichen Faktoren; wählen Sie für einen qualitativen Faktor Voll-/Teilfaktoriell, Plackett-Burman oder D-optimal.',
    "Bu tasarım iki seviyelidir; 2'den fazla seviyeli nitel faktör için tam faktöriyel veya D-optimal seçin.":
        'Dieser Plan hat zwei Stufen; wählen Sie für einen qualitativen Faktor mit mehr als 2 Stufen Vollfaktoriell oder D-optimal.',
    'Tam faktöriyelde nitel faktör kendi seviye sayısıyla yer alır.':
        'Im Vollfaktoriellen geht ein qualitativer Faktor mit seiner eigenen Stufenzahl ein.',
    'Nitel faktörün en az 2 seviyesi olmalı (en çok 50).':
        'Ein qualitativer Faktor muss mindestens 2 Stufen haben (höchstens 50).',
    'Nitel faktörün seviyeleri birbirinden farklı olmalı.':
        'Die Stufen eines qualitativen Faktors müssen voneinander verschieden sein.',
    "Nitel faktörlerin seviye kombinasyonu çok fazla: bazı nitel faktörleri Optimizasyon'da 'Sabit' sütunuyla bir seviyeye sabitleyin.":
        "Die Zahl der Stufenkombinationen der qualitativen Faktoren ist zu groß: Legen Sie einige qualitative Faktoren in der Optimierung über die Spalte 'Konstant' auf eine Stufe fest.",
    'Nitel faktör yalnızca seviyelerinden birine sabitlenebilir.':
        'Ein qualitativer Faktor kann nur auf eine seiner Stufen festgelegt werden.',
    'Nitel faktörün değeri seviyelerinden biri değil.':
        'Der Wert eines qualitativen Faktors ist keine seiner Stufen.',
    'Deney sayısı model terim sayısından az olamaz; deney sayısını artırın veya daha basit bir model seçin.':
        'Die Versuchszahl darf nicht kleiner als die Zahl der Modellterme sein; erhöhen Sie die Versuchszahl oder wählen Sie ein einfacheres Modell.',
    'Merkezi kompozit tasarım en az 2 faktör gerektirir.':
        'Ein zentral zusammengesetzter Plan erfordert mindestens 2 Faktoren.',
    'Box-Behnken tasarımı en az 3 faktör gerektirir.':
        'Ein Box-Behnken-Plan erfordert mindestens 3 Faktoren.',
    "Kesirli faktöriyel bu faktör sayısı ve üreteç sayısı (p) ile oluşturulamıyor; p'yi küçültün.":
        'Ein Teilfaktorieller Plan lässt sich mit dieser Faktorzahl und Generatorzahl (p) nicht erzeugen; verkleinern Sie p.',
    'Plackett-Burman tasarımı bu faktör / deney sayısıyla oluşturulamıyor.':
        'Ein Plackett-Burman-Plan lässt sich mit dieser Faktor-/Versuchszahl nicht erzeugen.',
    'Kısıtlar tüm aday noktaları dışarıda bırakıyor.':
        'Die Nebenbedingungen schließen alle Kandidatenpunkte aus.',
    'Bu tasarımın bazı deneyleri kısıtların dışında kalıyor; klasik tasarımlar deneylerini kaydıramaz. Kısıtlı bölge için D-Optimal (veya I-Optimal) seçin.':
        'Einige Versuche dieses Plans liegen außerhalb der Nebenbedingungen; klassische Pläne können ihre Versuche nicht verschieben. Wählen Sie für den eingeschränkten Bereich D-Optimal (oder I-Optimal).',
    'Kısıtlar, optimizasyon sınırları içinde hiçbir faktör ayarına izin vermiyor; kısıtları veya alt/üst sınırları gevşetin.':
        'Die Nebenbedingungen lassen innerhalb der Optimierungsgrenzen keine Faktoreinstellung zu; lockern Sie die Nebenbedingungen oder die unteren/oberen Grenzen.',
    'Bir kısıt faktör aralıkları içinde hiçbir noktada sağlanamıyor; katsayıları veya sınırı düzeltin.':
        'Eine Nebenbedingung lässt sich innerhalb der Faktorbereiche an keinem Punkt erfüllen; korrigieren Sie die Koeffizienten oder die Grenze.',
    'Eşitlik kısıtı (=) desteklenmiyor: deney bölgesini hacimsiz bırakır ve üzerinde hiçbir model tahmin edilemez. Faktörü sabit tutun veya aralarında küçük bir fark olan bir ≤ ve bir ≥ kısıtı girin.':
        'Eine Gleichheitsbedingung (=) wird nicht unterstützt: Sie lässt den Versuchsraum ohne Volumen, und auf ihm lässt sich kein Modell schätzen. Halten Sie den Faktor konstant oder geben Sie eine ≤- und eine ≥-Nebenbedingung mit kleinem Abstand ein.',
    'Nitel faktör bir kısıtta kullanılamaz.':
        'Ein qualitativer Faktor kann in einer Nebenbedingung nicht verwendet werden.',
    'Kısıtta tanımlı olmayan bir faktör var.':
        'In der Nebenbedingung gibt es einen nicht definierten Faktor.',
    'Kısıtta en az bir faktörün katsayısı sıfırdan farklı olmalı.':
        'In der Nebenbedingung muss der Koeffizient mindestens eines Faktors von null verschieden sein.',
    'Çok fazla kısıt: en çok 20 kısıt girilebilir.':
        'Zu viele Nebenbedingungen: Es können höchstens 20 Nebenbedingungen eingegeben werden.',
    "Kısıtlı bölge, faktör aralıklarına göre bu model için çok küçük: aday noktalar her terimi tahmin edebiliyor, ancak tahmin çok kararsız olur (kodlu bilgi matrisinin koşul sayısı 1e5'i aşıyor). Faktörlerin alt/üst değerlerini kısıtlı bölgeye doğru daraltın veya daha basit bir model seçin.":
        'Der eingeschränkte Bereich ist im Verhältnis zu den Faktorbereichen für dieses Modell zu klein: Die Kandidatenpunkte können jeden Term schätzen, die Schätzung wäre aber sehr instabil (die Konditionszahl der kodierten Informationsmatrix übersteigt 1e5). Verengen Sie die unteren/oberen Werte der Faktoren zum eingeschränkten Bereich hin oder wählen Sie ein einfacheres Modell.',
    'Kısıtlı bölge bu modeli desteklemiyor: kısıtların bıraktığı alanda bazı model terimleri tahmin edilemez. Daha basit bir model seçin veya kısıtları gevşetin.':
        'Der eingeschränkte Bereich trägt dieses Modell nicht: In dem von den Nebenbedingungen belassenen Raum lassen sich einige Modellterme nicht schätzen. Wählen Sie ein einfacheres Modell oder lockern Sie die Nebenbedingungen.',
    'Bir ayar izin verilen en büyük değeri aşıyor (deney, merkez noktası, tekrar, aday nokta veya Monte Carlo örnek sayısı). Değeri küçültün veya daha az faktör / seviye kullanın.':
        'Eine Einstellung überschreitet den größten zulässigen Wert (Versuche, Zentralpunkte, Wiederholungen, Kandidatenpunkte oder Anzahl der Monte-Carlo-Stichproben). Verkleinern Sie den Wert oder verwenden Sie weniger Faktoren / Stufen.',
    'Bu tasarım çok fazla deney gerektiriyor; sihirbaz bu kadar büyük tasarımları önermez.':
        'Dieser Plan erfordert zu viele Versuche; der Assistent empfiehlt keine so großen Pläne.',
    'Bir ayarın türü yanlış (ör. sayı yerine metin).':
        'Der Typ einer Einstellung ist falsch (z. B. Text statt Zahl).',
    'PLS: yanıtla ilişkili X varyansı kalmadı; daha az bileşen veya MLR deneyin.':
        'PLS: Es ist keine mit der Antwort zusammenhängende X-Varianz mehr übrig; versuchen Sie weniger Komponenten oder MLR.',
    'Matris tekil: tasarım bu modeli tahmin etmeye yetmiyor. Daha basit bir model veya daha fazla deney seçin.':
        'Die Matrix ist singulär: Der Plan reicht nicht aus, um dieses Modell zu schätzen. Wählen Sie ein einfacheres Modell oder mehr Versuche.',
    'Bu yanıt için en az 2 ölçüm gerekli.':
        'Für diese Antwort sind mindestens 2 Messwerte nötig.',
    'Maksimize hedefi için alt sınır hedef değerden küçük olmalı.':
        'Beim Ziel Maximieren muss die untere Grenze kleiner als der Zielwert sein.',
    'Minimize hedefi için hedef değer üst sınırdan küçük olmalı.':
        'Beim Ziel Minimieren muss der Zielwert kleiner als die obere Grenze sein.',
    'Hedef türü için alt sınır üst sınırdan küçük olmalı.':
        'Beim Ziel Zielwert muss die untere Grenze kleiner als die obere sein.',
    'Hedef değer alt ve üst sınırın arasında olmalı.':
        'Der Zielwert muss zwischen der unteren und der oberen Grenze liegen.',
    'Ağırlık pozitif olmalı.':
        'Die Gewichtung muss positiv sein.',
    'Çalışma tablosunda kategorik faktör için tanımsız bir seviye var.':
        'In der Versuchstabelle gibt es für einen qualitativen Faktor eine nicht definierte Stufe.',
    'Üçgen dağılımda ayar noktası sınırların içinde olmalı.':
        'Bei der Dreieckverteilung muss der Einstellpunkt innerhalb der Grenzen liegen.',
    'PLS için model sabit terim ve en az bir başka terim içermeli.':
        'Für PLS muss das Modell den konstanten Term und mindestens einen weiteren Term enthalten.',
    'PLS için yanıtın ölçümleri değişken olmalı: bütün değerleri aynı olan (sabit) bir yanıt PLS ile uydurulamaz. Bu yanıt için MLR seçin veya ölçümleri kontrol edin.':
        'Für PLS muss die Antwort variieren: Eine Antwort, deren Werte alle gleich sind (konstant), kann nicht mit PLS angepasst werden. Wählen Sie für diese Antwort MLR oder prüfen Sie die Messwerte.',
    "Nitel faktör '{0}' Monte Carlo'da yalnızca 'Sabit' dağılım alabilir; seviyeler arasında sapma tanımlı değildir. Optimizasyon sayfasında bu faktörün dağılımını 'Sabit' yapın.":
        "Der qualitative Faktor '{0}' kann in Monte Carlo nur die Verteilung 'Konstant' haben; zwischen Stufen ist keine Streuung definiert. Setzen Sie die Verteilung dieses Faktors im Optimierungsfenster auf 'Konstant'.",
    'Bellek yetersiz: daha küçük bir hesaplama deneyin.':
        'Nicht genügend Speicher: Versuchen Sie eine kleinere Berechnung.',
    'Kek tarifi':
        'Kuchenrezept',
    'Gıda: şeker, fırın sıcaklığı ve süre; kabarma, nem ve tat.':
        'Lebensmittel: Zucker, Ofentemperatur und Zeit; Volumen, Feuchtigkeit und Geschmack.',
    'Kimyasal sentez':
        'Chemische Synthese',
    'Laboratuvar: sıcaklık, pH, katalizör ve süre; verim ve saflık.':
        'Labor: Temperatur, pH, Katalysator und Zeit; Ausbeute und Reinheit.',
    '3B baskı':
        '3D-Druck',
    'Üretim: nozul sıcaklığı, hız ve katman; dayanım ve ölçü hatası.':
        'Fertigung: Düsentemperatur, Geschwindigkeit und Schichthöhe; Festigkeit und Maßabweichung.',
    'Kahve demleme':
        'Kaffeezubereitung',
    'İçecek: öğütme, su sıcaklığı, süre ve oran; TDS ve acılık.':
        'Getränk: Mahlgrad, Wassertemperatur, Zeit und Verhältnis; TDS und Bitterkeit.',
    '<p>Kaydedilmiş bir {APP_NAME} projesini (.doeproj) açar.</p>':
        '<p>Öffnet ein gespeichertes {APP_NAME}-Projekt (.doeproj).</p>',
    '<p><b>{title}</b></p><p>{meaning}</p><p><b>İyi değer:</b> {good}</p>':
        '<p><b>{title}</b></p><p>{meaning}</p><p><b>Guter Wert:</b> {good}</p>',
    'Beklenmeyen bir hata oluştu ({0}).\n\nAyrıntı: {text}':
        'Es ist ein unerwarteter Fehler aufgetreten ({0}).\n\nEinzelheit: {text}',
    'içe aktarıldı ({0})':
        'importiert ({0})',
    'Frac Fac':
        'Frac Fac',
    'Sayısal hata: matris tekil veya kötü koşullu. Tasarım bu modeli tahmin etmeye yetmiyor olabilir.\n\nAyrıntı: {text}':
        'Numerischer Fehler: Die Matrix ist singulär oder schlecht konditioniert. Der Plan reicht möglicherweise nicht aus, um dieses Modell zu schätzen.\n\nEinzelheit: {text}',
    'Hesaplama yapılamadı.\n\nAyrıntı (motor): {text}':
        'Die Berechnung konnte nicht durchgeführt werden.\n\nEinzelheit (Engine): {text}',
    'Nitel ({n_levels} seviye)':
        'Qualitativ ({n_levels} Stufen)',
    '{explanation}\n\nAyrıntı (motor): {text}':
        '{explanation}\n\nEinzelheit (Engine): {text}',
    'Toplam deney':
        'Versuche insgesamt',
    'Tasarım deneyi':
        'Planversuche',
    'Güç (%)':
        'Teststärke (%)',
    'Tasarım türü (teknik kısaltma).':
        'Plantyp (technisches Kürzel).',
    'Tasarımın tahmin edeceği model.':
        'Das Modell, das der Plan schätzt.',
    'Merkez noktaları ve tekrarlar dahil deney sayısı.':
        'Versuchszahl einschließlich Zentralpunkten und Wiederholungen.',
    'Merkez noktaları hariç deney sayısı.':
        'Versuchszahl ohne Zentralpunkte.',
    'Artık serbestlik derecesi (deney sayısı - model terimi sayısı): en az 1, tercihen 5 veya fazlası.':
        'Residuen-Freiheitsgrade (Versuchszahl - Zahl der Modellterme): mindestens 1, besser 5 oder mehr.',
    'Ortalama tahmin varyansı (I-kriteri): küçük olması iyi.':
        'Mittlere Vorhersagevarianz (I-Kriterium): klein ist gut.',
    "Tasarım matrisinin koşul sayısı: 1'e yakın en iyisi, 10'un altı iyi.":
        'Konditionszahl der Planmatrix: nahe 1 ist am besten, unter 10 ist gut.',
    'Adımlar: tamamlanan adımlara tıklayarak geri dönebilirsiniz.':
        'Schritte: Mit einem Klick auf abgeschlossene Schritte können Sie zurückspringen.',
    '< Geri':
        '< Zurück',
    'İleri >':
        'Weiter >',
    'Bitir':
        'Fertigstellen',
    'Yardım':
        'Hilfe',
    "Bu projede ölçülmüş yanıtlar var: Bitir'e bastığınızda yeni tasarım çalışma tablosunun yerini alır ve ölçümler silinir (Düzen → Geri al ile geri alınabilir).":
        'Dieses Projekt enthält gemessene Antworten: Wenn Sie auf Fertigstellen klicken, ersetzt der neue Plan die Versuchstabelle und die Messwerte werden gelöscht (mit Bearbeiten → Rückgängig wiederherstellbar).',
    'Deney bölgesine kısıt koy':
        'Nebenbedingung für den Versuchsraum festlegen',
    '<p>Faktör kombinasyonlarına doğrusal kısıt koyar (ör. Sıcaklık + Süre ≤ 100). D-Optimal tasarım yalnızca kısıtlara uyan noktaları seçer; deneylerinden biri kısıt dışında kalan klasik tasarımlar kullanılamaz.</p>':
        '<p>Legt lineare Nebenbedingungen für Faktorkombinationen fest (z. B. Temperatur + Zeit ≤ 100). Der D-optimale Plan wählt nur Punkte, die die Nebenbedingungen erfüllen; klassische Pläne, bei denen einer der Versuche außerhalb der Nebenbedingungen läge, sind nicht verwendbar.</p>',
    'Sınırsız':
        'Unbegrenzt',
    "Bu sayıdan fazla deney gerektiren tasarımlar 'Kriter karşılanmadı' grubuna gider.":
        "Pläne, die mehr Versuche als diese Zahl erfordern, kommen in die Gruppe 'Kriterium nicht erfüllt'.",
    "Artık serbestlik derecesi bundan küçük olan tasarımlar 'Kriter karşılanmadı' grubuna gider.":
        "Pläne mit weniger Residuen-Freiheitsgraden als diese Zahl kommen in die Gruppe 'Kriterium nicht erfüllt'.",
    'Maks. deney:':
        'Max. Versuche:',
    'Min. SD:':
        'Min. FG:',
    'Min. güç:':
        'Min. Teststärke:',
    'Tüm faktörlerin orta değerinde tekrarlanan deneyler; tekrarlanabilirliği ve eğriliği ölçer (en az 3 önerilir).':
        'Wiederholte Versuche in der Mitte aller Faktoren; messen Reproduzierbarkeit und Krümmung (mindestens 3 empfohlen).',
    'Tüm tasarımın kaç kez tekrarlanacağı (1 = tekrar yok).':
        'Wie oft der gesamte Plan wiederholt wird (1 = keine Wiederholung).',
    'Amaca göre':
        'Nach Ziel',
    'Tasarımların hangi model için karşılaştırılacağı. Varsayılan: tarama ve sağlamlıkta doğrusal, karakterizasyonda etkileşimli, optimizasyonda kuadratik.':
        'Für welches Modell die Pläne verglichen werden. Voreinstellung: beim Screening und bei der Robustheit linear, bei der Charakterisierung mit Wechselwirkungen, bei der Optimierung quadratisch.',
    'Merkez noktası:':
        'Zentralpunkt:',
    'Tasarım tekrarı:':
        'Planwiederholung:',
    'Modeli düzenle:':
        'Modell bearbeiten:',
    'Tasarımlar hesaplanıyor...':
        'Die Pläne werden berechnet...',
    'Yeniden hesapla':
        'Neu berechnen',
    'Bir amaç seçin.':
        'Wählen Sie ein Ziel.',
    'Tasarımlar karşılaştırılıyor...':
        'Die Pläne werden verglichen...',
    'Tasarımlar karşılaştırılamadı':
        'Die Pläne konnten nicht verglichen werden',
    'Ne tür bir tasarım yapmak istiyorsunuz?':
        'Welche Art von Versuchsplan möchten Sie erstellen?',
    'Filtre':
        'Filter',
    "<p>Gücü (en küçük terim gücü) bu yüzdeden düşük olan tasarımlar 'Kriter karşılanmadı' grubuna gider.</p>":
        "<p>Pläne, deren Teststärke (die des schwächsten Terms) unter diesem Prozentsatz liegt, kommen in die Gruppe 'Kriterium nicht erfüllt'.</p>",
    'Tasarım seçenekleri':
        'Planoptionen',
    'Toplam deney:':
        'Versuche insgesamt:',
    'Model SD:':
        'Modell-FG:',
    'Artık SD:':
        'Residuen-FG:',
    'Uyum eksikliği SD:':
        'Anpassungsmangel-FG:',
    'Saf hata SD:':
        'Reiner-Fehler-FG:',
    'Bir amaç seçin: seçiminiz önerilen model ve tasarımları belirler.':
        'Wählen Sie ein Ziel: Ihre Wahl bestimmt das empfohlene Modell und die empfohlenen Pläne.',
    'Tasarımdaki deney':
        'Versuche im Plan',
    'Tasarım tekrarı':
        'Planwiederholung',
    'N = toplam deney':
        'N = Versuche insgesamt',
    'Faktör sayısı':
        'Anzahl Faktoren',
    'Yanıt sayısı':
        'Anzahl Antworten',
    'Serbestlik dereceleri':
        'Freiheitsgrade',
    'Saf hata':
        'Reiner Fehler',
    'Sihirbazda yaptığınız değişiklikler kaydedilmeden kapatılacak. Sihirbaz kapatılsın mı?':
        'Die Änderungen im Assistenten werden ohne Speichern geschlossen. Assistent schließen?',
    "En az bir yanıt tanımlayın ('Ekle...' satırına adını yazın veya Yeni...).":
        "Definieren Sie mindestens eine Antwort (Namen in die Zeile 'Hinzufügen...' schreiben oder Neu...).",
    'Uygulanamaz: ':
        'Nicht anwendbar: ',
    'Bir tasarım seçin.':
        'Wählen Sie einen Plan.',
    '  Kriter karşılanmadı: ':
        '  Kriterium nicht erfüllt: ',
    'Kriter karşılanmadı: ':
        'Kriterium nicht erfüllt: ',
    'Listeden bir tasarım seçin.':
        'Wählen Sie einen Plan aus der Liste.',
    'Tasarımlar hâlâ hesaplanıyor.':
        'Die Pläne werden noch berechnet.',
    'Kısıt nedeniyle uygulanamaz: ':
        'Wegen der Nebenbedingungen nicht anwendbar: ',
    '%{n:.2f}':
        '{n:.2f} %',
    'Model grafiği':
        'Modelldiagramm',
    'Henüz uydurulmuş bir model yok. Ölçümleri girdikten sonra modeli uydurun: kontur, yüzey ve Pareto grafiği burada görünür. Tabloyu değiştirmek modeli siler.':
        'Es gibt noch kein angepasstes Modell. Geben Sie die Messwerte ein und passen Sie dann das Modell an: Kontur-, Oberflächen- und Pareto-Diagramm erscheinen hier. Eine Änderung der Tabelle löscht das Modell.',
    '<p>Tüm yanıtlar için modeli uydurur (Analiz sayfasındaki düğmeyle aynı işlem).</p>':
        '<p>Passt das Modell für alle Antworten an (dieselbe Aktion wie die Schaltfläche auf der Analyse-Seite).</p>',
    '<p>Tahmin edilen yanıtın kontur grafiği (ilk iki sürekli faktör).</p>':
        '<p>Konturdiagramm der vorhergesagten Antwort (die ersten zwei stetigen Faktoren).</p>',
    '<p>Tahmin edilen yanıt yüzeyi (ilk iki sürekli faktör).</p>':
        '<p>Oberfläche der vorhergesagten Antwort (die ersten zwei stetigen Faktoren).</p>',
    '<p>Modeldeki terimlerin standartlaştırılmış etkileri.</p>':
        '<p>Standardisierte Effekte der Modellterme.</p>',
    'Yüzey':
        'Oberfläche',
    'İstatistikler, her yanıtın modelinde kullanılan (dahil edilen) deneylerin sayısal değerleri üzerinden hesaplanır; süzgeç ve arama burada uygulanmaz.':
        'Die Statistiken werden über die numerischen Werte der Läufe berechnet, die das Modell jeder Antwort verwendet (einbezogene Läufe); Filter und Suche gelten hier nicht.',
    '{} / {} deney · {} faktör · {} yanıt':
        '{} / {} Läufe · {} Faktoren · {} Antworten',
    '<p>Deneyleri standart sırada, düzenlenebilir tablo olarak gösterir.</p>':
        '<p>Zeigt die Läufe in Standardreihenfolge als bearbeitbare Tabelle.</p>',
    '<p>Aynı tablo; yanıt hücreleri o yanıtın en düşük-en yüksek aralığında renk basamağıyla boyanır.</p>':
        '<p>Dieselbe Tabelle; Antwortzellen werden in einer Stufe des Bereichs von Minimum bis Maximum dieser Antwort eingefärbt.</p>',
    '<p>Her yanıt için n, eksik, ortalama, standart sapma, en küçük, ortanca ve en büyük değer.</p>':
        '<p>Für jede Antwort: n, fehlend, Mittelwert, Standardabweichung, Minimum, Median und Maximum.</p>',
    '<p>Aynı tablo; deneyler yapılacakları (Çalışma Sırası) sırayla dizilir.</p>':
        '<p>Dieselbe Tabelle; die Läufe stehen in der Reihenfolge, in der sie durchgeführt werden (Laufreihenfolge).</p>',
    'Tamamlandı':
        'Abgeschlossen',
    'Eksik':
        'Unvollständig',
    'Bekliyor':
        'Ausstehend',
    'Tüm yanıtlar girilmiş':
        'Alle Antworten eingetragen',
    'Bazı yanıtlar girilmemiş':
        'Einige Antworten fehlen',
    'Henüz ölçüm girilmemiş':
        'Noch keine Messung eingetragen',
    'n':
        'n',
    'Ortalama':
        'Mittelwert',
    'Std. sapma':
        'Std.-Abw.',
    'En küçük':
        'Minimum',
    'Ortanca':
        'Median',
    'En büyük':
        'Maximum',
    'Veri Tablosu':
        'Datentabelle',
    'Isı Haritası':
        'Heatmap',
    'İstatistik':
        'Statistik',
    '<p>Her yanıtın hücreleri, o yanıtın en düşük ve en yüksek değeri arasında beş eşit basamağa bölünür.</p>':
        '<p>Die Zellen jeder Antwort werden zwischen dem niedrigsten und dem höchsten Wert dieser Antwort in fünf gleiche Stufen geteilt.</p>',
    'Düşük':
        'Niedrig',
    'Yüksek':
        'Hoch',
    '(her yanıtın kendi en düşük-en yüksek aralığı)':
        '(Bereich von Minimum bis Maximum der jeweiligen Antwort)',
    'Deney İlerlemesi':
        'Lauffortschritt',
    '<p>Tüm yanıtları girilmiş deneylerin toplam deneye oranı.</p>':
        '<p>Anteil der Läufe, deren Antworten alle eingetragen sind.</p>',
    'Ara: deney, faktör, değer...':
        'Suchen: Lauf, Faktor, Wert...',
    '<p>Görünen hücrelerde, deney türünde ve durumda arar (büyük/küçük harf fark etmez).</p>':
        '<p>Durchsucht die angezeigten Zellen, den Lauftyp und den Status (Groß-/Kleinschreibung egal).</p>',
    '<p>Deneyleri türüne, durumuna ve Dahil/Hariç değerine göre süzer.</p>':
        '<p>Filtert die Läufe nach Typ, Status und Einbeziehen/Ausschließen.</p>',
    'Sütunlar':
        'Spalten',
    '<p>Sütunları gösterir veya gizler; kodlanmış faktör değerlerini ekler.</p>':
        '<p>Blendet Spalten ein oder aus; fügt die kodierten Faktorwerte hinzu.</p>',
    'Grafik paneli':
        'Diagrammbereich',
    '<p>Tablonun yanındaki model grafiği panelini açar veya kapatır. Dar pencerelerde panel kendiliğinden gizlenir.</p>':
        '<p>Öffnet oder schließt den Modelldiagramm-Bereich neben der Tabelle. In einem schmalen Fenster blendet er sich selbst aus.</p>',
    'Kodlanmış değerler':
        'Kodierte Werte',
    'Her faktörün yanına -1...+1 kodlu değerini salt okunur sütun olarak ekler.':
        'Fügt neben jedem Faktor seinen kodierten Wert (-1...+1) als schreibgeschützte Spalte hinzu.',
    'Kodlanmış değer (-1 ile +1 arası), salt okunur.':
        'Kodierter Wert (zwischen -1 und +1), schreibgeschützt.',
    'Tamamlanan':
        'Abgeschlossen',
    'Bekleyen':
        'Ausstehend',
    'Kodlanmış değer sütunları salt okunurdur. Yapıştırmak için Deney Adı, Dahil/Hariç, bir faktör veya bir yanıt sütununda bir hücre seçin.':
        'Spalten mit kodierten Werten sind schreibgeschützt. Wählen Sie zum Einfügen eine Zelle in Laufname, Einbeziehen/Ausschließen, einer Faktor- oder einer Antwortspalte.',
    '{done} / {total} (%{pct})':
        '{done} / {total} ({pct} %)',
    'Durum: {0}':
        'Status: {0}',
    'Yalnızca {0}':
        'Nur {0}',
    'Süzgeçleri temizle':
        'Filter löschen',
    '{0} (kod)':
        '{0} (kodiert)',
    '{0}: kodlanmış değer (-1 ile +1 arası), salt okunur.':
        '{0}: kodierter Wert (zwischen -1 und +1), schreibgeschützt.',
    '3B':
        '3D',
    'Amaç ve sınırlar tamam.':
        'Ziel und Grenzen sind gesetzt.',
    'Amaç veya sınırlar eksik: optimizasyona girmez.':
        'Ziel oder Grenzen fehlen: nicht Teil der Optimierung.',
    'Amaç yok: eğri çizilmez.':
        'Kein Ziel: keine Kurve.',
    'Boş: ölçülen yanıt. Dolu: hesaplanan sütun (ör. [A] / [B]).':
        'Leer: gemessene Zielgröße. Gefüllt: berechnete Spalte (z. B. [A] / [B]).',
    'Bu faktörü siler (Düzen → Geri al ile geri gelir).':
        'Löscht diesen Faktor (Bearbeiten → Rückgängig stellt ihn wieder her).',
    'Bu faktörün bir kopyasını ekler.':
        'Fügt eine Kopie dieses Faktors hinzu.',
    'Bu yanıtı siler (Düzen → Geri al ile geri gelir).':
        'Löscht diese Zielgröße (Bearbeiten → Rückgängig stellt sie wieder her).',
    'Bu yanıtın bir kopyasını ekler (amaç ve sınırlarıyla).':
        'Fügt eine Kopie dieser Zielgröße hinzu (mit Ziel und Grenzen).',
    'Eğri için bir amaç seçip Min, Hedef ve Maks yazın.':
        'Wählen Sie ein Ziel und tragen Sie Min, Ziel und Max ein, um die Kurve zu zeichnen.',
    'Görünüm':
        'Ansicht',
    'Henüz tasarım yok: önce bir tasarım oluşturun.':
        'Noch kein Versuchsplan: erzeugen Sie zuerst einen.',
    'Her öğe bir kart: alanlar, aralık şeridi ve grafik.':
        'Eine Karte pro Eintrag: Felder, Bereichsleiste und Diagramm.',
    'Kart Görünümü':
        'Kartenansicht',
    'Kritik yanıt sınırların dışına çıkarsa optimum kabul edilmez.':
        'Verlässt eine kritische Zielgröße ihre Grenzen, gilt das Optimum nicht.',
    'Listenin sonuna yeni bir faktör ekler.':
        'Fügt am Ende der Liste einen neuen Faktor hinzu.',
    'Listenin sonuna yeni bir yanıt ekler.':
        'Fügt am Ende der Liste eine neue Zielgröße hinzu.',
    "Merkez, Min ile Maks'ın ortasıdır (kodlanmış 0).":
        'Das Zentrum liegt in der Mitte zwischen Min und Max (kodiert 0).',
    'Nicel: sayısal aralık. Nitel: adlandırılmış seviyeler.':
        'Quantitativ: ein Zahlenbereich. Qualitativ: benannte Stufen.',
    'Noktaların 3B görünümü veya iki eksenli düzlemi.':
        'Die Punkte in 3D oder in einer Ebene mit zwei Achsen.',
    'Optimizasyonda yanıtla ne yapılacağı.':
        'Was die Optimierung mit der Zielgröße macht.',
    'Seviyeler':
        'Stufen',
    'Seviyeleri virgülle ayırarak yazın (ör. A, B, C).':
        'Stufen durch Kommas trennen (z. B. A, B, C).',
    'Tablo Görünümü':
        'Tabellenansicht',
    'Tablo tarzı düzenleme (Excel gibi).':
        'Bearbeitung im Tabellenstil.',
    'Tasarım uzayı':
        'Versuchsraum',
    'X ekseni':
        'X-Achse',
    'Y ekseni':
        'Y-Achse',
    'Z ekseni':
        'Z-Achse',
    'Yeni faktör':
        'Neuer Faktor',
    'Yeni yanıt':
        'Neue Zielgröße',
    'Çoğalt':
        'Duplizieren',
    'α (eksen)':
        'α (axial)',
    'Tasarla. Analiz et. Optimize et.':
        'Entwerfen. Analysieren. Optimieren.',
    # --- "Canlı" start page and header band (2.8) ---
    '{APP_NAME} ile deney tasarlayın':
        'Versuche mit {APP_NAME} planen',
    'Faktörlerinizi tanımlayın, deney planını kurun, ölçümleri girin ve modelin gösterdiği en iyi ayarlara ulaşın.':
        'Definieren Sie Ihre Faktoren, erstellen Sie den Versuchsplan, geben Sie die Messwerte ein und erreichen Sie die besten Einstellungen, die das Modell zeigt.',
    'Deney Şablonları':
        'Versuchsvorlagen',
    'Analiz ve Sonuçlar':
        'Analyse und Ergebnisse',
    'Tahmin edilen yanıtın kontur haritası.':
        'Konturkarte der vorhergesagten Zielgröße.',
    'Tahmin edilen yanıtın üç boyutlu yüzeyi.':
        'Dreidimensionale Fläche der vorhergesagten Zielgröße.',
    'Etkilerin büyüklük sırası ve anlamlılık sınırı.':
        'Die Effekte nach Größe, mit der Signifikanzgrenze.',
    'Bulunan en iyi ayar ve istenebilirlik değerleri.':
        'Die gefundene beste Einstellung und ihre Wünschbarkeitswerte.',
    'Faktörler ve Yanıtlar':
        'Faktoren und Zielgrößen',
    'Sembol':
        'Symbol',
    'Seviye / Aralık':
        'Stufen / Bereich',
    'Henüz faktör ve yanıt yok. Bir şablona tıklayın: sihirbaz sizi tanımlama adımından geçirir.':
        'Noch keine Faktoren und Zielgrößen. Klicken Sie auf eine Vorlage: Der Assistent führt Sie durch die Definition.',
    '{} düzey':
        '{} Stufen',
    'dd.MM.yyyy HH:mm':
        'dd.MM.yyyy HH:mm',
    'Bu proje için işlemler':
        'Aktionen für dieses Projekt',
    'Listeden kaldır':
        'Aus der Liste entfernen',
    'En iyi ayar bulundu':
        'Beste Einstellung gefunden',
    'Model uyarıları':
        'Modellwarnungen',
    'Uydurulan modellerle ilgili uyarıları gösterir (Analiz menüsü).':
        'Zeigt die Warnungen zu den angepassten Modellen (Menü Analyse).',
    'Model uyarısı yok.':
        'Keine Modellwarnungen.',
    '<h2>{0} {1}</h2><p><i>{2}</i></p><p>Deney tasarımı (DoE) için masaüstü uygulaması. Akademisyenler ve öğrenciler için ücretsiz ve açık kaynaklıdır.</p><p><b>Neler yapar?</b></p><ul><li><b>Tasarım:</b> tam ve kesirli faktöriyel, Plackett-Burman, merkezi kompozit (CCD), Box-Behnken, D- ve I-optimal; nitel faktörler ve doğrusal kısıtlar.</li><li><b>Analiz:</b> MLR / PLS ile model uydurma, çapraz doğrulama (R2, Q2), ANOVA, katsayılar ve tanı grafikleri.</li><li><b>Optimizasyon:</b> istenebilirlik tabanlı en iyi ayar, sweet spot ve Monte Carlo ile hata olasılığı.</li><li><b>Rapor:</b> HTML ve PDF; tablolar Excel / CSV olarak içe ve dışa aktarılır.</li></ul><p><b>Geliştiren:</b> {3}</p><table>{4}</table><p><b>Kaynak kodu:</b> {5}<br><b>Lisans:</b> {6} — Copyright (c) {7} {3}</p><p><b>Atıf:</b> {8}</p><p><b>Yöntem:</b> hesaplamaların tamamı, yayımlanmış DoE literatüründen yazılmış açık kaynaklı <code>doe</code> motoruyla yapılır; komut satırı aracı (<code>python -m doe</code>) aynı sonuçları üretir.</p><p><b>Bileşenler:</b> {9}</p>':
        '<h2>{0} {1}</h2><p><i>{2}</i></p><p>Desktop-Anwendung für die statistische Versuchsplanung (DoE). Kostenlos und quelloffen, für Hochschulangehörige und Studierende.</p><p><b>Was kann die Anwendung?</b></p><ul><li><b>Versuchsplan:</b> voll- und teilfaktorielle Pläne, Plackett-Burman, zentral zusammengesetzte Pläne (CCD), Box-Behnken, D- und I-optimale Pläne; qualitative Faktoren und lineare Nebenbedingungen.</li><li><b>Analyse:</b> Modellanpassung mit MLR / PLS, Kreuzvalidierung (R2, Q2), ANOVA, Koeffizienten und Diagnosediagramme.</li><li><b>Optimierung:</b> beste Einstellung anhand der Wünschbarkeit, Sweet Spot und Fehlerwahrscheinlichkeit per Monte-Carlo-Simulation.</li><li><b>Bericht:</b> HTML und PDF; Tabellen lassen sich als Excel / CSV importieren und exportieren.</li></ul><p><b>Entwickelt von:</b> {3}</p><table>{4}</table><p><b>Quellcode:</b> {5}<br><b>Lizenz:</b> {6} — Copyright (c) {7} {3}</p><p><b>Zitierweise:</b> {8}</p><p><b>Methode:</b> Alle Berechnungen übernimmt die quelloffene Engine <code>doe</code>, die nach der veröffentlichten DoE-Literatur geschrieben wurde; das Kommandozeilenwerkzeug (<code>python -m doe</code>) liefert dieselben Ergebnisse.</p><p><b>Komponenten:</b> {9}</p>',
    '<p>Başlangıç ekranı projenizin giriş sayfasıdır. Karşılama bandının altındaki <b>Hızlı Başlangıç</b> panelinde <b>Yeni tasarım (sihirbaz)</b> amaç, yanıtlar, faktörler ve tasarım seçimini adım adım sorar, sonunda çalışma tablosu açılır. <b>Proje aç</b> kayıtlı bir projeyi, <b>Örnek proje</b> hazır bir kimyasal reaksiyon örneğini yükler. Yanındaki <b>Son kullanılan projeler</b> listesinde bir proje çift tıklanarak açılır.</p><p><b>Deney Şablonları</b> panelindeki üç kart (Tam Faktöriyel, Box-Behnken, Merkezi Bileşik) tasarımı hemen oluşturur; faktör ve yanıt yoksa sihirbaz açılır. Yanındaki <b>Faktörler ve Yanıtlar</b> tablosu açık projenin faktörlerini ve yanıtlarını listeler.</p><p>Projede çalışma tablosu olduğunda <b>Analiz ve Sonuçlar</b> bölümü görünür: model uydurulduktan sonra kontur, yüzey ve Pareto grafikleri ile optimizasyon özeti yan yana çizilir, altlarında çalışma tablosunun ilk satırları yer alır. Sayfanın sonunda yapay verili örnek projeler ve <b>Nasıl çalışır?</b> adımları bulunur.</p><p>Soldaki proje ağacından Faktörler, Yanıtlar, Çalışma tablosu, Analiz, Optimizasyon ve Notlar sayfalarına ulaşılır. Geliştirici, lisans ve sürüm bilgileri menü çubuğundaki <b>Hakkında</b> düğmesindedir. Ctrl+Z son değişikliği geri alır.</p>':
        '<p>Der Startbildschirm ist die Einstiegsseite Ihres Projekts. Im Bereich <b>Schnellstart</b> unter dem Begrüßungsband fragt <b>Neuer Versuchsplan (Assistent)</b> Ziel, Antworten, Faktoren und Planwahl Schritt für Schritt ab; am Ende öffnet sich die Versuchstabelle. <b>Projekt öffnen</b> lädt ein gespeichertes Projekt, <b>Beispielprojekt</b> ein fertiges Beispiel einer chemischen Reaktion. In der Liste <b>Zuletzt verwendete Projekte</b> daneben öffnet ein Doppelklick ein Projekt.</p><p>Die drei Karten im Bereich <b>Versuchsvorlagen</b> (Vollfaktoriell, Box-Behnken, Zentral zusammengesetzt) erzeugen den Versuchsplan sofort; gibt es noch keine Faktoren und Antworten, öffnet sich der Assistent. Die Tabelle <b>Faktoren und Zielgrößen</b> daneben führt die Faktoren und Antworten des geöffneten Projekts auf.</p><p>Sobald das Projekt eine Versuchstabelle hat, erscheint der Bereich <b>Analyse und Ergebnisse</b>: Nach dem Anpassen eines Modells werden Kontur-, Oberflächen- und Pareto-Diagramm sowie die Optimierungsübersicht nebeneinander gezeichnet, darunter stehen die ersten Zeilen der Versuchstabelle. Am Ende der Seite finden Sie die Beispielprojekte mit synthetischen Daten und die Schritte unter <b>Wie funktioniert es?</b>.</p><p>Über den Projektbaum links erreichen Sie die Seiten Faktoren, Antworten, Versuchstabelle, Analyse, Optimierung und Notizen. Angaben zu Entwickler, Lizenz und Version stehen unter <b>Info</b> in der Menüleiste. Strg+Z macht die letzte Änderung rückgängig.</p>',
    'Projeler':
        'Projekte',
    "\n<h2>Hızlı başlangıç</h2>\n<ol>\n<li><b>Örnek proje</b>: başlangıç ekranındaki <i>Örnek proje</i> kutusu 3 faktörlü kimyasal reaksiyon örneğini\nyükler; tasarım ve (simüle) ölçümler hazırdır. Doğrudan <b>Analiz</b> ve <b>Optimizasyon</b> sayfalarına\ngeçebilirsiniz.</li>\n<li><b>Yeni tasarım (sihirbaz)</b>: 5 adım. <b>Amaç</b> (tarama, karakterizasyon, optimizasyon, sağlamlık),\n<b>Yanıtlar</b> (ad, birim, hedef), <b>Faktörler</b> (ad, birim, nicel/nitel, ayarlar ör. 40 – 60),\n<b>Tasarım seç</b> (önerilen tasarım seçili gelir; deney sayısı, SD, I-optimallik ve koşul sayısı\nkarşılaştırılır) ve <b>Özet</b>. <b>Bitir</b> çalışma tablosunu oluşturur.</li>\n<li><b>Çalışma Tablosu</b>: deneyleri <i>Çalışma Sırası</i>na göre yapın ve ölçümleri yeşil başlıklı yanıt\nsütunlarına girin. Bir deneyi <i>Dahil/Hariç</i> sütunundan <b>Hariç</b> yaparsanız modele katılmaz.\nExcel'den kopyala-yapıştır (Ctrl+V), .xlsx/.csv içe ve dışa aktarma desteklenir.</li>\n<li><b>Analiz</b>: <b>Modeli uydur</b>. R2 (uyum), Q2 (tahmin gücü), model geçerliliği ve tekrarlanabilirlik\nçubukları; katsayı grafiği, gözlenen-tahmin ve artık grafikleri ile ANOVA tablosu gösterilir.</li>\n<li><b>Optimizasyon</b>: her yanıt için hedef (maksimize / minimize / hedef değer) ve sınırları girin,\n<b>Optimize et</b>'e basın. En iyi ayarlar, tahminler, istenebilirlik ve hata olasılığı ile\nseçtiğiniz iki faktör için kontur grafiği gösterilir.</li>\n</ol>\n<p>Projeyi <i>Dosya &rarr; Kaydet</i> ile <b>.doeproj</b> uzantılı bir dosya olarak saklayın;\n<i>Rapor &rarr; Rapor oluştur</i> (Ctrl+R) sonuçları HTML veya PDF rapor olarak kaydeder.</p>\n<p>Proje sayfalarının altındaki <b>Sonraki adım</b> satırı sırada ne olduğunu söyler. Bir değerin üzerine gelince\nne anlama geldiği görünür; üst banttaki <b>?</b> düğmesi veya F1 açık sayfanın yardımını açar. Ctrl+Z son\ndeğişikliği geri alır.</p>\n":
        '\n<h2>Schnellstart</h2>\n<ol>\n<li><b>Beispielprojekt</b>: Das Feld <i>Beispielprojekt</i> auf dem Startbildschirm lädt das Beispiel einer\nchemischen Reaktion mit 3 Faktoren; Versuchsplan und (simulierte) Messwerte sind bereits vorhanden. Sie können\ndirekt zu den Seiten <b>Analyse</b> und <b>Optimierung</b> wechseln.</li>\n<li><b>Neuer Versuchsplan (Assistent)</b>: 5 Schritte. <b>Ziel</b> (Screening, Charakterisierung, Optimierung,\nRobustheit), <b>Antworten</b> (Name, Einheit, Ziel), <b>Faktoren</b> (Name, Einheit, quantitativ/qualitativ,\nEinstellungen z. B. 40 – 60), <b>Plan wählen</b> (der empfohlene Plan ist vorausgewählt; Versuchsanzahl, FG,\nI-Optimalität und Konditionszahl werden verglichen) und <b>Zusammenfassung</b>. <b>Fertigstellen</b> erzeugt die Versuchstabelle.</li>\n<li><b>Versuchstabelle</b>: Führen Sie die Versuche in der Reihenfolge der <i>Versuchsfolge</i> durch und tragen Sie die\nMesswerte in die Antwortspalten mit grünem Kopf ein. Ein Versuch, den Sie in der Spalte <i>Einbeziehen/Ausschließen</i>\nauf <b>Ausschließen</b> setzen, geht nicht in das Modell ein. Kopieren und Einfügen aus Excel (Strg+V) sowie Import und Export von .xlsx/.csv werden unterstützt.</li>\n<li><b>Analyse</b>: <b>Modell anpassen</b>. Angezeigt werden die Balken für R2 (Anpassung), Q2 (Vorhersagekraft),\nModellgültigkeit und Reproduzierbarkeit sowie Koeffizientendiagramm, Diagramme für beobachtet-vorhergesagt und Residuen und die ANOVA-Tabelle.</li>\n<li><b>Optimierung</b>: Geben Sie für jede Antwort das Ziel (maximieren / minimieren / Zielwert) und die Grenzen ein\nund klicken Sie auf <b>Optimieren</b>. Angezeigt werden die besten Einstellungen, Vorhersagen, Wünschbarkeit und\nFehlerwahrscheinlichkeit sowie ein Konturdiagramm für zwei Faktoren Ihrer Wahl.</li>\n</ol>\n<p>Speichern Sie das Projekt mit <i>Datei &rarr; Speichern</i> als Datei mit der Endung <b>.doeproj</b>;\n<i>Bericht &rarr; Bericht erstellen</i> (Strg+R) speichert die Ergebnisse als HTML- oder PDF-Bericht.</p>\n<p>Die Zeile <b>Nächster Schritt</b> am unteren Rand der Projektfenster nennt, was als Nächstes ansteht. Wenn Sie mit der\nMaus über einen Wert fahren, wird seine Bedeutung angezeigt; die Schaltfläche <b>?</b> im oberen Band oder F1 öffnet die\nHilfe des geöffneten Fensters. Strg+Z macht die letzte Änderung rückgängig.</p>\n',
    "<p>Her yanıt için bir <b>amaç</b> seçin (maksimize / minimize / hedef). Seçince ölçülen değerlerden önerilen sınırlar yazılır; isterseniz değiştirin. Ardından <b>Optimize et</b>'e basın.</p><p><b>Toplam istenebilirlik</b> 0'a yakınsa tüm hedefler karşılanıyor demektir. <b>Hata olasılığı</b>, faktörler biraz saparsa sonucun sınır dışına çıkma olasılığıdır.</p><p><b>Sweet spot</b> sekmesi, seçtiğiniz iki faktör üzerinde tüm hedeflerin karşılandığı bölgeyi yeşil gösterir. Araç çubuğundaki <b>Rapor</b> düğmesi (Ctrl+R) sonuçları HTML veya PDF olarak kaydeder.</p>":
        '<p>Wählen Sie für jede Antwort ein <b>Ziel</b> (maximieren / minimieren / Zielwert). Mit der Wahl werden aus den Messwerten vorgeschlagene Grenzen eingetragen; ändern Sie sie bei Bedarf. Klicken Sie dann auf <b>Optimieren</b>.</p><p>Liegt die <b>Gesamtwünschbarkeit</b> nahe 0, werden alle Ziele erreicht. Die <b>Fehlerwahrscheinlichkeit</b> ist die Wahrscheinlichkeit, dass das Ergebnis außerhalb der Grenzen liegt, wenn die Faktoren etwas streuen.</p><p>Der Reiter <b>Sweet Spot</b> zeigt für zwei Faktoren Ihrer Wahl den Bereich, in dem alle Ziele erreicht werden, grün. Die Schaltfläche <b>Bericht</b> in der Symbolleiste (Strg+R) speichert die Ergebnisse als HTML oder PDF.</p>',
    '<p><b>Üçüncü taraf lisansları:</b> Qt (LGPL) ve diğer bileşenlerin lisans metinleri kurulum klasöründeki <code>{0}</code> dosyasındadır.</p>':
        '<p><b>Lizenzen von Drittanbietern:</b> Die Lizenztexte von Qt (LGPL) und den übrigen Komponenten stehen in <code>{0}</code> im Installationsordner.</p>',
    'Otomatik':
        'Automatisch',
    'D-Optimal tasarımın deney sayısı (merkez noktaları hariç). Otomatik: model terimi sayısı + 3. Model terimi sayısından az olamaz; eşitse tasarım doymuştur.':
        'Versuchszahl des D-optimalen Plans (ohne Zentralpunkte). Automatisch: Zahl der Modellterme + 3. Sie darf nicht kleiner als die Zahl der Modellterme sein; ist sie gleich, ist der Plan gesättigt.',
    "Plackett-Burman tasarımının deney sayısı (4'ün katı). En küçük: faktör sayısından fazla deneyi olan en küçük boyut; büyük boyut artık serbestlik derecesi bırakır.":
        'Versuchszahl des Plackett-Burman-Plans (ein Vielfaches von 4). Kleinste: die kleinste Größe mit mehr Versuchen als Faktoren; eine größere Größe lässt Residuen-Freiheitsgrade übrig.',
    '{n} deney':
        '{n} Versuche',
    'D-Optimal deney:':
        'D-optimal Versuche:',
    'Plackett-Burman deney:':
        'Plackett-Burman Versuche:',
    'Yanıt formüllerini düzeltin (Yanıtlar adımı):':
        'Korrigieren Sie die Antwortformeln (Schritt Antworten):',
    'Doymuş tasarım: ':
        'Gesättigter Plan: ',
    'Bu tasarım yine de oluşturulsun mu?':
        'Diesen Plan trotzdem erstellen?',
    'deney sayısı model terim sayısından az':
        'weniger Versuche als Modellterme',
    'deney sayısı bu kadar faktör için çok küçük':
        'zu wenige Versuche für so viele Faktoren',
    'Model, kayıtlı veri ve ayarlarla yeniden uyduruldu.':
        'Modell aus den gespeicherten Daten und Einstellungen neu angepasst.',
    'Model ve optimum, kayıtlı veri ve ayarlarla yeniden hesaplandı.':
        'Modell und Optimum aus den gespeicherten Daten und Einstellungen neu berechnet.',
    'Model uyarıları var: Analiz sayfasında veya uyarı simgesinde okuyun.':
        'Es gibt Modellwarnungen: Lesen Sie sie auf der Seite Analyse oder über das Warnsymbol.',
    "Kayıtlı model yeniden uydurulamadı; Analiz sayfasında 'Modeli uydur' ile deneyin.":
        "Das gespeicherte Modell konnte nicht neu angepasst werden; versuchen Sie 'Modell anpassen' auf der Seite Analyse.",
    "{name} (Maksimize): 'Alt sınır' ve 'Hedef' girin; alt sınır hedeften küçük olmalı.":
        "{name} (Maximieren): Geben Sie 'Untere Grenze' und 'Zielwert' ein; die untere Grenze muss kleiner als der Zielwert sein.",
    "{name} (Minimize): 'Hedef' ve 'Üst sınır' girin; hedef üst sınırdan küçük olmalı.":
        "{name} (Minimieren): Geben Sie 'Zielwert' und 'Obere Grenze' ein; der Zielwert muss kleiner als die obere Grenze sein.",
    "{name} (Hedef): 'Alt sınır' ve 'Üst sınır' girin; alt sınır < hedef < üst sınır olmalı.":
        "{name} (Zielwert): Geben Sie 'Untere Grenze' und 'Obere Grenze' ein; untere Grenze < Zielwert < obere Grenze.",
    "Sınırları bu sayfadaki 'Yanıt hedefleri' tablosuna veya Yanıtlar sayfasına girin.":
        "Geben Sie die Grenzen in der Tabelle 'Antwortziele' auf dieser Seite oder auf der Seite Antworten ein.",
}
