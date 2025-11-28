import os
import osmnx as ox
import geopandas as gpd
import pandas as pd

# =============================
#  CẤU HÌNH OSMNX (tùy chọn)
# =============================
ox.settings.use_cache = True
ox.settings.cache_folder = "./cache"
ox.settings.log_console = False
ox.settings.timeout = 180               # tăng timeout để hạn chế lỗi ngắt kết nối
ox.settings.overpass_rate_limit = True  # tôn trọng rate-limit của Overpass

# =============================
#  CẤU HÌNH VÙNG (chỉ Tây Bắc Bộ)
# =============================
REGIONS = {
    "tay_bac_bo": [
        "Lao Cai, Vietnam", "Lai Chau, Vietnam", "Yen Bai, Vietnam",
        "Dien Bien, Vietnam", "Son La, Vietnam", "Hoa Binh, Vietnam"
    ]
}

# Thư mục lưu
os.makedirs("data/raw", exist_ok=True)

# =============================
#  HÀM TIỆN ÍCH
# =============================
def file_ok(path: str) -> bool:
    """Trả True nếu file tồn tại, đọc được và có >= 1 feature."""
    if not os.path.exists(path):
        return False
    try:
        gdf = gpd.read_file(path)
        return (gdf is not None) and (len(gdf) > 0)
    except Exception:
        return False

def concat_and_dedup(gdfs, geom_col="geometry"):
    """Nối nhiều GeoDataFrame và khử trùng lặp theo hình học."""
    if not gdfs:
        return gpd.GeoDataFrame(columns=[geom_col], geometry=geom_col, crs="EPSG:4326")
    gdf = pd.concat(gdfs, ignore_index=True)

    # Chuẩn CRS
    try:
        if gdf.crs is None:
            gdf.set_crs(4326, inplace=True)
        else:
            gdf = gdf.to_crs(4326)
    except Exception:
        pass

    # Khử trùng lặp theo hình học (hash WKB)
    gdf["_wkb_"] = gdf.geometry.apply(lambda g: g.wkb if g is not None else None)
    gdf = gdf.drop_duplicates(subset=["_wkb_"]).drop(columns=["_wkb_"])
    return gdf

def download_roads_for_places(places):
    """Tải và nối đường giao thông (drive) cho danh sách tỉnh/thành."""
    parts = []
    for p in places:
        try:
            G = ox.graph_from_place(p, network_type="drive", simplify=True)
            edges = ox.graph_to_gdfs(G, nodes=False, edges=True)
            if not edges.empty:
                parts.append(edges)
        except Exception as e:
            print(f"⚠️ Lỗi tải đường ở {p}: {e}")
    return concat_and_dedup(parts)

def download_rivers_for_places(places):
    """Tải và nối sông suối (waterway=*) cho danh sách tỉnh/thành."""
    parts = []
    tags_river = {"waterway": True}
    for p in places:
        try:
            feats = ox.features_from_place(p, tags=tags_river)
            if not feats.empty:
                parts.append(feats)
        except Exception as e:
            print(f"⚠️ Lỗi tải sông suối ở {p}: {e}")

    # Ưu tiên line (LineString/MultiLineString). Nếu lọc xong rỗng thì giữ tất cả.
    gdf_all = concat_and_dedup(parts)
    if not gdf_all.empty and "geometry" in gdf_all:
        try:
            only_lines = gdf_all[gdf_all.geometry.type.isin(["LineString", "MultiLineString"])]
            if not only_lines.empty:
                gdf_all = only_lines
        except Exception:
            pass
    return gdf_all

# =============================
#  CHỈ CHẠY CHO VÙNG TÂY BẮC BỘ
# =============================
region_key = "tay_bac_bo"
places = REGIONS[region_key]

roads_path  = f"data/raw/roads_{region_key}.gpkg"
rivers_path = f"data/raw/rivers_{region_key}.gpkg"

# ---- ĐƯỜNG ----
if file_ok(roads_path):
    print(f"⚡ File đường đã tồn tại & hợp lệ, dùng lại: {roads_path}")
    roads = gpd.read_file(roads_path)
else:
    print(f"🚗 Đang tải đường cho vùng {region_key} ...")
    roads = download_roads_for_places(places)
    if not roads.empty:
        roads.to_file(roads_path, driver="GPKG")
        print("✅ Đã lưu đường vào:", roads_path)
    else:
        print(f"❌ Không có dữ liệu đường cho {region_key}")

# ---- SÔNG SUỐI ----
if file_ok(rivers_path):
    print(f"⚡ File sông suối đã tồn tại & hợp lệ, dùng lại: {rivers_path}")
    rivers = gpd.read_file(rivers_path)
else:
    print(f"🌊 Đang tải sông suối cho vùng {region_key} ...")
    rivers = download_rivers_for_places(places)
    if not rivers.empty:
        rivers.to_file(rivers_path, driver="GPKG")
        print("✅ Đã lưu sông suối vào:", rivers_path)
    else:
        print(f"❌ Không có dữ liệu sông suối cho {region_key}")

print("🎉 Hoàn tất! Đã sẵn sàng dữ liệu đường & sông suối cho vùng Tây Bắc Bộ.")
