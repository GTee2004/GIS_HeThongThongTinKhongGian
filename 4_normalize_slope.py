import rasterio
import numpy as np

slope_in  = "data/processed/slope_deg.tif"
slope_out = "data/processed/slope_norm.tif"

with rasterio.open(slope_in) as src:
    slope = src.read(1).astype(float)
    profile = src.profile

valid = slope[~np.isnan(slope)]
p2, p98 = np.nanpercentile(valid, [2, 98])

slope_norm = (slope - p2) / (p98 - p2)
slope_norm = np.clip(slope_norm, 0, 1)

profile.update(dtype=rasterio.float32)

with rasterio.open(slope_out, "w", **profile) as dst:
    dst.write(slope_norm.astype(rasterio.float32), 1)

print("✅ Đã chuẩn hóa độ dốc, lưu tại:", slope_out)
