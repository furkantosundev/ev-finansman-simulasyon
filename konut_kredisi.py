#!/usr/bin/env python3
"""
Konut Kredisi Hesaplama Aracı
- Aylık eşit taksit (annüite) yöntemi
- Konut kredisinde KKDF ve BSMV uygulanmaz
- Detaylı ödeme planı (anapara, faiz, bakiye)
"""

from datetime import datetime
from dateutil.relativedelta import relativedelta
import math

# ─── DEFAULT AYARLAR ──────────────────────────────────────
DEFAULT_KREDI_TUTARI = 1_700_000
DEFAULT_FAIZ_ORANI = 2.50       # aylık %2.50
DEFAULT_VADE_AY = 120           # ay
BASLANGIC_TARIHI = datetime(2026, 3, 27)

# Mevduat parametreleri (fırsat maliyeti)
YILLIK_BRUT_FAIZ = 0.39
YIL_GUN = 365
MEVDUAT_VADE_GUN = 181

def stopaj_orani(vade_gun):
    if vade_gun <= 180:
        return 0.175
    elif vade_gun <= 365:
        return 0.15
    else:
        return 0.10

def aylik_net_faiz_orani():
    stopaj = stopaj_orani(MEVDUAT_VADE_GUN)
    brut = YILLIK_BRUT_FAIZ * (MEVDUAT_VADE_GUN / YIL_GUN)
    net = brut * (1 - stopaj)
    return net / (MEVDUAT_VADE_GUN / 30)

def input_float(prompt, default):
    val = input(f"  {prompt} [{default:,.2f}]: ").strip()
    if not val:
        return default
    return float(val.replace(",", "").replace(".", "", val.count(".") - 1) if "." in val else val.replace(",", ""))

def input_int(prompt, default):
    val = input(f"  {prompt} [{default}]: ").strip()
    if not val:
        return default
    return int(val)

def main():
    print(f"\n{'#'*70}")
    print(f"  KONUT KREDİSİ HESAPLAMA ARACI")
    print(f"{'#'*70}\n")

    # ─── INPUT ────────────────────────────────────────────
    kredi = input_float("Kredi Tutarı (TL)", DEFAULT_KREDI_TUTARI)
    vade = input_int("Vade (ay)", DEFAULT_VADE_AY)
    faiz = input_float("Aylık Faiz Oranı (%)", DEFAULT_FAIZ_ORANI)

    r = faiz / 100  # %2.50 → 0.025
    n = vade

    # ─── AYLIK TAKSİT HESABI (Annüite Formülü) ───────────
    # Taksit = Anapara × r × (1+r)^n / ((1+r)^n - 1)
    taksit = kredi * r * (1 + r)**n / ((1 + r)**n - 1)

    # Yıllık maliyet oranı (bileşik)
    yillik_maliyet = ((1 + r)**12 - 1) * 100

    print(f"\n{'='*70}")
    print(f"  KREDİ ÖZETİ")
    print(f"{'='*70}")
    print(f"  Kredi Tutarı         : {kredi:>14,.0f} TL")
    print(f"  Vade                 : {vade:>14} ay ({vade/12:.1f} yıl)")
    print(f"  Aylık Faiz           :          %{faiz:.2f}")
    print(f"  Yıllık Maliyet Oranı :          %{yillik_maliyet:.3f}")
    print(f"  Aylık Taksit         : {taksit:>14,.2f} TL")
    print(f"  Toplam Geri Ödeme    : {taksit * vade:>14,.2f} TL")
    print(f"  Toplam Faiz          : {taksit * vade - kredi:>14,.2f} TL")

    # ─── ÖDEME PLANI ──────────────────────────────────────
    print(f"\n  {'─'*72}")
    print(f"  {'No':>4} {'Tarih':>12} {'Taksit':>13} {'Anapara':>13} {'Faiz':>13} {'Bakiye':>14}")
    print(f"  {'─'*72}")

    bakiye = kredi
    toplam_anapara = 0
    toplam_faiz = 0

    for ay in range(1, vade + 1):
        t = BASLANGIC_TARIHI + relativedelta(months=ay - 1)

        # Faiz hesabı
        ay_faiz = bakiye * r
        ay_anapara = taksit - ay_faiz

        # Son taksit düzeltmesi
        if ay == vade:
            ay_anapara = bakiye
            taksit_son = ay_anapara + ay_faiz
        else:
            taksit_son = taksit

        bakiye -= ay_anapara
        toplam_anapara += ay_anapara
        toplam_faiz += ay_faiz

        # Gösterim: ilk 15 ay, son 3 ay, ve her 12. ay
        if ay <= 15 or ay > vade - 3 or ay % 12 == 0:
            print(f"  {ay:>4} {t.strftime('%d.%m.%Y'):>12} {taksit_son:>12,.2f}"
                  f" {ay_anapara:>12,.2f} {ay_faiz:>12,.2f} {max(bakiye,0):>13,.2f}")
        elif ay == 16:
            print(f"  {'...':>4} {'...':>12} {'...':>12} {'...':>12} {'...':>12} {'...':>13}")

    # ─── TOPLAMLAR ────────────────────────────────────────
    toplam_odeme = toplam_anapara + toplam_faiz

    print(f"  {'─'*72}")
    print(f"  {'TOP':>4} {'':>12} {toplam_odeme:>12,.2f}"
          f" {toplam_anapara:>12,.2f} {toplam_faiz:>12,.2f}")

    # ─── MALİYET ANALİZİ ─────────────────────────────────
    print(f"\n{'='*70}")
    print(f"  MALİYET ANALİZİ")
    print(f"{'='*70}")
    print(f"  Anapara              : {kredi:>14,.0f} TL")
    print(f"  Toplam Faiz          : {toplam_faiz:>14,.0f} TL")
    print(f"  {'─'*40}")
    print(f"  Toplam Geri Ödeme    : {toplam_odeme:>14,.0f} TL")
    print(f"  Faiz / Anapara       :          %{toplam_faiz / kredi * 100:.1f}")

    # ─── FIRSAT MALİYETİ ─────────────────────────────────
    aylik_mevduat = aylik_net_faiz_orani()
    print(f"\n{'='*70}")
    print(f"  FIRSAT MALİYETİ KARŞILAŞTIRMASI")
    print(f"{'='*70}")
    print(f"  Mevduat (yıllık brüt)      : %{YILLIK_BRUT_FAIZ*100:.0f}")
    print(f"  Aylık net mevduat getirisi  : %{aylik_mevduat*100:.3f}")
    print(f"  Kredi aylık faiz oranı      : %{r*100:.3f}")
    print()

    if r > aylik_mevduat:
        fark = r - aylik_mevduat
        print(f"  ⚠ Kredi faizi mevduat getirisinden YÜKSEK (%{fark*100:.3f} fark)")
        print(f"    → Elinizde nakit varsa kredi çekmeden ödemeniz daha avantajlı")
    else:
        fark = aylik_mevduat - r
        print(f"  ✓ Mevduat getirisi kredi faizinden YÜKSEK (%{fark*100:.3f} fark)")
        print(f"    → Parayı mevduatta tutup kredi çekmek avantajlı olabilir")

    print()

if __name__ == "__main__":
    main()
