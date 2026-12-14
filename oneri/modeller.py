"""Öneri modelleri.

Hepsi aynı arayüzü kullanır:
    model.egit(puanlar)          # puanlar: {kullanıcı: {film: puan}}
    model.tahmin(kullanici, film) -> 1 ile 5 arasında bir sayı
    model.oneri_listesi(kullanici, n) -> en yüksek tahminli n film

Ders atıfları:
- Slayt 15-17: fayda matrisi (utility matrix). Görev, boş hücreleri tahmin etmektir.
- Slayt 36-45: kullanıcı-kullanıcı işbirlikçi filtreleme algoritması.
- Slayt 46-49: ürün-ürün işbirlikçi filtreleme ("flip rows/columns").
- Slayt 52-59: çözümlü örnekler. testler/ klasörü bu örnekleri doğrular.
"""
import heapq

from .benzerlik import cevir, merkezle, ortalamalar, tum_benzerlikler


def sinirla(x, alt=1.0, ust=5.0):
    return max(alt, min(ust, x))


class TemelModel:
    ad = "Temel"

    def egit(self, puanlar):
        self.puanlar = puanlar
        self.kul_ort = ortalamalar(puanlar)
        tum = [p for v in puanlar.values() for p in v.values()]
        self.genel_ort = sum(tum) / len(tum)
        self.tum_filmler = {f for v in puanlar.values() for f in v}
        return self

    def tahmin(self, kullanici, film):
        raise NotImplementedError

    def oneri_listesi(self, kullanici, n=10):
        """Kullanıcının izlemediği filmler arasından en yüksek tahminli n film."""
        izledi = self.puanlar.get(kullanici, {})
        adaylar = ((self.tahmin(kullanici, f), f) for f in self.tum_filmler if f not in izledi)
        return heapq.nlargest(n, adaylar)


class OrtalamaModeli(TemelModel):
    """Karşılaştırma için en basit model: herkese kendi ortalama puanını tahmin et."""
    ad = "Kullanıcı ortalaması (temel)"

    def tahmin(self, kullanici, film):
        return self.kul_ort.get(kullanici, self.genel_ort)


class KullaniciKullaniciCF(TemelModel):
    """Slayt 36-45 ve slayt 57'deki çözümlü örnek.

    0. Puanları merkezle, eksikleri 0 say (slayt 41-42).
    1. Filmi puanlamış, kullanıcıya en benzer k kişiyi bul (komşuluk N, slayt 42).
    2. Komşuların merkezlenmiş puanlarının benzerlikle ağırlıklı ortalamasını al
       (slayt 44), kullanıcının ortalamasını geri ekle (slayt 57).
    """
    ad = "Kullanıcı-kullanıcı CF"

    def __init__(self, k=30):  # slayt 42: "threshold to top k (e.g. k = 30)"
        self.k = k

    def egit(self, puanlar):
        super().egit(puanlar)
        self.merkez = merkezle(puanlar)
        self.benz = tum_benzerlikler(puanlar)
        self.film_puanlayanlar = cevir(puanlar)
        return self

    def tahmin(self, kullanici, film):
        if kullanici not in self.puanlar:
            return self.genel_ort
        benz = self.benz.get(kullanici, {})
        adaylar = []
        for v in self.film_puanlayanlar.get(film, {}):
            s = benz.get(v, 0.0)
            if v != kullanici and s > 0:
                adaylar.append((s, v))
        komsular = heapq.nlargest(self.k, adaylar)
        if not komsular:
            return self.kul_ort[kullanici]
        pay = sum(s * self.merkez[v][film] for s, v in komsular)
        payda = sum(s for s, _ in komsular)
        return sinirla(self.kul_ort[kullanici] + pay / payda)


class UrunUrunCF(TemelModel):
    """Slayt 46-49 ve slayt 52-56'daki örnek.

    Aynı yöntem, matris çevrilerek uygulanır: benzer kullanıcılar yerine benzer
    filmler bulunur. Kullanıcının o benzer filmlere verdiği puanların ağırlıklı
    ortalaması alınır (slayt 56: utility(1,5) = (0.41·2 + 0.59·3) / (0.41 + 0.59)).
    """
    ad = "Ürün-ürün CF"

    def __init__(self, k=30):
        self.k = k

    def egit(self, puanlar):
        super().egit(puanlar)
        self.benz = tum_benzerlikler(cevir(puanlar))
        return self

    def tahmin(self, kullanici, film):
        izledikleri = self.puanlar.get(kullanici)
        if not izledikleri:
            return self.genel_ort
        benz = self.benz.get(film, {})
        adaylar = []
        for j in izledikleri:
            s = benz.get(j, 0.0)
            if j != film and s > 0:
                adaylar.append((s, j))
        komsular = heapq.nlargest(self.k, adaylar)
        if not komsular:
            return self.kul_ort[kullanici]
        pay = sum(s * izledikleri[j] for s, j in komsular)
        payda = sum(s for s, _ in komsular)
        return sinirla(pay / payda)
