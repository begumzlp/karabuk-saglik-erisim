import os
import requests
import osmnx as ox
import geopandas as gpd
from shapely.geometry import box

BASE = r"C:\KARABUK_SAGLIK_ERISIM_CBS"
ALT_KLASORLER = [
    r"01_ALTLIK_VERILER\Idari_Sinirlar",
    r"01_ALTLIK_VERILER\DEM",
    r"01_ALTLIK_VERILER\Nufus_Ve_Talep_Odaklari",
    r"02_YOL_AGI_VE_SAGLIK\OSM_Yol_Agi_Temiz",
    r"02_YOL_AGI_VE_SAGLIK\Mevcut_Hastane_Ve_112",
    r"02_YOL_AGI_VE_SAGLIK\Imar_Kamu_Alanlari",
    r"03_CBS_AG_ANALIZLERI\Hiz_Egim_Empedans",
    r"03_CBS_AG_ANALIZLERI\Mevcut_Isochrone_5_8_10dk",
    r"03_CBS_AG_ANALIZLERI\Kor_Nokta_Nufus_Analizi",
    r"04_YER_SECIMI_OPTIMIZASYONU\AHP_Aday_Noktalar",
    r"04_YER_SECIMI_OPTIMIZASYONU\MCLP_Yeni_112_Istasyonlari",
    r"04_YER_SECIMI_OPTIMIZASYONU\PMedian_Mobil_Birim_Noktalari",
    r"05_RAPOR_VE_HARITALAR",
]
for d in ALT_KLASORLER:
    os.makedirs(os.path.join(BASE, d), exist_ok=True)

# 1) Sabit calisma alani kutusu (Karabuk Merkez - 100. Yil - Besbinevler - OSB - Safranbolu)
poligon = box(32.56, 41.14, 32.73, 41.29)
sinir_gdf = gpd.GeoDataFrame({"ad": ["Karabuk_Safranbolu_AOI"]}, geometry=[poligon], crs="EPSG:4326").to_crs(epsg=32636)
sinir_gdf.to_file(f"{BASE}\\01_ALTLIK_VERILER\\Idari_Sinirlar\\calisma_siniri.gpkg", driver="GPKG")
print("1) Calisma siniri kaydedildi.")

# 2) Copernicus DEM 30m (hesapsiz dogrudan indirme)
dem_path = f"{BASE}\\01_ALTLIK_VERILER\\DEM\\karabuk_dem.tif"
if not os.path.exists(dem_path):
    dem_url = (
        "https://copernicus-dem-30m.s3.amazonaws.com/"
        "Copernicus_DSM_COG_10_N41_00_E032_00_DEM/"
        "Copernicus_DSM_COG_10_N41_00_E032_00_DEM.tif"
    )
    print("2) Copernicus DEM indiriliyor...")
    try:
        r = requests.get(dem_url, stream=True, timeout=120)
        r.raise_for_status()
        with open(dem_path, "wb") as f:
            for chunk in r.iter_content(chunk_size=1024 * 256):
                if chunk:
                    f.write(chunk)
        print("   DEM indirildi:", dem_path)
    except Exception as e:
        print("   UYARI: DEM otomatik inemedi:", e)
        print("   OpenTopography'den indirip karabuk_dem.tif adiyla DEM klasorune koy.")
else:
    print("2) DEM zaten mevcut, atlandi.")

# 3) Surus yol agi
print("3) Surus yol agi (OSM) cekiliyor...")
G = ox.graph_from_polygon(poligon, network_type="drive", simplify=True)
hiz_tablosu = {
    "motorway": 90, "trunk": 70, "primary": 50, "secondary": 40,
    "tertiary": 35, "unclassified": 25, "residential": 25,
    "living_street": 15, "service": 15,
}
G = ox.add_edge_speeds(G, hwy_speeds=hiz_tablosu, fallback=25)
G = ox.add_edge_travel_times(G)
G_utm = ox.project_graph(G, to_crs="EPSG:32636")
ox.save_graphml(G_utm, f"{BASE}\\02_YOL_AGI_VE_SAGLIK\\OSM_Yol_Agi_Temiz\\yol_agi_ham.graphml")
nodes, edges = ox.graph_to_gdfs(G_utm)
edges.to_file(f"{BASE}\\02_YOL_AGI_VE_SAGLIK\\OSM_Yol_Agi_Temiz\\yol_agi_ham.gpkg", layer="yollar", driver="GPKG")
nodes.to_file(f"{BASE}\\02_YOL_AGI_VE_SAGLIK\\OSM_Yol_Agi_Temiz\\yol_agi_ham.gpkg", layer="dugumler", driver="GPKG")
print(f"   Yol agi hazir: {len(nodes)} dugum, {len(edges)} kenar")

# 4) Saglik tesisleri
print("4) Saglik tesisleri cekiliyor...")
saglik_tags = {"amenity": ["hospital", "clinic", "doctors", "pharmacy"], "emergency": "ambulance_station"}
saglik = ox.features_from_polygon(poligon, saglik_tags).to_crs(epsg=32636)
saglik["geometry"] = saglik.geometry.centroid
s_cols = [c for c in ["name", "amenity", "emergency", "geometry"] if c in saglik.columns]
saglik[s_cols].to_file(f"{BASE}\\02_YOL_AGI_VE_SAGLIK\\Mevcut_Hastane_Ve_112\\osm_saglik.gpkg", driver="GPKG")
print(f"   Saglik noktasi sayisi: {len(saglik)}")

# 5) Aday kamu alanlari (park, meydan, otopark, belediye tesisi)
print("5) Aday kamu alanlari cekiliyor...")
kamu_tags = {
    "leisure": ["park", "garden"],
    "place": ["square"],
    "amenity": ["parking", "community_centre", "townhall"],
}
kamu = ox.features_from_polygon(poligon, kamu_tags).to_crs(epsg=32636)
kamu["alan_m2"] = kamu.geometry.area.round(1)
kamu["geometry"] = kamu.geometry.centroid
k_cols = [c for c in ["name", "leisure", "place", "amenity", "alan_m2", "geometry"] if c in kamu.columns]
kamu[k_cols].to_file(f"{BASE}\\02_YOL_AGI_VE_SAGLIK\\Imar_Kamu_Alanlari\\osm_kamu_adaylar.gpkg", driver="GPKG")
print(f"   Kamu aday sayisi: {len(kamu)}")
print("ADIM 1 TAMAMLANDI!")