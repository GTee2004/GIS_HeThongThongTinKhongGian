import os
import geopandas as gpd
import rasterio
from rasterio.features import rasterize
from scipy.ndimage import distance_transform_edt
import numpy as np

os.makedirs("data/processed", exist_ok=True)

dem_path    = "data/processed/dem_tay_bac_bo_clip.tif"
roads_path  = "data/raw/roads_tay_bac_bo.gpkg"
rivers_path = "data/raw/rivers_tay_bac_bo.gpkg"

with rasterio.open(dem_path) as src:
    profile   = src.profile
    transform = src.transform
    out_shape = (src.height, src.width)
    cell_size = abs(transform.a)

def rasterize_layer(gdf):
    shapes = ((geom, 1) for geom in gdf.geometry if geom is not None)
    return rasterize(
        shapes=shapes,
        out_shape=out_shape,
        transform=transform,
        fill=0,
        dtype="uint8"
    )

roads  = gpd.read_file(roads_path).to_crs(profile["crs"])
rivers = gpd.read_file(rivers_path).to_crs(profile["crs"])

roads_raster  = rasterize_layer(roads)
rivers_raster = rasterize_layer(rivers)

dist_roads  = distance_transform_edt(roads_raster == 0)  * cell_size
dist_rivers = distance_transform_edt(rivers_raster == 0) * cell_size

def normalize_inverse(dist, max_cut):
    dist = np.clip(dist, 0, max_cut)
    score = 1 - (dist / max_cut)
    return np.clip(score, 0, 1)

road_prox  = normalize_inverse(dist_roads, 300)    # 0–300m
river_prox = normalize_inverse(dist_rivers, 500)   # 0–500m

profile.update(dtype=rasterio.float32)

with rasterio.open("data/processed/road_prox_norm.tif", "w", **profile) as dst:
    dst.write(road_prox.astype(rasterio.float32), 1)

with rasterio.open("data/processed/river_prox_norm.tif", "w", **profile) as dst:
    dst.write(river_prox.astype(rasterio.float32), 1)

print("✅ Đã tạo road_prox_norm.tif & river_prox_norm.tif")
