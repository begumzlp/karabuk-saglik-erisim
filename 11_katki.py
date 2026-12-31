exec(open("07_mclp_filtreli.py", encoding="utf-8-sig").read())

def kapsanan(ek):
    s_ = nx.multi_source_dijkstra_path_length(G, set(kaynak) | set(ek), weight="travel_time")
    return h.nufus[[s_.get(d, np.inf) <= 300 for d in h.dugum]].sum()

yeni = gpd.GeoSeries(gpd.points_from_xy([32.674413, 32.656389], [41.256249, 41.215615]), crs=4326).to_crs(n.crs)
kuzey, guney = [dugum(q) for q in yeni]
taban = kapsanan([])
print("\nYALNIZ KUZEY:", round(kapsanan([kuzey]) - taban))
print("YALNIZ GUNEY:", round(kapsanan([guney]) - taban))
print("IKISI BIRDEN:", round(kapsanan([kuzey, guney]) - taban))
