exec(open("08_pmedyan.py", encoding="utf-8-sig").read().split("for p_ in (4, 5):")[0])

x0, y0, x1, y1 = n.x.min() - 100, n.y.min() - 100, n.x.max() + 100, n.y.max() + 100
z = np.full((int((y1 - y0) / 30) + 1, int((x1 - x0) / 30) + 1), np.nan, dtype="float32")
with rasterio.open(r"01_ALTLIK_VERILER\DEM\karabuk_dem.tif") as r:
    reproject(rasterio.band(r, 1), z, dst_crs="EPSG:32636", dst_nodata=np.nan,
              dst_transform=from_origin(x0, y1, 30, 30), resampling=Resampling.bilinear)
dy, dx = np.gradient(z, 30)
egim = np.hypot(dx, dy) * 100

kavsak = {d for u, v, _ in ana.index for d in (u, v)}
aday = [d for d in kavsak
        if egim[int((y1 - n.y[d]) / 30), int((n.x[d] - x0) / 30)] < 8]
uz = [nx.single_source_dijkstra_path_length(U, t_, weight="length") for t_ in hedef]
D = np.array([[L.get(a_, 1e6) for L in uz] for a_ in aday])
print("\nIKINCI SENARYO, ADAY:", len(aday))

def maliyet(s_):
    return D[s_].min(axis=0) @ agir

for p_ in (4, 5):
    sec = []
    for _ in range(p_):
        sec.append(min(range(len(aday)), key=lambda i: maliyet(sec + [i])))
    degisti = True
    while degisti:
        degisti = False
        for k_ in range(p_):
            yeni = min((sec[:k_] + [i] + sec[k_ + 1:] for i in range(len(aday))), key=maliyet)
            if maliyet(yeni) < maliyet(sec) - 0.01:
                sec, degisti = yeni, True
    en_yakin = D[sec].min(axis=0)
    ll_ = n.to_crs(4326)
    print(f"\n{p_} MOBIL NOKTA: ortalama {en_yakin @ agir / agir.sum():.0f} m")
    for i in sec:
        print(f"  {ll_.y[aday[i]]:.6f}, {ll_.x[aday[i]]:.6f}")
    for ad, mesafe in zip(m.ad, en_yakin):
        print(f"    {ad}: {mesafe:.0f} m")
