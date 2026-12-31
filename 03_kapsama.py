import os
import numpy as np
import pandas as pd
import geopandas as gpd
import networkx as nx
import osmnx as ox
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

G = ox.load_graphml(r"02_YOL_AGI_VE_SAGLIK\OSM_Yol_Agi_Temiz\yol_agi_genis.graphml")
hizlar = {"motorway": 90, "trunk": 70, "primary": 50, "secondary": 45,
          "tertiary": 40, "unclassified": 30, "residential": 30, "living_street": 20}
G = ox.add_edge_speeds(G, hwy_speeds=hizlar, fallback=30)
G = ox.add_edge_travel_times(G)
exec(open('egim.py', encoding='utf-8-sig').read())

n, e = ox.graph_to_gdfs(G)
s = pd.read_csv(r"02_YOL_AGI_VE_SAGLIK\Mevcut_Hastane_Ve_112\mevcut_112.csv", encoding="utf-8-sig")
p = gpd.GeoSeries(gpd.points_from_xy(s.boylam, s.enlem), crs=4326).to_crs(n.crs)
kaynak = [n.index[np.argmin(np.hypot(n.x - q.x, n.y - q.y))] for q in p]

sure = nx.multi_source_dijkstra_path_length(G, set(kaynak), weight="travel_time")
t = pd.Series({k: sure.get(k, np.inf) / 60 for k in n.index})
for dk in (5, 8, 10):
    print(f"{dk} dk icinde kavsak orani: %{(t <= dk).mean() * 100:.1f}")

e["dk"] = [t[v] for u, v, k in e.index]
klasor = r"03_CBS_AG_ANALIZLERI\Mevcut_Isochrone_5_8_10dk"
os.makedirs(klasor, exist_ok=True)
e[["dk", "length", "geometry"]].to_file(klasor + r"\yol_sureleri.gpkg", driver="GPKG")

fig, ax = plt.subplots(figsize=(10, 12))
for alt, ust, renk, ad in [(0, 5, "green", "0-5 dk"), (5, 8, "gold", "5-8 dk"),
                           (8, 10, "orange", "8-10 dk"), (10, np.inf, "red", "10 dk ustu")]:
    parca = e[(e.dk > alt if alt else e.dk >= 0) & (e.dk <= ust)]
    if len(parca):
        parca.plot(ax=ax, color=renk, linewidth=0.8, label=ad)
p.plot(ax=ax, color="black", marker="^", markersize=60, label="112", zorder=5)
ax.legend()
ax.set_axis_off()
plt.savefig(klasor + r"\kapsama.png", dpi=200, bbox_inches="tight")
print("BITTI")

