exec(open("07_mclp_filtreli.py", encoding="utf-8-sig").read())

M = np.array([[1,3,4,5],[1/3,1,2,3],[1/4,1/2,1,2],[1/5,1/3,1/2,1]])
W = M.prod(axis=1) ** 0.25
W = W / W.sum()
CR = ((M @ W / W).mean() - 4) / 3 / 0.90
print("\nAGIRLIK:", W.round(3), "CR:", round(float(CR), 3))

satir = []
with rasterio.open(r"01_ALTLIK_VERILER\DEM\karabuk_dem.tif") as r:
    for d, g in yer.items():
        q = gpd.GeoSeries([g], crs=4326).to_crs(n.crs).iloc[0]
        z = np.full((11, 11), np.nan, dtype="float32")
        reproject(rasterio.band(r, 1), z, dst_crs="EPSG:32636", dst_nodata=np.nan,
                  dst_transform=from_origin(q.x - 165, q.y + 165, 30, 30),
                  resampling=Resampling.bilinear)
        dy, dx = np.gradient(z, 30)
        eg = np.nanmedian((np.hypot(dx, dy) * 100)[4:7, 4:7])
        r_ = nx.single_source_dijkstra_path_length(G, d, cutoff=300, weight="travel_time")
        satir.append({"enlem": g.y, "boylam": g.x,
                      "talep": talep[talep.index.isin(list(r_))].sum(),
                      "yol_m": ana.distance(q).min(), "istasyon_dk": t[d], "egim": eg})

a = pd.DataFrame(satir)
puan = np.column_stack([a.talep / a.talep.max(), 1 - a.yol_m / 100,
                        a.istasyon_dk / a.istasyon_dk.max(), 1 - a.egim / 8])
a["ahp"] = puan @ W
a = a.sort_values("ahp", ascending=False)
a.to_csv(r"04_YER_SECIMI_OPTIMIZASYONU\AHP_Aday_Noktalar\ahp_puanlari.csv", index=False, encoding="utf-8-sig")
print(a.head(8).round(6).to_string(index=False))
