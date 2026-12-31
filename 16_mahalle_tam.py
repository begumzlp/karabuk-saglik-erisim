exec(open("15_mahalle.py", encoding="utf-8-sig").read())

y = ox.features_from_bbox((32.56, 41.12, 32.74, 41.30), {"place": ["neighbourhood", "quarter", "suburb", "village"]})
y = y[y.name.notna()][["name", "geometry"]].to_crs(n.crs)
y["geometry"] = y.geometry.centroid

kalan = h[~h.index.isin(j.index)]
y2 = gpd.sjoin_nearest(kalan, y, max_distance=1500)
y2 = y2[~y2.index.duplicated()]
y2["name"] = y2["name"] + " (yaklasik)"
j2 = pd.concat([j[["name", "nufus", "once", "sonra"]], y2[["name", "nufus", "once", "sonra"]]])

tb = j2.groupby("name")[["nufus", "once", "sonra"]].sum()
tb["once_%"] = (tb.once / tb.nufus * 100).round(1)
tb["sonra_%"] = (tb.sonra / tb.nufus * 100).round(1)
tb["kapsanmayan"] = tb.nufus - tb.once
tb = tb.sort_values("kapsanmayan", ascending=False).round(0)
tb.to_csv(r"05_RAPOR_VE_HARITALAR\mahalle_tablosu.csv", encoding="utf-8-sig")
print("\nYENI ESLESEN:", round(j2.nufus.sum()), "/", round(toplam), " BIRIM:", len(tb))
print(tb[["nufus", "once_%", "sonra_%"]].head(15).to_string())
