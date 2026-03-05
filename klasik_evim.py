#!/usr/bin/env python3
"""
Klasik Evim Sistemi (Emlak Katılım) - Ödeme Planı Hesaplayıcı
- Peşinatsız, 15 ay eşit taksit
- Org ücreti %7 (ilk 5 ayda tahsil)
- Teslim: %40 birikim + %40 taksit sayısı + min 150 gün
"""

from datetime import datetime
from dateutil.relativedelta import relativedelta

# ─── AYARLAR ──────────────────────────────────────────────
FINANSMAN_TUTARI = 1_700_000
ORG_BEDELI_ORANI = 0.07
VADE_AY = 15
TESLIM_YUZDE = 0.40
TESLIM_MIN_GUN = 150
BASLANGIC_TARIHI = datetime(2026, 2, 27)

# Mevduat
YILLIK_BRUT_FAIZ = 0.39
YIL_GUN = 365
MEVDUAT_VADE_GUN = 181  # 181 gün → %15 stopaj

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

def main():
    tutar = FINANSMAN_TUTARI
    org_toplam = round(tutar * ORG_BEDELI_ORANI)
    genel_toplam = tutar + org_toplam
    taksit = round(tutar / VADE_AY)
    aylik_net = aylik_net_faiz_orani()

    # Org ücreti dağılımı (PDF'den 1.7M için: 59.500 ilk ay + 4 × 14.875)
    org_ilk = round(org_toplam * (59500 / 119000))
    org_sonra = round((org_toplam - org_ilk) / 4)

    print(f"\n{'#'*70}")
    print(f"  KLASİK EVİM SİSTEMİ (Emlak Katılım)")
    print(f"{'#'*70}")
    print(f"  Sözleşme Tutarı  : {tutar:>14,.0f} TL")
    print(f"  Peşinat          : {'YOK':>14}")
    print(f"  Vade             : {VADE_AY:>14} ay")
    print(f"  Taksit           : {taksit:>14,.0f} TL/ay")
    print(f"  Org Bedeli (%{ORG_BEDELI_ORANI*100:.0f})  : {org_toplam:>14,.0f} TL")
    print(f"  Genel Toplam     : {genel_toplam:>14,.0f} TL")
    min_taksit_sayisi = int(VADE_AY * TESLIM_YUZDE)  # %40 taksit sayısı
    print(f"  Teslim Şartı     : %{TESLIM_YUZDE*100:.0f} birikim + {min_taksit_sayisi} taksit + {TESLIM_MIN_GUN} gün")
    print(f"  Mevduat Faizi    : %{YILLIK_BRUT_FAIZ*100:.0f} brüt yıllık (aylık net %{aylik_net*100:.3f})")

    # ─── ÖDEME PLANI ──────────────────────────────────────
    print(f"\n  {'─'*66}")
    print(f"  {'Ay':>3} {'Tarih':>12} {'Taksit':>12} {'Org':>10} {'Ödeme':>12} {'Birikim':>12} {'%':>6} {'Gün':>5}")
    print(f"  {'─'*66}")

    birikim = 0
    toplam_odenen = 0
    teslim_ay = None
    kalan_para = genel_toplam  # eldeki para (mevduatta)
    toplam_faiz = 0
    faiz_detay = []

    for ay in range(1, VADE_AY + 1):
        t = BASLANGIC_TARIHI + relativedelta(months=ay - 1)
        gun = (t - BASLANGIC_TARIHI).days

        # Aylık faiz (ödenmeden önce)
        faiz = kalan_para * aylik_net
        toplam_faiz += faiz

        # Taksit
        if ay == VADE_AY:
            taksit_tutar = tutar - birikim
        else:
            taksit_tutar = taksit

        # Org ücreti
        if ay == 1:
            org = org_ilk
        elif ay <= 5:
            org = org_sonra
        else:
            org = 0

        odeme = taksit_tutar + org
        birikim += taksit_tutar
        toplam_odenen += odeme
        kalan_para -= odeme

        # Teslim kontrolü (3 şart: %40 birikim + %40 taksit sayısı + 150 gün)
        if teslim_ay is None and birikim >= tutar * TESLIM_YUZDE and ay >= min_taksit_sayisi and gun >= TESLIM_MIN_GUN:
            teslim_ay = ay

        isaret = " ◄ TESLİM" if ay == teslim_ay else ""

        print(f"  {ay:>3} {t.strftime('%d.%m.%Y'):>12}"
              f" {taksit_tutar:>11,.0f} {org:>9,.0f} {odeme:>11,.0f}"
              f" {birikim:>11,.0f} {birikim/tutar*100:>5.1f}% {gun:>4}{isaret}")

        faiz_detay.append({
            "ay": ay, "kalan": kalan_para, "faiz": faiz, "kumulatif": toplam_faiz
        })

    # ─── MEVDUAT FAİZ GETİRİSİ ───────────────────────────
    print(f"\n  {'─'*66}")
    print(f"  MEVDUAT GETİRİSİ (ödenmemiş parayı mevduatta tutma)")
    print(f"  {'─'*66}")
    print(f"  {'Ay':>3} {'Elde Kalan':>14} {'Aylık Faiz':>13} {'Küm. Faiz':>13}")
    print(f"  {'─'*50}")

    for d in faiz_detay:
        print(f"  {d['ay']:>3} {d['kalan']:>13,.0f} {d['faiz']:>12,.0f} {d['kumulatif']:>12,.0f}")

    # ─── ÖZET ─────────────────────────────────────────────
    print(f"\n  {'='*66}")
    print(f"  ÖZET")
    print(f"  {'='*66}")
    print(f"  Toplam Ödeme          : {genel_toplam:>14,.0f} TL")
    print(f"  Mevduat Faiz Getirisi : {toplam_faiz:>14,.0f} TL")
    print(f"  NET MALİYET           : {genel_toplam - toplam_faiz:>14,.0f} TL")
    print(f"  Teslim                : {teslim_ay}. ay ({(BASLANGIC_TARIHI + relativedelta(months=teslim_ay-1)).strftime('%B %Y')})")
    print()

if __name__ == "__main__":
    main()
