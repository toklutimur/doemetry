# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Fırat Tekmanlı
"""Turkish user-facing texts: labels, design explanations, help, error messages."""

from __future__ import annotations

import re


from doe_gui import APP_NAME
from doe_gui.i18n import tr

# document windows of the main window, in the order of mainwindow.PAGE_CLASSES
SECTIONS = [tr("Başlangıç"), tr("Faktörler"), tr("Yanıtlar"), tr("Çalışma Tablosu"), tr("Analiz"), tr("Optimizasyon"), tr("Notlar")]
# Görünüm > Tema: the app's colour theme (an app setting, not project data; keys: theme.CHOICES)
THEME_MENU = tr("&Tema")
THEME_CHOICE_LABELS = {"system": tr("Sistem"), "light": tr("Açık"), "dark": tr("Koyu"),
                      "studio": tr("Stüdyo"), "vivid": tr("Canlı")}
THEME_CHOICE_TIPS = {"system": tr("Windows'un uygulama modunu (açık / koyu) izler; uygulama açılırken okunur."),
                     "light": tr("Açık renk tema: açık zemin, koyu yazı."),
                     "dark": tr("Koyu renk tema: koyu zemin, açık yazı."),
                     "studio": tr("Stüdyo teması: sıcak antrasit zemin, fildişi yazı, bronz vurgu."),
                     "vivid": tr("Canlı tema: lavanta zemin, beyaz kartlar, mor başlık bandı ve canlı vurgular (varsayılan).")}
# shell (dashboard redesign): menus, command search, shortcuts dialog, status segments
MENU_TITLES = {"file": tr("&Dosya"), "edit": tr("Dü&zen"), "design": tr("&Tasarım"), "analysis": tr("&Analiz"),
               "optimize": tr("&Optimizasyon"), "report": tr("&Rapor"), "view": tr("&Görünüm"), "help": tr("&Yardım")}
SEARCH_PLACEHOLDER = tr("Komut ara (Ctrl+Q)")
SEARCH_TIP = tr("Menü komutlarını ara: yazın, listeden seçin, komut çalışsın (Ctrl+Q).")
SEARCH_NONE = tr("Bu komut şu an kullanılamıyor.")
SHORTCUTS_ACTION = tr("&Kısayollar")
CLOSE_LABEL = tr("Kapat")
SHORTCUTS_TITLE = tr("Klavye kısayolları")
SHORTCUTS_HEADERS = (tr("Komut"), tr("Kısayol"))
SHORTCUTS_NOTE = tr("Kısayolu olan menü komutları listelenir; Ctrl+Q komut aramasını açar.")
STATUS_EMPTY = "-"
STATUS_DESIGN = tr("Tasarım: {}")
STATUS_RUNS = tr("Deney: {}")
STATUS_FIT = tr("{}: R2 {} · R2 düz. {}")
STATUS_FIT_NONE = tr("Model: -")
STATUS_SAVED = tr("Kaydedildi")
STATUS_UNSAVED = tr("● Kaydedilmemiş değişiklik")
STATUS_NOT_SAVED_YET = tr("Henüz kaydedilmedi")
STATUS_CANCELLED = tr("Hesaplama iptal edildi; proje değişmedi.")
STATUS_STOPPING = tr("İptal edilen hesaplama durduruluyor; birkaç saniye sonra yeniden deneyin.")
CANDIDATES_WAITING = (tr("İptal edilen hesaplama durduruluyor; durunca tasarım karşılaştırması kendiliğinden "
                      "başlayacak."))
CANDIDATES_CANCELLED = (tr("Tasarım karşılaştırması iptal edildi. Listeyi hesaplamak için 'Yeniden hesapla' düğmesine basın."))
GENERATE_CANCELLED = tr("Tasarım oluşturma iptal edildi; proje değişmedi.")
# kontur / sweet spot: the shaded part of a plot that lies outside the project's constraints
INFEASIBLE_LABEL = tr("Kısıt dışı bölge (taralı)")
INFEASIBLE_NOTE = (tr("Taralı alan proje kısıtlarının dışında kalıyor (deney bölgesinin dışı); eksende olmayan "
                   "faktörler sabit değerlerinde alındı."))
INFEASIBLE_ALL_NOTE = (tr("Bu eksenler ve sabit değerlerle grafiğin tamamı kısıtların dışında kalıyor; sabit tutulan "
                       "faktörlerin değerlerini kısıtlara uyacak şekilde değiştirin."))
INFEASIBLE_ERROR_NOTE = tr("Kısıtlar geçersiz olduğu için kısıt dışı bölge gösterilmiyor: ")
# Analiz (2.4): sub-tabs, the chart cards, the new charts' notes and read-outs (plain text)
ANALYSIS_TABS = ((tr("Grafikler"), tr("Yanıt yüzeyi, kontur, Pareto ve gözlenen - tahmin grafikleri.")),
                 ("ANOVA", tr("Varyans analizi tablosu.")),
                 (tr("Katsayılar"), tr("Katsayı grafiği ve tablosu.")),
                 (tr("Tanı"), tr("Uyum özeti, artık grafiği, özet tablosu ve model inceltme geçmişi.")))
ANALYSIS_X_LABEL = tr("X ekseni:")
ANALYSIS_Y_LABEL = tr("Y ekseni:")
SURFACE_HINT = tr("Fareyle sürükleyerek döndürün.")
CONTOUR_HINT = tr("Fareyi grafiğin üzerinde gezdirin: o noktanın tahmini gösterilir.")
PARETO_HINT = tr("Çubuk kritik çizgiyi aşarsa terim %5 düzeyinde anlamlıdır.")
OTHERS_HELD_OPT = tr("Diğer faktörler optimumda sabit: ")
OTHERS_HELD_CENTER = tr("Diğer faktörler tasarım merkezinde sabit: ")
NEED_TWO_FACTORS = tr("Yüzey ve kontur grafikleri için en az iki sürekli faktör gerekir.")
PARETO_OLD_MODEL = (tr("Bu model Pareto grafiği için gereken t değerlerini içermiyor (eski bir sürümle "
                    "uydurulmuş): 'Modeli uydur' ile yeniden uydurun."))
PARETO_NO_TERMS = tr("Modelde yalnızca sabit terim var: Pareto grafiği çizilecek terim yok.")
PARETO_CRIT_LABEL = tr("Kritik t = {}")
PARETO_NO_CRIT = tr("Kritik t hesaplanamadı (artık serbestlik derecesi yok)")
PARETO_MORE = tr("+{} terim daha")
PARETO_XLABEL = tr("Standartlaştırılmış etki |t|")
HOVER_PREDICTION = tr("Tahmin: {}")
GAUGE_TITLE = tr("İstenebilirlik (0 - 1)")
GAUGE_CAPTION = tr("Optimumda, 0 - 1 ölçeğinde: 1 = tüm hedefler tam karşılandı. Ham puan Optimizasyon sayfasındadır.")
GAUGE_TIP = tr("İstenebilirlik (0 - 1 ölçeği): {} (1 tüm hedeflerin tam karşılandığı anlamına gelir).")
# D-Optimal / I-Optimal on a constrained region: corners of the region left out of the candidate set
VERTICES_DROPPED = (tr("Aday nokta sınırı ({cap}) dolduğu için kısıtlı bölgenin {n} köşe noktası aday kümeye "
                    "alınmadı."))
VERTICES_SKIPPED = (tr("Kısıt sayısı bu faktör sayısı için çok yüksek: kısıtlı bölgenin köşe noktaları aday kümeye "
                    "eklenmedi (sınır: {cap} denklem sistemi); tasarım ızgara ve kesim noktalarından seçildi."))

DESIGN_LABELS = {
    "full_factorial": tr("Tam faktöriyel"),
    "fractional_factorial": tr("Kesirli faktöriyel"),
    "plackett_burman": "Plackett-Burman",
    "ccd": tr("Merkezi kompozit (CCD)"),
    "box_behnken": "Box-Behnken",
    "d_optimal": "D-optimal",
    "i_optimal": "I-optimal",
}

MODEL_LABELS = {"linear": tr("Doğrusal"), "interaction": tr("Etkileşimli"), "quadratic": tr("Kuadratik")}
CCD_VARIANTS = {"ccf": tr("CCF (yüzey merkezli)"), "ccc": tr("CCC (dairesel)"), "cci": tr("CCI (iç)")}
METHOD_LABELS = {"mlr": tr("MLR (çoklu doğrusal regresyon)"), "pls": tr("PLS (kısmi en küçük kareler)")}
CV_LABELS = {"loo": tr("Birini dışarıda bırak (LOO)"), "kfold": tr("k-katlı gruplar")}
GOAL_LABELS = {"none": tr("Yok"), "maximize": tr("Maksimize"), "minimize": tr("Minimize"), "target": tr("Hedef")}
DIST_LABELS = {"fixed": tr("Sabit"), "normal": tr("Normal (sd)"), "uniform": tr("Düzgün (±yarı genişlik)"),
               "triangular": tr("Üçgen (±yarı genişlik)")}
RUN_TYPES = {"factorial": tr("Faktöriyel"), "centre": tr("Merkez"), "axial": tr("Eksenel"), "edge": tr("Kenar"),
             "optimal": tr("Optimal"), "screening": tr("Tarama"), "fraction": tr("Kesir"), "imported": tr("İçe aktarılmış")}
KIND_LABELS = {"continuous": tr("Nicel (sürekli)"), "categorical": tr("Nitel")}


def kind_label(kind: str, n_levels: int | None = None) -> str:
    """'Nicel (sürekli)' or 'Nitel (k seviye)' with the factor's real level count."""
    if kind == "categorical":
        return tr("Nitel ({n_levels} seviye)").format(n_levels=n_levels) if n_levels else KIND_LABELS["categorical"]
    return KIND_LABELS.get(kind, "")

# --- design wizard ---------------------------------------------------------------------
WIZARD_STEPS = [tr("Amaç"), tr("Yanıtlar"), tr("Faktörler"), tr("Tasarım seç"), tr("Özet")]
OBJECTIVES = ("screening", "characterization", "rsm", "robustness")
OBJECTIVE_LABELS = {"screening": tr("Tarama"), "characterization": tr("Sistem karakterizasyonu"),
                    "rsm": tr("Optimizasyon (RSM)"), "robustness": tr("Sağlamlık doğrulama")}
OBJECTIVE_TILES = {"screening": tr("Tarama"), "characterization": "Sistem\nkarakterizasyonu",
                   "rsm": "Optimizasyon\n(RSM)", "robustness": tr("Sağlamlık\ndoğrulama")}
OBJECTIVE_HELP = {
    "screening": tr("Tarama, bir araştırmanın ilk aşamasıdır: amaç önemli nicel faktörleri ayıklamak ve nitel "
                 "faktörlerin en iyi ayarını bulmaktır. Tarama tasarımlarında varsayılan model doğrusaldır; "
                 "isterseniz etkileşim terimleri eklenebilir.\nTarama, sistem karakterizasyonu veya optimizasyona "
                 "geçmeden önce problemi sadeleştirir."),
    "characterization": tr("Sistem karakterizasyonu, tüm iki faktörlü etkileşimleri içeren modellerle sistemin "
                        "davranışını anlamayı hedefler. En etkili nicel faktörler ve nitel ayarlar incelenir; "
                        "makul bir deney sayısı için tercihen altıdan az faktör. Elde edilen modeller ayar noktası "
                        "kararlarında kullanılabilir.\nÖnce bir tarama tasarımı yapılması önerilir."),
    "rsm": tr("Optimizasyon / yanıt yüzeyi yöntemi (RSM), kuadratik modellerle yanıtları optimize etmeyi veya çelişen "
           "hedefler arasında en iyi uzlaşmayı bulmayı amaçlar. Tasarım, optimizasyon ve tasarım uzayı için "
           "kullanılabilecek iyi tahmin modellerine odaklanır.\nBirden çok hedef birleştirilebilir (maksimize, "
           "minimize veya bir aralıkta tutma).\nOptimizasyon çalışmaları çoğunlukla iki ile beş nicel faktörle "
           "yapılır; nitel faktörlerin en iyi ayarı genellikle taramada belirlenmiştir."),
    "robustness": tr("Sağlamlık doğrulama, seçilmiş bir çalışma noktasında faktörlerdeki küçük sapmaların yanıtları "
                  "şartname dışına çıkarıp çıkarmadığını sınar. Faktörler dar aralıklarda değiştirilir; doğrusal "
                  "model ve az deneyli tasarımlar (Frac Fac Res III, Plackett-Burman) kullanılır."),
}
DEFAULT_OBJECTIVE_MODEL = {"screening": "linear", "characterization": "interaction", "rsm": "quadratic",
                           "robustness": "linear"}
GROUP_LABELS = {"recommended": tr("Önerilen"), "alternative": tr("Alternatif"), "not_met": tr("Kriter karşılanmadı")}
CANDIDATE_HELP = {
    "full_fac": tr("Tam faktöriyel: seviyelerin tüm kombinasyonları (nicel faktör 2 seviyede, nitel faktör tüm "
                "seviyelerinde). Ana etkiler ve tüm etkileşimler birbirinden ayrı tahmin edilir."),
    "frac_fac": tr("Kesirli faktöriyel: tam faktöriyelin dengeli bir alt kümesi (iki seviye). Çözünürlük III'te ana "
                "etkiler iki faktörlü etkileşimlerle, IV'te etkileşimler kendi aralarında karışır. 2'den fazla "
                "seviyeli nitel faktörle kullanılamaz."),
    "frac_fac_v": tr("Kesirli faktöriyel, çözünürlük V veya üstü: ana etkiler ve tüm iki faktörlü etkileşimler "
                  "birbirinden ayrı (karışmasız) tahmin edilir."),
    "pb": tr("Plackett-Burman: çok sayıda faktörden önemli olanları en az deneyle ayıklayan tarama tasarımı; "
          "yalnızca ana etkiler, iki seviye (2'den fazla seviyeli nitel faktörle kullanılamaz)."),
    "d_optimal": tr("D-Optimal: bilgisayarla seçilen tasarım; verilen deney sayısında katsayı belirsizliğini en aza "
                 "indirir. Nitel faktörler, kısıtlı bölgeler ve sınırlı deney bütçesi için uygundur."),
    "ccf": tr("CCF (yüzey merkezli kompozit): faktöriyel köşeler + küp yüzlerinde eksenel noktalar + merkez; her "
           "faktör 3 seviyede ve aralığın içinde kalır."),
    "ccc": tr("CCC (dairesel kompozit): eksenel noktalar küpün dışında (±α, dönüşlü); 5 seviye. Eksenel noktalar "
           "faktör aralığını aşar, bunun uygulanabilir olduğundan emin olun."),
    "bbd": tr("BBD (Box-Behnken): her faktör 3 seviyede, köşe noktaları yok; uç kombinasyonlardan kaçınır. En az 3 "
           "faktör gerekir."),
}
CANDIDATE_LABELS = {"full_fac": tr("Full Fac (2 seviye)")}
MIXED_FULL_LABEL = tr("Full Fac (karışık seviye)")   # a qualitative factor of more than 2 levels


def candidate_label(c: dict) -> str:
    """Technical abbreviations stay in their standard form (CCF, D-Optimal, Frac Fac Res V+)."""
    if c.get("key") == "full_fac" and "mixed" in str(c.get("label", "")):
        return MIXED_FULL_LABEL
    return CANDIDATE_LABELS.get(c.get("key"), c.get("label", ""))


_SKIP = [(r"have more than 2 levels", tr("2'den fazla seviyeli nitel faktörle kullanılamaz (iki seviyeli tasarım)")),
         (r"needs continuous factors", tr("nitel faktörle kullanılamaz")),
         (r"at least 3 factors|needs at least 3", tr("en az 3 faktör gerekir")),
         (r"at least 2 factors", tr("en az 2 faktör gerekir")),
         (r"constraints apply", tr("kısıt varken yalnızca D-Optimal kullanılabilir")),
         (r"outside the constraints", tr("bazı deneyleri kısıtların dışında kalıyor (kısıtlı bölgede D-Optimal "
                                      "kullanın)")),
         (r"no tabled", tr("bu faktör sayısı için uygun kesir yok")),
         (r"candidate grid|candidate set has", tr("aday nokta sayısı çok büyük")),
         (r"runs cannot support \d+ model terms", tr("deney sayısı model terim sayısından az")),
         (r"holds at most \d+ factors", tr("deney sayısı bu kadar faktör için çok küçük")),
         (r"is more than|exceed|would have \d+ runs", tr("deney sayısı çok büyük")),
         (r"constrained region is too small relative", tr("kısıtlı bölge faktör aralıklarına göre çok küçük "
                                                         "(aralıkları daraltın)")),
         (r"constrained region cannot support", tr("kısıtlı bölge bu modeli desteklemiyor")),
         (r"singular", tr("model bu tasarımla tahmin edilemez")),
         (r"residual DF", tr("artık serbestlik derecesi yetersiz")),
         (r"runs >", tr("maks. deney sayısını aşıyor")),
         (r"^power ", tr("güç, istenen en düşük değerin altında"))]


def candidate_reason(text: str) -> str:
    """Turkish reason for a skipped candidate or an unmet criterion (engine text is English)."""
    for pat, reason in _SKIP:
        if re.search(pat, text):
            return reason
    return tr("uygulanamaz")


def design_label(design: dict) -> str:
    """Short label of the design settings (``project.design``) for overviews and the summary."""
    if design.get("imported"):
        return tr("içe aktarıldı ({0})").format(design['imported'])
    t = design.get("type")
    if t == "ccd":
        return str(design.get("variant", "ccc")).upper()
    return {"full_factorial": tr("Full Fac (2 seviye)"), "fractional_factorial": tr("Frac Fac"),
            "plackett_burman": "Plackett-Burman", "box_behnken": "BBD", "d_optimal": "D-Optimal",
            "i_optimal": "I-Optimal"}.get(t, str(t))


WIZARD_HELP = [
    tr("<p><b>Amaç</b>: çalışmanızın amacını seçin. Seçime göre önerilen model ve tasarımlar değişir: tarama "
    "(doğrusal), sistem karakterizasyonu (etkileşimli), optimizasyon (kuadratik), sağlamlık (doğrulama).</p>"),
    tr("<p><b>Yanıtlar</b>: ölçeceğiniz sonuçları girin. 'Ekle...' satırına ad yazmak veya <b>Yeni...</b> yeni bir "
    "yanıt ekler. Amaç, Min, Hedef ve Maks optimizasyonda kullanılır; sonra da değiştirilebilir.</p>"),
    tr("<p><b>Faktörler</b>: değiştireceğiniz ayarları girin. Ayarlar sütununa nicel faktör için alt ve üst değeri "
    "(ör. 40 – 60), nitel faktör için en az iki seviyeyi virgülle ayırarak (ör. A, B, C) yazın.</p>"),
    tr("<p><b>Tasarım seç</b>: tablo, amacınıza uyan tasarımları karşılaştırır. <b>Önerilen</b> tasarım seçili gelir. "
    "<b>SD</b> artık serbestlik derecesidir (en az 1, tercihen 5+). <b>I-optimallik</b> ortalama tahmin "
    "varyansıdır (küçük iyi), <b>koşul sayısı</b> 1'e yakın olmalıdır. Sağdaki panelden merkez noktası ve modeli "
    "değiştirebilir, deney sayısına üst sınır koyabilirsiniz.</p>"),
    tr("<p><b>Özet</b>: seçimlerinizi kontrol edin ve <b>Bitir</b>'e basın. Çalışma tablosu açılır; deneyleri "
    "Çalışma Sırası sütunundaki sırayla yapın.</p>"),
]

# --- model editor (Analiz) -------------------------------------------------------------------
MODEL_EDITOR_HELP = (tr("<p>Soldan bir yanıt seçin, sağda o yanıtın modelinde kalacak terimleri işaretleyin. Her yanıtın "
                     "kendi modeli olabilir. Anlamsız terimleri çıkarmak Q2'yi genellikle "
                     "artırır; bir etkileşim veya kare terimi kalıyorsa ilgili ana etkiler de kalmalıdır. "
                     "<b>Tümünü geri al</b> bütün yanıtları 'Model:' ayarına döndürür. Değişiklik Düzen → Geri al "
                     "ile geri alınabilir.</p>"))

# --- start screen ------------------------------------------------------------------------
TIPS_START = {
    "wizard": tr("<p><b>Yeni tasarım</b>: sihirbaz amaç, yanıtlar, faktörler ve tasarım seçimi adımlarıyla sizi "
              "yönlendirir; sonunda çalışma tablosu hazır olur.</p>"),
    "open": tr("<p>Kaydedilmiş bir {APP_NAME} projesini (.doeproj) açar.</p>").format(APP_NAME=APP_NAME),
    "example": tr("<p>Hazır bir örnek: 3 faktörlü kimyasal reaksiyon, tasarım ve (simüle) ölçümlerle. Analiz ve "
               "optimizasyonu denemek için.</p>"),
}
START_STEPS = (tr("<ol><li><b>Yeni tasarım</b> sihirbazında amacı, ölçeceğiniz yanıtları ve faktörleri tanımlayın, "
               "önerilen tasarımı seçin.</li><li><b>Çalışma tablosu</b> açılır: deneyleri Çalışma Sırası'na göre "
               "yapın ve sonuçları yeşil başlıklı yanıt sütunlarına girin.</li><li><b>Analiz</b> sayfasında "
               "modeli uydurun, <b>Optimizasyon</b> sayfasında en iyi ayarları bulun, <b>Rapor</b> ile "
               "kaydedin.</li></ol><p>Soldaki proje ağacından her sayfaya ulaşabilirsiniz. Ctrl+Z son "
               "değişikliği geri alır, F1 açık sayfanın yardımını gösterir.</p>"))

# --- dashboard (Proje Panosu) --------------------------------------------------------------
DASH_TIP_TITLE = tr("Hızlı Başlangıç")          # the quick-start panel's heading
DASH_TIP_CARD_TITLE = tr("İpucu")               # the dismissible card inside it: its own heading, not the panel's
DASH_TIP_TEXT = (tr("Bir tasarım kartına tıklayın: faktörleriniz ve yanıtlarınız hazırsa tasarım hemen oluşturulur, "
                 "değilse sihirbaz açılır. Soldaki ağaçtan her sayfaya ulaşabilir, Ctrl+Z ile son değişikliği "
                 "geri alabilirsiniz."))
DASH_TIP_HINT = tr("Bu ipucunu Görünüm menüsünden yeniden gösterebilirsiniz.")
DASH_TIP_DISMISS = tr("Anladım")
DASH_TIP_SHOW_ACTION = tr("Başlangıç ipucunu göster")
DASH_DESIGN_CARDS = (
    ("full_factorial", tr("Tam Faktöriyel"), tr("Her düzey birleşimi denenir; etkileşimleri açıkça ayırır.")),
    ("box_behnken", "Box-Behnken", tr("Köşe noktası yok; 3 veya daha fazla faktörde ikinci derece model.")),
    ("ccd", tr("Merkezi Bileşik"), tr("Yüzey merkezli (CCF) ikinci derece model; optimizasyon için önerilir.")),
)
DASH_CARD_SELECTED = tr("Seçili")
DASH_DATA_CONFIRM = (tr("Çalışma tablosunda girilmiş ölçümler var. Yeni tasarım tablonun yerini alacak ve ölçümler "
                     "silinecek (Düzen → Geri al ile geri alınabilir). Devam edilsin mi?"))
DASH_CARD_TIP = tr("Tasarımı oluşturur (Düzen > Geri al ile geri alınır). Faktör ve yanıt yoksa sihirbaz açılır.")
# the kind pill of the factor / response table on the start page
DASH_ITEM_KINDS = {"factors": tr("Faktör"), "responses": tr("Yanıt")}
DASH_RECENT_TITLE = tr("Son kullanılan projeler")

# --- "Canlı" start page (2.8): the hero banner and the two dense columns ------------------------
DASH_HERO_TITLE = tr("{APP_NAME} ile deney tasarlayın").format(APP_NAME=APP_NAME)
DASH_HERO_TEXT = (tr("Faktörlerinizi tanımlayın, deney planını kurun, ölçümleri girin ve modelin gösterdiği en iyi "
                  "ayarlara ulaşın."))
DASH_TEMPLATES_TITLE = tr("Deney Şablonları")
DASH_ANALYSIS_TITLE = tr("Analiz ve Sonuçlar")
# (mode, segment label, tip): the first three redraw the section's chart, the last shows the optimum
DASH_ANALYSIS_MODES = (("contour", tr("Kontur"), tr("Tahmin edilen yanıtın kontur haritası.")),
                       ("surface", tr("Yüzey"), tr("Tahmin edilen yanıtın üç boyutlu yüzeyi.")),
                       ("pareto", tr("Pareto"), tr("Etkilerin büyüklük sırası ve anlamlılık sınırı.")),
                       ("optimum", tr("Optimizasyon"), tr("Bulunan en iyi ayar ve istenebilirlik değerleri.")))
DASH_ITEMS_TITLE = tr("Faktörler ve Yanıtlar")
DASH_ITEMS_HEADERS = (tr("Tür"), tr("Ad"), tr("Sembol"), tr("Birim"), tr("Seviye / Aralık"))
DASH_ITEMS_EMPTY = (tr("Henüz faktör ve yanıt yok. Bir şablona tıklayın: sihirbaz sizi tanımlama adımından "
                    "geçirir."))
DASH_ITEMS_LEVELS = tr("{} düzey")
DASH_RECENT_EMPTY = (tr("Henüz kayıtlı proje yok. Kaydettiğiniz veya açtığınız projeler burada listelenir; açmak "
                     "için çift tıklayın."))
DASH_RECENT_TIME = tr("dd.MM.yyyy HH:mm")          # QDateTime format of a recent project's row
DASH_RECENT_ACTIONS = tr("Bu proje için işlemler")
DASH_RECENT_FORGET = tr("Listeden kaldır")
DASH_OPT_FOUND = tr("En iyi ayar bulundu")
# the header band's three round buttons (2.8): the bell opens the model warnings over engine.model_warnings
BAND_WARNINGS = tr("Model uyarıları")
BAND_WARNINGS_TIP = tr("Uydurulan modellerle ilgili uyarıları gösterir (Analiz menüsü).")
BAND_WARNINGS_NONE = tr("Model uyarısı yok.")


def run_type_label(value: str) -> str:
    return RUN_TYPES.get(value, value)


QUICKSTART_HTML = tr("""
<h2>Hızlı başlangıç</h2>
<ol>
<li><b>Örnek proje</b>: başlangıç ekranındaki <i>Örnek proje</i> kutusu 3 faktörlü kimyasal reaksiyon örneğini
yükler; tasarım ve (simüle) ölçümler hazırdır. Doğrudan <b>Analiz</b> ve <b>Optimizasyon</b> sayfalarına
geçebilirsiniz.</li>
<li><b>Yeni tasarım (sihirbaz)</b>: 5 adım. <b>Amaç</b> (tarama, karakterizasyon, optimizasyon, sağlamlık),
<b>Yanıtlar</b> (ad, birim, hedef), <b>Faktörler</b> (ad, birim, nicel/nitel, ayarlar ör. 40 – 60),
<b>Tasarım seç</b> (önerilen tasarım seçili gelir; deney sayısı, SD, I-optimallik ve koşul sayısı
karşılaştırılır) ve <b>Özet</b>. <b>Bitir</b> çalışma tablosunu oluşturur.</li>
<li><b>Çalışma Tablosu</b>: deneyleri <i>Çalışma Sırası</i>na göre yapın ve ölçümleri yeşil başlıklı yanıt
sütunlarına girin. Bir deneyi <i>Dahil/Hariç</i> sütunundan <b>Hariç</b> yaparsanız modele katılmaz.
Excel'den kopyala-yapıştır (Ctrl+V), .xlsx/.csv içe ve dışa aktarma desteklenir.</li>
<li><b>Analiz</b>: <b>Modeli uydur</b>. R2 (uyum), Q2 (tahmin gücü), model geçerliliği ve tekrarlanabilirlik
çubukları; katsayı grafiği, gözlenen-tahmin ve artık grafikleri ile ANOVA tablosu gösterilir.</li>
<li><b>Optimizasyon</b>: her yanıt için hedef (maksimize / minimize / hedef değer) ve sınırları girin,
<b>Optimize et</b>'e basın. En iyi ayarlar, tahminler, istenebilirlik ve hata olasılığı ile
seçtiğiniz iki faktör için kontur grafiği gösterilir.</li>
</ol>
<p>Projeyi <i>Dosya &rarr; Kaydet</i> ile <b>.doeproj</b> uzantılı bir dosya olarak saklayın;
<i>Rapor &rarr; Rapor oluştur</i> (Ctrl+R) sonuçları HTML veya PDF rapor olarak kaydeder.</p>
<p>Proje sayfalarının altındaki <b>Sonraki adım</b> satırı sırada ne olduğunu söyler. Bir değerin üzerine gelince
ne anlama geldiği görünür; üst banttaki <b>?</b> düğmesi veya F1 açık sayfanın yardımını açar. Ctrl+Z son
değişikliği geri alır.</p>
""")

def _tip(title: str, meaning: str, good: str) -> str:
    """Rich-text tooltip: static Turkish text only (never project data)."""
    return tr("<p><b>{title}</b></p><p>{meaning}</p><p><b>İyi değer:</b> {good}</p>").format(title=title, meaning=meaning, good=good)


# Tooltips for every metric and option: what it means / what is good.
TIPS = {
    "power": _tip(tr("Güç (%) - bizim tanımımız"), tr("Bir model katsayısı artık standart sapma kadar büyükse (kodlu "
                  "birimde 1σ), iki yönlü t-testinin bu etkiyi α = 0,05 düzeyinde anlamlı bulma olasılığı. "
                  "Sabit dışındaki terimlerin en küçüğü gösterilir; artık serbestlik derecesi yoksa '-'."),
                  tr("%80 veya üstü. Düşükse gerçek bir etki gözden kaçabilir: deney sayısını artırın.")),
    "r2": _tip(tr("R2 (uyum)"), tr("Modelin ölçülen değerlerdeki değişimin ne kadarını açıkladığı (0-1)."),
               tr("1'e yakın. 0,5'in altı zayıf bir modeldir. Tek başına yeterli değildir: Q2'ye de bakın.")),
    "r2adj": _tip(tr("R2 düzeltilmiş"), tr("Terim sayısına göre düzeltilmiş R2; gereksiz terim eklemek onu düşürür."),
                  tr("R2'ye yakın olmalı. R2'den çok düşükse modelde gereksiz terimler vardır.")),
    "q2": _tip(tr("Q2 (tahmin gücü)"), tr("Çapraz doğrulama ile ölçülür: model, görmediği bir deneyi ne kadar iyi "
               "tahmin ediyor (en fazla 1, negatif olabilir)."),
               tr("0,5'in üzeri iyi, 0,9'un üzeri mükemmel. R2 ile farkı 0,2-0,3'ten küçük olmalı.")),
    "validity": _tip(tr("Model geçerliliği"), tr("Uyum eksikliği testine dayanır: modelin hatası, tekrar deneylerinin "
                     "(saf hata) gösterdiği gürültüden büyük mü?"),
                     tr("0,25'in üzeri. Altındaysa model bir şeyi kaçırıyor (eksik terim, aykırı değer). "
                     "Tekrar deneyi yoksa hesaplanamaz.")),
    "reproducibility": _tip(tr("Tekrarlanabilirlik"), tr("Tekrar deneylerindeki (ör. merkez noktaları) dağılımın "
                            "toplam değişime oranından hesaplanır: aynı ayarda ölçüm ne kadar aynı çıkıyor?"),
                            tr("0,5'in üzeri. Düşükse ölçüm gürültüsü büyüktür.")),
    "n_terms": _tip(tr("Model terimi sayısı"), tr("Modelin katsayı sayısı (sabit, ana etkiler, etkileşimler, kareler)."),
                    tr("Deney sayısından küçük olmalı; en az 3-5 deney fazlası güvenilir bir model verir.")),
    "d_eff": _tip(tr("D-verimlilik (%)"), tr("Tasarımın model katsayılarını ne kadar kesin tahmin ettiğinin ölçüsü "
                  "(ideal ortogonal tasarıma göre)."), tr("Yüksek olması iyi; %50'nin üzeri genellikle yeterli.")),
    "g_eff": _tip(tr("G-verimlilik (%)"), tr("Deney bölgesindeki en kötü tahmin varyansının ideal değere oranı."),
                  tr("%50'nin üzeri iyi; düşükse bölgenin bir köşesinde tahminler belirsizdir.")),
    "condition": _tip(tr("Koşul sayısı"), tr("Tasarım matrisinin ne kadar 'dengeli' olduğu; terimlerin birbirine "
                      "karışma derecesi."), tr("1'e yakın en iyisi. 10'un altı iyi, 100'ün üstü sorunludur.")),
    "avg_pred_var": _tip(tr("Ortalama tahmin varyansı"), tr("Deney bölgesi boyunca tahminlerin ortalama belirsizliği "
                         "(hata varyansı biriminde)."), tr("Küçük olması iyi; I-optimal tasarım bunu en aza indirir.")),
    "resolution": _tip(tr("Çözünürlük"), tr("Kesirli faktöriyelde hangi etkilerin birbirine karıştığını gösterir."),
                       tr("III: ana etkiler etkileşimlerle karışır; IV: ana etkiler temiz; V ve üstü: "
                       "iki faktörlü etkileşimler de temiz.")),
    "design_type": _tip(tr("Tasarım türü"), tr("Deney noktalarının nasıl seçileceği. Her türün açıklaması listede "
                        "üzerine gelince görünür."), tr("Optimizasyon için CCD veya Box-Behnken; kategorik faktör "
                        "varsa D-optimal; çok faktörlü tarama için kesirli faktöriyel veya Plackett-Burman.")),
    "model": _tip(tr("Model"), tr("Doğrusal: yalnızca ana etkiler. Etkileşimli: + iki faktörlü etkileşimler. "
                  "Kuadratik: + kare terimleri (eğrilik, optimum noktası)."),
                  tr("Optimum aramak için kuadratik; tarama için doğrusal veya etkileşimli.")),
    "variant": _tip(tr("CCD türü"), tr("Eksenel (yıldız) noktaların yeri. CCF: küp yüzlerinde, 3 seviye. CCC: küpün "
                    "dışında. CCI: küpün içine sığdırılmış."), tr("Faktör sınırları aşılamıyorsa CCF (en güvenli seçim).")),
    "p": _tip(tr("Üreteç sayısı (p)"), tr("Kesirli faktöriyelde deney sayısı 2^(k-p) olur; p arttıkça deney azalır."),
              tr("Çözünürlük en az IV kalacak şekilde küçük p.")),
    "pb_runs": _tip(tr("Deney sayısı (Plackett-Burman)"), tr("Tarama tasarımının deney sayısı (4'ün katı)."),
                    tr("Otomatik: faktör sayısından büyük en küçük boyut.")),
    "runs": _tip(tr("Deney sayısı"), tr("D/I-optimal tasarımda yapılacak deney sayısı."),
                 tr("Model terimi sayısından en az 3-5 fazla.")),
    "center_points": _tip(tr("Merkez noktası"), tr("Tüm faktörlerin orta değerinde tekrarlanan deneyler. Ölçüm "
                          "gürültüsünü (tekrarlanabilirlik) ve eğriliği ölçmeye yarar."),
                          tr("3 (en az 2). Merkez noktası olmadan model geçerliliği hesaplanamaz.")),
    "replicates": _tip(tr("Tekrar sayısı"), tr("Tüm tasarımın kaç kez tekrarlanacağı; deney sayısı aynı oranda artar."),
                       tr("Genellikle 1 (merkez noktaları tekrar görevini görür).")),
    "randomize": _tip(tr("Deney sırasını rastgele yap"), tr("Deneyler rastgele sırayla yapılır; zamanla değişen "
                      "etkiler (ısınma, malzeme partisi) sonuçlara karışmaz."), tr("Açık bırakın.")),
    "seed": _tip(tr("Rastgele tohum"), tr("Aynı tohum aynı rastgele sırayı / aynı tasarımı verir."),
                 tr("Herhangi bir sayı; tekrar üretilebilirlik için değiştirmeyin.")),
    "method": _tip(tr("Yöntem"), tr("MLR: klasik çoklu doğrusal regresyon. PLS: yanıtlar ve terimler birbiriyle "
                   "ilişkiliyse veya deney az ise daha kararlı."), tr("Tasarlanmış deneylerde MLR.")),
    "cv": _tip(tr("Çapraz doğrulama"), tr("Q2'nin nasıl hesaplanacağı: her deney (LOO) veya her grup sırayla "
               "dışarıda bırakılıp kalanlardan tahmin edilir."), tr("LOO (birini dışarıda bırak) varsayılandır.")),
    "cv_groups": _tip(tr("Grup sayısı"), tr("k-katlı çapraz doğrulamada deneylerin bölüneceği grup sayısı."), "7"),
    "refine": _tip(tr("Modeli incelt"), tr("Q2'yi düşürmeyen (önemsiz) terimleri hiyerarşiye uyarak çıkarır."),
                   tr("Açık: daha sade ve genellikle daha iyi tahmin eden bir model.")),
    "goal": _tip(tr("Amaç"), tr("Yanıtla ne yapmak istediğiniz: maksimize, minimize veya belirli bir hedef değer. "
                 "'Yok' seçilen yanıt optimizasyona katılmaz."), tr("Her önemli yanıt için bir amaç seçin.")),
    "low": _tip(tr("Alt sınır"), tr("Kabul edilebilir en düşük değer. Maksimize'de bunun altı 'başarısız' sayılır."),
                tr("Maksimize: alt sınır < hedef. Seçince ölçümlerden önerilen bir değer yazılır.")),
    "target": _tip(tr("Hedef"), tr("Ulaşmak istediğiniz değer: bu değere ulaşan yanıt tam puan alır."),
                   tr("Gerçekçi bir değer (ölçülen aralığa yakın).")),
    "high": _tip(tr("Üst sınır"), tr("Kabul edilebilir en yüksek değer. Minimize'de bunun üstü 'başarısız' sayılır."),
                 tr("Minimize: hedef < üst sınır.")),
    "weight": _tip(tr("Ağırlık"), tr("Yanıtın toplam istenebilirlikteki önemi (diğer yanıtlara göre)."),
                   tr("1 (eşit önem). Daha önemli yanıta 2-5 verin.")),
    "critical": _tip(tr("Kritik"), tr("İşaretli yanıt sınırların dışına çıkarsa optimum kabul edilmez; hata "
                     "olasılığında da bu yanıtlar sayılır."), tr("Güvenlik veya şartname yanıtları için işaretleyin.")),
    "desirability": _tip(tr("Toplam istenebilirlik"), tr("Tüm hedeflerin ne kadar karşılandığının tek bir sayıyla "
                         "özeti (uzaklık ölçeği)."), tr("0'a yakın: hedefler karşılanıyor. -100: sınırda. "
                         "Daha düşük: en az bir yanıt sınırın dışında.")),
    "pof": _tip(tr("Hata olasılığı"), tr("Faktörler ayarlandığı değerden biraz saparsa (Monte Carlo) bir yanıtın "
                "sınırların dışına çıkma olasılığı."), tr("%1'in altı çok iyi, %5'in altı genellikle kabul edilir.")),
    "mc_enabled": _tip("Monte Carlo", tr("Optimumda faktörlere rastgele sapmalar verilip yanıtlar binlerce kez "
                       "tahmin edilir; sınır dışına çıkanların oranı hata olasılığıdır."), tr("Açık bırakın.")),
    "mc_n": _tip(tr("Simülasyon sayısı"), tr("Monte Carlo'da denenen rastgele nokta sayısı."),
                 tr("10 000 (daha fazlası daha kesin ama daha yavaş).")),
    "mc_seed": _tip(tr("Tohum (Monte Carlo)"), tr("Aynı tohum aynı simülasyonu verir."), tr("Değiştirmeyin.")),
    "mc_noise": _tip(tr("Artık gürültüsünü ekle"), tr("Tahminlere modelin artık hatası kadar rastgele gürültü eklenir "
                     "(ölçüm tekrarlanabilirliği)."), tr("Açık: gerçekçi hata olasılığı.")),
    "mc_dist": _tip(tr("MC dağılımı"), tr("Faktörün optimum ayar etrafında nasıl sapacağı. Sabit: sapma yok. "
                    "Normal: standart sapma ile. Düzgün/Üçgen: ± yarı genişlik içinde."),
                    tr("Cihazınızın ayar hassasiyeti (ör. sıcaklık ±1 °C → Normal, sd 0,5).")),
    "mc_param": _tip(tr("Parametre"), tr("Normal için standart sapma (sd), Düzgün/Üçgen için yarı genişlik; faktörün "
                     "kendi biriminde."), tr("Gerçek ayar hassasiyeti; bilmiyorsanız küçük bir değer.")),
    "limit_low": _tip(tr("Alt sınır (faktör)"), tr("Optimizasyonun bu faktör için arayacağı en düşük değer."),
                      tr("Boş: tasarım aralığı.")),
    "limit_high": _tip(tr("Üst sınır (faktör)"), tr("Optimizasyonun bu faktör için arayacağı en yüksek değer."),
                       tr("Boş: tasarım aralığı.")),
    "fixed": _tip(tr("Sabit"), tr("Faktörü bu değerde sabitler; optimizasyon onu değiştirmez."),
                  tr("Kategorik faktörde seviye adı (ör. 'A').")),
    "sweet_spot": _tip(tr("Sweet spot"), tr("Seçilen iki faktör üzerinde, her noktada kaç hedefin karşılandığı. "
                       "Yeşil: tüm hedefler; mavi: bazıları; kırmızı: hiçbiri."),
                       tr("Geniş bir yeşil bölge: süreç sapmalara karşı dayanıklıdır.")),
    "cancel_job": _tip(tr("İptal"), tr("Süren hesaplamayı durdurur. Proje, hesaplama başlamadan önceki hâliyle kalır; "
                       "yarım kalan sonuç kullanılmaz."), tr("Kısayol: Esc (hesaplama sürerken).")),
    "exclude_for": _tip(tr("Yanıttan hariç tut / dahil et"), tr("Seçili yanıt hücrelerinin deneylerini yalnızca o "
                        "yanıtın modelinden çıkarır (yanıta özel hariç tutma); hücre üstü çizili ve gri "
                        "görünür, diğer yanıtların modelleri deneyi kullanmaya devam eder. Seçili hücrelerin "
                        "hepsi zaten hariçse yeniden dahil eder. Tüm yanıtlar için: Dahil/Hariç sütunu."),
                        tr("Yalnızca o yanıtta hatalı olduğu bilinen ölçümler için kullanın.")),
    "formula": _tip(tr("Formül (türetilmiş yanıt)"), tr("Yanıt ölçülmez, diğer sütunlardan hesaplanır: sayılar, "
                    "faktör ve yanıt adları, + - * / ve parantez. Boşluk içeren adı köşeli parantezle yazın: "
                    "[Verim] / [Saflık] * 100. Çalışma tablosundaki sütun salt okunurdur ve bir ölçüm "
                    "değişince kendiliğinden güncellenir. Formülü silerseniz sütun, son değerleriyle ölçülen "
                    "bir yanıta döner."),
                    tr("Yalnızca nicel faktörler ve yanıtlar; nitel faktör ve döngü (yanıtın kendisine dayanması) "
                    "kullanılamaz.")),
}

# Short explanation per page ('?' button / F1). Static HTML (no project data).
PAGE_HELP = {
    "StartPage": tr("<p>Başlangıç ekranı projenizin giriş sayfasıdır. Karşılama bandının altındaki "
                 "<b>Hızlı Başlangıç</b> panelinde <b>Yeni tasarım (sihirbaz)</b> amaç, yanıtlar, faktörler ve "
                 "tasarım seçimini adım adım sorar, sonunda çalışma tablosu açılır. <b>Proje aç</b> kayıtlı bir "
                 "projeyi, <b>Örnek proje</b> hazır bir kimyasal reaksiyon örneğini yükler. Yanındaki <b>Son "
                 "kullanılan projeler</b> listesinde bir proje çift tıklanarak açılır.</p>"
                 "<p><b>Deney Şablonları</b> panelindeki üç kart (Tam Faktöriyel, Box-Behnken, Merkezi Bileşik) "
                 "tasarımı hemen oluşturur; faktör ve yanıt yoksa sihirbaz açılır. Yanındaki <b>Faktörler ve "
                 "Yanıtlar</b> tablosu açık projenin faktörlerini ve yanıtlarını listeler.</p>"
                 "<p>Projede çalışma tablosu olduğunda <b>Analiz ve Sonuçlar</b> bölümü görünür: model "
                 "uydurulduktan sonra kontur, yüzey ve Pareto grafikleri ile optimizasyon özeti yan yana çizilir, "
                 "altlarında çalışma tablosunun ilk satırları yer alır. Sayfanın sonunda yapay verili örnek "
                 "projeler ve <b>Nasıl çalışır?</b> adımları bulunur.</p>"
                 "<p>Soldaki proje ağacından Faktörler, Yanıtlar, Çalışma tablosu, Analiz, Optimizasyon ve Notlar "
                 "sayfalarına ulaşılır. Geliştirici, lisans ve sürüm bilgileri menü çubuğundaki "
                 "<b>Hakkında</b> düğmesindedir. Ctrl+Z son değişikliği geri alır.</p>"),
    "NotesPage": tr("<p>Projenize bir ad verin ve amaç, malzeme, ölçüm yöntemi gibi notları yazın. Genel bakış "
                 "projenin durumunu özetler.</p>"),
    "FactorsPage": tr("<p><b>Faktör</b>, deneyde değiştirdiğiniz ayardır (sıcaklık, süre, malzeme...).</p>"
                   "<p><b>Nicel</b> faktör için Ayarlar sütununa en düşük ve en yüksek değeri (ör. 40 – 60) girin. "
                   "<b>Nitel</b> faktör (ör. tedarikçi A / B / C) için seviyelerin adlarını virgülle "
                   "ayırarak yazın; iki veya daha fazla seviye olabilir.</p>"
                   "<p>Aralık ne kadar genişse etkiler o kadar net görünür; ama güvenli ve uygulanabilir "
                   "sınırlar içinde kalın.</p>"
                   "<p><b>Kısıtlar</b>: bazı faktör kombinasyonları yapılamıyorsa (ör. yüksek sıcaklıkta uzun "
                   "süre) <b>Tasarım → Deney bölgesi kısıtı ekle</b> ile doğrusal bir kısıt girin: her nicel "
                   "faktörün katsayısı, ≤ veya ≥ ve sınır, gerçek birimlerle (ör. 1 × Sıcaklık + 2 × Süre ≤ "
                   "200); tablo bu sayfanın altında görünür. Kısıtlar tasarımı ve optimizasyonu "
                   "birlikte sınırlar: D-Optimal tasarım yalnızca kısıtlara uyan noktaları seçer, klasik "
                   "tasarımlar (CCD, faktöriyel...) bir deneyi kısıt dışında kalıyorsa kullanılamaz; "
                   "optimum her zaman kısıtların içindedir.</p>"),
    "ResponsesPage": tr("<p><b>Yanıt</b>, her deneyde ölçtüğünüz sonuçtur (verim, safsızlık, maliyet...). Her yanıt "
                     "çalışma tablosunda yeşil başlıklı bir sütun olur. Amaç, Min, Hedef ve Maks optimizasyonda "
                     "kullanılır.</p>"),
    "WorksheetPage": tr("<p>Deneyleri <b>Çalışma Sırası</b> sütunundaki sırayla yapın ve sonuçları yeşil başlıklı "
                     "yanıt sütunlarına yazın. Eksik ölçümleri boş bırakabilirsiniz. <b>Dahil/Hariç</b> sütununda "
                     "<b>Hariç</b> seçilen deney gri görünür ve modele katılmaz. Bir ölçümü yalnızca kendi yanıtının "
                     "modelinden çıkarmak için hücreyi seçip sağ tıklayın: <b>Yanıttan hariç tut / dahil et</b> "
                     "(Ctrl+H); hücre üstü çizili görünür. Başlığı <b>=</b> ile başlayan sütun formülle hesaplanır "
                     "(türetilmiş yanıt) ve elle değiştirilemez.</p><p>Excel'den kopyalayıp Ctrl+V ile "
                     "yapıştırabilir, .xlsx/.csv içe ve dışa aktarabilirsiniz. Ctrl+Z son değişikliği geri "
                     "alır, Ctrl+Y yineler.</p>"),
    "AnalysisPage": tr("<p>Her yanıt için bir regresyon modeli uydurulur. Dört çubuk modelin kalitesini gösterir:</p>"
                    "<ul><li><b>R2</b> (uyum): 1'e yakın olmalı.</li><li><b>Q2</b> (tahmin gücü): 0,5'in "
                    "üzeri iyi; R2 ile farkı 0,3'ten küçük olmalı.</li><li><b>Model geçerliliği</b>: 0,25'in "
                    "üzeri.</li><li><b>Tekrarlanabilirlik</b>: 0,5'in üzeri.</li></ul>"
                    "<p><b>Katsayı grafiği</b>: mavi çubuklar anlamlı etkilerdir (güven aralığı sıfırı "
                    "içermiyor); gri olanlar gürültüden ayırt edilemez.</p>"),
    "OptimizePage": tr("<p>Her yanıt için bir <b>amaç</b> seçin (maksimize / minimize / hedef). Seçince ölçülen "
                    "değerlerden önerilen sınırlar yazılır; isterseniz değiştirin. Ardından "
                    "<b>Optimize et</b>'e basın.</p><p><b>Toplam istenebilirlik</b> 0'a yakınsa tüm hedefler "
                    "karşılanıyor demektir. <b>Hata olasılığı</b>, faktörler biraz saparsa sonucun sınır dışına "
                    "çıkma olasılığıdır.</p><p><b>Sweet spot</b> sekmesi, seçtiğiniz iki faktör üzerinde tüm "
                    "hedeflerin karşılandığı bölgeyi yeşil gösterir. Araç çubuğundaki <b>Rapor</b> "
                    "düğmesi (Ctrl+R) sonuçları HTML veya PDF olarak kaydeder.</p>"),
}

# engine messages (English) -> Turkish; first match wins, the original text is kept as detail
_PATTERNS = [
    (r"high must be greater than low", tr("Üst değer alt değerden büyük olmalı.")),
    (r"factor names must be unique", tr("Faktör adları benzersiz olmalı.")),
    (r"needs continuous factors", tr("Bu tasarım türü yalnızca sürekli faktörlerle çalışır; kategorik faktör "
                                  "için tam/kesirli faktöriyel, Plackett-Burman veya D-optimal seçin.")),
    (r"is a 2-level design", tr("Bu tasarım iki seviyelidir; 2'den fazla seviyeli nitel faktör için tam faktöriyel "
                             "veya D-optimal seçin.")),
    (r"take exactly their own number of levels", tr("Tam faktöriyelde nitel faktör kendi seviye sayısıyla yer alır.")),
    (r"a categorical factor needs 2 to", tr("Nitel faktörün en az 2 seviyesi olmalı (en çok 50).")),
    (r"categorical levels must be distinct", tr("Nitel faktörün seviyeleri birbirinden farklı olmalı.")),
    (r"level combinations of the categorical", tr("Nitel faktörlerin seviye kombinasyonu çok fazla: bazı nitel "
                                               "faktörleri Optimizasyon'da 'Sabit' sütunuyla bir seviyeye sabitleyin.")),
    (r"can only be fixed at one of its levels", tr("Nitel faktör yalnızca seviyelerinden birine sabitlenebilir.")),
    (r"not a level code", tr("Nitel faktörün değeri seviyelerinden biri değil.")),
    (r"runs cannot support .* model terms", tr("Deney sayısı model terim sayısından az olamaz; deney sayısını "
                                            "artırın veya daha basit bir model seçin.")),
    (r"central composite design needs at least 2", tr("Merkezi kompozit tasarım en az 2 faktör gerektirir.")),
    (r"Box-Behnken needs at least 3", tr("Box-Behnken tasarımı en az 3 faktör gerektirir.")),
    (r"need 0 <= p < k|is impossible", tr("Kesirli faktöriyel bu faktör sayısı ve üreteç sayısı (p) ile "
                                       "oluşturulamıyor; p'yi küçültün.")),
    (r"exceed the largest Plackett-Burman|holds at most|Plackett-Burman size",
     tr("Plackett-Burman tasarımı bu faktör / deney sayısıyla oluşturulamıyor.")),
    (r"constraints remove every candidate", tr("Kısıtlar tüm aday noktaları dışarıda bırakıyor.")),
    (r"outside the constraints", tr("Bu tasarımın bazı deneyleri kısıtların dışında kalıyor; klasik tasarımlar "
                                 "deneylerini kaydıramaz. Kısıtlı bölge için D-Optimal (veya I-Optimal) seçin.")),
    (r"no feasible factor setting", tr("Kısıtlar, optimizasyon sınırları içinde hiçbir faktör ayarına izin "
                                    "vermiyor; kısıtları veya alt/üst sınırları gevşetin.")),
    (r"no point inside the factor ranges", tr("Bir kısıt faktör aralıkları içinde hiçbir noktada sağlanamıyor; "
                                           "katsayıları veya sınırı düzeltin.")),
    (r"constraint \d+: equality constraints", tr("Eşitlik kısıtı (=) desteklenmiyor: deney bölgesini hacimsiz "
                                              "bırakır ve üzerinde hiçbir model tahmin edilemez. Faktörü sabit "
                                              "tutun veya aralarında küçük bir fark olan bir ≤ ve bir ≥ kısıtı "
                                              "girin.")),
    (r"constraint \d+: .*qualitative", tr("Nitel faktör bir kısıtta kullanılamaz.")),
    (r"constraint \d+: .*is not a factor", tr("Kısıtta tanımlı olmayan bir faktör var.")),
    (r"constraint \d+: every coefficient is 0", tr("Kısıtta en az bir faktörün katsayısı sıfırdan farklı olmalı.")),
    (r"constraints: .*at most", tr("Çok fazla kısıt: en çok 20 kısıt girilebilir.")),
    (r"constrained region is too small relative", tr("Kısıtlı bölge, faktör aralıklarına göre bu model için çok küçük: "
                                                   "aday noktalar her terimi tahmin edebiliyor, ancak tahmin çok "
                                                   "kararsız olur (kodlu bilgi matrisinin koşul sayısı 1e5'i aşıyor). "
                                                   "Faktörlerin alt/üst değerlerini kısıtlı bölgeye doğru daraltın "
                                                   "veya daha basit bir model seçin.")),
    (r"constrained region cannot support", tr("Kısıtlı bölge bu modeli desteklemiyor: kısıtların bıraktığı alanda "
                                           "bazı model terimleri tahmin edilemez. Daha basit bir model seçin "
                                           "veya kısıtları gevşetin.")),
    (r"is more than the largest allowed|more than the largest exchange allowed",
     tr("Bir ayar izin verilen en büyük değeri aşıyor (deney, merkez noktası, tekrar, aday nokta veya Monte "
     "Carlo örnek sayısı). Değeri küçültün veya daha az faktör / seviye kullanın.")),
    (r"runs is more than the \d+ runs a candidate may have", tr("Bu tasarım çok fazla deney gerektiriyor; "
                                                             "sihirbaz bu kadar büyük tasarımları önermez.")),
    (r"must be a whole number|must be a finite number|must be an object|must be a list|must be a text",
     tr("Bir ayarın türü yanlış (ör. sayı yerine metin).")),
    (r"no X variation left", tr("PLS: yanıtla ilişkili X varyansı kalmadı; daha az bileşen veya MLR deneyin.")),
    (r"singular|Singular", tr("Matris tekil: tasarım bu modeli tahmin etmeye yetmiyor. Daha basit bir model "
                           "veya daha fazla deney seçin.")),
    (r"fewer than 2 observations", tr("Bu yanıt için en az 2 ölçüm gerekli.")),
    (r"maximize needs low < target", tr("Maksimize hedefi için alt sınır hedef değerden küçük olmalı.")),
    (r"minimize needs target < high", tr("Minimize hedefi için hedef değer üst sınırdan küçük olmalı.")),
    (r"target needs low < high", tr("Hedef türü için alt sınır üst sınırdan küçük olmalı.")),
    (r"strictly between low and high", tr("Hedef değer alt ve üst sınırın arasında olmalı.")),
    (r"weight must be positive", tr("Ağırlık pozitif olmalı.")),
    (r"unknown level", tr("Çalışma tablosunda kategorik faktör için tanımsız bir seviye var.")),
    (r"set point \(mode\) must lie", tr("Üçgen dağılımda ayar noktası sınırların içinde olmalı.")),
    (r"PLS needs a constant", tr("PLS için model sabit terim ve en az bir başka terim içermeli.")),
]


# Engine messages translated in full (the name they quote is kept, the English text is not shown)
_FULL = [
    (r"categorical factor (.+) only supports a fixed distribution",
     tr("Nitel faktör '{0}' Monte Carlo'da yalnızca 'Sabit' dağılım alabilir; seviyeler arasında sapma tanımlı "
     "değildir. Optimizasyon sayfasında bu faktörün dağılımını 'Sabit' yapın.")),
    (r"PLS needs a response that varies",
     tr("PLS için yanıtın ölçümleri değişken olmalı: bütün değerleri aynı olan (sabit) bir yanıt PLS ile "
     "uydurulamaz. Bu yanıt için MLR seçin veya ölçümleri kontrol edin.")),
]


def error_message(exc: BaseException) -> str:
    """Turkish explanation for an engine/input exception (never a traceback)."""
    text = str(exc).strip() or exc.__class__.__name__
    if exc.__class__.__name__ in ("ProjectError", "EngineInputError"):
        return text
    # by name, not isinstance: importing numpy here would load it before the window appears
    if type(exc).__name__ == "LinAlgError":
        return (tr(
                    "Sayısal hata: matris tekil veya kötü koşullu. Tasarım bu modeli tahmin etmeye yetmiyor "
                    "olabilir.\n\nAyrıntı: {text}").format(text=text))
    if isinstance(exc, MemoryError):
        return tr("Bellek yetersiz: daha küçük bir hesaplama deneyin.")
    if isinstance(exc, OSError):
        # a file operation that did not go through project.file_error: still Turkish (QA3 D3)
        from doe_gui.project import file_error

        return str(file_error(exc, getattr(exc, "filename", None), writing=None))
    for pat, full in _FULL:
        m = re.search(pat, text)
        if m:
            return full.format(*m.groups())
    for pat, explanation in _PATTERNS:
        if re.search(pat, text):
            return tr("{explanation}\n\nAyrıntı (motor): {text}").format(explanation=explanation, text=text)
    if isinstance(exc, (ValueError, KeyError)):
        return tr("Hesaplama yapılamadı.\n\nAyrıntı (motor): {text}").format(text=text)
    return tr("Beklenmeyen bir hata oluştu ({0}).\n\nAyrıntı: {text}").format(exc.__class__.__name__, text=text)

# Optimizasyon (2.5): the results card, the two desirability numbers and the status line. Two numbers
# describe the same optimum: the raw distance score (0 best, -100 at the limits, our wording) and the
# same result on a 0 - 1 scale (the gauge); each label says which one it is.
OPT_RESULT_TITLE = tr("Optimum sonuçları")
OPT_RESULT_CAPTION = tr("Faktörlerin en iyi ayarı ve bu ayarda tahmin edilen yanıtlar.")
OPT_RAW_LABEL = tr("Ham uzaklık puanı")
OPT_RAW_SCALE = tr("Ham puan: 0 = tüm hedefler tam karşılandı, -100 = sınırda, daha düşük = sınır dışında.")
OPT_GAUGE_LABEL = tr("İstenebilirlik (0 - 1)")
OPT_GAUGE_SCALE = tr("0 - 1 ölçeği: aynı sonuç, 1 = tüm hedefler tam karşılandı.")
OPT_POF_LABEL = tr("Hata olasılığı")
OPT_BEST_TITLE = tr("En iyi faktör ayarları")
OPT_PREDICTED_TITLE = tr("Tahmin edilen yanıtlar")
OPT_STATUS_DONE = tr("Optimum: ham uzaklık puanı {}, istenebilirlik (0 - 1) {}")
OPT_NO_RESULT = tr("Optimizasyon henüz çalıştırılmadı: 'Optimize et' düğmesine basın.")
# Çalışma tablosu (2.5): the card frame's header row
WS_CARD_TITLE = tr("Deney çalışma tablosu")
WS_CARD_COUNTS = tr("{} deney · {} faktör · {} yanıt")
# Tasarım sihirbazı (2.5): the stage header of each step
WIZARD_TITLES = (tr("Tasarımın amacı"), tr("Yanıtları tanımlayın"), tr("Faktörleri tanımlayın"), tr("Model ve tasarım seçin"), tr("Özet"))
WIZARD_STEP_COUNTER = tr("Adım {} / {}")
WIZARD_CAPTIONS = (tr("Deneyin amacına göre uygun tasarım ailesi önerilir."),
                   tr("Ölçeceğiniz yanıtları, birimlerini ve hedeflerini girin."),
                   tr("Değiştireceğiniz faktörleri ve sınırlarını girin."),
                   tr("Aday tasarımları karşılaştırın ve birini seçin."),
                   tr("Seçimi gözden geçirin; Bitir ile çalışma tablosu oluşturulur."))
# Proje Panosu (2.5): the preview section that appears once the project has data
DASH_PREVIEW_TITLE = tr("Önizleme")
DASH_PREVIEW_SHEET = tr("Çalışma tablosu (ilk {} satır)")
DASH_PREVIEW_OPT = tr("Optimizasyon özeti")
DASH_PREVIEW_OPT_BEST = tr("En iyi ayar")
DASH_PREVIEW_MORE = tr("+{} satır daha (Çalışma Tablosu sayfasında)")
DASH_PREVIEW_HEAD_RUN = tr("Deney")            # preview table: the experiment-name column header
DASH_PREVIEW_HEAD_RUN_TIP = tr("Deney Adı")     # ... and its tooltip
PREVIEW_CHART_FAILED =tr("Önizleme grafiği çizilemedi.")
PREVIEW_NO_FIT =tr("Grafik için önce Analiz sayfasında modeli uydurun.")
# the Pareto bars' hover text: the full term name, |t| and p
PARETO_BAR_TIP = "{}: |t| = {}, p = {}"
# Proje Panosu: the illustrative demo projects (demos/<key>_<tr|en>.doeproj, made by demos/generate.py).
# (key, title, one line: domain, factors, responses); the factor / run counts and the design come from the file
DEMO_SECTION_TITLE = tr("Örnek projeler")
DEMO_SECTION_TEXT = (tr("Yapay (tanıtım amaçlı) verilerle dört hazır proje. Proje arayüz dilinde açılır; model ve "
                     "optimizasyon kendiliğinden hesaplanır."))
DEMO_CARDS = (("cake", tr("Kek tarifi"), tr("Gıda: şeker, fırın sıcaklığı ve süre; kabarma, nem ve tat.")),
              ("synthesis", tr("Kimyasal sentez"), tr("Laboratuvar: sıcaklık, pH, katalizör ve süre; verim ve saflık.")),
              ("printing", tr("3B baskı"), tr("Üretim: nozul sıcaklığı, hız ve katman; dayanım ve ölçü hatası.")),
              ("coffee", tr("Kahve demleme"), tr("İçecek: öğütme, su sıcaklığı, süre ve oran; TDS ve acılık.")))
DEMO_META = tr("{} faktör · {} deney · {}")
DEMO_OPEN_LABEL = tr("Aç")
DEMO_OPEN_TIP = tr("Örnek projeyi arayüz dilinde açar (dosyası yoksa İngilizce açılır).")
# the tag on the Pano of an opened demo
DEMO_TAG = tr("Yapay örnek veri: bu proje yalnızca tanıtım amaçlıdır; veriler gerçek bir deneyden "
              "alınmamıştır.")
DEMO_RUNNING = tr("Örnek proje hesaplanıyor (model ve optimizasyon)...")
DEMO_DONE = (tr("Örnek proje hazır: model ve optimizasyon hesaplandı. Kaydetmek isterseniz Farklı kaydet ile "
             "yeni bir dosya seçin."))
DEMO_OPEN_FAILED = tr("Örnek proje açılamadı")
DEMO_CALC_FAILED = tr("Örnek proje hesaplanamadı")
# a saved project reopens with its model and optimum recomputed from the stored data (MainWindow.restore_results)
MODEL_RESTORED = tr("Model, kayıtlı veri ve ayarlarla yeniden uyduruldu.")
RESULTS_RESTORED = tr("Model ve optimum, kayıtlı veri ve ayarlarla yeniden hesaplandı.")
RESTORE_WARNINGS = tr("Model uyarıları var: Analiz sayfasında veya uyarı simgesinde okuyun.")
RESTORE_FAILED = tr("Kayıtlı model yeniden uydurulamadı; Analiz sayfasında 'Modeli uydur' ile deneyin.")
