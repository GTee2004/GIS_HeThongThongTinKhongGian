import rasterio
from rasterio.merge import merge
import os

# Đảm bảo đường dẫn đúng tới thư mục chứa các tệp DEM
dem_dir = r"D:\GIS\data\raw"  # Đảm bảo đây là thư mục chứa các tệp DEM

# Quét tất cả các tệp .tif trong thư mục dem_dir
dem_files = [f for f in os.listdir(dem_dir) if f.endswith('.tif')]

# Đọc các DEM
src_files_to_mosaic = [rasterio.open(os.path.join(dem_dir, dem_file)) for dem_file in dem_files]

# Ghép các DEM lại
mosaic, out_transform = merge(src_files_to_mosaic)

# Cập nhật thông tin metadata của DEM ghép
out_meta = src_files_to_mosaic[0].meta.copy()
out_meta.update({
    "driver": "GTiff",
    "count": 1,  # Đảm bảo số lượng band là 1
    "height": mosaic.shape[1],  # Chiều cao (số hàng pixel)
    "width": mosaic.shape[2],   # Chiều rộng (số cột pixel)
    "crs": src_files_to_mosaic[0].crs,
    "transform": out_transform
})

# Lưu DEM ghép thành một tệp mới
out_path = "data/raw/dem_tay_bac_bo.tif"

# Mở tệp đầu ra và ghi mosaic vào đó
with rasterio.open(out_path, "w", **out_meta) as dest:
    dest.write(mosaic[0], 1)  # Ghi vào band 1 của tệp đầu ra

print(f"✅ Đã ghép tất cả các DEM và lưu vào {out_path}")
