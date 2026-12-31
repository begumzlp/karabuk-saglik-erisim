import numpy as np
import geopandas as gpd
import osmnx as ox
import rasterio
from rasterio.warp import reproject, Resampling
from rasterio.transform import from_origin

noktalar = {"A (her iki senaryo)": (41.242588, 32.697053),
            "B (her iki senaryo)": (41.256488, 32.674313),
            "C (ucuncu istasyon)": (41.216018, 32.654905)}

G = ox.load_graphml(r"02_YOL_AGI_VE_SAGLIK\OSM_Yol_Agi_Temiz\yol_agi_genis.graphml")
e = ox.graph_to_gdfs(G, nodes=False)
ana = e[e.highway.astype(str).str.contains("trunk|primary|secondary|tertiary")]

with rasterio.open(r"01_ALTLIK_VERILER\DEM\karabuk_dem.tif") as r:
    for ad, (enlem, boylam) in noktalar.items():
        p = gpd.GeoSeries(gpd.points_from_xy([boylam], [enlem]), crs=4326).to_crs(e.crs).iloc[0]
        z = np.full((11, 11), np.nan, dtype="float32")
        reproject(rasterio.band(r, 1), z, dst_crs="EPSG:32636", dst_nodata=np.nan,
                  dst_transform=from_origin(p.x - 165, p.y + 165, 30, 30),
                  resampling=Resampling.bilinear)
        dy, dx = np.gradient(z, 30)
        egim = np.nanmedian((np.hypot(dx, dy) * 100)[4:7, 4:7])
        yol = ana.distance(p).min()
        print(f"{ad}: egim %{egim:.1f}, ana yola {yol:.0f} m ->",
              "UYGUN" if egim < 8 and yol < 100 else "KONTROL ET")
