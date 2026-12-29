# caption-safe

Dikey videoya gömülen altyazıları okunur tutar. [English](README.md)

Betiklerle yapılan altyazılar çoğu zaman ekrandan taşar veya uygulamanın düğmelerinin altında
kalır, çünkü satırlar harf sayısına göre bölünür. caption-safe, yazıyı gerçekten kullandığın
yazı tipiyle ölçer. Kontur ve gölgeyi hesaba katar, kelimeyi bölmez, yazıyı küçültmez; uzun
metni en fazla iki satırlık parçalara ayırır.

Python 3.10 veya üstü gerekir:

```sh
pip install git+https://github.com/Omertastekin/caption-safe
caption-safe girdi.srt -o cikti.srt --font YaziTipi.ttf --size 74 --outline 8
```

Altyazıyı videoya gömerken aynı yazı tipini, boyutu ve video ölçüsünü kullan. Varsayılan
boşluklar Instagram Reels üretiminden gelir, platformların resmî değeri değildir.

Lisans: MIT
