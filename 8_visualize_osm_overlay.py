# 8_visualize_osm_overlay_opt3.py
import folium
import rasterio
import numpy as np
import geopandas as gpd
from rasterio.features import rasterize

# ============================================================
# 1) RASTER RISK & VEGETATION
# ============================================================
risk_path = "data/outputs/risk_class_tay_bac_bo.tif"
with rasterio.open(risk_path) as src:
    risk = src.read(1)
    bounds = src.bounds
    nodata = src.nodata
    transform = src.transform
    raster_crs = src.crs

veg_path = "data/processed/vegetation_norm.tif"
with rasterio.open(veg_path) as src:
    vegetation = src.read(1).astype(float)

# Mask theo ranh giới tỉnh
boundary_region = gpd.read_file("data/raw/tay_bac_bo_boundary.gpkg").to_crs(raster_crs)
shapes = [(geom, 1) for geom in boundary_region.geometry]
province_mask = rasterize(
    shapes, out_shape=risk.shape, transform=transform, fill=0, dtype="uint8"
)

# ============================================================
# 2) RASTER: Tạo overlay nguy cơ
# ============================================================
h, w = risk.shape
rgba_risk = np.zeros((h, w, 4), dtype=np.uint8)

valid = (province_mask == 1)
if nodata is not None:
    valid &= (risk != nodata)

rgba_risk[(risk == 0) & valid] = [34, 139, 34, 110]   # Low
rgba_risk[(risk == 1) & valid] = [255, 215, 0, 140]   # Medium
rgba_risk[(risk == 2) & valid] = [220, 20, 60, 200]    # High

# ============================================================
# 3) Tạo overlay vegetation (>0.6)
# ============================================================
rgba_veg = np.zeros((h, w, 4), dtype=np.uint8)
veg_mask = (vegetation > 0.6) & (province_mask == 1)
alpha = ((np.clip(vegetation, 0.6, 1.0) - 0.6) / 0.4 * 120).astype(np.uint8)

rgba_veg[veg_mask, 1] = 255
rgba_veg[veg_mask, 3] = alpha[veg_mask]

# ============================================================
# 4) Tối ưu roads & rivers (CÁCH 3)
# ============================================================

# ---- Roads (giảm số lượng) ----
roads = gpd.read_file("data/raw/roads_tay_bac_bo.gpkg").to_crs("EPSG:4326")

# Chỉ lấy các loại đường lớn
important_roads = ["primary", "secondary", "trunk"]
roads = roads[roads["highway"].isin(important_roads)]

# Simplify hình học (giảm số điểm)
roads["geometry"] = roads.geometry.simplify(0.001, preserve_topology=True)

print("Số lượng đường sau khi lọc:", len(roads))

# ---- Rivers (simplify) ----
rivers = gpd.read_file("data/raw/rivers_tay_bac_bo.gpkg").to_crs("EPSG:4326")
rivers["geometry"] = rivers.geometry.simplify(0.001, preserve_topology=True)
print("Số lượng sông suối:", len(rivers))

# ============================================================
# 5) Boundary từng tỉnh (simplify để nhẹ file)
# ============================================================
provinces = {
    "Lào Cai": "data/raw/provinces/lao_cai.gpkg",
    "Lai Châu": "data/raw/provinces/lai_chau.gpkg",
    "Yên Bái": "data/raw/provinces/yen_bai.gpkg",
    "Điện Biên": "data/raw/provinces/dien_bien.gpkg",
    "Sơn La": "data/raw/provinces/son_la.gpkg",
    "Hòa Bình": "data/raw/provinces/hoa_binh.gpkg"
}

province_gdfs = {}
for name, path in provinces.items():
    gdf = gpd.read_file(path).to_crs("EPSG:4326")
    gdf["geometry"] = gdf.geometry.simplify(0.003, preserve_topology=True)
    province_gdfs[name] = gdf

# ============================================================
# 6) KHỞI TẠO MAP
# ============================================================
center_lat = (bounds.top + bounds.bottom) / 2
center_lon = (bounds.left + bounds.right) / 2
m = folium.Map(location=[center_lat, center_lon], zoom_start=8, tiles="OpenStreetMap")

# ============================================================
# 7) ADD RASTER OVERLAY
# ============================================================
folium.raster_layers.ImageOverlay(
    image=rgba_risk,
    bounds=[[bounds.bottom, bounds.left], [bounds.top, bounds.right]],
    opacity=1,
    name="Nguy cơ sạt lở"
).add_to(m)

folium.raster_layers.ImageOverlay(
    image=rgba_veg,
    bounds=[[bounds.bottom, bounds.left], [bounds.top, bounds.right]],
    opacity=1,
    name="Lớp phủ cây xanh (>0.6)"
).add_to(m)

# ============================================================
# 8) ADD VECTOR LAYER (ĐÃ TỐI ƯU)
# ============================================================

# ---- Roads ----
folium.GeoJson(
    roads,
    name="Đường chính (filtered + simplified)",
    style_function=lambda f: {"color": "blue", "weight": 1}
).add_to(m)

# ---- Rivers ----
folium.GeoJson(
    rivers,
    name="Sông suối (simplified)",
    style_function=lambda f: {"color": "cyan", "weight": 1}
).add_to(m)

# ---- Tỉnh ----
for name, gdf in province_gdfs.items():
    folium.GeoJson(
        gdf,
        name=f"Tỉnh: {name}",
        style_function=lambda f: {
            "fill": False,
            "color": "red",
            "weight": 1.2
        }
    ).add_to(m)

# ---- Vùng Tây Bắc Bộ ----
boundary_region_4326 = boundary_region.to_crs("EPSG:4326")
boundary_region_4326["geometry"] = boundary_region_4326.geometry.simplify(0.003)

folium.GeoJson(
    boundary_region_4326,
    name="Ranh giới Tây Bắc Bộ",
    style_function=lambda f: {
        "fill": False,
        "color": "black",
        "weight": 2
    }
).add_to(m)

# ============================================================
# 9) SAVE
# ============================================================
folium.LayerControl().add_to(m)

out_html = "data/outputs/risk_map_opt3_new.html"
m.save(out_html)

print("✅ Đã tạo bản đồ tối ưu Cách 3 tại:", out_html)
