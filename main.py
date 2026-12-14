"""Film Öneri Sistemi: projenin tamamını çalıştırır.

Kullanım:
    python3 main.py                      # varsayılan: veri/ml-100k, k=30
    python3 main.py --k 50 --kullanici 1

Adımlar (her biri bir ders konusuna karşılık gelir):
    1. Veriyi oku, fayda matrisine çevir          (slayt 15-17)
    2. Matrisin ne kadar boş olduğunu göster      (slayt 8)
    3. Eğitim/test olarak böl                     (slayt 18: Evaluation)
    4. Üç modeli eğit, test et                    (slayt 36-49)
    5. Hipotez testiyle karşılaştır               (slayt 50-51, Hypothesis Testing)
    6. Örnek bir kullanıcıya film öner            (slayt 3: "What other item will this user like?")
"""
import argparse
import os
import time

from oneri.degerlendirme import bonferroni, eslestirilmis_test, hatalar, mae, rmse
from oneri.modeller import KullaniciKullaniciCF, OrtalamaModeli, UrunUrunCF
from oneri.veri import egitim_test_bol, film_adlari, matrise_cevir, movielens_oku, ozet


def baslik(metin):
    print(f"\n=== {metin} ===")


def main():
    ap = argparse.ArgumentParser(description="MovieLens 100K üzerinde işbirlikçi filtreleme")
    ap.add_argument("--veri", default=os.path.join(os.path.dirname(__file__), "veri", "ml-100k"))
    ap.add_argument("--k", type=int, default=30, help="komşu sayısı (slayt 42: k = 30)")
    ap.add_argument("--kullanici", default="1", help="öneri listesi çıkarılacak kullanıcı")
    ap.add_argument("--tohum", type=int, default=42)
    args = ap.parse_args()

    baslik("1-2. Veri ve fayda matrisi (slayt 8, 15-17)")
    kayitlar = movielens_oku(args.veri)
    adlar = film_adlari(args.veri)
    o = ozet(matrise_cevir(kayitlar))
    print(f"Veri: {o['kullanici']} kullanıcı × {o['film']} film, {o['puan']} puan")
    print(f"Matrisin dolu kısmı: %{o['doluluk'] * 100:.1f}  (boş: %{(1 - o['doluluk']) * 100:.1f})")
    egitim, test = egitim_test_bol(kayitlar, tohum=args.tohum)
    print(f"Eğitim: {sum(len(v) for v in egitim.values())} puan, "
          f"test: {len(test)} puan (test modele gösterilmez)")

    baslik(f"3-4. Modeller (k = {args.k})")
    modeller = [OrtalamaModeli(), KullaniciKullaniciCF(k=args.k), UrunUrunCF(k=args.k)]
    sonuc = {}
    print(f"{'Model':<32}{'RMSE':>8}{'MAE':>8}{'Süre (sn)':>12}")
    for m in modeller:
        t0 = time.time()
        m.egit(egitim)
        h = hatalar(m, test)
        sure = time.time() - t0
        sonuc[m.ad] = h
        print(f"{m.ad:<32}{rmse(h):>8.3f}{mae(h):>8.3f}{sure:>12.1f}")

    baslik("5. Hipotez testi (slayt 50-51: ürün-ürün daha mı iyi?)")
    adlar_m = [m.ad for m in modeller]
    ciftler = [(adlar_m[2], adlar_m[1]), (adlar_m[2], adlar_m[0]), (adlar_m[1], adlar_m[0])]
    esik = bonferroni(0.05, len(ciftler))
    print(f"3 karşılaştırma → Bonferroni eşiği: 0.05 / 3 = {esik:.4f}")
    for a, b in ciftler:
        fark, t, p = eslestirilmis_test(sonuc[a], sonuc[b])
        karar = "ANLAMLI fark" if p < esik else "anlamlı fark yok"
        iyi = a if fark < 0 else b
        print(f"{a} vs {b}: t = {t:.2f}, p = {p:.2g} → {karar} (daha iyi: {iyi})")

    baslik(f"6. Kullanıcı {args.kullanici} için öneriler (ürün-ürün CF)")
    tum = egitim_test_bol(kayitlar, test_orani=0.0)[0]
    model = UrunUrunCF(k=args.k).egit(tum)
    sevdikleri = sorted(tum[args.kullanici].items(), key=lambda x: -x[1])[:5]
    print("En sevdiği filmler:", ", ".join(adlar[f] for f, _ in sevdikleri))
    for tahmin, f in model.oneri_listesi(args.kullanici, n=10):
        print(f"  {tahmin:.2f} ★  {adlar[f]}")


if __name__ == "__main__":
    main()
