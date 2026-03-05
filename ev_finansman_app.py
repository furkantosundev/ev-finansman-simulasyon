#!/usr/bin/env python3
"""
Ev Finansmanı Karşılaştırma — Streamlit Dashboard
Dinamik Finansman Açığı Optimizasyonu
Çalıştır: streamlit run ev_finansman_app.py
"""

import streamlit as st
import pandas as pd
from datetime import datetime
from dateutil.relativedelta import relativedelta

# ─── SAYFA AYARLARI ──────────────────────────────────────
st.set_page_config(
    page_title="Ev Finansmanı Karşılaştırma",
    page_icon="🏠",
    layout="wide",
)

st.title("🏠 Ev Finansmanı Karşılaştırma Simülasyonu")

# ─── ORTAK FONKSİYONLAR ─────────────────────────────────

def mevduat_getirisi(anapara, gun, yillik_brut_faiz, stopaj):
    if anapara <= 0 or gun <= 0:
        return 0.0
    brut = anapara * yillik_brut_faiz * (gun / 365)
    return brut * (1 - stopaj)

def aylik_tasarruf_birikimi(aylik_tasarruf, teslim_gun, yillik_brut_faiz, stopaj):
    """Aylık tasarrufların teslim gününe kadar birikim + faiz toplamı."""
    teslim_ay = teslim_gun // 30
    birikim = 0.0
    for ay in range(1, teslim_ay + 1):
        kalan_gun = teslim_gun - (ay * 30)
        if kalan_gun > 0:
            birikim += aylik_tasarruf + mevduat_getirisi(aylik_tasarruf, kalan_gun, yillik_brut_faiz, stopaj)
        else:
            birikim += aylik_tasarruf
    return birikim

def fmt(val):
    """TL formatla."""
    return f"{val:,.0f}"

def fmt_pct(val):
    return f"%{val*100:.2f}"

# ─── SIDEBAR: PARAMETRELERİ ─────────────────────────────

st.sidebar.header("⚙️ Parametreler")

ev_fiyati = st.sidebar.number_input("Ev Fiyatı (TL)", value=5_700_000, step=100_000, format="%d")
elde_nakit = st.sidebar.number_input("Elde Nakit (TL)", value=4_000_000, step=100_000, format="%d")
statik_acik = ev_fiyati - elde_nakit
st.sidebar.metric("Statik Finansman Açığı", f"{fmt(statik_acik)} TL")

teslim_gun = st.sidebar.number_input("Teslime Kalan (gün)", value=181, step=1)
baslangic_tarihi = datetime.now()

st.sidebar.divider()
st.sidebar.subheader("Aylık Ödeme Kapasitesi")
aylik_tasarruf = st.sidebar.slider("Aylık Taksit/Birikim Kapasitesi (TL)", 0, 200_000, 30_000, 10_000)

st.sidebar.divider()
st.sidebar.subheader("Mevduat")
yillik_brut_faiz = st.sidebar.slider("Yıllık Brüt Faiz (%)", 10.0, 60.0, 39.0, 0.5) / 100

# Stopaj oranı: varsayılan vadeye göre otomatik belirlenir
_default_stopaj = 17.5 if teslim_gun <= 180 else (15.0 if teslim_gun <= 365 else 10.0)
stopaj_orani = st.sidebar.slider("Stopaj Oranı (%)", 0.0, 30.0, _default_stopaj, 0.5,
                                  help="≤180g: %17.5 | ≤365g: %15 | >365g: %10") / 100

st.sidebar.subheader("Kredi")
kredi_aylik_faiz = st.sidebar.slider("Aylık Kredi Faizi (%)", 0.50, 5.00, 2.50, 0.10) / 100

st.sidebar.subheader("Evim Sistemi")
org_orani = st.sidebar.slider("Org Bedeli (%)", 0.0, 15.0, 7.0, 0.5) / 100

st.sidebar.subheader("Kredi Vade Seçenekleri")
kredi_vade_1 = st.sidebar.number_input("Vade 1 (ay)", value=15, step=1)
kredi_vade_2 = st.sidebar.number_input("Vade 2 (ay)", value=24, step=1)
kredi_vade_3 = st.sidebar.number_input("Vade 3 (ay)", value=36, step=1)
kredi_vade_4 = st.sidebar.number_input("Vade 4 (ay)", value=48, step=1)
kredi_vade_5 = st.sidebar.number_input("Vade 5 (ay)", value=60, step=1)
kredi_vade_6 = st.sidebar.number_input("Vade 6 (ay)", value=72, step=1)
kredi_vade_7 = st.sidebar.number_input("Vade 7 (ay)", value=120, step=1)

# ─── DİNAMİK AÇIK HESABI ────────────────────────────────

# 4M'nin 181 günlük mevduat getirisi (tüm senaryolarda ortak)
mevduat_gel_181 = mevduat_getirisi(elde_nakit, teslim_gun, yillik_brut_faiz, stopaj_orani)

# Evim/Fuzul açığı: aylık tasarruf açığı düşürmez (taksitler zaten bundan ödeniyor)
evim_acik = max(0, ev_fiyati - (elde_nakit + mevduat_gel_181))

# Kredi açığı: 181 gün boyunca kredi ödemesi yok → tasarruf mevduatta birikir
birikim_181 = aylik_tasarruf_birikimi(aylik_tasarruf, teslim_gun, yillik_brut_faiz, stopaj_orani)
kredi_toplam_nakit_181 = elde_nakit + mevduat_gel_181 + birikim_181
kredi_acik = max(0, ev_fiyati - kredi_toplam_nakit_181)

teslim_ay_sayisi = teslim_gun // 30

# ─── ÜST BİLGİ KARTLARI ────────────────────────────────

st.header("📐 Dinamik Finansman Açığı Hesabı")

c1, c2, c3 = st.columns(3)
c1.metric("Statik Açık", f"{fmt(statik_acik)} TL")
c2.metric(f"Mevduat Getirisi ({teslim_gun}g)", f"{fmt(mevduat_gel_181)} TL")
c3.metric(f"Aylık Birikim ({teslim_ay_sayisi} ay, sadece kredi)", f"{fmt(birikim_181)} TL")

c4, c5, c6 = st.columns(3)
c4.metric("Evim/Fuzul Açığı", f"{fmt(evim_acik)} TL",
          delta=f"{fmt(evim_acik - statik_acik)} TL (mevduat etkisi)", delta_color="inverse")
c5.metric("Kredi Açığı", f"{fmt(kredi_acik)} TL",
          delta=f"{fmt(kredi_acik - statik_acik)} TL (mevduat+birikim)", delta_color="inverse")
c6.metric("Kredi Finansman Gerekli mi?", "Hayır ✓" if kredi_acik <= 0 else "Evet")

st.info(
    "**Evim/Fuzul:** Aylık tasarruf = taksit ödeme kapasitesi. Taksitler sistemde birikiyor, "
    "açığı ayrıca düşürmez.  \n"
    "**Kredi:** 181 gün boyunca kredi ödemesi yok → tasarruf mevduatta birikir → açığı düşürür."
)

st.divider()

# ═══════════════════════════════════════════════════════════
# SENARYO 0: SIFIR FİNANSMAN (gercek_acik <= 0 ise)
# ═══════════════════════════════════════════════════════════

def hesapla_sifir_finansman():
    kalan = kredi_toplam_nakit_181 - ev_fiyati
    kazanc = mevduat_gel_181 + birikim_181
    ozet = {
        "ad": "Sıfır Finansman",
        "sozlesme_tutar": 0,
        "finansman_gerekli": False,
        "toplam_odeme": ev_fiyati,
        "finansman_maliyeti": 0,
        "mevduat_getirisi": kazanc,
        "firsat_maliyeti": 0,
        "net_maliyet": -kazanc,
        "aylik_yuk": aylik_tasarruf,
        "aylik_yuk_max": aylik_tasarruf,
        "nakit_181": kredi_toplam_nakit_181,
        "teslim": f"{teslim_gun} gün",
        "borc_bitis": "Yok",
        "borc_bitis_ay": 0,
    }
    rows = [{
        "Ay": 0, "Tarih": baslangic_tarihi.strftime("%d.%m.%Y"),
        "Açıklama": "Teslimde ödeme",
        "Tutar": ev_fiyati,
        "Kalan Nakit": kalan,
    }]
    return pd.DataFrame(rows), ozet

# ═══════════════════════════════════════════════════════════
# SENARYO 1: KLASİK EVİM
# ═══════════════════════════════════════════════════════════

def hesapla_klasik_evim():
    tutar = evim_acik
    if tutar <= 0:
        return None, None

    org_toplam = round(tutar * org_orani)
    genel_toplam = tutar + org_toplam
    taksit = round(tutar / 15)

    org_ilk = round(org_toplam * (59500 / 119000))
    org_sonra = round((org_toplam - org_ilk) / 4)

    rows = []
    birikim = 0
    toplam_odenen = 0
    teslim_ay = None

    for ay in range(1, 16):
        t = baslangic_tarihi + relativedelta(months=ay - 1)
        gun = (t - baslangic_tarihi).days

        taksit_tutar = (tutar - birikim) if ay == 15 else taksit
        org = org_ilk if ay == 1 else (org_sonra if ay <= 5 else 0)
        odeme = taksit_tutar + org
        birikim += taksit_tutar
        toplam_odenen += odeme

        if teslim_ay is None and birikim >= tutar * 0.40 and ay >= int(15 * 0.40) and gun >= 150:
            teslim_ay = ay

        rows.append({
            "Ay": ay,
            "Tarih": t.strftime("%d.%m.%Y"),
            "Taksit": taksit_tutar,
            "Org": org,
            "Ödeme": odeme,
            "Birikim": birikim,
            "Birikim %": birikim / tutar * 100 if tutar > 0 else 0,
            "Teslim": "✓" if ay == teslim_ay else "",
        })

    # Aylık yük uyarısı
    if taksit > aylik_tasarruf and aylik_tasarruf > 0:
        st.warning(f"⚠️ Klasik Evim taksiti ({fmt(taksit)} TL) aylık tasarruftan ({fmt(aylik_tasarruf)} TL) büyük!")

    fin_maliyet = org_toplam
    net_maliyet = fin_maliyet - mevduat_gel_181
    bitis = baslangic_tarihi + relativedelta(months=14)
    nakit_181 = elde_nakit + mevduat_gel_181  # birikim yok, taksitler gelirden

    ozet = {
        "ad": "Klasik Evim",
        "sozlesme_tutar": tutar,
        "finansman_gerekli": True,
        "toplam_odeme": genel_toplam,
        "finansman_maliyeti": fin_maliyet,
        "mevduat_getirisi": mevduat_gel_181,
        "firsat_maliyeti": 0,
        "net_maliyet": net_maliyet,
        "aylik_yuk": toplam_odenen / 15,
        "aylik_yuk_max": max(r["Ödeme"] for r in rows),
        "nakit_181": nakit_181,
        "teslim": f"{(baslangic_tarihi + relativedelta(months=teslim_ay - 1) - baslangic_tarihi).days} gün" if teslim_ay else "?",
        "borc_bitis": bitis.strftime("%B %Y"),
        "borc_bitis_ay": 15,
    }
    return pd.DataFrame(rows), ozet

# ═══════════════════════════════════════════════════════════
# SENARYO 2: FUZUL (İTERATİF)
# ═══════════════════════════════════════════════════════════

def hesapla_fuzul():
    # İteratif açık hesabı: peşinat mevduattan çıkar → faiz düşer → açık artar
    # Birikim dahil EDİLMEZ — taksitler zaten gelirden (aylik_tasarruf) ödeniyor
    acik = max(0, ev_fiyati - elde_nakit)  # başlangıç tahmini
    for _ in range(20):
        oran = acik / 1_000_000 if acik > 0 else 0
        pesinat = round(320_000 * oran)
        mevduattaki = elde_nakit - pesinat
        mev_gel = mevduat_getirisi(mevduattaki, teslim_gun, yillik_brut_faiz, stopaj_orani)
        toplam = mevduattaki + mev_gel
        acik_yeni = max(0, ev_fiyati - toplam)
        if abs(acik_yeni - acik) < 1000:
            acik = acik_yeni
            break
        acik = acik_yeni

    if acik <= 0:
        return None, None

    tutar = acik
    oran = tutar / 1_000_000
    org_toplam = round(tutar * org_orani)
    genel_toplam = tutar + org_toplam

    pesinat = round(320_000 * oran)
    taksit = round(20_000 * oran)
    balon = round(110_000 * oran)
    mevduattaki = elde_nakit - pesinat

    # Balon yedirme: aylık taksitler / toplam ay = ortalama aylık yük (peşinat hariç, nakitten çıkıyor)
    toplam_taksitler = (taksit * 23) + (balon * 2)
    ortalama_aylik = toplam_taksitler / 25  # 25 ay taksit dönemi

    # Org dağılımı: yarısı peşin, yarısı 4 taksit
    org_ilk = round(org_toplam / 2)
    org_sonra = round((org_toplam - org_ilk) / 4)

    rows = []
    birikim = pesinat
    toplam_odenen = pesinat + org_ilk
    teslim_ay = None

    # Satır 0: Peşinat + Org(1/2) — bugün
    rows.append({
        "Ay": 0, "Tarih": baslangic_tarihi.strftime("%d.%m.%Y"),
        "Taksit": pesinat, "Org": org_ilk, "Ödeme": pesinat + org_ilk,
        "Birikim": birikim, "Birikim %": birikim / tutar * 100 if tutar > 0 else 0,
        "Teslim": "", "Not": "Peşinat+Org(1/2)",
    })

    # Satır 1: İlk taksit + Org(1/4) — aynı gün
    birikim += taksit
    toplam_odenen += taksit + org_sonra
    rows.append({
        "Ay": 1, "Tarih": baslangic_tarihi.strftime("%d.%m.%Y"),
        "Taksit": taksit, "Org": org_sonra, "Ödeme": taksit + org_sonra,
        "Birikim": birikim, "Birikim %": birikim / tutar * 100 if tutar > 0 else 0,
        "Teslim": "", "Not": "Org(1/4)",
    })

    for ay in range(2, 26):
        t = baslangic_tarihi + relativedelta(months=ay - 1)
        taksit_tutar = taksit if ay <= 23 else balon
        org = org_sonra if 2 <= ay <= 4 else 0  # org 2/4, 3/4, 4/4
        birikim += taksit_tutar
        odeme = taksit_tutar + org
        toplam_odenen += odeme

        gun_gecen = (t - baslangic_tarihi).days
        if teslim_ay is None and gun_gecen >= teslim_gun:
            teslim_ay = ay

        not_str = "BALON" if ay >= 24 else ""
        if org > 0:
            not_str = f"Org({ay}/4)" if not not_str else f"{not_str}+Org"

        rows.append({
            "Ay": ay, "Tarih": t.strftime("%d.%m.%Y"),
            "Taksit": taksit_tutar, "Org": org, "Ödeme": odeme,
            "Birikim": birikim, "Birikim %": birikim / tutar * 100 if tutar > 0 else 0,
            "Teslim": "✓" if ay == teslim_ay else "",
            "Not": not_str,
        })

    mev_gel = mevduat_getirisi(mevduattaki, teslim_gun, yillik_brut_faiz, stopaj_orani)
    firsat = mevduat_getirisi(pesinat, teslim_gun, yillik_brut_faiz, stopaj_orani)
    nakit_181 = mevduattaki + mev_gel
    fin_maliyet = org_toplam
    net_maliyet = fin_maliyet - mev_gel + firsat
    bitis = baslangic_tarihi + relativedelta(months=24)  # Ay 0=bugün, son ay=24. ayda
    max_odeme = max(r["Ödeme"] for r in rows if r["Ay"] > 0)  # Ay 0 = peşinat, nakitten

    ozet = {
        "ad": "Fuzul Kampanya",
        "sozlesme_tutar": tutar,
        "finansman_gerekli": True,
        "toplam_odeme": genel_toplam,
        "finansman_maliyeti": fin_maliyet,
        "mevduat_getirisi": mev_gel,
        "firsat_maliyeti": firsat,
        "net_maliyet": net_maliyet,
        "aylik_yuk": ortalama_aylik,
        "aylik_yuk_max": max_odeme,
        "nakit_181": nakit_181,
        "teslim": f"{teslim_gun} gün",
        "borc_bitis": bitis.strftime("%B %Y"),
        "borc_bitis_ay": 25,
    }
    return pd.DataFrame(rows), ozet

# ═══════════════════════════════════════════════════════════
# SENARYO 3: KREDİ
# ═══════════════════════════════════════════════════════════

def hesapla_kredi(vade_ay):
    kredi = kredi_acik
    if kredi <= 0:
        return None, None

    r = kredi_aylik_faiz
    taksit = kredi * r * (1 + r)**vade_ay / ((1 + r)**vade_ay - 1)
    toplam_geri = taksit * vade_ay
    toplam_faiz = toplam_geri - kredi

    rows = []
    bakiye = kredi
    for ay in range(1, vade_ay + 1):
        t = baslangic_tarihi + relativedelta(months=ay)
        ay_faiz = bakiye * r
        ay_anapara = taksit - ay_faiz
        if ay == vade_ay:
            ay_anapara = bakiye
        bakiye -= ay_anapara

        rows.append({
            "Ay": ay, "Tarih": t.strftime("%d.%m.%Y"),
            "Taksit": taksit if ay < vade_ay else ay_anapara + ay_faiz,
            "Anapara": ay_anapara, "Faiz": ay_faiz,
            "Bakiye": max(bakiye, 0),
        })

    # Kredi senaryosunda 4M tamamı mevduatta + birikim (peşinat yok, 181g kredi ödemesi yok)
    kredi_mevduat_ve_birikim = mevduat_gel_181 + birikim_181
    net_maliyet = toplam_faiz - kredi_mevduat_ve_birikim
    bitis = baslangic_tarihi + relativedelta(months=vade_ay)

    ozet = {
        "ad": f"Kredi {vade_ay}ay",
        "sozlesme_tutar": kredi,
        "finansman_gerekli": True,
        "toplam_odeme": toplam_geri,
        "finansman_maliyeti": toplam_faiz,
        "mevduat_getirisi": kredi_mevduat_ve_birikim,
        "firsat_maliyeti": 0,
        "net_maliyet": net_maliyet,
        "aylik_yuk": taksit,
        "aylik_yuk_max": taksit,
        "nakit_181": kredi_toplam_nakit_181,
        "teslim": f"{teslim_gun} gün",
        "borc_bitis": bitis.strftime("%B %Y"),
        "borc_bitis_ay": vade_ay,
    }
    return pd.DataFrame(rows), ozet

# ─── HESAPLA ─────────────────────────────────────────────

tum_senaryolar = []
tum_df = {}

# Sıfır Finansman (kredi senaryosu perspektifinden: birikim dahil)
if kredi_acik <= 0:
    df_sifir, oz_sifir = hesapla_sifir_finansman()
    tum_senaryolar.append(oz_sifir)
    tum_df["Sıfır Finansman"] = df_sifir

# Klasik Evim (evim_acik kullanır)
df_klasik, oz_klasik = hesapla_klasik_evim()
if oz_klasik:
    tum_senaryolar.append(oz_klasik)
    tum_df["Klasik Evim"] = df_klasik

# Fuzul
df_fuzul, oz_fuzul = hesapla_fuzul()
if oz_fuzul:
    tum_senaryolar.append(oz_fuzul)
    tum_df["Fuzul Kampanya"] = df_fuzul

# Kredi seçenekleri
for vade in [kredi_vade_1, kredi_vade_2, kredi_vade_3, kredi_vade_4, kredi_vade_5, kredi_vade_6, kredi_vade_7]:
    df_k, oz_k = hesapla_kredi(vade)
    if oz_k:
        tum_senaryolar.append(oz_k)
        tum_df[oz_k["ad"]] = df_k

if not tum_senaryolar:
    st.success("🎉 Finansmana gerek yok! Mevduat getirisi ve birikim ile ev fiyatını karşılayabilirsiniz.")
    st.stop()

# ═══════════════════════════════════════════════════════════
# KARŞILAŞTIRMA TABLOSU
# ═══════════════════════════════════════════════════════════

st.header("📊 Karşılaştırma Özeti")

with st.expander("ℹ️ Kolon Açıklamaları", expanded=False):
    st.markdown("""
| Kolon | Formül / Açıklama |
|-------|-------------------|
| **Sözleşme/Kredi** | Finansman kuruluşuyla yapılan sözleşme veya kredi tutarı |
| **Toplam Ödeme** | Sözleşme tutarı + org bedeli (veya kredi anapara + faiz) |
| **Finansman Maliyeti** | Evim/Fuzul: org bedeli · Kredi: toplam faiz |
| **Mevduat Getirisi** | Elde kalan nakdin {teslim_gun} günlük net mevduat faizi (brüt × (1 − stopaj)). Peşinat varsa düşük gelir |
| **Net Kazanç** | Mevduat Getirisi − Finansman Maliyeti. Pozitif = kazanç |
| **Gerçek Maliyet** | Ev Fiyatı + Finansman Maliyeti − Mevduat Getirisi |
| **Aylık Yük (ort)** | Toplam taksitler ÷ toplam ay (peşinat hariç) |
| **Aylık Yük (max)** | En yüksek aylık ödeme (peşinat hariç) |
| **{teslim_gun}. Gün Nakit** | Teslim günü elde kalan nakit (mevduat getirisi dahil) |
| **{teslim_gun}. Gün Elde** | {teslim_gun}. Gün Nakit + Sözleşme/Kredi tutarı |
""")

karsilastirma_rows = []
for s in tum_senaryolar:
    net_kazanc = s["mevduat_getirisi"] - s["finansman_maliyeti"]
    gercek_maliyet = ev_fiyati + s["finansman_maliyeti"] - s["mevduat_getirisi"]
    karsilastirma_rows.append({
        "Senaryo": s["ad"],
        "Sözleşme/Kredi": s["sozlesme_tutar"],
        "Finansman Gerekli": "Hayır" if not s["finansman_gerekli"] else "Evet",
        "Toplam Ödeme": s["toplam_odeme"],
        "Finansman Maliyeti": s["finansman_maliyeti"],
        "Mevduat Getirisi": s["mevduat_getirisi"],
        "Net Kazanç": net_kazanc,
        "Gerçek Maliyet": gercek_maliyet,
        "Aylık Yük (ort)": s["aylik_yuk"],
        "Aylık Yük (max)": s["aylik_yuk_max"],
        f"{teslim_gun}. Gün Nakit": s["nakit_181"],
        f"{teslim_gun}. Gün Elde": s["nakit_181"] + s["sozlesme_tutar"],
        "Teslim": s["teslim"],
        "Borç Bitiş": s["borc_bitis"],
    })

df_karsilastirma = pd.DataFrame(karsilastirma_rows).set_index("Senaryo")

num_cols = ["Sözleşme/Kredi", "Toplam Ödeme", "Finansman Maliyeti",
            "Mevduat Getirisi", "Net Kazanç",
            "Gerçek Maliyet", "Aylık Yük (ort)", "Aylık Yük (max)",
            f"{teslim_gun}. Gün Nakit", f"{teslim_gun}. Gün Elde"]

styled = df_karsilastirma.style.format(
    {c: "{:,.0f}" for c in num_cols}
).apply(
    lambda col: [
        "background-color: #d4edda; font-weight: bold"
        if col.name == "Gerçek Maliyet" and v == col.min()
        else ""
        for v in col
    ],
    subset=["Gerçek Maliyet"]
)

st.dataframe(styled, use_container_width=True, height=250)

en_iyi = min(tum_senaryolar, key=lambda s: s["finansman_maliyeti"] - s["mevduat_getirisi"])
en_iyi_gercek = ev_fiyati + en_iyi["finansman_maliyeti"] - en_iyi["mevduat_getirisi"]
st.success(f"**En düşük gerçek maliyet:** {en_iyi['ad']} → **{fmt(en_iyi_gercek)} TL**")

# ═══════════════════════════════════════════════════════════
# GÖRSEL KARŞILAŞTIRMALAR
# ═══════════════════════════════════════════════════════════

st.divider()
col_left, col_right = st.columns(2)

with col_left:
    st.subheader("Gerçek Maliyet Karşılaştırması")
    chart_data = pd.DataFrame({
        "Senaryo": [s["ad"] for s in tum_senaryolar],
        "Gerçek Maliyet (TL)": [ev_fiyati + s["finansman_maliyeti"] - s["mevduat_getirisi"] for s in tum_senaryolar],
    }).set_index("Senaryo")
    st.bar_chart(chart_data)

with col_right:
    st.subheader("Aylık Yük (ort) Karşılaştırması")
    chart_data2 = pd.DataFrame({
        "Senaryo": [s["ad"] for s in tum_senaryolar],
        "Aylık Yük ort (TL)": [s["aylik_yuk"] for s in tum_senaryolar],
    }).set_index("Senaryo")
    st.bar_chart(chart_data2)

# ═══════════════════════════════════════════════════════════
# DETAYLI ÖDEME PLANLARI
# ═══════════════════════════════════════════════════════════

st.divider()
st.header("📋 Detaylı Ödeme Planları")

tab_names = list(tum_df.keys())
if tab_names:
    tabs = st.tabs(tab_names)

    def goster_evim_ozet(ozet):
        c1, c2, c3, c4 = st.columns(4)
        c1.metric("Sözleşme/Kredi", f"{fmt(ozet['sozlesme_tutar'])} TL")
        c2.metric("Mevduat Getirisi", f"{fmt(ozet['mevduat_getirisi'])} TL")
        gercek = ev_fiyati + ozet['finansman_maliyeti'] - ozet['mevduat_getirisi']
        c3.metric("Gerçek Maliyet", f"{fmt(gercek)} TL")
        c4.metric("Borç Bitiş", ozet["borc_bitis"])

    def format_evim_df(df):
        cols_fmt = {}
        for c in ["Taksit", "Org", "Ödeme", "Birikim", "Tutar", "Kalan Nakit"]:
            if c in df.columns:
                cols_fmt[c] = "{:,.0f}"
        if "Birikim %" in df.columns:
            cols_fmt["Birikim %"] = "{:.1f}%"
        return df.style.format(cols_fmt)

    def format_kredi_df(df):
        return df.style.format({
            "Taksit": "{:,.2f}",
            "Anapara": "{:,.2f}",
            "Faiz": "{:,.2f}",
            "Bakiye": "{:,.2f}",
        })

    for i, name in enumerate(tab_names):
        with tabs[i]:
            # Find matching ozet
            ozet = next(s for s in tum_senaryolar if s["ad"] == name)
            goster_evim_ozet(ozet)
            df = tum_df[name]
            if "Bakiye" in df.columns:
                st.dataframe(format_kredi_df(df), use_container_width=True, hide_index=True)
            else:
                st.dataframe(format_evim_df(df), use_container_width=True, hide_index=True)

# ─── FOOTER ──────────────────────────────────────────────
st.divider()
st.caption(
    f"Hesaplama tarihi: {datetime.now().strftime('%d.%m.%Y %H:%M')} | "
    f"Stopaj: %{stopaj_orani*100:.1f} | "
    f"Mevduat: %{yillik_brut_faiz*100:.0f} brüt yıllık | "
    f"Dinamik açık modeli (aylık tasarruf: {fmt(aylik_tasarruf)} TL)"
)
