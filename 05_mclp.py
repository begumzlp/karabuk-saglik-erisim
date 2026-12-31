exec(open("04_nufus.py", encoding="utf-8-sig").read())
import pandas as pd
from itertools import combinations

ESIK = 5
def dugum(q):
    return n.index[np.hypot(n.x.values - q.x, n.y.values - q.y).argmin()]

h["dugum"] = [dugum(q) for q in h.geometry]
talep = h[h.dk > ESIK].groupby("dugum").nufus.sum()
w = talep.values

k = gpd.read_file(r"02_YOL_AGI_VE_SAGLIK\Imar_Kamu_Alanlari\osm_kamu_adaylar.gpkg").to_crs(n.crs)
adaylar = list(dict.fromkeys(dugum(q) for q in k.geometry.centroid))
C = []
for a_ in adaylar:
    r_ = nx.single_source_dijkstra_path_length(G, a_, cutoff=ESIK * 60, weight="travel_time")
    C.append([d in r_ for d in talep.index])
C, ilk = np.unique(np.array(C), axis=0, return_index=True)
adaylar = [adaylar[i] for i in ilk]
print("ADAY:", len(adaylar), "KAPSAM DISI KISI:", round(w.sum()))

ll = n.to_crs(4326)
for p_ in (2, 3):
    en, secim = -1, None
    for bas in combinations(range(len(C)), p_ - 1):
        u = C[list(bas)].any(axis=0)
        kalan = C[bas[-1] + 1:]
        if len(kalan) == 0:
            continue
        kazanc = u @ w + kalan @ (w * ~u)
        j = kazanc.argmax()
        if kazanc[j] > en:
            en, secim = kazanc[j], list(bas) + [bas[-1] + 1 + j]
    print(f"\n{p_} YENI ISTASYON: +{round(en)} kisi (%{en / toplam * 100:.1f})")
    for i in secim:
        g = ll.loc[adaylar[i]].geometry
        print(f"  {g.y:.6f}, {g.x:.6f}")
