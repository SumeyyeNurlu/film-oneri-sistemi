"""Veriyi okuma, bölme ve özetleme.

Veri seti: MovieLens 100K (GroupLens, Minnesota Üniversitesi).
943 kullanıcının 1.682 filme verdiği 100.000 puan (1-5 yıldız).

Ders atıfları:
- Slayt 15-17: fayda matrisi. Okunan veri {kullanıcı: {film: puan}} biçimine çevrilir.
- Slayt 8: "Why Big Data?". Matrisin büyük kısmı boştur; ozet() bu oranı ölçer.
- Slayt 18: "Problems to tackle: 3. Evaluation". Değerlendirmek için veri,
  eğitim ve test olarak ayrılır.
"""
import os
import random
from collections import defaultdict


def movielens_oku(klasor):
    """u.data dosyasını okur: her satır 'kullanıcı  film  puan  zaman' (sekmeyle ayrılmış)."""
    kayitlar = []
    with open(os.path.join(klasor, "u.data"), encoding="utf-8") as f:
        for satir in f:
            k, m, p, _ = satir.split("\t")
            kayitlar.append((k, m, float(p)))
    return kayitlar


def film_adlari(klasor):
    """u.item dosyasından film_id → film adı."""
    adlar = {}
    with open(os.path.join(klasor, "u.item"), encoding="latin-1") as f:
        for satir in f:
            parca = satir.split("|")
            adlar[parca[0]] = parca[1]
    return adlar


def matrise_cevir(kayitlar):
    """[(kullanıcı, film, puan)] → {kullanıcı: {film: puan}} (seyrek fayda matrisi)."""
    m = defaultdict(dict)
    for k, f, p in kayitlar:
        m[k][f] = p
    return dict(m)


def egitim_test_bol(kayitlar, test_orani=0.2, tohum=42):
    """Puanları rastgele karıştırıp %80 eğitim, %20 test olarak böler.

    Sabit tohum, sonuçların her çalıştırmada aynı çıkmasını sağlar.
    Testteki puanlar modele gösterilmez, sonra tahminle karşılaştırılır.
    """
    karisik = kayitlar[:]
    random.Random(tohum).shuffle(karisik)
    n_test = int(len(karisik) * test_orani)
    return matrise_cevir(karisik[n_test:]), karisik[:n_test]


def ozet(puanlar):
    """Matrisin boyutu ve doluluk oranı (slayt 8: seyrek ve büyük veri)."""
    n_kul = len(puanlar)
    filmler = {f for v in puanlar.values() for f in v}
    n_puan = sum(len(v) for v in puanlar.values())
    return {
        "kullanici": n_kul,
        "film": len(filmler),
        "puan": n_puan,
        "doluluk": n_puan / (n_kul * len(filmler)),
    }
