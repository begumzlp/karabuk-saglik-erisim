import numpy as np
import pandas as pd
import geopandas as gpd
import osmnx as ox

# (bati, guney, dogu, kuzey)
G = ox.graph_from_bbox((32.56, 41.12, 32.74, 41.30), network_type="drive")
G = ox.project_graph(G, to_crs="EPSG:32636")
ox.save_graphml(G, r"02_YOL_AGI_VE_SAGLIK\OSM_Yol_Agi_Temiz\yol_agi_genis.graphml")
n = ox.graph_to_gdfs(G, edges=False)
print("DUGUM:", len(n))

for dosya in [r"02_YOL_AGI_VE_SAGLIK\Mevcut_Hastane_Ve_112\mevcut_112.csv",
              r"01_ALTLIK_VERILER\Nufus_Ve_Talep_Odaklari\talep_gunduz.csv"]:
    d = pd.read_csv(dosya, encoding="utf-8-sig")
    p = gpd.GeoSeries(gpd.points_from_xy(d.boylam, d.enlem), crs=4326).to_crs(32636)
    for i, nokta in zip(d.id, p):
        uzaklik = np.hypot(n.x - nokta.x, n.y - nokta.y).min()
        print(i, round(float(uzaklik)), "m", "<-- KONTROL ET" if uzaklik > 150 else "")
