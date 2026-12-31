exec(open("10_karsilastirma.py", encoding="utf-8-sig").read())

def kapsanan(ek):
    s_ = nx.multi_source_dijkstra_path_length(G, set(kaynak) | set(ek), weight="travel_time")
    return h.nufus[[s_.get(d, np.inf) <= 300 for d in h.dugum]].sum()

bati, kuzey = [dugum(q) for q in yeni]
taban = kapsanan([])
print("\nYALNIZ KUZEY:", round(kapsanan([kuzey]) - taban))
print("YALNIZ IKINCI:", round(kapsanan([bati]) - taban))
print("IKISI BIRDEN:", round(kapsanan([bati, kuzey]) - taban))
