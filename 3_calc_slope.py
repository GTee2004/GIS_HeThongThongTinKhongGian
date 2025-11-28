import os
import pathlib
import whitebox

BASE_DIR = pathlib.Path(__file__).resolve().parent

dem_path  = BASE_DIR / "data" / "processed" / "dem_tay_bac_bo_clip.tif"
out_dir   = BASE_DIR / "data" / "processed"
slope_path = out_dir / "slope_deg.tif"

os.makedirs(out_dir, exist_ok=True)

print("📁 Thư mục project:", BASE_DIR)
print("📄 DEM input:     ", dem_path)
print("📄 Slope output:  ", slope_path)

# 1) Kiểm tra DEM có tồn tại không
if not dem_path.exists():
    raise SystemExit(f"❌ Không tìm thấy DEM cắt tỉnh Tây Bắc Bộ: {dem_path}\n→ Anh cần chạy lại 2_clip_dem_tay_bac_bo.py trước.")

# 2) Khởi tạo WhiteboxTools
wbt = whitebox.WhiteboxTools()
wbt.set_working_dir(str(BASE_DIR))

print("🚀 Đang chạy WhiteboxTools Slope ...")

ret = wbt.slope(
    dem=str(dem_path),
    output=str(slope_path),
    units="degrees"
)

print("🔁 Kết quả trả về từ WhiteboxTools:", ret)

# 3) Kiểm tra file output thật sự có không
if slope_path.exists():
    print("🎉 ĐÃ TẠO THÀNH CÔNG:", slope_path)
else:
    print("⚠️ Whitebox báo lỗi, không thấy file:", slope_path)
    print("👉 Xem kỹ log bên trên để biết lỗi gì (thường là do dem_path).")
