#!/usr/bin/env python3
"""
Banka mevduat hesaplama yöntemi keşfi.
%15 stopaj ile bankanın verdiği rakamlara ulaşmaya çalışıyoruz.

Banka verileri:
  4.000.000 TL → net 647.224 TL
  1.000.000 TL → net 153.934 TL
"""

brut_oran = 0.415
stopaj = 0.15  # güncel oran

testler = [
    (4_000_000, 647_224),
    (1_000_000, 153_934),
]

print("=" * 70)
print(f"Brüt Oran: %{brut_oran*100} | Stopaj: %{stopaj*100}")
print("=" * 70)

for anapara, hedef in testler:
    print(f"\n{'─'*70}")
    print(f"ANAPARA: {anapara:>12,} TL | HEDEF NET: {hedef:>10,} TL")
    print(f"{'─'*70}")

    # Ters hesap: basit faiz kaç gün?
    gerekli_gun = hedef / (anapara * brut_oran * (1 - stopaj) / 365)
    print(f"\n  Basit faiz için gerekli gün: {gerekli_gun:.2f}")

    # Basit faiz farklı gün sayıları
    print(f"\n  Basit faiz (Anapara × Oran × Gün / 365 × (1-stopaj)):")
    for gun in [150, 155, 159, 160, 162, 165, 167, 168, 170, 175, 180, 182, 183, 184, 185]:
        brut = anapara * brut_oran * gun / 365
        net = brut * (1 - stopaj)
        fark = net - hedef
        isaret = "◀ EŞLEŞME" if abs(fark) < 200 else ("≈" if abs(fark) < 1000 else "")
        print(f"    {gun:>3} gün: net={net:>12,.0f} TL (fark: {fark:>+10,.0f}) {isaret}")

    # Bileşik: 32 günlük vade
    print(f"\n  32 günlük vade, bileşik yenileme:")
    for donem in range(4, 7):
        bakiye = anapara
        toplam_net = 0
        for _ in range(donem):
            brut = bakiye * brut_oran * 32 / 365
            net = brut * (1 - stopaj)
            toplam_net += net
            bakiye += net
        fark = toplam_net - hedef
        isaret = "◀ EŞLEŞME" if abs(fark) < 500 else ""
        print(f"    {donem} dönem ({donem*32:>3} gün): net={toplam_net:>12,.0f} TL (fark: {fark:>+10,.0f}) {isaret}")

    # Bileşik: aylık (yıllık/12)
    print(f"\n  Aylık bileşik (oran/12):")
    for ay in [5, 6]:
        bakiye = anapara
        toplam_net = 0
        for _ in range(ay):
            brut = bakiye * (brut_oran / 12)
            net = brut * (1 - stopaj)
            toplam_net += net
            bakiye += net
        fark = toplam_net - hedef
        isaret = "◀ EŞLEŞME" if abs(fark) < 500 else ""
        print(f"    {ay} ay: net={toplam_net:>12,.0f} TL (fark: {fark:>+10,.0f}) {isaret}")

    # Bileşik: 30 günlük vade
    print(f"\n  30 günlük vade, bileşik yenileme:")
    for donem in range(4, 8):
        bakiye = anapara
        toplam_net = 0
        for _ in range(donem):
            brut = bakiye * brut_oran * 30 / 365
            net = brut * (1 - stopaj)
            toplam_net += net
            bakiye += net
        fark = toplam_net - hedef
        isaret = "◀ EŞLEŞME" if abs(fark) < 500 else ""
        print(f"    {donem} dönem ({donem*30:>3} gün): net={toplam_net:>12,.0f} TL (fark: {fark:>+10,.0f}) {isaret}")

print(f"\n{'='*70}")
print("ORAN KONTROLÜ:")
print(f"  647.224 / 4 = {647224/4:,.0f}")
print(f"  153.934 × 4 = {153934*4:,}")
print(f"  Fark: {647224 - 153934*4:,} TL")
print(f"  → 4M getirisi, 1M'nin tam 4 katı {'DEĞİL' if 647224 != 153934*4 else ''}")
print(f"  → Bu fark bileşik faizden kaynaklanıyor olabilir (büyük anapara daha fazla bileşik getiri)")
