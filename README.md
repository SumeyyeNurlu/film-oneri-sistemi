# MovieLens ile Film Öneri Sistemi

**Büyük Veri Analitiği · Dönem Projesi** · Sümeyye Nurlu · G231210053

## 1. Amaç
Derste işlenen öneri sistemleri yöntemlerini (Ders 11, *Recommender Systems Part 1*) gerçek bir veri setinde uygulamak:
1. Kullanıcıların izlemediği filmlere kaç puan vereceklerini tahmin etmek,
2. Kullanıcı-kullanıcı ve ürün-ürün işbirlikçi filtrelemeyi karşılaştırmak,
3. Dersteki *"ürün-ürün genelde daha iyi çalışır"* (slayt 50-51) iddiasını hipotez testiyle sınamak.

## 2. Veri
**MovieLens 100K** (GroupLens, Minnesota Üniversitesi): 943 kullanıcı, 1.682 film, 100.000 puan (1-5 yıldız).

Fayda matrisinin yalnızca **%6,3'ü dolu, %93,7'si boş**. Bu, dersteki "Why Big Data?" (slayt 8) sorusunun somut karşılığıdır: matris büyük ve seyrektir.

Değerlendirme için puanlar rastgele **%80 eğitim / %20 test** olarak ayrıldı (sabit tohum = 42). Test puanları modele gösterilmez.

## 3. Yöntem ve ders atıfları
"Slayt N" = `11-Recommender_System_Part1_with_Example-v2.pdf` dosyasının N. sayfası.

| Dosya | Ne yapar | Ders |
|---|---|---|
| `oneri/veri.py` | Veriyi okur, fayda matrisine çevirir, eğitim/test böler | Slayt 8, 15-18 |
| `oneri/benzerlik.py` | Ortalama çıkarma, kosinüs benzerliği, tüm benzerlikleri **MapReduce** kalıbıyla hesaplama | Slayt 27-29, 41-42; Data Frameworks: MapReduce |
| `oneri/modeller.py` | 3 model: kullanıcı ortalaması (temel), kullanıcı-kullanıcı CF, ürün-ürün CF | Slayt 36-49 |
| `oneri/degerlendirme.py` | RMSE, MAE, eşleştirilmiş hipotez testi, Bonferroni düzeltmesi | Slayt 18, 50-51; Large Scale Hypothesis Testing |
| `testler/test_ders_ornekleri.py` | Dersteki 3 çözümlü örneğin aynen bulunduğunu doğrular | Slayt 52-59 |
| `main.py` | Bütün adımları sırayla çalıştırır | — |

**Algoritma (slayt 39-45):**
0. Her kullanıcının puanından kendi ortalamasını çıkar, boşları 0 say.
1. Kosinüs benzerliğiyle, filmi puanlamış en benzer **k = 30** komşuyu bul (slayt 42).
2. Komşuların puanlarının benzerlikle ağırlıklı ortalamasını al (slayt 44).

Ürün-ürün için aynı yöntem matris çevrilerek uygulanır (slayt 46: *"flip rows/columns"*).

**MapReduce ile benzerlik:** Her film için, o filmi puanlamış her kullanıcı çifti (a, b) → çarpım yayılır (*map*). Aynı çiftin çarpımları toplanır (*reduce*). Hiç ortak filmi olmayan çiftlere hiç bakılmaz. Seyrek veride hesabı hızlandıran budur.

## 4. Doğrulama
Kod, ders slaytlarındaki elle çözülmüş örneklerin hepsini aynen bulur (8/8 test geçti):

| Ders örneği | Slayttaki sonuç | Kodun sonucu |
|---|---|---|
| Kullanıcı-kullanıcı, C → Fargo (slayt 57) | 3,27 | 3,27 ✓ |
| Ürün-ürün alıştırması, Film A → Kullanıcı 4 (slayt 58-59) | 4,18 | 4,18 ✓ |
| Ürün-ürün örneği, Film 1 → Kullanıcı 5 (slayt 52-56) | sim = 0,41 / 0,59; tahmin ≈ 2,6 | aynı ✓ |

## 5. Sonuçlar (20.000 test puanı)

| Model | RMSE ↓ | MAE ↓ |
|---|---|---|
| Kullanıcı ortalaması (temel) | 1,043 | 0,834 |
| **Kullanıcı-kullanıcı CF** | **0,939** | **0,732** |
| Ürün-ürün CF | 0,969 | 0,766 |

- **MAE 0,73:** kullanıcı-kullanıcı modeli bir filme vereceğin puanı ortalama **0,73 yıldız** farkla tahmin ediyor.
- İki CF modeli de temel modelden **anlamlı biçimde daha iyi** (p < 10⁻¹⁷⁰).
- **Hipotez testi:** 3 karşılaştırma yapıldığı için Bonferroni eşiği 0,05 / 3 = 0,0167. Bu veri setinde **kullanıcı-kullanıcı, ürün-ürün'den anlamlı biçimde daha iyi** (t = 9,26, p ≈ 2·10⁻²⁰).

Tüm program yaklaşık 9 saniyede çalışır. Tam çıktı `sonuclar.txt` dosyasında.

## 6. Tartışma
Derste ürün-ürün yönteminin "**genelde**" (*often*) daha iyi olduğu söylenir (slayt 50-51). Bu veri setinde tersi çıktı. Olası nedenler:
- MovieLens 100K'da kullanıcılar çok aktif (kişi başı en az 20, ortalama 106 puan). Bu yüzden kullanıcı benzerlikleri güvenilir.
- Filmlerin çoğu az puanlanmış (uzun kuyruk, slayt 11-14). Az puanlı filmler arasındaki benzerlikler gürültülü.
- Ürün-ürün tahmini, derste olduğu gibi ham puanlarla yapıldı (slayt 56). Kullanıcı ortalaması düzeltmesi eklense sonuç değişebilir.

Sonuç: "Hangi yöntem daha iyi?" sorusunun cevabı veriye bağlıdır. Bu yüzden ölçüp test etmek gerekir.

**Sınırlılıklar:** Öneri listesinde az bilinen filmler öne çıkabiliyor, çünkü az puanlı filmlerin benzerlikleri uç değer alabiliyor. Gerçek sistemlerde en az puan sayısı eşiği konur. Proje tek bilgisayarda düz Python ile çalışır; milyonlarca kullanıcı için aynı map-reduce mantığı Spark/Hadoop'ta dağıtık çalıştırılır.

## 7. Çalıştırma
Python 3 yeterlidir, ek kütüphane gerekmez.
```bash
python3 main.py                              # tüm proje
python3 -m unittest discover testler -v      # ders örnekleriyle doğrulama
python3 main.py --k 50 --kullanici 42        # farklı ayarlar
```
Veri `veri/ml-100k/` klasöründe olmalıdır (https://grouplens.org/datasets/movielens/100k/).
