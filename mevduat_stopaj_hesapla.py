#!/usr/bin/env python3
"""
Mevduat Faiz Hesaplayıcı - Güncel Stopaj Oranları (10041 sayılı Karar, 9 Temmuz 2025)
"""

# Stopaj oranları (9 Temmuz 2025 sonrası)
STOPAJ_ORANLARI = {
    "6 aya kadar (180 gün)":       0.175,   # %17,5
    "1 yıla kadar (365 gün)":      0.15,    # %15
    "1 yıldan uzun (540 gün)":     0.10,    # %10
    "Enflasyona endeksli (1 yıl+)": 0.00,   # %0
}

YILLIK_BRUT_FAIZ = 0.39  # %39
YIL_GUN = 365

def hesapla(anapara, vade_gun, stopaj_orani, aciklama):
    brut_faiz = anapara * YILLIK_BRUT_FAIZ * (vade_gun / YIL_GUN)
    stopaj = brut_faiz * stopaj_orani
    net_faiz = brut_faiz - stopaj
    toplam = anapara + net_faiz

    print(f"\n{'='*60}")
    print(f"  {aciklama}")
    print(f"{'='*60}")
    print(f"  Anapara           : {anapara:>15,.2f} TL")
    print(f"  Vade              : {vade_gun:>15} gün")
    print(f"  Yıllık Brüt Faiz  : %{YILLIK_BRUT_FAIZ*100:.1f}")
    print(f"  Stopaj Oranı      : %{stopaj_orani*100:.1f}")
    print(f"  {'─'*40}")
    print(f"  Brüt Faiz         : {brut_faiz:>15,.2f} TL")
    print(f"  Stopaj Kesintisi  : {stopaj:>15,.2f} TL")
    print(f"  Net Faiz Getirisi : {net_faiz:>15,.2f} TL")
    print(f"  Vade Sonu Toplam  : {toplam:>15,.2f} TL")
    print(f"  {'─'*40}")
    print(f"  Aylık Net Getiri  : {net_faiz / (vade_gun/30):>15,.2f} TL/ay")
    print(f"  Yıllık Net Oran   : %{(net_faiz / anapara) * (YIL_GUN / vade_gun) * 100:.2f}")

def main():
    anapara = float(input("\nAnapara miktarı (TL): ").replace(",", "").replace(".", "").strip() or "4000000")

    print(f"\n{'#'*60}")
    print(f"  MEVDUAT FAİZ HESAPLAYICI")
    print(f"  Brüt Faiz: %{YILLIK_BRUT_FAIZ*100:.1f} | Tarih: 9 Temmuz 2025 sonrası")
    print(f"  Anapara: {anapara:,.0f} TL")
    print(f"{'#'*60}")

    vadeler = [
        ("6 aya kadar (180 gün)",        180, 0.175),
        ("1 yıla kadar (365 gün)",       365, 0.15),
        ("1 yıldan uzun (540 gün)",      540, 0.10),
    ]

    for aciklama, gun, stopaj in vadeler:
        hesapla(anapara, gun, stopaj, aciklama)

    # Karşılaştırma tablosu
    print(f"\n\n{'='*60}")
    print(f"  KARŞILAŞTIRMA TABLOSU")
    print(f"{'='*60}")
    print(f"  {'Vade':<28} {'Stopaj':>7} {'Net Faiz':>14} {'Net Oran':>10}")
    print(f"  {'─'*60}")

    for aciklama, gun, stopaj in vadeler:
        brut = anapara * YILLIK_BRUT_FAIZ * (gun / YIL_GUN)
        net = brut * (1 - stopaj)
        net_yillik = (net / anapara) * (YIL_GUN / gun) * 100
        print(f"  {aciklama:<28} %{stopaj*100:>5.1f} {net:>13,.0f} TL  %{net_yillik:>5.2f}")

    print()

if __name__ == "__main__":
    main()
