<div align="center">

<img src="doe_gui/assets/doemetry.png" alt="Doemetry logo" width="200">

# Doemetry

**Daha az deney, daha iyi sonuç.** Ücretsiz ve açık kaynak deney tasarımı (DoE) uygulaması.<br>
**Fewer experiments, better results.** A free and open-source Design of Experiments (DoE) app.

**[İndir / Download](https://github.com/toklutimur/doemetry/releases/latest)** (Windows) · Video: **[Türkçe](https://youtu.be/w3hxmDutlME)** / **[English](https://youtu.be/VUbIBixK8X4)** · **[Kılavuz / Manual](docs/MANUAL.md)**

[Türkçe](#türkçe) · [English](#english)

</div>

---

## Türkçe

En iyi keki arıyorsun. Önce şekeri değiştiriyorsun, sonra fırın sıcaklığını… Ama ikisi birbirini etkiliyorsa en iyi
keki hiç denemeden geçebilirsin. Üstelik o ana kadar epey kek yemiş olursun 🍰

Deney tasarımı, faktörleri birlikte ve planlı değiştirerek bunu çözer. Kekte de işe yarar, laboratuvarda ve üretimde de.

![Analiz sayfası: yanıt yüzeyi, kontur ve Pareto grafikleri](packaging/screenshots/vivid/37_demo_kek_analiz.png)

### Ne yapıyor?

- **Planlar:** hangi deneyleri yapacağını söyler
- **Modeller:** hangi faktörün gerçekten önemli olduğunu gösterir
- **Optimize eder:** hedeflerine en uygun ayarları bulur

Kod yazmak gerekmez. Arayüz Türkçe, İngilizce ve Almanca. Kekleri pişirmek hâlâ sende.

| Başlangıç | Optimizasyon |
|---|---|
| ![Başlangıç sayfası](packaging/screenshots/vivid/37_demo_kek_pano.png) | ![Optimizasyon sayfası](packaging/screenshots/vivid/37_demo_kek_optimizasyon.png) |

### Başla

[`Doemetry-Setup` dosyasını indir](https://github.com/toklutimur/doemetry/releases/latest), kur ve hazır örnek
projelerden birini aç. Yönetici izni istemez, yani bilgi işlemi aramana gerek yok 😌

Yöntemi öğrenmek için:

- [27 kekle deney tasarımı](https://youtu.be/w3hxmDutlME): sıfırdan anlatım
- [9 örnek tek videoda](https://youtu.be/VS66AGv_Mj8): tabletten mancınığa, patlamış mısırdan talaşlı imalata
- [Örneklerin dosyaları](tutorials/README.md): veriler sentetik, yöntem gerçek
- [Techmann](https://www.youtube.com/@TechmannDE): eğitim videoları kanalım

Python ve komut satırı için [kılavuza](docs/MANUAL.md#komut-satırı) bak.

### Neden yaptım?

DoE'yi ilk defa ODTÜ'de lisans okurken bir araştırma görevlisinden duydum. Yıllar sonra kolay kullanılan, arkasında
ne döndüğü de görünen bir uygulama hayal ettim. Bu alandaki yazılımların çoğu pahalı, ben de oturup yaptım.

Algoritmalar [yayımlanmış literatüre](docs/MANUAL.md#kaynaklar) dayanıyor, testler de sonuçları bilinen değerlerle
karşılaştırıyor. Fikir ve kararlar benim, kodu yazarken Claude Code'dan yardım aldım 🤖

### Destek

Dene, boz, [acımadan eleştir](https://github.com/toklutimur/doemetry/issues). Beğenirsen bir ⭐ bırak, çok beğenirsen
[kahve ısmarla](https://buymeacoffee.com/toklutimur) ☕

Lisans [MIT](LICENSE). Derste veya araştırmada kullanırsan [atıf](#cite) yapman beni mutlu eder.

---

## English

You are looking for the best cake. You change the sugar, then the oven temperature… But if the two affect each other,
you can miss the best cake without ever baking it. And by then you have eaten a lot of cake 🍰

Design of Experiments solves this by changing the factors together, with a plan. It works for cakes, and also in the
lab and in production.

![Analysis page: response surface, contour and Pareto charts](packaging/screenshots/vivid/41_demo_analiz_en.png)

### What does it do?

- **Plans:** tells you which experiments to run
- **Models:** shows which factors really matter
- **Optimises:** finds the settings that best fit your goals

No coding needed. The interface speaks English, German and Turkish. Baking the cakes is still up to you.

![Start page of the app in English](packaging/screenshots/vivid/40_baslangic_en.png)

### Get started

[Download `Doemetry-Setup`](https://github.com/toklutimur/doemetry/releases/latest), install it and open one of the
example projects. It needs no admin rights, so you can leave the IT department in peace 😌

To learn the method:

- [Design of Experiments with 27 cakes](https://youtu.be/VUbIBixK8X4): from scratch
- [9 examples in one video](https://youtu.be/4OlpRRpeWNc): from tablets to catapults, from popcorn to machining
- [The example files](tutorials/README.md): the data is synthetic, the method is real
- [Techmann](https://www.youtube.com/@TechmannDE): my tutorial channel

For Python and the command line, see the [manual](docs/MANUAL.md#command-line).

### Why I made it

I first heard of DoE from a research assistant during my bachelor's at METU. Years later I imagined an app that is
easy to use and open about what happens under the hood. Most software in this field is expensive, so I made one.

The algorithms come from the [published literature](docs/MANUAL.md#references), and the tests compare the results with
known values. The idea and the decisions are mine, Claude Code helped me write the code 🤖

### Support

Try it, break it, [roast it](https://github.com/toklutimur/doemetry/issues). If you like it, leave a ⭐. If you really
like it, [buy me a coffee](https://buymeacoffee.com/toklutimur) ☕

### Cite

The licence is [MIT](LICENSE). If you use Doemetry in teaching or research, a citation would make me happy:

```bibtex
@software{tekmanli_doemetry_2026,
  author  = {Tekmanlı, Fırat},
  title   = {Doemetry},
  version = {2.2.2},
  year    = {2026},
  license = {MIT},
  url     = {https://github.com/toklutimur/doemetry}
}
```

---

<div align="center">

**Fırat Tekmanlı** · [LinkedIn](https://www.linkedin.com/in/tekmanli) · [YouTube](https://www.youtube.com/@toklutimur) · [toklutimur@gmail.com](mailto:toklutimur@gmail.com)

</div>
