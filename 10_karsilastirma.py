exec(open("07_mclp_filtreli.py", encoding="utf-8-sig").read())

yeni = gpd.GeoSeries(gpd.points_from_xy([32.620002, 32.674413], [41.206974, 41.256249]), crs=4326).to_crs(n.crs)
senaryolar = [("Mevcut (8 istasyon)", list(kaynak)),
              ("Oneri (8 + 2 istasyon)", list(kaynak) + [dugum(q) for q in yeni])]

fig, axes = plt.subplots(1, 2, figsize=(16, 10))
satirlar = []
for ax, (ad, kay) in zip(axes, senaryolar):
    s_ = nx.multi_source_dijkstra_path_length(G, set(kay), weight="travel_time")
    ic = e.index.get_level_values(1).map(lambda d: s_.get(d, np.inf) <= 300)
    e[ic].plot(ax=ax, color="green", linewidth=0.7)
    e[~ic].plot(ax=ax, color="red", linewidth=0.7)
    p.plot(ax=ax, color="black", marker="^", markersize=50, zorder=5)
    if len(kay) > len(kaynak):
        yeni.plot(ax=ax, color="blue", marker="*", markersize=200, zorder=6)
    kisi = h.nufus[[s_.get(d, np.inf) <= 300 for d in h.dugum]].sum()
    oran = kisi / toplam * 100
    ax.set_title(f"{ad}: 5 dk kapsama %{oran:.1f}")
    ax.set_axis_off()
    satirlar.append({"senaryo": ad, "kapsanan_nufus": round(kisi), "oran": round(oran, 1)})

plt.tight_layout()
plt.savefig(r"05_RAPOR_VE_HARITALAR\oncesi_sonrasi.png", dpi=200)
tablo = pd.DataFrame(satirlar)
tablo.to_csv(r"05_RAPOR_VE_HARITALAR\karsilastirma.csv", index=False, encoding="utf-8-sig")
print(tablo.to_string(index=False))

