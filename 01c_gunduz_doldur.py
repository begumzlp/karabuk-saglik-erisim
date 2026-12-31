import time
import pandas as pd
import osmnx as ox

OUT_GUNDUZ = r"C:\KARABUK_SAGLIK_ERISIM_CBS\01_ALTLIK_VERILER\Nufus_Ve_Talep_Odaklari\talep_gunduz.csv"
LAT_MIN, LAT_MAX = 41.14, 41.29
LON_MIN, LON_MAX = 32.56, 32.73

gunduz_odaklari = [
    ("G1", "KBU Demir Celik Kampusu", 100, [
        "Karabük Üniversitesi, Kılavuzlar, Karabük, Turkey",
        "Karabük Üniversitesi, Karabük, Turkey",
    ]),
    ("G2", "100 Yil Carsi", 70, [
        "100. Yıl, Karabük, Turkey",
        "100. Yıl Mahallesi, Karabük, Turkey",
    ]),
    ("G3", "Karabuk Kent Meydani", 80, [
        "Kemal Güneş Caddesi, Karabük, Turkey",
        "Karabük, Turkey",
    ]),
    ("G4", "Kardemir Girisi", 60, [
        "Kardemir, Karabük, Turkey",
        "Öğlebeli, Karabük, Turkey",
    ]),
    ("G5", "Karabuk OSB", 45, [
        "Karabük Organize Sanayi Bölgesi, Karabük, Turkey",
        "Çerçiler, Karabük, Turkey",
    ]),
    ("G6", "Besbinevler Merkez", 50, [
        "5000 Evler 75. Yıl Mahallesi, Karabük, Turkey",
        "5000 Evler, Karabük, Turkey",
    ]),
    ("G7", "Safranbolu Kirankoy", 65, [
        "Kıranköy, Safranbolu, Turkey",
        "Atatürk Mahallesi, Safranbolu, Turkey",
    ]),
    ("G8", "Safranbolu Tarihi Carsi", 55, [
        "Eski Çarşı, Safranbolu, Turkey",
        "Çeşme Mahallesi, Safranbolu, Turkey",
    ]),
]

kullanilan = []
rows = []
for gid, ad, agirlik, sorgular in gunduz_odaklari:
    bulundu = False
    for q in sorgular:
        try:
            lat, lon = ox.geocode(q)
            if (LAT_MIN <= lat <= LAT_MAX and LON_MIN <= lon <= LON_MAX
                    and all(abs(lat - ulat) > 0.0005 or abs(lon - ulon) > 0.0005 for ulat, ulon in kullanilan)):
                lat, lon = round(lat, 6), round(lon, 6)
                kullanilan.append((lat, lon))
                rows.append({"id": gid, "ad": ad, "agirlik": agirlik, "enlem": lat, "boylam": lon})
                print(f"OK   {gid} | {ad} -> {lat}, {lon} ({q})")
                bulundu = True
                break
        except Exception:
            pass
        time.sleep(1.2)
    if not bulundu:
        print(f"ATLA {gid} | {ad}")
    time.sleep(1.2)

pd.DataFrame(rows).to_csv(OUT_GUNDUZ, index=False, encoding="utf-8-sig")
print(f"TAMAMLANDI ({len(rows)}/8): {OUT_GUNDUZ}")
