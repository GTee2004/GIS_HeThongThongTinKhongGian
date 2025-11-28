import os
import geopandas as gpd
import rasterio
from rasterio.mask import mask
from shapely.geometry import mapping

dem_in  = "data/raw/dem_tay_bac_bo.tif"
bnd_path = "data/raw/tay_bac_bo_boundary.gpkg"
dem_out = "data/processed/dem_tay_bac_bo_clip.tif"

os.makedirs("data/processed", exist_ok=True)

boundary = gpd.read_file(bnd_path)

with rasterio.open(dem_in) as src:
    boundary = boundary.to_crs(src.crs)
    geoms = [mapping(boundary.geometry.iloc[0])]

    out_img, out_transform = mask(
        src, geoms, crop=True, nodata=src.nodata
    )

    out_meta = src.meta.copy()
    out_meta.update({
        "height": out_img.shape[1],
        "width": out_img.shape[2],
        "transform": out_transform
    })

with rasterio.open(dem_out, "w", **out_meta) as dst:
    dst.write(out_img)

print("✅ Đã cắt DEM theo khu vực Tây Bắc Bộ, lưu tại:", dem_out)
