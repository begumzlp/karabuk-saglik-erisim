import numpy as np
import geopandas as gpd
import rasterio
from rasterio.warp import transform_bounds
from rasterio.windows import from_bounds

exec(open("03_kapsama.py", encoding="utf-8-sig").read().split("e[\"dk\"]")[0])

with rasterio.open(r"01_ALTLIK_VERILER\Nufus_Ve_Talep_Odaklari\ghsl_pop.tif") as r:
    w = from_bounds(*transform_bounds("EPSG:4326", r.crs, 32.56, 41.12, 32.74, 41.30), r.transform)
    w = w.round_offsets().round_lengths()
    a = r.read(1, window=w)
    satir, sutun = np.where(a > 0)
    x, y = rasterio.transform.xy(r.window_transform(w), satir, sutun)
    h = gpd.GeoDataFrame({"nufus": a[satir, sutun].astype(float)},
                         geometry=gpd.points_from_xy(x, y), crs=r.crs).to_crs(n.crs)

nx_, ny_, nt = n.x.values, n.y.values, t.reindex(n.index).values
dk, uzak = [], []
for q in h.geometry:
    d = np.hypot(nx_ - q.x, ny_ - q.y)
    i = d.argmin()
    dk.append(nt[i])
    uzak.append(d[i])
h["dk"], h["yol_m"] = dk, uzak

toplam = h.nufus.sum()
print("TOPLAM NUFUS:", round(toplam))
for s_ in (5, 8, 10):
    print(f"{s_} dk icinde nufus: %{h.nufus[h.dk <= s_].sum() / toplam * 100:.1f}")
print("10 dk disi kisi:", round(h.nufus[h.dk > 10].sum()))
print("Yola 300 m'den uzak kisi:", round(h.nufus[h.yol_m > 300].sum()))
h.to_file(r"03_CBS_AG_ANALIZLERI\Kor_Nokta_Nufus_Analizi\nufus_sureleri.gpkg", driver="GPKG")
