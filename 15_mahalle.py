exec(open("07_mclp_filtreli.py", encoding="utf-8-sig").read())

f = ox.features_from_bbox((32.56, 41.12, 32.74, 41.30), {"boundary": "administrative"})
f = f[f.geometry.type.isin(["Polygon", "MultiPolygon"])]
print("\nSEVIYELER:", f.admin_level.value_counts().to_dict())
mah = f[f.admin_level == "8"][["name", "geometry"]].to_crs(n.crs)

yeni = gpd.GeoSeries(gpd.points_from_xy([32.674413, 32.620002], [41.256249, 41.206974]), crs=4326).to_crs(n.crs)
s2 = nx.multi_source_dijkstra_path_length(G, set(kaynak) | {dugum(q) for q in yeni}, weight="travel_time")
h["once"] = h.nufus.where(h.dk <= 5, 0)
h["sonra"] = h.nufus.where(np.array([s2.get(d, np.inf) <= 300 for d in h.dugum]), 0)

j = gpd.sjoin(h, mah, predicate="within")
tb = j.groupby("name")[["nufus", "once", "sonra"]].sum()
tb["once_%"] = (tb.once / tb.nufus * 100).round(1)
tb["sonra_%"] = (tb.sonra / tb.nufus * 100).round(1)
tb["kapsanmayan"] = tb.nufus - tb.once
tb = tb.sort_values("kapsanmayan", ascending=False).round(0)
tb.to_csv(r"05_RAPOR_VE_HARITALAR\mahalle_tablosu.csv", encoding="utf-8-sig")
print("MAHALLE:", len(tb), " ESLESEN NUFUS:", round(j.nufus.sum()), "/", round(toplam))
print(tb[["nufus", "once_%", "sonra_%"]].head(12).to_string())
