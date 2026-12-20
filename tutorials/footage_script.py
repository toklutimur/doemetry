# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Fırat Tekmanlı
"""Narration for the nine tutorial videos (English, written from the scenario text in ``README.md``).

``NARRATION[<key>][<phase>]`` is a list of sentences; each sentence is one cached TTS request and is spoken
while the matching on-screen step runs (``record_footage.PHASES`` fixes the order). The data is synthetic and
the text says so once, early. No commercial package, brand, company or person is named
(``tests/test_record_footage.py`` runs the repo's forbidden-names guard over this text).
"""

from __future__ import annotations

PHASES = ("intro", "objective", "responses", "factors", "design", "data", "fit", "optimum", "outro")

NARRATION: dict[str, dict[str, list[str]]] = {
    "tablet": {
        "intro": [
            "Welcome to Doemetry. In this first tutorial we ask a simple kitchen-table question: under which conditions does an effervescent tablet dissolve fastest?",
            "A quick note: all numbers in this video are synthetic. They were generated for the tutorial, they are not real measurements.",
        ],
        "objective": [
            "We start a new design. Because we only want to understand a few factors and their interaction, we choose system characterization as the goal.",
        ],
        "responses": [
            "The response is the dissolve time in seconds, measured with a stopwatch until the last fizz is gone. We want it as small as possible, so the goal is minimize, with a target of thirty seconds and an upper limit of one hundred and twenty.",
        ],
        "factors": [
            "Now the factors. Water temperature runs from ten to fifty degrees, and water volume from one hundred to three hundred milliliters.",
            "Stirring is a categorical factor with two levels, no and yes.",
        ],
        "design": [
            "The wizard compares candidate designs. We take the full factorial: all eight corner combinations, plus three centre points that show how repeatable the measurement is.",
            "That makes eleven runs in random order. We finish the wizard and the worksheet opens.",
        ],
        "data": [
            "Now we enter the results of each run into the worksheet, one dissolve time per row.",
        ],
        "fit": [
            "On the analysis page we fit the model. Doemetry keeps only the terms that matter.",
            "Temperature, volume, stirring and the interaction of temperature with stirring remain. R squared is about zero point nine nine six, so the model explains the data very well.",
        ],
        "optimum": [
            "On the optimization page we ask for the best settings.",
            "The optimum is fifty degrees, three hundred milliliters, with stirring: the tablet dissolves in about forty-two seconds.",
        ],
        "outro": [
            "In a real experiment you would now run a confirmation test at these settings. That is the whole loop: question, design, data, model, optimum.",
        ],
    },
    "helicopter_screening": {
        "intro": [
            "In this tutorial we screen the factors of a paper helicopter: which design features really change the flight time?",
            "All numbers shown are synthetic, generated for the tutorial.",
        ],
        "objective": [
            "The first goal is screening, so we pick the screening objective in the wizard.",
        ],
        "responses": [
            "The response is the flight time in seconds. Longer is better, so we maximize it, from a minimum of one and a half seconds to a target of three.",
        ],
        "factors": [
            "There are five factors: wing length, body length and body width, plus two categorical ones, the paper weight and a paper clip.",
        ],
        "design": [
            "Five factors with all combinations would need thirty-two helicopters. A half fraction needs only sixteen and still separates all main effects.",
            "We choose the fractional factorial and use the linear model, because an interaction model would have as many unknowns as runs.",
        ],
        "data": [
            "We enter the sixteen flight times into the worksheet.",
        ],
        "fit": [
            "We fit the model. Doemetry thins it automatically: wing length, body length, paper and clip stay, and body width is dropped.",
            "R squared is about zero point nine seven six.",
        ],
        "optimum": [
            "The optimization page points the same way: the longest wings, the shortest body, the lighter paper and no clip give the longest flight, about three seconds. The next tutorial refines this with a response surface.",
        ],
        "outro": [
            "Screening told us which factors matter, with only sixteen runs.",
        ],
    },
    "helicopter_ccd": {
        "intro": [
            "This tutorial continues the helicopter story. Screening said longer wings are better, but wings that are too long flutter. So where is the sweet spot?",
            "The data is synthetic, made for this tutorial.",
        ],
        "objective": [
            "To find an optimum we need curvature, so we choose optimization, also called response surface methodology.",
        ],
        "responses": [
            "The response is again the flight time. We maximize it, from two and a half seconds up to a target of three point two.",
        ],
        "factors": [
            "Only the two important factors remain: wing length from eight to twelve centimeters and body length from four to eight.",
        ],
        "design": [
            "With two factors the wizard recommends the face-centred design. We pick the circumscribed central composite design from the alternative group instead, and use four centre points.",
            "Its axial points are rotatable, which gives twelve helicopters.",
        ],
        "data": [
            "We type the twelve measured flight times into the worksheet.",
        ],
        "fit": [
            "The quadratic model fits with an R squared of about zero point nine eight nine. The square terms capture the curvature we expected.",
        ],
        "optimum": [
            "The optimum is a wing of about eleven point two centimeters and a body of five point four, for a flight time of about two point nine six seconds.",
            "The contour plot shows the ridge around this point.",
        ],
        "outro": [
            "The next step would be a confirmation flight at exactly these dimensions.",
        ],
    },
    "catapult": {
        "intro": [
            "Today we want to hit a target: land a ball exactly two hundred and fifty centimeters away with a catapult, and make the shots repeatable.",
            "The data in this video is synthetic.",
        ],
        "objective": [
            "We choose optimization, because we need a model that predicts the distance.",
        ],
        "responses": [
            "The response is the distance in centimeters. This time the goal is not maximize or minimize but target: two hundred and fifty, with a tolerance from two hundred thirty-five to two hundred sixty-five.",
        ],
        "factors": [
            "The factors are the pull-back angle from one hundred to one hundred sixty degrees, the band hole and the pin position, both from one to four.",
        ],
        "design": [
            "We use the face-centred central composite design. It has only three levels per factor, so hole and pin stay whole numbers.",
            "With three centre points that is seventeen shots.",
        ],
        "data": [
            "We enter the seventeen measured distances.",
        ],
        "fit": [
            "The quadratic model reaches an R squared of about zero point nine nine seven.",
        ],
        "optimum": [
            "In the optimizer we also tell Doemetry that we can only set the angle by hand to within about three degrees. This switches on the Monte Carlo analysis.",
            "The optimum is about one hundred thirty-seven degrees, hole two point seven, pin two point four, giving two hundred and fifty centimeters. The Monte Carlo result says that, with the angle set to within three degrees, the chance of missing the target is only about two and a half percent.",
        ],
        "outro": [
            "Round the hole and pin to whole numbers, let the app predict that point, then fire a confirmation shot.",
        ],
    },
    "popcorn": {
        "intro": [
            "Microwave popcorn: we want the fewest unpopped kernels and the least burning. Those two goals pull in opposite directions.",
            "The numbers are synthetic, generated for the tutorial.",
        ],
        "objective": [
            "We choose optimization, because we have two responses to balance.",
        ],
        "responses": [
            "The first response is the percentage of popped kernels, which we maximize. The second is a burnt score from zero to ten, which we minimize.",
        ],
        "factors": [
            "The factors are the time from one hundred twenty to two hundred forty seconds, the power from sixty to one hundred percent, and the oil from zero to fifteen milliliters.",
        ],
        "design": [
            "The Box-Behnken design needs no extreme corner runs, which suits a microwave. With three centre points it is fifteen batches.",
        ],
        "data": [
            "We enter both responses for every batch.",
        ],
        "fit": [
            "Doemetry fits one model for each response. R squared is about zero point nine nine three for popped kernels and zero point nine nine eight for the burnt score.",
        ],
        "optimum": [
            "The optimizer combines both goals with desirability. The compromise is about one hundred seventy-seven seconds at seventy-eight percent power with fifteen milliliters of oil.",
            "That gives about eighty-seven percent popped and a burnt score of about one point nine five.",
        ],
        "outro": [
            "More time pops more kernels but burns more: desirability finds the best compromise.",
        ],
    },
    "cookies": {
        "intro": [
            "This is the advanced tutorial: cookies with a categorical factor and a constraint on the experimental region.",
            "All data is synthetic.",
        ],
        "objective": [
            "We choose optimization.",
        ],
        "responses": [
            "Two responses: the cookie diameter, with a target of eight centimeters, and the taste score, which we maximize.",
        ],
        "factors": [
            "The fat has three levels: butter, margarine and coconut oil. Then sugar, oven temperature and bake time.",
            "Too hot and too long burns the cookies, so we add a constraint: zero point one times the oven temperature plus the bake time must not exceed thirty-two.",
        ],
        "design": [
            "That constraint rules out classic designs, so we use a D-optimal design. A full quadratic model with a three-level factor has eighteen parameters, so we ask for twenty-six runs and no centre points.",
        ],
        "data": [
            "We enter the diameter and taste of all twenty-six trays.",
        ],
        "fit": [
            "Both models fit well: R squared about zero point nine six four for diameter and zero point nine eight for taste.",
        ],
        "optimum": [
            "The optimizer respects the constraint. The best cookie uses butter, about one hundred twenty-eight grams of sugar, one hundred seventy-six degrees and twelve minutes.",
            "Diameter is eight centimeters and taste is eight.",
        ],
        "outro": [
            "A constrained, mixed design handled in one wizard.",
        ],
    },
    "cress": {
        "intro": [
            "Which of seven candidate factors really affects the germination of cress? We screen them all in just twelve dishes.",
            "The data is synthetic, generated for this tutorial.",
        ],
        "objective": [
            "The objective is screening.",
        ],
        "responses": [
            "The response is the germination percentage after seventy-two hours. More is better.",
        ],
        "factors": [
            "Seven factors: water per day, light, temperature, surface, pre-soak time, seed count and cover. Four of them are categorical.",
        ],
        "design": [
            "The wizard recommends a sixteen-run fractional factorial, but a Plackett-Burman design needs only twelve. We pick it from the alternative group, with no centre points.",
            "Seven factors plus the constant make eight unknowns, so this design is saturated: there is no spare run to estimate noise.",
        ],
        "data": [
            "We enter the twelve germination percentages.",
        ],
        "fit": [
            "After fitting, Doemetry keeps four active factors: water, temperature, soak and cover. The other three are dropped. R squared is about zero point nine nine.",
        ],
        "optimum": [
            "The optimizer shows the settings for the highest germination using only the factors that matter.",
        ],
        "outro": [
            "Twelve dishes were enough to screen seven factors.",
        ],
    },
    "turning": {
        "intro": [
            "An industrial example: surface roughness in turning. A good finish usually means slow cutting, but we also want productivity.",
            "The data here is entirely synthetic.",
        ],
        "objective": [
            "We choose optimization.",
        ],
        "responses": [
            "The first response is the roughness, Ra, which we minimize. The second is the metal removal rate, which is not measured at all: it is a formula, cutting speed times feed times depth of cut. We type the formula right here, and we maximize it.",
        ],
        "factors": [
            "The factors are the cutting speed from one hundred to three hundred meters per minute, the feed from zero point zero five to zero point two five, and the depth of cut from half a millimeter to one and a half.",
        ],
        "design": [
            "A Box-Behnken design with three centre points gives fifteen runs.",
        ],
        "data": [
            "The worksheet already computes the removal rate from the formula, so we only enter the roughness values.",
        ],
        "fit": [
            "The roughness model has an R squared of about zero point nine nine nine. The removal rate needs no model: it is exact.",
        ],
        "optimum": [
            "The optimum is a cutting speed of three hundred, a feed of about zero point zero nine four and a depth of one and a half millimeters.",
            "The roughness is about zero point seven five, and the removal rate is evaluated from the formula: about forty-two point five.",
        ],
        "outro": [
            "Because the removal rate depends on the factors only, the optimizer evaluates the formula exactly instead of using a fitted model.",
        ],
    },
    # The cake is the general-audience video: the motion-graphics explainer (``EXPLAINER``) comes first and says
    # "synthetic" once, in its hook; these phases are the app part that follows it.
    "cake": {
        "intro": [
            "Now let's do it for real in Doemetry, starting from a blank project. We open the design wizard.",
        ],
        "objective": [
            "We want the best settings, so the goal is optimization.",
        ],
        "responses": [
            "First the two things we measure. Taste is a panel score from one to ten, and height is in centimeters. We want both as high as possible.",
        ],
        "factors": [
            "Then the four knobs: sugar from one hundred to two hundred grams, butter from sixty to one hundred forty grams, oven temperature from one hundred sixty to two hundred degrees, and bake time from twenty-five to forty-five minutes.",
        ],
        "design": [
            "The wizard offers designs that can see curves and interactions. We pick the face-centred central composite design, with the middle recipe baked three times.",
            "That is twenty-seven bakes, in random order.",
        ],
        "data": [
            "After baking, we type each cake's taste score and height into the worksheet.",
            "Each row is one cake, baked in the random order the design gave us, so a slowly warming kitchen or a tired taster cannot pass for an effect.",
            "Some cakes come out flat or dry, others tall and tender. Those differences are exactly what the model will learn from.",
            "Three of the rows are the same middle recipe. How much those three cakes differ tells us how noisy our tasting is.",
            "And if a cake had failed for a silly reason, like a dropped tray, we would simply leave that row out.",
        ],
        "fit": [
            "We fit the model. Doemetry keeps only the terms that matter, including the two pairs that work together: sugar with oven temperature, and oven temperature with bake time.",
            "R squared is about zero point nine nine for taste and zero point nine eight for height.",
        ],
        "optimum": [
            "Finally, we ask for the recipe that balances both goals. Doemetry searches the whole region, not just the twenty-seven recipes we baked.",
            "About one hundred forty-one grams of sugar, ninety-three grams of butter, one hundred eighty-eight degrees, and thirty-six minutes in the oven.",
        ],
        "outro": [
            "Let's write that down.",
        ],
    },
}

# The scenario whose video opens with the motion-graphics explainer (``record_footage.record_explained``).
EXPLAINER_KEY = "cake"

# The motion-graphics scenes of the cake video (``tutorials/motion_graphics.py``), in playing order. "app" marks
# where the recorded app part (``NARRATION["cake"]``) goes; every other key is one rendered scene.
EXPLAINER_ORDER = ("hook", "ofat", "factors", "design", "model", "app", "card")

EXPLAINER: dict[str, list[str]] = {
    "hook": [
        "Here is a simple question with a surprisingly tricky answer: what is the best recipe for a cake?",
        "Every number in this video is synthetic, made up for the tutorial, but the method is real.",
    ],
    "ofat": [
        "Most of us test one thing at a time. We start from our usual recipe, with a cool oven, and change only the sugar. More sugar tastes better, so we keep the sweetest cake.",
        "Then, with that sugar fixed, we change only the oven temperature, and pick the best one.",
        "It feels thorough. But now lift the fog. Sugar and heat work together: sugar browns faster in a hot oven. The tastiest cake, with less sugar and a hotter oven, was never even tried.",
    ],
    "factors": [
        "So let's be systematic. There are four knobs we can turn: sugar, butter, oven temperature and bake time, each with a sensible range for a home kitchen.",
        "And there are two things we judge: how good it tastes, scored by a tasting panel from one to ten, and how high it rises, measured with a ruler.",
    ],
    "design": [
        "Testing every combination would take hundreds of bakes. A designed experiment picks a smart set instead: the corners of the ranges, the middle of each side, and the middle recipe a few times.",
        "That is just twenty-seven cakes.",
    ],
    "model": [
        "From those twenty-seven results, a model learns how taste and height respond to every knob, curves and interactions included.",
        "The fog is gone. We can see the whole map, and the best balance of both goals is marked.",
        "Because we also want a tall cake, it sits a little away from the tastiest spot: a touch less taste, a bit more height, and still tastier than one at a time.",
    ],
    "card": [
        "So here is our recipe card: the best balance of taste and height, with a predicted taste of about seven point seven and a height of about six point one centimeters.",
        "Bake it once more to confirm it, and enjoy.",
    ],
}


# ------------------------------------------------------------------------------------------------ Turkish
# The Turkish narration (``record_footage.py --lang tr``). Same keys, phases and sentence counts as ``NARRATION`` /
# ``EXPLAINER`` (``tests/test_record_footage.py`` enforces it), so every sentence stays aligned with its on-screen step.
# The text is read by a cloned voice, so it is written for the ear: every number as Turkish words (a decimal is read
# digit by digit: "sıfır virgül dokuz dokuz altı"), no digits or symbols, no unit abbreviations, and foreign names as
# they are pronounced ("Boks-Benken", "Plaket-Börmen", "Monte Karlo", "de-optimal"). The only Latin letter left
# is "R" of "R kare" and the product name "Doemetry" (``tests/test_record_footage.py`` keeps that allow-list short).
# Button, page and menu names are the Turkish UI wording of ``doe_gui`` (the source language of the app).

NARRATION_TR: dict[str, dict[str, list[str]]] = {
    "tablet": {
        "intro": [
            "Doemetry uygulamasına hoş geldiniz. Bu ilk eğitimde mutfak masasından basit bir soru soruyoruz: köpüren bir tablet hangi koşullarda en hızlı çözünür?",
            "Küçük bir not: bu videodaki bütün sayılar sentetiktir. Eğitim için üretildiler, gerçek ölçümler değiller.",
        ],
        "objective": [
            "Yeni bir tasarım başlatıyoruz. Yalnızca birkaç faktörü ve etkileşimini anlamak istediğimiz için amaç olarak sistem karakterizasyonunu seçiyoruz.",
        ],
        "responses": [
            "Yanıt, çözünme süresi: son köpürme bitene kadar kronometreyle saniye cinsinden ölçülüyor. Bunun olabildiğince küçük olmasını istiyoruz, bu yüzden amaç Minimize; hedef otuz saniye, üst sınır yüz yirmi saniye.",
        ],
        "factors": [
            "Şimdi faktörler. Su sıcaklığı on ile elli santigrat derece arasında, su hacmi de yüz ile üç yüz mililitre arasında değişiyor.",
            "Karıştırma, hayır ve evet olmak üzere iki seviyeli nitel bir faktör.",
        ],
        "design": [
            "Sihirbaz aday tasarımları karşılaştırıyor. Biz tam faktöriyeli seçiyoruz: sekiz köşe kombinasyonunun hepsi, bir de ölçümün ne kadar tekrarlanabilir olduğunu gösteren üç merkez noktası.",
            "Böylece rastgele sırada on bir deney oluyor. Sihirbazı bitiriyoruz ve çalışma tablosu açılıyor.",
        ],
        "data": [
            "Şimdi her deneyin sonucunu çalışma tablosuna giriyoruz, her satıra bir çözünme süresi.",
        ],
        "fit": [
            "Analiz sayfasında modeli uyduruyoruz. Doemetry yalnızca önemli terimleri tutuyor.",
            "Sıcaklık, hacim, karıştırma ve sıcaklıkla karıştırmanın etkileşimi kalıyor. R kare yaklaşık sıfır virgül dokuz dokuz altı; yani model veriyi çok iyi açıklıyor.",
        ],
        "optimum": [
            "Optimizasyon sayfasında en iyi ayarları istiyoruz.",
            "Optimum elli santigrat derece, üç yüz mililitre ve karıştırarak: tablet yaklaşık kırk iki saniyede çözünüyor.",
        ],
        "outro": [
            "Gerçek bir deneyde şimdi bu ayarlarda bir doğrulama deneyi yapardınız. Bütün döngü bu: soru, tasarım, veri, model, optimum.",
        ],
    },
    "helicopter_screening": {
        "intro": [
            "Bu eğitimde bir kâğıt helikopterin faktörlerini eliyoruz: hangi tasarım özellikleri uçuş süresini gerçekten değiştiriyor?",
            "Gösterilen bütün sayılar sentetiktir, eğitim için üretildi.",
        ],
        "objective": [
            "İlk amaç tarama, bu yüzden sihirbazda tarama amacını seçiyoruz.",
        ],
        "responses": [
            "Yanıt, saniye cinsinden uçuş süresi. Uzun olması iyi, bu yüzden maksimize ediyoruz: alt sınır bir virgül beş saniye, hedef üç saniye.",
        ],
        "factors": [
            "Beş faktör var: kanat uzunluğu, gövde uzunluğu ve gövde genişliği; bir de iki nitel faktör, kâğıt ağırlığı ve ataş.",
        ],
        "design": [
            "Beş faktörün bütün kombinasyonları otuz iki helikopter isterdi. Yarım kesir yalnızca on altı helikopter istiyor ve yine de bütün ana etkileri ayırıyor.",
            "Kesirli faktöriyeli seçiyor ve doğrusal modeli kullanıyoruz, çünkü etkileşimli modelde bilinmeyen sayısı deney sayısı kadar olurdu.",
        ],
        "data": [
            "On altı uçuş süresini çalışma tablosuna giriyoruz.",
        ],
        "fit": [
            "Modeli uyduruyoruz. Doemetry onu kendiliğinden inceltiyor: kanat uzunluğu, gövde uzunluğu, kâğıt ve ataş kalıyor, gövde genişliği çıkıyor.",
            "R kare yaklaşık sıfır virgül dokuz yedi altı.",
        ],
        "optimum": [
            "Optimizasyon sayfası da aynı yönü gösteriyor: en uzun kanat, en kısa gövde, hafif kâğıt ve ataşsız tasarım en uzun uçuşu veriyor, yaklaşık üç saniye. Bir sonraki eğitim bunu bir yanıt yüzeyiyle inceltiyor.",
        ],
        "outro": [
            "Tarama, yalnızca on altı deneyle hangi faktörlerin önemli olduğunu söyledi.",
        ],
    },
    "helicopter_ccd": {
        "intro": [
            "Bu eğitim helikopter hikâyesinin devamı. Tarama, uzun kanatların daha iyi olduğunu söyledi, ama çok uzun kanatlar çırpınıyor. Peki tatlı nokta nerede?",
            "Veri sentetiktir, bu eğitim için üretildi.",
        ],
        "objective": [
            "Optimum bulmak için eğriliğe ihtiyacımız var, bu yüzden yanıt yüzeyi yöntemi de denen optimizasyonu seçiyoruz.",
        ],
        "responses": [
            "Yanıt yine uçuş süresi. Maksimize ediyoruz: iki virgül beş saniyeden, hedef olan üç virgül iki saniyeye kadar.",
        ],
        "factors": [
            "Yalnızca iki önemli faktör kalıyor: sekiz ile on iki santimetre arasında kanat uzunluğu, dört ile sekiz arasında gövde uzunluğu.",
        ],
        "design": [
            "İki faktörde sihirbaz yüzey merkezli tasarımı öneriyor. Biz bunun yerine alternatif gruptan dairesel merkezi kompozit tasarımı seçiyor ve dört merkez noktası kullanıyoruz.",
            "Eksenel noktaları döndürülebilir; bu da on iki helikopter ediyor.",
        ],
        "data": [
            "Ölçülen on iki uçuş süresini çalışma tablosuna yazıyoruz.",
        ],
        "fit": [
            "Kuadratik model, R kare yaklaşık sıfır virgül dokuz sekiz dokuz ile uyuyor. Kare terimleri beklediğimiz eğriliği yakalıyor.",
        ],
        "optimum": [
            "Optimum, yaklaşık on bir virgül iki santimetre kanat ve beş virgül dört gövde; uçuş süresi yaklaşık iki virgül dokuz altı saniye.",
            "Kontur grafiği bu noktanın çevresindeki sırtı gösteriyor.",
        ],
        "outro": [
            "Sonraki adım, tam bu ölçülerde bir doğrulama uçuşu olurdu.",
        ],
    },
    "catapult": {
        "intro": [
            "Bugün bir hedefi vurmak istiyoruz: bir mancınıkla topu tam iki yüz elli santimetre öteye düşürmek ve atışları tekrarlanabilir yapmak.",
            "Bu videodaki veri sentetiktir.",
        ],
        "objective": [
            "Mesafeyi tahmin eden bir modele ihtiyacımız olduğu için optimizasyonu seçiyoruz.",
        ],
        "responses": [
            "Yanıt, santimetre cinsinden mesafe. Bu kez amaç maksimize ya da minimize değil, hedef: iki yüz elli; tolerans iki yüz otuz beşten iki yüz altmış beşe kadar.",
        ],
        "factors": [
            "Faktörler: yüz ile yüz altmış derece arasında geri çekme açısı, bir ile dört arasında lastik deliği ve pim konumu.",
        ],
        "design": [
            "Yüzey merkezli merkezi kompozit tasarımı kullanıyoruz. Faktör başına yalnızca üç seviyesi var, bu yüzden delik ve pim tam sayı kalıyor.",
            "Üç merkez noktasıyla bu on yedi atış ediyor.",
        ],
        "data": [
            "Ölçülen on yedi mesafeyi giriyoruz.",
        ],
        "fit": [
            "Kuadratik model, R kare yaklaşık sıfır virgül dokuz dokuz yedi değerine ulaşıyor.",
        ],
        "optimum": [
            "Optimizasyonda uygulamaya, açıyı elle ancak yaklaşık üç derece hassasiyetle ayarlayabildiğimizi de söylüyoruz. Bu, Monte Karlo analizini açıyor.",
            "Optimum yaklaşık yüz otuz yedi derece, delik iki virgül yedi, pim iki virgül dört; sonuç iki yüz elli santimetre. Monte Karlo sonucuna göre açı üç derece içinde ayarlandığında hedefi ıskalama olasılığı yalnızca yaklaşık yüzde iki buçuk.",
        ],
        "outro": [
            "Deliği ve pimi tam sayıya yuvarlayın, uygulamaya o noktayı tahmin ettirin, sonra bir doğrulama atışı yapın.",
        ],
    },
    "popcorn": {
        "intro": [
            "Mikrodalgada patlamış mısır: en az patlamamış tane ve en az yanma istiyoruz. Bu iki hedef zıt yönlere çekiyor.",
            "Sayılar sentetiktir, eğitim için üretildi.",
        ],
        "objective": [
            "İki yanıtı dengelememiz gerektiği için optimizasyonu seçiyoruz.",
        ],
        "responses": [
            "İlk yanıt, maksimize ettiğimiz patlayan tane yüzdesi. İkincisi, minimize ettiğimiz, sıfırdan ona kadar bir yanık puanı.",
        ],
        "factors": [
            "Faktörler: yüz yirmi ile iki yüz kırk saniye arasında süre, yüzde altmış ile yüz arasında güç ve sıfır ile on beş mililitre arasında yağ.",
        ],
        "design": [
            "Boks-Benken tasarımı uç köşe deneyleri istemez, bu da mikrodalgaya uygun. Üç merkez noktasıyla on beş parti ediyor.",
        ],
        "data": [
            "Her parti için iki yanıtı da giriyoruz.",
        ],
        "fit": [
            "Doemetry her yanıt için ayrı bir model uyduruyor. R kare, patlayan tane için yaklaşık sıfır virgül dokuz dokuz üç, yanık puanı için sıfır virgül dokuz dokuz sekiz.",
        ],
        "optimum": [
            "Optimize edici iki hedefi istenebilirlikle birleştiriyor. Uzlaşma, yaklaşık yüz yetmiş yedi saniye, yüzde yetmiş sekiz güç ve on beş mililitre yağ.",
            "Bu, yaklaşık yüzde seksen yedi patlayan tane ve yaklaşık bir virgül dokuz beş yanık puanı demek.",
        ],
        "outro": [
            "Daha uzun süre daha çok tane patlatır ama daha çok da yakar: istenebilirlik en iyi uzlaşmayı bulur.",
        ],
    },
    "cookies": {
        "intro": [
            "Bu ileri düzey eğitim: nitel bir faktörü ve deney bölgesinde bir kısıtı olan kurabiyeler.",
            "Bütün veri sentetiktir.",
        ],
        "objective": [
            "Optimizasyonu seçiyoruz.",
        ],
        "responses": [
            "İki yanıt: hedefi sekiz santimetre olan kurabiye çapı ve maksimize ettiğimiz lezzet puanı.",
        ],
        "factors": [
            "Yağın üç seviyesi var: tereyağı, margarin ve hindistan cevizi yağı. Sonra şeker, fırın sıcaklığı ve pişirme süresi.",
            "Çok sıcak ve çok uzun kurabiyeleri yakar, bu yüzden bir kısıt ekliyoruz: sıfır virgül bir çarpı fırın sıcaklığı artı pişirme süresi, otuz ikiyi geçmemeli.",
        ],
        "design": [
            "Bu kısıt klasik tasarımları eliyor, bu yüzden de-optimal bir tasarım kullanıyoruz. Üç seviyeli bir faktörü olan tam kuadratik modelin on sekiz parametresi var, bu yüzden yirmi altı deney istiyoruz, merkez noktası yok.",
        ],
        "data": [
            "Yirmi altı tepsinin çapını ve lezzetini giriyoruz.",
        ],
        "fit": [
            "İki model de iyi uyuyor: R kare çap için yaklaşık sıfır virgül dokuz altı dört, lezzet için sıfır virgül dokuz sekiz.",
        ],
        "optimum": [
            "Optimize edici kısıta uyuyor. En iyi kurabiye tereyağı, yaklaşık yüz yirmi sekiz gram şeker, yüz yetmiş altı derece ve on iki dakika kullanıyor.",
            "Çap sekiz santimetre, lezzet de sekiz.",
        ],
        "outro": [
            "Kısıtlı, karma bir tasarım tek bir sihirbazda halloldu.",
        ],
    },
    "cress": {
        "intro": [
            "Yedi aday faktörden hangisi tere çimlenmesini gerçekten etkiliyor? Hepsini yalnızca on iki kapta eliyoruz.",
            "Veri sentetiktir, bu eğitim için üretildi.",
        ],
        "objective": [
            "Amaç tarama.",
        ],
        "responses": [
            "Yanıt, yetmiş iki saat sonraki çimlenme yüzdesi. Ne kadar çoksa o kadar iyi.",
        ],
        "factors": [
            "Yedi faktör: günlük su, ışık, sıcaklık, yüzey, ön ıslatma süresi, tohum sayısı ve örtü. Bunlardan dördü nitel.",
        ],
        "design": [
            "Sihirbaz on altı deneyli bir kesirli faktöriyel öneriyor, ama Plaket-Börmen tasarımı yalnızca on iki deney istiyor. Onu alternatif gruptan seçiyoruz, merkez noktası olmadan.",
            "Yedi faktör ile sabit terim sekiz bilinmeyen eder, yani bu tasarım doygun: gürültüyü tahmin etmek için artık deney yok.",
        ],
        "data": [
            "On iki çimlenme yüzdesini giriyoruz.",
        ],
        "fit": [
            "Uydurmadan sonra Doemetry dört etkin faktörü tutuyor: su, sıcaklık, ıslatma ve örtü. Diğer üçü çıkıyor. R kare yaklaşık sıfır virgül dokuz dokuz.",
        ],
        "optimum": [
            "Optimize edici, yalnızca önemli faktörleri kullanarak en yüksek çimlenme için ayarları gösteriyor.",
        ],
        "outro": [
            "Yedi faktörü elemek için on iki kap yetti.",
        ],
    },
    "turning": {
        "intro": [
            "Endüstriyel bir örnek: tornalamada yüzey pürüzlülüğü. İyi bir yüzey genellikle yavaş kesme demektir, ama verimlilik de istiyoruz.",
            "Buradaki veri tamamen sentetiktir.",
        ],
        "objective": [
            "Optimizasyonu seçiyoruz.",
        ],
        "responses": [
            "İlk yanıt, minimize ettiğimiz yüzey pürüzlülüğü. İkincisi, talaş kaldırma hızı, hiç ölçülmüyor: bir formül, kesme hızı çarpı ilerleme çarpı kesme derinliği. Formülü tam burada yazıyoruz ve onu maksimize ediyoruz.",
        ],
        "factors": [
            "Faktörler: dakikada yüz ile üç yüz metre arasında kesme hızı, sıfır virgül sıfır beş ile sıfır virgül iki beş arasında ilerleme ve yarım milimetreden bir buçuk milimetreye kesme derinliği.",
        ],
        "design": [
            "Üç merkez noktalı bir Boks-Benken tasarımı on beş deney veriyor.",
        ],
        "data": [
            "Çalışma tablosu kaldırma hızını formülden zaten hesaplıyor, biz yalnızca pürüzlülük değerlerini giriyoruz.",
        ],
        "fit": [
            "Pürüzlülük modelinin R karesi yaklaşık sıfır virgül dokuz dokuz dokuz. Kaldırma hızı model istemiyor: tam olarak biliniyor.",
        ],
        "optimum": [
            "Optimum, üç yüz kesme hızı, yaklaşık sıfır virgül sıfır dokuz dört ilerleme ve bir buçuk milimetre derinlik.",
            "Pürüzlülük yaklaşık sıfır virgül yedi beş, kaldırma hızı ise formülden hesaplanıyor: yaklaşık kırk iki virgül beş.",
        ],
        "outro": [
            "Kaldırma hızı yalnızca faktörlere bağlı olduğu için optimize edici, uydurulmuş bir model yerine formülü tam olarak hesaplıyor.",
        ],
    },
    "cake": {
        "intro": [
            "Şimdi bunu Doemetry uygulamasında gerçekten yapalım, boş bir projeden başlayarak. Tasarım sihirbazını açıyoruz.",
        ],
        "objective": [
            "En iyi ayarları istiyoruz, yani amaç optimizasyon.",
        ],
        "responses": [
            "Önce ölçtüğümüz iki şey. Lezzet, bir ile on arasında bir panel puanı, yükseklik santimetre cinsinden. İkisinin de olabildiğince yüksek olmasını istiyoruz.",
        ],
        "factors": [
            "Sonra dört düğme: yüz ile iki yüz gram arasında şeker, altmış ile yüz kırk gram arasında tereyağı, yüz altmış ile iki yüz derece arasında fırın sıcaklığı ve yirmi beş ile kırk beş dakika arasında pişirme süresi.",
        ],
        "design": [
            "Sihirbaz, eğrileri ve etkileşimleri görebilen tasarımlar sunuyor. Biz yüzey merkezli merkezi kompozit tasarımı seçiyoruz, orta tarifi üç kez pişirerek.",
            "Bu, rastgele sırada yirmi yedi pişirme ediyor.",
        ],
        "data": [
            "Pişirdikten sonra her pastanın lezzet puanını ve yüksekliğini çalışma tablosuna yazıyoruz.",
            "Her satır bir pasta, tasarımın verdiği rastgele sırayla pişirildi; böylece yavaş ısınan bir mutfak ya da yorulan bir tadıcı etki gibi görünemez.",
            "Bazı pastalar yassı ya da kuru çıkıyor, bazıları yüksek ve yumuşak. Modelin öğreneceği tam da bu farklar.",
            "Satırlardan üçü aynı orta tarif. Bu üç pastanın ne kadar farklı olduğu, tadımımızın ne kadar gürültülü olduğunu söyler.",
            "Ve bir pasta, tepsiyi düşürmek gibi saçma bir nedenle bozulsaydı, o satırı basitçe dışarıda bırakırdık.",
        ],
        "fit": [
            "Modeli uyduruyoruz. Doemetry yalnızca önemli terimleri tutuyor; birlikte çalışan iki çift de dahil: şeker ile fırın sıcaklığı, fırın sıcaklığı ile pişirme süresi.",
            "R kare lezzet için yaklaşık sıfır virgül dokuz dokuz, yükseklik için sıfır virgül dokuz sekiz.",
        ],
        "optimum": [
            "Son olarak iki hedefi dengeleyen tarifi istiyoruz. Doemetry yalnızca pişirdiğimiz yirmi yedi tarife değil, bütün bölgeye bakıyor.",
            "Yaklaşık yüz kırk bir gram şeker, doksan üç gram tereyağı, yüz seksen sekiz derece ve fırında otuz altı dakika.",
        ],
        "outro": [
            "Bunu not edelim.",
        ],
    },
}

EXPLAINER_TR: dict[str, list[str]] = {
    "hook": [
        "İşte basit ama şaşırtıcı derecede zor bir soru: en iyi kek tarifi nedir?",
        "Bu videodaki her sayı sentetiktir, eğitim için uydurulmuştur, ama yöntem gerçek.",
    ],
    "ofat": [
        "Çoğumuz her seferinde yalnızca bir şeyi dener. Her zamanki tarifimizle, serin bir fırınla başlar ve yalnızca şekeri değiştiririz. Daha çok şeker daha lezzetli, o yüzden en tatlı keki tutarız.",
        "Sonra şekeri sabitleyip yalnızca fırın sıcaklığını değiştirir ve en iyisini seçeriz.",
        "Kapsamlı görünüyor. Ama şimdi sisi kaldıralım. Şeker ve ısı birlikte çalışır: şeker sıcak fırında daha çabuk kızarır. Daha az şekerli ve daha sıcak fırınlı en lezzetli kek hiç denenmedi bile.",
    ],
    "factors": [
        "Öyleyse sistemli olalım. Çevirebileceğimiz dört düğme var: şeker, tereyağı, fırın sıcaklığı ve pişirme süresi; her birinin ev mutfağı için makul bir aralığı var.",
        "Bir de yargıladığımız iki şey var: lezzetin ne kadar iyi olduğu, bir tadım paneli tarafından birden ona puanlanıyor; ve ne kadar kabardığı, cetvelle ölçülüyor.",
    ],
    "design": [
        "Her kombinasyonu denemek yüzlerce pişirme sürerdi. Tasarlanmış bir deney bunun yerine akıllı bir küme seçer: aralıkların köşeleri, her kenarın ortası ve orta tarifin birkaç kez tekrarı.",
        "Bu yalnızca yirmi yedi kek.",
    ],
    "model": [
        "Bu yirmi yedi sonuçtan bir model, lezzet ve yüksekliğin her düğmeye nasıl tepki verdiğini öğrenir; eğriler ve etkileşimler dahil.",
        "Sis dağıldı. Bütün haritayı görebiliyoruz ve iki hedefin en iyi dengesi işaretli.",
        "Yüksek bir kek de istediğimiz için, en lezzetli noktadan biraz uzakta duruyor: biraz daha az lezzet, biraz daha çok yükseklik ve yine de her seferinde bir şey denemekten daha lezzetli.",
    ],
    "card": [
        "İşte tarif kartımız: lezzet ve yüksekliğin en iyi dengesi, tahmini lezzet yaklaşık yedi virgül yedi ve yükseklik yaklaşık altı virgül bir santimetre.",
        "Doğrulamak için bir kez daha pişirin ve afiyet olsun.",
    ],
}
