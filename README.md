Dự Án Phân Tích Rủi Ro Tây Bắc Bộ

Dự án này bao gồm các bước từ việc xử lý dữ liệu địa lý (DEM, đường, sông, rừng) đến việc tạo các chỉ số nguy cơ và trực quan hóa trên bản đồ sử dụng Folium.

Mục Lục:
Cài Đặt Môi Trường
Các Bước Chính
Tải Dữ Liệu OSM
Xử Lý DEM
Tính Toán Độ Dốc và Khoảng Cách
Tính Toán Rủi Ro
Trực Quan Hóa Dữ Liệu
Cấu Trúc Thư Mục
Yêu Cầu
Cách Sử Dụng
Cài Đặt Môi Trường
Để bắt đầu, em cần cài đặt các thư viện yêu cầu. Cài đặt các thư viện sau bằng pip:

pip install fiona gdal rasterio geopandas osmnx whitebox folium

Các thư viện yêu cầu:

Fiona: Xử lý các tệp dữ liệu không gian.
GDAL: Công cụ cơ bản để xử lý dữ liệu địa lý.
Rasterio: Đọc và ghi các tệp raster.
GeoPandas: Xử lý dữ liệu không gian dạng vector.
OSMnx: Tải và xử lý dữ liệu từ OpenStreetMap.
WhiteboxTools: Tính toán các yếu tố địa lý như độ dốc.
Folium: Trực quan hóa bản đồ.

Các tệp .whl của các thư viện này có sẵn trong thư mục wheels/ và có thể cài đặt bằng cách:
pip install wheels/fiona-1.10.1-cp313-cp313-win_amd64.whl
pip install wheels/gdal-3.11.4-cp313-cp313-win_amd64.whl
pip install wheels/rasterio-1.4.3-cp313-cp313-win_amd64.whl

Các Bước Chính

Tải Dữ Liệu OSM
File: 1_get_boundary_tay_bac_bo.py, 5_download_osm.py
Mô tả:
Tải các dữ liệu ranh giới của các tỉnh Tây Bắc Bộ từ OpenStreetMap.
Lưu trữ dữ liệu vào các tệp GeoPackage.

Xử Lý DEM
File: 0_create_dem.py, 2_clip_dem_tay_bac_bo.py
Mô tả:
Ghép các tệp DEM thành một tệp DEM hoàn chỉnh.
Cắt DEM theo ranh giới của khu vực Tây Bắc Bộ.

Tính Toán Độ Dốc và Khoảng Cách
File: 3_calc_slope.py, 4_normalize_slope.py, 6_calc_distance.py
Mô tả:
Tính toán độ dốc từ DEM.
Chuẩn hóa độ dốc.
Tính khoảng cách từ các điểm trong DEM đến các tuyến đường và sông.

Tính Toán Rủi Ro
File: 7_combine_risk.py
Mô tả:
Kết hợp các yếu tố nguy cơ như độ dốc, khoảng cách đến sông, đường, và các yếu tố thực vật (rừng) để tính toán mức độ rủi ro cho khu vực Tây Bắc Bộ.

Trực Quan Hóa Dữ Liệu
File: 8_visualize_osm_overlay.py, 8_visualize_osm_overlay_opt3.py

Mô tả:

Sử dụng Folium để tạo bản đồ tương tác với các lớp dữ liệu như rủi ro, đường, sông, và cây xanh.
Thêm các lớp buffer (vùng đệm) quanh đường, sông, và rừng.

Cấu Trúc Thư Mục
project/
│
├── cache/ # Thư mục cache cho OSMnx
├── data/ # Dữ liệu đầu vào và đầu ra
│ ├── outputs/ # Các kết quả sau khi xử lý (output)
│ ├── processed/ # Dữ liệu đã xử lý
│ ├── raw/ # Dữ liệu thô
│
├── wheels/ # Các thư viện cài đặt dạng .whl
├── venv/ # Môi trường ảo
│
├── 0_create_dem.py # Ghép DEM
├── 1_get_boundary_tay_bac_bo.py # Tải ranh giới hành chính
├── 2_clip_dem_tay_bac_bo.py # Cắt DEM theo ranh giới
├── 3_calc_slope.py # Tính độ dốc
├── 4_normalize_slope.py # Chuẩn hóa độ dốc
├── 5_download_osm.py # Tải dữ liệu OpenStreetMap (đường, sông)
├── 6_calc_distance.py # Tính khoảng cách đến đường, sông
├── 6b_calc_vegetation.py # Tính toán vùng cây rừng và buffer
├── 7_combine_risk.py # Kết hợp các yếu tố nguy cơ
├── 8_visualize_osm_overlay.py # Trực quan hóa bản đồ (không tối ưu)
├── 8_visualize_osm_overlay_opt3.py # Trực quan hóa bản đồ (tối ưu)

Yêu Cầu

Các thư viện yêu cầu:

pip install fiona gdal rasterio geopandas osmnx whitebox folium

Cài đặt từ tệp .whl nếu gặp lỗi với cài đặt thông qua pip:

pip install wheels/fiona-1.10.1-cp313-cp313-win_amd64.whl
pip install wheels/gdal-3.11.4-cp313-cp313-win_amd64.whl
pip install wheels/rasterio-1.4.3-cp313-cp313-win_amd64.whl

Cách Sử Dụng

Tải dữ liệu:
Chạy 1_get_boundary_tay_bac_bo.py để tải dữ liệu ranh giới các tỉnh Tây Bắc Bộ từ OpenStreetMap.
Chạy 5_download_osm.py để tải dữ liệu đường và sông.

Xử lý DEM:
Chạy 0_create_dem.py để ghép các tệp DEM lại.
Chạy 2_clip_dem_tay_bac_bo.py để cắt DEM theo ranh giới tỉnh.
Tính toán độ dốc và khoảng cách:
Chạy 3_calc_slope.py để tính độ dốc từ DEM.
Chạy 4_normalize_slope.py để chuẩn hóa độ dốc.
Chạy 6_calc_distance.py để tính khoảng cách từ các điểm đến đường và sông.
Tính toán rủi ro:
Chạy 7_combine_risk.py để kết hợp các yếu tố nguy cơ và tính toán mức độ rủi ro.
Trực quan hóa:
Chạy 8_visualize_osm_overlay.py (hoặc 8_visualize_osm_overlay_opt3.py để tối ưu) để tạo bản đồ và hiển thị các lớp rủi ro, đường, sông, và cây xanh.
