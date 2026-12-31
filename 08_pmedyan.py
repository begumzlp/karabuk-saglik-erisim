exec(open("07_mclp_filtreli.py", encoding="utf-8-sig").read())

m = pd.read_csv(r"01_ALTLIK_VERILER\Nufus_Ve_Talep_Odaklari\talep_gunduz.csv", encoding="utf-8-sig")
mp = gpd.GeoSeries(gpd.points_from_xy(m.boylam, m.enlem), crs=4326).to_crs(n.crs)
hedef = [dugum(q) for q in mp]
aday = list(yer)
U = G.to_undirected()
D = np.array([[L.get(d, 1e6) for d in hedef]
              for L in (nx.single_source_dijkstra_path_length(U, a_, weight="length") for a_ in aday)])
agir = m.agirlik.values

for p_ in (4, 5):
    sec = min(combinations(range(len(aday)), p_),
              key=lambda s_: D[list(s_)].min(axis=0) @ agir)
    en_yakin = D[list(sec)].min(axis=0)
    print(f"\n{p_} MOBIL NOKTA: ortalama {en_yakin @ agir / agir.sum():.0f} m")
    for i in sec:
        print(f"  {yer[aday[i]].y:.6f}, {yer[aday[i]].x:.6f}")
    for ad, mesafe in zip(m.ad, en_yakin):
        print(f"    {ad}: {mesafe:.0f} m")
