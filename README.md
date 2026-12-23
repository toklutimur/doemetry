# Doemetry

Free and open-source Design of Experiments (DoE) app for Windows, plus a Python library.

**[Download / İndir](https://github.com/toklutimur/doemetry/releases/latest)** · **[Video](https://youtu.be/VUbIBixK8X4)** · **[Manual / Kılavuz](docs/MANUAL.md)** · [Türkçe](#türkçe) · [English](#english)

![Doemetry analysis page: response surface, contour, Pareto, observed vs predicted](packaging/screenshots/vivid/41_demo_analiz_en.png)

---

## Türkçe

DoE'yi ilk defa ODTÜ'de lisans okurken bir araştırma görevlisinden duymuştum 😅 Yıllar sonra kolay
kullanılan, arkasında ne döndüğü de açıkça görünen bir DoE uygulaması hayal ettim ve oturup yaptım.
Akademisyenler, mühendisler, öğrenciler, laboratuvarda çalışanlar ve neden olmasın, aşçılar için 🙂

### Neden?

Akademide de sanayide de çoğu kişi hâlâ her seferinde tek bir şeyi değiştiriyor: önce şeker, sonra fırın
sıcaklığı… Ama şeker ile sıcaklık birbirini etkiliyorsa en iyi keki hiç denemeden geçebilirsin. Gördüğüm birçok
hoca bile bunu atlıyordu. Bence DoE çok daha yaygın olmalı. Bu alandaki yazılımların çoğu pahalı ve
lisanslı, bazılarının arayüzü de beni hayattan soğuttu 😅 Doemetry bu yüzden ücretsiz ve açık kaynak.

### Ne yapıyor?

- Deney planını çıkarır
- Sonuçlarına model uydurur
- En iyi ayarları bulur
- Kod yazmanı istemez
- Türkçe, İngilizce ve Almanca çalışır

### Kurulum

[Releases](https://github.com/toklutimur/doemetry/releases/latest) sayfasından `Doemetry-Setup` dosyasını indir,
çalıştır, bitti. Yönetici izni istemez. Nereden başlayacağını bilmiyorsan hazır örnek projelerden birini aç.

Python tarafını kullanacaksan (3.11 ve üstü):

```
python -m pip install -e .[test]
python examples/run_example.py out
```

Komutların hepsi [kılavuzda](docs/MANUAL.md#komut-satırı).

### Öğrenmek istersen

[Videoda](https://youtu.be/w3hxmDutlME) yöntemi sıfırdan, 27 kekle anlatıyorum. 9 senaryonun hepsi baştan sona
[tek videoda](https://youtu.be/VS66AGv_Mj8). 4 faktör var: şeker, tereyağı,
fırın sıcaklığı, pişirme süresi. 2 hedef var: lezzet ve yükseklik. Kek dışında 8 senaryo daha
[`tutorials/`](tutorials/README.md) klasöründe, videoları [v2.2.0 sürümünde](https://github.com/toklutimur/doemetry/releases/tag/v2.2.0). Örneklerdeki veriler sentetik, yani eğitim
için ürettim. Yöntem gerçek.

### İçinde ne var?

- Algoritmaları yalnızca yayımlanmış DoE literatüründen uyguladım. [Kaynaklar](docs/MANUAL.md#kaynaklar) kılavuzda.
- Hesap motoru Python, NumPy ve SciPy. Uygulama ve komut satırı aynı motoru kullanıyor.
- Testler sadece kod çalışıyor mu diye bakmıyor, sonuçları bilinen değerlerle karşılaştırıyor.
- Fikir ve kararlar benim. Kodu yazarken yapay zekâ asistanı olarak Claude Code kullandım 🤖

### Destek olmak istersen

Dene, boz, acımadan eleştir, sonra da ne düşündüğünü yaz: [issue açabilirsin](https://github.com/toklutimur/doemetry/issues).
Bir yıldız günümü güzelleştirir ⭐ Kahve ısmarlamak istersen de çok sevinirim:
[buymeacoffee.com/toklutimur](https://buymeacoffee.com/toklutimur) ☕

### Lisans ve atıf

MIT. Herkes ücretsiz kullanabilir, değiştirebilir ve paylaşabilir, yeter ki telif ve lisans notu kalsın. Kullandığım
kütüphanelerin lisansları `THIRD-PARTY-NOTICES.txt` dosyasında. Derste veya araştırmada kullandıysan
[atıf yaparsan](#cite) sevinirim.

---

## English

I first heard of DoE from a research assistant when I was doing my bachelor's at METU 😅 Years later I
imagined a DoE app with a user-friendly UI and a transparent, open-source backend, so I made one. It is for
academics, engineers, students, lab workers, and cooks, why not 🙂

### Why?

Most people in academia and industry still change one thing at a time: first the sugar, then the oven
temperature… But if sugar and temperature affect each other, you can miss the best cake without ever trying
it. Even many professors I've seen overlooked this. I believe DoE should be much more common. Most of the
software in this field is expensive and licensed, and the UI of some of it made me hate my life 😅 That's why
Doemetry is free and open source.

### What does it do?

- Builds your experiment plan
- Fits a model to your results
- Finds the best settings
- Doesn't ask you to write code
- Speaks English, German and Turkish

### Install

Download `Doemetry-Setup` from [Releases](https://github.com/toklutimur/doemetry/releases/latest), run it, done. No admin
rights needed. If you don't know where to start, open one of the example projects.

If you want the Python side (3.11 or newer):

```
python -m pip install -e .[test]
python examples/run_example.py out
```

All the commands are in the [manual](docs/MANUAL.md#command-line).

### Want to learn it?

In the [video](https://youtu.be/VUbIBixK8X4) I explain the method from scratch with 27 cakes. All 9 scenarios are also
in [one video](https://youtu.be/4OlpRRpeWNc), start to finish. There are 4 factors: sugar, butter,
oven temperature and bake time. There are 2 goals: taste and height. 8 more scenarios are in
[`tutorials/`](tutorials/README.md), and their videos are in the [v2.2.0 release](https://github.com/toklutimur/doemetry/releases/tag/v2.2.0). The data in the examples is synthetic, I
made it for teaching. The method is real.

### Under the hood

- I implemented the algorithms only from the published DoE literature. The [references](docs/MANUAL.md#references) are in the manual.
- The engine is Python, NumPy and SciPy. The app and the command line share it.
- The tests don't just check that the code runs, they compare the results with known values.
- The idea and the decisions are mine. I used Claude Code as an AI assistant while writing the code 🤖

### Want to support it?

Try it, break it, roast it, then tell me what you think: [open an issue](https://github.com/toklutimur/doemetry/issues).
A star would make my day ⭐ And if you want to buy me a coffee, I would appreciate it a lot:
[buymeacoffee.com/toklutimur](https://buymeacoffee.com/toklutimur) ☕

### Licence

MIT. Anyone can use, change and share it for free, just keep the copyright and licence notice. The licences of the
libraries I used are in `THIRD-PARTY-NOTICES.txt`.

### Cite

If you used it in teaching or research, I'd be happy if you cite it:

```bibtex
@software{tekmanli_doemetry_2026,
  author  = {Tekmanlı, Fırat},
  title   = {Doemetry},
  version = {2.2.1},
  year    = {2026},
  license = {MIT},
  url     = {https://github.com/toklutimur/doemetry}
}
```

---

**Fırat Tekmanlı** · [toklutimur@gmail.com](mailto:toklutimur@gmail.com) · [LinkedIn](https://www.linkedin.com/in/tekmanli) · [YouTube](https://www.youtube.com/@toklutimuur)

Have a nice day 🫡
