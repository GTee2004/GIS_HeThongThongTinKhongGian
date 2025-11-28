# 7_combine_risk.py (đã cập nhật để thêm vegetation)
import os
import rasterio
import numpy as np

# ===== ĐƯỜNG DẪN =====
slope_norm_path = "data/processed/slope_norm.tif"
slope_deg_path  = "data/processed/slope_deg.tif"
river_path      = "data/processed/river_prox_norm.tif"
road_path       = "data/processed/road_prox_norm.tif"
veg_path        = "data/processed/vegetation_norm.tif"   # 🌳 NEW

with rasterio.open(slope_norm_path) as src:
    slope_norm = src.read(1).astype(float)
    profile = src.profile
    slope_nodata = src.nodata

with rasterio.open(slope_deg_path) as src:
    slope_deg = src.read(1).astype(float)

with rasterio.open(river_path) as src:
    river = src.read(1).astype(float)

with rasterio.open(road_path) as src:
    road = src.read(1).astype(float)

with rasterio.open(veg_path) as src:
    vegetation = src.read(1).astype(float)  # 0–1, càng lớn càng nhiều cây

# ===== MASK HỢP LỆ (trong tỉnh) =====
mask_valid = np.ones_like(slope_norm, dtype=bool)

# nếu slope_norm có nodata <=> ngoài tỉnh
if slope_nodata is not None:
    mask_valid &= (slope_norm != slope_nodata)

for arr in (river, road, vegetation):
    mask_valid &= ~np.isnan(arr)

# ===== CÔNG THỨC RISK =====
# vegetation là yếu tố GIẢM rủi ro: nhiều cây -> (1 - vegetation) nhỏ -> risk giảm
risk = slope_norm * river * np.sqrt(road) * (1.0 - vegetation)
risk[~mask_valid] = np.nan
risk = np.clip(risk, 0, 1)

# ===== PHÂN NGƯỠNG THEO PHÂN VỊ 50 / 80 =====
valid_values = risk[~np.isnan(risk)]
q50, q80 = np.nanpercentile(valid_values, [50, 80])
print("Ngưỡng phân loại (q50, q80):", q50, q80)

risk_class = np.zeros_like(risk, dtype=np.uint8)
risk_class[(risk > q50) & (risk <= q80)] = 1   # trung bình
risk_class[risk > q80] = 2                     # cao

# ===== ÉP DỐC THẤP THÀNH THẤP =====
flat_mask = slope_deg < 5
risk_class[flat_mask] = 0
risk[flat_mask] = np.minimum(risk[flat_mask], q50)

# ===== ĐẶT NODATA CHO VÙNG NGOÀI TỈNH =====
nodata_mask = ~mask_valid
risk_class[nodata_mask] = 255       # giá trị nodata cho raster phân loại
risk[nodata_mask] = np.nan          # để không ảnh hưởng thống kê

# ===== GHI FILE =====
os.makedirs("data/outputs", exist_ok=True)

# 1) risk_score_tay_bac_bo.tif (float)
profile_score = profile.copy()
profile_score.update(dtype=rasterio.float32)
with rasterio.open("data/outputs/risk_score_tay_bac_bo.tif", "w", **profile_score) as dst:
    dst.write(risk.astype(rasterio.float32), 1)

# 2) risk_class_tay_bac_bo.tif (uint8) + nodata = 255
profile_class = profile.copy()
profile_class.update(dtype=rasterio.uint8)
profile_class["nodata"] = 255

with rasterio.open("data/outputs/risk_class_tay_bac_bo.tif", "w", **profile_class) as dst:
    dst.write(risk_class, 1)

print("✅ Đã tạo lại risk_score_tay_bac_bo.tif & risk_class_tay_bac_bo.tif (có hiệu ứng cây xanh).")
