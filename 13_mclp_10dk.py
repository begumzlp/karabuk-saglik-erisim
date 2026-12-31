kod = open("05_mclp.py", encoding="utf-8-sig").read()

filtre = """
import rasterio
from rasterio.warp import reproject, Resampling
from rasterio.transform import from_origin

ana = e[e.highway.astype(str).str.contains("trunk|primary|secondary|tertiary")]
yer = {}
merkez = k.geometry.centroid
with rasterio.open(r"01_ALTLIK_VERILER\\DEM\\karabuk_dem.tif") as r:
    for q, g4 in zip(merkez, merkez.to_crs(4326)):
        z = np.full((11, 11), np.nan, dtype="float32")
        reproject(rasterio.band(r, 1), z, dst_crs="EPSG:32636", dst_nodata=np.nan,
                  dst_transform=from_origin(q.x - 165, q.y + 165, 30, 30),
                  resampling=Resampling.bilinear)
        dy, dx = np.gradient(z, 30)
        egim = np.nanmedian((np.hypot(dx, dy) * 100)[4:7, 4:7])
        if egim < 8 and ana.distance(q).min() < 100:
            yer.setdefault(dugum(q), g4)
print("ALAN:", len(k), "-> UYGUN KAVSAK:", len(yer))
adaylar = list(yer)
"""

eski = "adaylar = list(dict.fromkeys(dugum(q) for q in k.geometry.centroid))"
assert eski in kod
kod = kod.replace(eski, filtre).replace("g = ll.loc[adaylar[i]].geometry", "g = yer[adaylar[i]]")
exec(kod.replace("ESIK = 5", "ESIK = 10"))

