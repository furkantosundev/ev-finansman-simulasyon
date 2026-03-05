#!/usr/bin/env python3
"""
Ev Finansmanı Karşılaştırma Simülasyonu — Dinamik Açık Modeli
- 5.7M TL ev, 181 gün sonra teslim
- Elde 4M TL nakit (mevduatta değerlendirilir)
- Aylık tasarruf = toplam ödeme kapasitesi (taksitler bundan çıkar)
- Evim/Fuzul: birikim açığı düşürmez (taksitler sistemde birikiyor)
- Kredi: 181 gün kredi ödemesi yok → tasarruf mevduatta birikir → açığı düşürür
"""

from datetime import datetime
from dateutil.relativedelta import relativedelta

# ─── GENEL SABITLER ──────────────────────────────────────
EV_FIYATI = 5_700_000
ELDE_NAKIT = 4_000_000
TESLIM_GUN = 181
BASLANGIC_TARIHI = datetime(2026, 2, 27)
AYLIK_TASARRUF = 120_000  # toplam aylık ödeme kapasitesi

# Mevduat parametreleri
YILLIK_BRUT_FAIZ = 0.39
YIL_GUN = 365

# Kredi parametreleri
KREDI_AYLIK_FAIZ = 0.025  # %2.50

# Evim sistemi parametreleri
ORG_BEDELI_ORANI = 0.07

# Fuzul baz (1M TL bazlı)
FUZUL_BAZ = 1_000_000
FUZUL_BAZ_PESINAT = 320_000
FUZUL_BAZ_TAKSIT = 20_000
FUZUL_BAZ_BALON = 110_000


# ─── ORTAK FONKSİYONLAR ─────────────────────────────────

def stopaj_orani(vade_gun):
    if vade_gun <= 180:
        return 0.175
    elif vade_gun <= 365:
        return 0.15
    else:
        return 0.10


def mevduat_getirisi(anapara, gun):
    """Belirli anapara ve gün için net mevduat getirisi hesaplar."""
    if anapara <= 0 or gun <= 0:
        return 0.0
    stopaj = stopaj_orani(gun)
    brut = anapara * YILLIK_BRUT_FAIZ * (gun / YIL_GUN)
    net = brut * (1 - stopaj)
    return net


def aylik_tasarruf_birikimi(aylik_tasarruf, teslim_gun):
    """Aylık tasarrufların teslim gününe kadar birikim + faiz toplamı.
    Sadece kredi senaryosu için geçerli (181 gün boyunca kredi ödemesi yok)."""
    teslim_ay = teslim_gun // 30
    birikim = 0.0
    for ay in range(1, teslim_ay + 1):
        kalan_gun = teslim_gun - (ay * 30)
        if kalan_gun > 0:
            birikim += aylik_tasarruf + mevduat_getirisi(aylik_tasarruf, kalan_gun)
        else:
            birikim += aylik_tasarruf
    return birikim


# ─── DİNAMİK AÇIK HESABI ────────────────────────────────

def hesapla_evim_acik():
    """Evim/Fuzul açığı: sadece mevduat getirisi, birikim dahil değil."""
    mevduat_gel = mevduat_getirisi(ELDE_NAKIT, TESLIM_GUN)
    evim_acik = max(0, EV_FIYATI - (ELDE_NAKIT + mevduat_gel))
    return evim_acik, mevduat_gel


def hesapla_kredi_acik():
    """Kredi açığı: mevduat + birikim (181g kredi ödemesi yok)."""
    mevduat_gel = mevduat_getirisi(ELDE_NAKIT, TESLIM_GUN)
    birikim = aylik_tasarruf_birikimi(AYLIK_TASARRUF, TESLIM_GUN)
    toplam_nakit = ELDE_NAKIT + mevduat_gel + birikim
    kredi_acik = max(0, EV_FIYATI - toplam_nakit)
    return kredi_acik, mevduat_gel, birikim, toplam_nakit


def hesapla_fuzul_iteratif_acik():
    """Fuzul'da peşinat mevduattan çıktığı için iteratif açık hesabı.
    Birikim dahil EDİLMEZ — taksitler zaten gelirden ödeniyor."""
    acik = max(0, EV_FIYATI - ELDE_NAKIT)
    for _ in range(20):
        oran = acik / FUZUL_BAZ if acik > 0 else 0
        pesinat = round(FUZUL_BAZ_PESINAT * oran)
        mevduattaki = ELDE_NAKIT - pesinat
        mev_gel = mevduat_getirisi(mevduattaki, TESLIM_GUN)
        toplam = mevduattaki + mev_gel
        acik_yeni = max(0, EV_FIYATI - toplam)
        if abs(acik_yeni - acik) < 1000:
            acik = acik_yeni
            break
        acik = acik_yeni
    return acik


# ─── SENARYO 0: SIFIR FİNANSMAN ─────────────────────────

def senaryo_sifir_finansman(mevduat_gel, birikim, toplam_nakit):
    kalan = toplam_nakit - EV_FIYATI
    kazanc = mevduat_gel + birikim

    print(f"\n{'#'*70}")
    print(f"  SENARYO 0: SIFIR FİNANSMAN")
    print(f"{'#'*70}")
    print(f"  Finansmana gerek yok!")
    print(f"  Toplam Nakit {TESLIM_GUN}. gün : {toplam_nakit:>14,.0f} TL")
    print(f"  Ev Fiyatı              : {EV_FIYATI:>14,.0f} TL")
    print(f"  Kalan                  : {kalan:>14,.0f} TL")

    return {
        "ad": "Sıfır Finansman",
        "sozlesme_tutar": 0,
        "toplam_odeme": EV_FIYATI,
        "finansman_maliyeti": 0,
        "mevduat_getirisi": kazanc,
        "firsat_maliyeti": 0,
        "net_maliyet": -kazanc,
        "aylik_yuk": AYLIK_TASARRUF,
        "aylik_yuk_max": AYLIK_TASARRUF,
        "nakit_181": toplam_nakit,
        "teslim": f"{TESLIM_GUN}. gün",
        "borc_bitis": "Yok",
        "borc_bitis_ay": 0,
    }


# ─── SENARYO 1: KLASİK EVİM SİSTEMİ ────────────────────

def senaryo_klasik_evim(evim_acik, mevduat_gel):
    tutar = evim_acik
    org_toplam = round(tutar * ORG_BEDELI_ORANI)
    genel_toplam = tutar + org_toplam
    taksit = round(tutar / 15)
    min_taksit_sayisi = int(15 * 0.40)

    org_ilk = round(org_toplam * (59500 / 119000))
    org_sonra = round((org_toplam - org_ilk) / 4)

    nakit_181 = ELDE_NAKIT + mevduat_gel  # birikim yok, taksitler gelirden

    print(f"\n{'#'*70}")
    print(f"  SENARYO 1: KLASİK EVİM SİSTEMİ (Emlak Katılım)")
    print(f"{'#'*70}")
    print(f"  Sözleşme Tutarı  : {tutar:>14,.0f} TL (evim açığı)")
    print(f"  Peşinat          : {'YOK':>14}")
    print(f"  Vade             : {'15':>14} ay")
    print(f"  Taksit           : {taksit:>14,.0f} TL/ay")
    print(f"  Org Bedeli (%7)  : {org_toplam:>14,.0f} TL")
    print(f"  Genel Toplam     : {genel_toplam:>14,.0f} TL")
    print(f"  Mevduattaki Para : {ELDE_NAKIT:>14,.0f} TL (tamamı)")

    if taksit > AYLIK_TASARRUF and AYLIK_TASARRUF > 0:
        print(f"  ⚠️  Taksit ({taksit:,.0f}) > Aylık kapasite ({AYLIK_TASARRUF:,.0f})!")

    print(f"\n  {'─'*66}")
    print(f"  {'Ay':>3} {'Tarih':>12} {'Taksit':>12} {'Org':>10} {'Ödeme':>12} {'Birikim':>12} {'%':>6}")
    print(f"  {'─'*66}")

    birikim = 0
    toplam_odenen = 0
    teslim_ay = None
    odemeler = []

    for ay in range(1, 16):
        t = BASLANGIC_TARIHI + relativedelta(months=ay - 1)
        gun = (t - BASLANGIC_TARIHI).days

        taksit_tutar = (tutar - birikim) if ay == 15 else taksit
        org = org_ilk if ay == 1 else (org_sonra if ay <= 5 else 0)
        odeme = taksit_tutar + org
        birikim += taksit_tutar
        toplam_odenen += odeme
        odemeler.append(odeme)

        if teslim_ay is None and birikim >= tutar * 0.40 and ay >= min_taksit_sayisi and gun >= 150:
            teslim_ay = ay

        isaret = " ◄ TESLİM" if ay == teslim_ay else ""
        print(f"  {ay:>3} {t.strftime('%d.%m.%Y'):>12}"
              f" {taksit_tutar:>11,.0f} {org:>9,.0f} {odeme:>11,.0f}"
              f" {birikim:>11,.0f} {birikim/tutar*100:>5.1f}%{isaret}")

    finansman_maliyeti = org_toplam
    net_maliyet = finansman_maliyeti - mevduat_gel
    bitis_tarihi = BASLANGIC_TARIHI + relativedelta(months=14)
    aylik_yuk_max = max(odemeler)
    aylik_yuk_ortalama = toplam_odenen / 15

    print(f"\n  {'='*66}")
    print(f"  SENARYO 1 ÖZET")
    print(f"  {'='*66}")
    print(f"  Sözleşme (evim açığı) : {tutar:>14,.0f} TL")
    print(f"  Toplam Ödeme          : {genel_toplam:>14,.0f} TL")
    print(f"  Org Bedeli (maliyet)  : {finansman_maliyeti:>14,.0f} TL")
    print(f"  Mevduat Getirisi      : {mevduat_gel:>14,.0f} TL")
    print(f"  NET MALİYET           : {net_maliyet:>14,.0f} TL")
    print(f"  Aylık Yük (ort)       : {aylik_yuk_ortalama:>14,.0f} TL/ay")
    print(f"  Aylık Yük (max)       : {aylik_yuk_max:>14,.0f} TL/ay")
    print(f"  {TESLIM_GUN}. Gün Nakit        : {nakit_181:>14,.0f} TL")
    print(f"  Borç Bitiş            : {bitis_tarihi.strftime('%B %Y')} (15. ay)")

    return {
        "ad": "Klasik Evim",
        "sozlesme_tutar": tutar,
        "toplam_odeme": genel_toplam,
        "finansman_maliyeti": finansman_maliyeti,
        "mevduat_getirisi": mevduat_gel,
        "firsat_maliyeti": 0,
        "net_maliyet": net_maliyet,
        "aylik_yuk": aylik_yuk_ortalama,
        "aylik_yuk_max": aylik_yuk_max,
        "nakit_181": nakit_181,
        "teslim": f"{teslim_ay}. ay" if teslim_ay else "?",
        "borc_bitis": bitis_tarihi.strftime("%B %Y"),
        "borc_bitis_ay": 15,
    }


# ─── SENARYO 2: FUZUL KAMPANYASI (İTERATİF) ─────────────

def senaryo_fuzul():
    tutar = hesapla_fuzul_iteratif_acik()
    if tutar <= 0:
        print(f"\n{'#'*70}")
        print(f"  SENARYO 2: FUZUL — Finansman gerekli değil")
        print(f"{'#'*70}")
        return None

    oran = tutar / FUZUL_BAZ
    org_toplam = round(tutar * ORG_BEDELI_ORANI)
    genel_toplam = tutar + org_toplam

    pesinat = round(FUZUL_BAZ_PESINAT * oran)
    taksit = round(FUZUL_BAZ_TAKSIT * oran)
    balon = round(FUZUL_BAZ_BALON * oran)
    mevduattaki = ELDE_NAKIT - pesinat

    # Org dağılımı: yarısı peşin, yarısı 4 taksit
    org_ilk = round(org_toplam / 2)
    org_sonra = round((org_toplam - org_ilk) / 4)

    # Balon yedirme (peşinat hariç, nakitten çıkıyor)
    toplam_taksitler = (taksit * 23) + (balon * 2)
    ortalama_aylik = toplam_taksitler / 25

    print(f"\n{'#'*70}")
    print(f"  SENARYO 2: FUZUL ERZİNCAN KAMPANYASI (İteratif Açık)")
    print(f"{'#'*70}")
    print(f"  Sözleşme Tutarı  : {tutar:>14,.0f} TL (iteratif açık)")
    print(f"  Peşinat          : {pesinat:>14,.0f} TL (4M'den çıkar)")
    print(f"  Aylık Taksit     : {taksit:>14,.0f} TL (1-23. ay)")
    print(f"  Balon Taksit     : {balon:>14,.0f} TL (24-25. ay)")
    print(f"  Ort. Aylık Yük   : {ortalama_aylik:>14,.0f} TL (balon yedirilmiş)")
    print(f"  Org Bedeli (%7)  : {org_toplam:>14,.0f} TL (1/2 peşin + 4 taksit)")
    print(f"  Genel Toplam     : {genel_toplam:>14,.0f} TL")
    print(f"  Mevduattaki Para : {mevduattaki:>14,.0f} TL (4M - peşinat)")

    print(f"\n  {'─'*76}")
    print(f"  {'Ay':>3} {'Tarih':>12} {'Taksit':>12} {'Org':>10} {'Ödeme':>12} {'Birikim':>12} {'%':>6}")
    print(f"  {'─'*76}")

    birikim_odeme = 0
    toplam_odenen = 0
    teslim_ay = None
    odemeler = []

    birikim_odeme += pesinat
    odeme_0 = pesinat + org_ilk
    toplam_odenen += odeme_0
    odemeler.append(odeme_0)

    print(f"  {'0':>3} {BASLANGIC_TARIHI.strftime('%d.%m.%Y'):>12}"
          f" {pesinat:>11,.0f} {org_ilk:>9,.0f} {odeme_0:>11,.0f}"
          f" {birikim_odeme:>11,.0f} {birikim_odeme/tutar*100:>5.1f}% Peşinat+Org(1/2)")

    for ay in range(1, 26):
        t = BASLANGIC_TARIHI + relativedelta(months=ay)
        taksit_tutar = taksit if ay <= 23 else balon
        org = org_sonra if 1 <= ay <= 4 else 0
        birikim_odeme += taksit_tutar
        odeme = taksit_tutar + org
        toplam_odenen += odeme
        odemeler.append(odeme)

        if teslim_ay is None and t.year >= 2026 and t.month >= 9:
            teslim_ay = ay

        isaret = " ◄ TESLİM" if ay == teslim_ay else ""
        balon_not = " (BALON)" if ay >= 24 else ""
        org_not = f" Org({ay}/4)" if org > 0 else ""

        print(f"  {ay:>3} {t.strftime('%d.%m.%Y'):>12}"
              f" {taksit_tutar:>11,.0f} {org:>9,.0f} {odeme:>11,.0f}"
              f" {birikim_odeme:>11,.0f} {birikim_odeme/tutar*100:>5.1f}%{isaret}{balon_not}{org_not}")

    mevduat_geliri = mevduat_getirisi(mevduattaki, TESLIM_GUN)
    firsat_maliyeti = mevduat_getirisi(pesinat, TESLIM_GUN)
    nakit_181 = mevduattaki + mevduat_geliri

    finansman_maliyeti = org_toplam
    net_maliyet = finansman_maliyeti - mevduat_geliri + firsat_maliyeti
    bitis_tarihi = BASLANGIC_TARIHI + relativedelta(months=25)
    max_odeme = max(odemeler[1:])  # [0] = peşinat, nakitten çıkıyor

    print(f"\n  {'='*66}")
    print(f"  SENARYO 2 ÖZET")
    print(f"  {'='*66}")
    print(f"  Sözleşme (iteratif)   : {tutar:>14,.0f} TL")
    print(f"  Toplam Ödeme          : {genel_toplam:>14,.0f} TL")
    print(f"  Org Bedeli (maliyet)  : {finansman_maliyeti:>14,.0f} TL")
    print(f"  Mevduat Getirisi      : {mevduat_geliri:>14,.0f} TL ({mevduattaki:,.0f}×{TESLIM_GUN}gün)")
    print(f"  Fırsat Maliyeti       : {firsat_maliyeti:>14,.0f} TL (peşinat faiz kaybı)")
    print(f"  NET MALİYET           : {net_maliyet:>14,.0f} TL")
    print(f"  Aylık Yük (ort/yedir) : {ortalama_aylik:>14,.0f} TL/ay")
    print(f"  Aylık Yük (max)       : {max_odeme:>14,.0f} TL/ay")
    print(f"  {TESLIM_GUN}. Gün Nakit        : {nakit_181:>14,.0f} TL")
    print(f"  Borç Bitiş            : {bitis_tarihi.strftime('%B %Y')} (25. ay)")

    return {
        "ad": "Fuzul Kampanya",
        "sozlesme_tutar": tutar,
        "toplam_odeme": genel_toplam,
        "finansman_maliyeti": finansman_maliyeti,
        "mevduat_getirisi": mevduat_geliri,
        "firsat_maliyeti": firsat_maliyeti,
        "net_maliyet": net_maliyet,
        "aylik_yuk": ortalama_aylik,
        "aylik_yuk_max": max_odeme,
        "nakit_181": nakit_181,
        "teslim": "Eylül 2026",
        "borc_bitis": bitis_tarihi.strftime("%B %Y"),
        "borc_bitis_ay": 25,
    }


# ─── SENARYO 3: BANKA KONUT KREDİSİ ────────────────────

def senaryo_kredi(kredi_acik, mevduat_gel, birikim, toplam_nakit, vade_ay=120):
    kredi = kredi_acik
    r = KREDI_AYLIK_FAIZ

    taksit = kredi * r * (1 + r)**vade_ay / ((1 + r)**vade_ay - 1)
    toplam_geri_odeme = taksit * vade_ay
    toplam_faiz = toplam_geri_odeme - kredi

    print(f"\n{'#'*70}")
    print(f"  SENARYO 3: BANKA KONUT KREDİSİ ({vade_ay} ay)")
    print(f"{'#'*70}")
    print(f"  Kredi Tutarı     : {kredi:>14,.0f} TL (kredi açığı)")
    print(f"  Peşinat          : {'YOK':>14}")
    print(f"  Aylık Faiz       :          %{r*100:.2f}")
    print(f"  Vade             : {vade_ay:>14} ay ({vade_ay/12:.1f} yıl)")
    print(f"  Aylık Taksit     : {taksit:>14,.2f} TL")
    print(f"  Toplam Geri Ödeme: {toplam_geri_odeme:>14,.0f} TL")
    print(f"  Toplam Faiz      : {toplam_faiz:>14,.0f} TL")
    print(f"  Mevduattaki Para : {ELDE_NAKIT:>14,.0f} TL (tamamı)")

    print(f"\n  {'─'*72}")
    print(f"  {'No':>4} {'Tarih':>12} {'Taksit':>13} {'Anapara':>13} {'Faiz':>13} {'Bakiye':>14}")
    print(f"  {'─'*72}")

    bakiye = kredi
    for ay in range(1, vade_ay + 1):
        t = BASLANGIC_TARIHI + relativedelta(months=ay)
        ay_faiz = bakiye * r
        ay_anapara = taksit - ay_faiz

        if ay == vade_ay:
            ay_anapara = bakiye
            taksit_goster = ay_anapara + ay_faiz
        else:
            taksit_goster = taksit

        bakiye -= ay_anapara

        if ay <= 12 or ay > vade_ay - 3 or ay % 12 == 0:
            print(f"  {ay:>4} {t.strftime('%d.%m.%Y'):>12} {taksit_goster:>12,.2f}"
                  f" {ay_anapara:>12,.2f} {ay_faiz:>12,.2f} {max(bakiye,0):>13,.2f}")
        elif ay == 13:
            print(f"  {'...':>4} {'...':>12} {'...':>12} {'...':>12} {'...':>12} {'...':>13}")

    kazanc = mevduat_gel + birikim
    finansman_maliyeti = toplam_faiz
    net_maliyet = finansman_maliyeti - kazanc
    bitis_tarihi = BASLANGIC_TARIHI + relativedelta(months=vade_ay)

    print(f"\n  {'='*66}")
    print(f"  SENARYO 3 ÖZET ({vade_ay} ay)")
    print(f"  {'='*66}")
    print(f"  Kredi (kredi açığı)   : {kredi:>14,.0f} TL")
    print(f"  Toplam Geri Ödeme     : {toplam_geri_odeme:>14,.0f} TL")
    print(f"  Faiz Maliyeti         : {finansman_maliyeti:>14,.0f} TL")
    print(f"  Mevduat+Birikim       : {kazanc:>14,.0f} TL")
    print(f"  NET MALİYET           : {net_maliyet:>14,.0f} TL")
    print(f"  Aylık Yük             : {taksit:>14,.0f} TL/ay")
    print(f"  {TESLIM_GUN}. Gün Nakit        : {toplam_nakit:>14,.0f} TL")
    print(f"  Borç Bitiş            : {bitis_tarihi.strftime('%B %Y')} ({vade_ay}. ay)")

    return {
        "ad": f"Kredi {vade_ay}ay",
        "sozlesme_tutar": kredi,
        "toplam_odeme": toplam_geri_odeme,
        "finansman_maliyeti": finansman_maliyeti,
        "mevduat_getirisi": kazanc,
        "firsat_maliyeti": 0,
        "net_maliyet": net_maliyet,
        "aylik_yuk": taksit,
        "aylik_yuk_max": taksit,
        "nakit_181": toplam_nakit,
        "teslim": "Kredi onayı anı",
        "borc_bitis": bitis_tarihi.strftime("%B %Y"),
        "borc_bitis_ay": vade_ay,
    }


# ─── KARŞILAŞTIRMA TABLOSU ──────────────────────────────

def karsilastirma_tablosu(sonuclar):
    print(f"\n{'#'*76}")
    print(f"  KARŞILAŞTIRMA ÖZET TABLOSU")
    print(f"{'#'*76}")

    header = f"  {'':>24}"
    for s in sonuclar:
        header += f" {s['ad']:>16}"
    print(header)
    print(f"  {'─'*76}")

    satirlar = [
        ("Sözleşme/Kredi", "sozlesme_tutar"),
        ("Toplam Ödeme", "toplam_odeme"),
        ("Finansman Maliyeti", "finansman_maliyeti"),
        ("Mevduat Getirisi (+)", "mevduat_getirisi"),
        ("Fırsat Maliyeti (−)", "firsat_maliyeti"),
        ("NET MALİYET", "net_maliyet"),
        ("Aylık Yük (ort)", "aylik_yuk"),
        ("Aylık Yük (max)", "aylik_yuk_max"),
        (f"{TESLIM_GUN}. Gün Nakit", "nakit_181"),
    ]

    for baslik, key in satirlar:
        satir = f"  {baslik:>24}"
        for s in sonuclar:
            val = s[key]
            satir += f" {val:>15,.0f}"
        print(satir)

    print(f"  {'─'*76}")
    satir = f"  {'Teslim':>24}"
    for s in sonuclar:
        satir += f" {s['teslim']:>16}"
    print(satir)

    satir = f"  {'Borç Bitiş':>24}"
    for s in sonuclar:
        satir += f" {s['borc_bitis']:>16}"
    print(satir)

    en_dusuk = min(sonuclar, key=lambda s: s["net_maliyet"])
    print(f"\n  ★ En düşük net maliyet: {en_dusuk['ad']} ({en_dusuk['net_maliyet']:,.0f} TL)")


# ─── MAIN ────────────────────────────────────────────────

def main():
    statik_acik = EV_FIYATI - ELDE_NAKIT
    evim_acik, mevduat_gel = hesapla_evim_acik()
    kredi_acik, _, birikim, kredi_toplam_nakit = hesapla_kredi_acik()

    print(f"\n{'='*70}")
    print(f"  EV FİNANSMANI — DİNAMİK AÇIK MODELİ")
    print(f"{'='*70}")
    print(f"  Ev Fiyatı        : {EV_FIYATI:>14,.0f} TL")
    print(f"  Elde Nakit       : {ELDE_NAKIT:>14,.0f} TL")
    print(f"  Statik Açık      : {statik_acik:>14,.0f} TL")
    print(f"  Mevduat Getirisi : {mevduat_gel:>14,.0f} TL ({TESLIM_GUN} gün)")
    print(f"  Aylık Birikim    : {birikim:>14,.0f} TL ({AYLIK_TASARRUF:,.0f}/ay × {TESLIM_GUN//30} ay + faiz, sadece kredi)")
    print(f"  ★ Evim/Fuzul Açık: {evim_acik:>14,.0f} TL (birikim hariç)")
    print(f"  ★ Kredi Açığı    : {kredi_acik:>14,.0f} TL (birikim dahil)")
    print(f"  Mevduat Faizi    : %{YILLIK_BRUT_FAIZ*100:.0f} brüt yıllık")
    print(f"  Kredi Faizi      : %{KREDI_AYLIK_FAIZ*100:.2f} aylık")
    print(f"  Stopaj ({TESLIM_GUN} gün)  : %{stopaj_orani(TESLIM_GUN)*100:.1f}")

    sonuclar = []

    # Sıfır Finansman (kredi perspektifinden)
    if kredi_acik <= 0:
        s0 = senaryo_sifir_finansman(mevduat_gel, birikim, kredi_toplam_nakit)
        sonuclar.append(s0)

    # Klasik Evim (evim_acik kullanır)
    if evim_acik > 0:
        s1 = senaryo_klasik_evim(evim_acik, mevduat_gel)
        sonuclar.append(s1)

    # Fuzul (iteratif, birikim hariç)
    s2 = senaryo_fuzul()
    if s2:
        sonuclar.append(s2)

    # Kredi (kredi_acik kullanır, birikim dahil)
    if kredi_acik > 0:
        for vade in [15, 60, 120]:
            s3 = senaryo_kredi(kredi_acik, mevduat_gel, birikim, kredi_toplam_nakit, vade_ay=vade)
            sonuclar.append(s3)

    if sonuclar:
        karsilastirma_tablosu(sonuclar)
    else:
        print("\n  🎉 Hiçbir finansmana gerek yok!")

    print()


if __name__ == "__main__":
    main()
