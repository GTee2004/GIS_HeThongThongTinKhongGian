# 6b_calc_vegetation.py (fix: tính diện tích & khoảng cách theo mét đúng cách)
import os
import osmnx as ox
import geopandas as gpd
import pandas as pd
import rasterio
from rasterio.features import rasterize
from scipy.ndimage import distance_transform_edt
import numpy as np
from pyproj import CRS, Geod

# ===== ĐƯỜNG DẪN =====
DEM_CLIP = "data/processed/dem_tay_bac_bo_clip.tif"
VEG_OUT  = "data/processed/vegetation_norm.tif"

# ===== VÙNG TÂY BẮC BỘ =====
PLACES_TAY_BAC_BO = [
    "Lao Cai, Vietnam", "Lai Chau, Vietnam", "Yen Bai, Vietnam",
    "Dien Bien, Vietnam", "Son La, Vietnam", "Hoa Binh, Vietnam"
]

# ===== THẺ OSM CHO CÂY/RỪNG =====
OSM_TAGS = {
    "landuse": ["forest"],
    "natural": ["wood", "tree", "tree_row"]
}

# ===== THAM SỐ LỌC / BUFFER =====
MIN_POLY_AREA_M2 = 1_000        # bỏ nhiễu < 1.000 m2
MAX_POLY_AREA_M2 = None         # ví dụ 50_000_000 nếu muốn giới hạn polygon cực lớn
BUFFER_METERS     = 100.0       # vùng đệm xanh quanh rừng

os.makedirs("data/processed", exist_ok=True)

# ===== Nếu đã có dữ liệu thì bỏ qua tải =====
if os.path.exists(VEG_OUT):
    try:
        with rasterio.open(VEG_OUT) as src:
            arr = src.read(1)
            if np.any(arr > 0):
                print(f"⚡ Dữ liệu cây xanh đã tồn tại & hợp lệ, dùng lại: {VEG_OUT}")
                raise SystemExit(0)
            else:
                print("⚠️ File vegetation_norm.tif rỗng, tải lại...")
    except Exception as e:
        print(f"⚠️ Không đọc được file vegetation_norm.tif ({e}), tải lại...")

# ===== Đọc kích thước/CRS từ DEM =====
with rasterio.open(DEM_CLIP) as src:
    profile   = src.profile
    transform = src.transform
    raster_crs = CRS.from_user_input(src.crs)
    out_shape = (src.height, src.width)

# --- Tính kích thước pixel theo mét (kể cả khi DEM ở CRS địa lý) ---
def pixel_size_meters(transf, crs: CRS) -> float:
    """
    Trả về kích thước pixel theo mét theo trục X (ước lượng),
    nếu CRS địa lý thì dùng khoảng cách địa trắc học giữa 2 tâm pixel kề nhau.
    """
    if crs.is_projected:
        return abs(transf.a)  # mét
    # CRS địa lý (độ): ước lượng tại vĩ độ giữa raster
    row_mid = out_shape[0] // 2
    col_mid = out_shape[1] // 2
    lon0 = transf.c + (col_mid + 0.5) * transf.a + (row_mid + 0.5) * transf.b
    lat0 = transf.f + (col_mid + 0.5) * transf.d + (row_mid + 0.5) * transf.e
    lon1 = lon0 + transf.a  # dịch 1 pixel theo X
    geod = Geod(ellps="WGS84")
    dist_m = geod.line_length([lon0, lon1], [lat0, lat0])
    return max(dist_m, 1.0)  # tránh 0

cell_size_m = pixel_size_meters(transform, raster_crs)
print(f"ℹ️ Kích thước pixel ~ {cell_size_m:.2f} m")

# ===== Tải polygon cây/rừng từ OSM =====
ox.settings.use_cache = True
ox.settings.cache_folder = "./cache"
ox.settings.log_console = False
ox.settings.timeout = 180
ox.settings.overpass_rate_limit = True

parts = []
for p in PLACES_TAY_BAC_BO:
    try:
        feats = ox.features_from_place(p, tags=OSM_TAGS)
        if feats is not None and len(feats) > 0:
            parts.append(feats)
            print(f"✅ Lấy được {len(feats)} feature cây/rừng ở {p}")
        else:
            print(f"⚠️ Không có dữ liệu cây/rừng ở {p}")
    except Exception as e:
        print(f"⚠️ Lỗi tải dữ liệu ở {p}: {e}")

if len(parts) == 0:
    raise SystemExit("❌ Không có dữ liệu cây/rừng từ OSM.")

gdf = gpd.GeoDataFrame(pd.concat(parts, ignore_index=True),
                       crs=parts[0].crs if parts[0].crs else "EPSG:4326")

# Lọc polygon hợp lệ
gdf = gdf[gdf.geometry.notnull()]
try:
    gdf = gdf[gdf.geometry.type.isin(["Polygon", "MultiPolygon"])]
except Exception:
    pass

# ---- Đưa về CRS của DEM (cho rasterize) ----
try:
    gdf_raster_crs = gdf.to_crs(raster_crs)
except Exception:
    gdf = gdf.set_crs(4326, allow_override=True)
    gdf_raster_crs = gdf.to_crs(raster_crs)

# ---- Chuyển sang CRS theo mét chỉ để TÍNH DIỆN TÍCH ----
# ước lượng UTM phù hợp theo trọng tâm dữ liệu
try:
    utm_crs = CRS.estimate_utm_crs(gdf_raster_crs.unary_union.centroid)
except Exception:
    utm_crs = CRS.from_epsg(3857)  # fallback Web Mercator (mét xấp xỉ)

gdf_m = gdf_raster_crs.to_crs(utm_crs)
gdf_m["area_m2"] = gdf_m.geometry.area

# Lọc theo diện tích (m2)
gdf_keep = gdf_m[gdf_m["area_m2"] >= MIN_POLY_AREA_M2]
if MAX_POLY_AREA_M2 is not None:
    gdf_keep = gdf_keep[gdf_keep["area_m2"] <= MAX_POLY_AREA_M2]

if len(gdf_keep) == 0:
    raise SystemExit("❌ Tất cả polygon bị loại sau khi lọc theo diện tích; giảm MIN_POLY_AREA_M2 hoặc bỏ MAX_POLY_AREA_M2.")

# Quay lại hình học theo CRS raster để rasterize
gdf_final = gdf_keep.to_crs(raster_crs)

print(f"ℹ️ Số polygon sau lọc: {len(gdf_final)}")

# ===== Raster hóa: trong rừng = 1, ngoài rừng = 0 =====
shapes = ((geom, 1) for geom in gdf_final.geometry if geom is not None)
forest_binary = rasterize(
    shapes=shapes,
    out_shape=out_shape,
    transform=transform,
    fill=0,
    dtype="uint8"
)

# ===== Vùng đệm xanh quanh rừng (≤ BUFFER_METERS) =====
# distance_transform_edt tính theo số pixel -> đổi sang mét bằng cell_size_m
dist_pix = distance_transform_edt(forest_binary == 0)
dist_m = dist_pix * cell_size_m
veg_buffer = 1.0 - np.clip(dist_m / BUFFER_METERS, 0.0, 1.0)

# Ưu tiên chỗ thật sự là rừng = 1
vegetation_norm = np.maximum(veg_buffer, forest_binary.astype(float))
vegetation_norm = np.clip(vegetation_norm, 0.0, 1.0)

# ===== Thống kê nhanh =====
px = vegetation_norm
print("📊 Thống kê vegetation_norm:")
print("  - Tỷ lệ pixel > 0.0 :", round(float((px > 0.0).mean()), 4))
print("  - Tỷ lệ pixel > 0.6 :", round(float((px > 0.6).mean()), 4))
print("  - Min / Max         :", round(float(np.nanmin(px)), 4), "/", round(float(np.nanmax(px)), 4))

# ===== Ghi file =====
profile_out = profile.copy()
profile_out.update(dtype=rasterio.float32)
with rasterio.open(VEG_OUT, "w", **profile_out) as dst:
    dst.write(vegetation_norm.astype(rasterio.float32), 1)

print(f"🌳 Đã tạo lớp phủ cây xanh (vegetation_norm) tại: {VEG_OUT}")
