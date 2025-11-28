import os
import osmnx as ox
import geopandas as gpd

# Danh sách tỉnh thuộc Tây Bắc Bộ
PROVINCES = {
    "lao_cai": "Lao Cai, Vietnam",
    "lai_chau": "Lai Chau, Vietnam",
    "yen_bai": "Yen Bai, Vietnam",
    "dien_bien": "Dien Bien, Vietnam",
    "son_la": "Son La, Vietnam",
    "hoa_binh": "Hoa Binh, Vietnam"
}

# Thư mục lưu output
out_dir = "data/raw/provinces"
os.makedirs(out_dir, exist_ok=True)

print("🚀 Bắt đầu tải ranh giới các tỉnh Tây Bắc Bộ...\n")

for key, place_name in PROVINCES.items():
    out_path = f"{out_dir}/{key}.gpkg"

    # Nếu file đã tồn tại thì bỏ qua
    if os.path.exists(out_path):
        print(f"⚡ File đã tồn tại, bỏ qua: {out_path}")
        continue

    try:
        gdf = ox.geocode_to_gdf(place_name)
        gdf = gdf.to_crs("EPSG:4326")
        gdf.to_file(out_path, driver="GPKG")
        print(f"✅ Đã lưu ranh giới {place_name} → {out_path}")

    except Exception as e:
        print(f"❌ Lỗi tải {place_name}: {e}")

print("\n🎉 Hoàn tất tải boundary các tỉnh Tây Bắc Bộ!")
