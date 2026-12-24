# LibreOffice Writer — Chuẩn hóa định dạng báo cáo (1-Click Report Formatter)

[![License: MPL 2.0](https://img.shields.io/badge/License-MPL_2.0-brightgreen.svg)](LICENSE)
[![Release: v1.0.0](https://img.shields.io/badge/Release-v1.0.0-blue.svg)](CHANGELOG.md)
[![LibreOffice: 7.0+](https://img.shields.io/badge/LibreOffice-7.0%2B-green.svg)](https://www.libreoffice.org/)

Tiện ích mở rộng (**LibreOffice Extension — `.oxt`**) mã nguồn mở cho **LibreOffice Writer**, bổ sung nút bấm **"Chuẩn hóa định dạng báo cáo (1-Click Format)"** ngay trên thanh công cụ **Standard**. Chỉ với **1 lần bấm**, toàn bộ văn bản (bao gồm cả các cụm ký tự có định dạng trực tiếp khác nhau và nội dung bên trong bảng) được đồng bộ ngay về bộ chuẩn báo cáo có thể tùy chỉnh linh hoạt qua file `config.json`.

---

## 1. Tính năng nổi bật

- **1-Click Format trên thanh công cụ Standard:** Gắn trực tiếp ngay sau nút *Clone Formatting* (`.uno:FormatPaintbrush`) trong LibreOffice Writer, đồng thời có mặt trong menu *Tools → Add-Ons*.
- **Thông số mặc định chuẩn báo cáo học thuật/hành chính:**
  - **Font chữ:** `Times New Roman`
  - **Cỡ chữ:** `13 pt`
  - **Căn lề:** `Căn đều 2 bên (Justify / ParagraphAdjust.BLOCK)`
  - **Giãn dòng:** `1.3 (Proportional 130%)`
- **Cấu hình động qua `config.json`:** Không đóng cứng (hard-code) 4 thông số trong mã nguồn. Người dùng có thể tự sửa file `config.json` (hoặc dùng script `scripts/configure.py`) để đổi font, cỡ chữ, căn lề, độ giãn dòng **mà không cần sửa code hay khởi động lại LibreOffice**.
- **An toàn & Hỗ trợ Hoàn tác (Undo):**
  - Tự động **fallback** về giá trị mặc định nếu `config.json` bị thiếu, hỏng cú pháp JSON hoặc chứa giá trị ngoài vùng hợp lệ.
  - Gộp toàn bộ thay đổi vào 1 ngữ cảnh Undo duy nhất — chỉ cần nhấn `Ctrl + Z` một lần để hoàn tác toàn bộ.

---

## 2. Tóm tắt kết quả Kiểm tra Mã nguồn gốc (Audit Summary)

Trước khi phát triển, dự án đã thực hiện kiểm tra đối chiếu mã nguồn gốc `LibreOffice/core` (commit `b45288a`) và bản cài đặt `LibreOffice 26.8.4.1` trên máy cục bộ. Chi tiết đầy đủ xem tại [AUDIT_REPORT.md](AUDIT_REPORT.md).

- `sw/uiconfig/swriter/toolbar/standardbar.xml` và `textobjectbar.xml`: Chỉ cung cấp các lệnh định dạng rời rạc (`.uno:CharFontName`, `.uno:FontHeight`, `.uno:JustifyPara`, `.uno:LineSpacing`).
- `sw/uiconfig/swriter/menubar/menubar.xml` và `officecfg/.../GenericCommands.xcu`: Menu giãn dòng nhanh chỉ có 4 mức cố định `1.0`, `1.15`, `1.5`, `2.0` — chưa có mức `1.3 (130%)` và chưa có lệnh gộp 4 thuộc tính.
- `scripting/examples/` và `wizards/`: Chỉ có các ví dụ cơ bản đơn thuộc tính hoặc wizard báo cáo cơ sở dữ liệu cho LibreOffice Base.
- **Kết luận:** Chưa tồn tại tính năng gộp 1-Click Report Formatter hay đọc cấu hình `config.json` trong LibreOffice Writer. Việc xây dựng extension độc lập `ReportFormatter.oxt` là hoàn toàn cần thiết và không trùng lặp.

---

## 3. Cài đặt (Installation)

### Cách 1: Cài đặt bằng dòng lệnh `unopkg` (Khuyên dùng)

```powershell
# Cài đặt extension vào LibreOffice
& "C:\Program Files\LibreOffice\program\unopkg.com" add -f ReportFormatter.oxt

# Kiểm tra trạng thái cài đặt
& "C:\Program Files\LibreOffice\program\unopkg.com" list

# Liên kết cấu hình LibreOffice với file config.json tại thư mục dự án
python scripts/configure.py --link-profile
```

*(Trên Linux/macOS, thay đường dẫn bằng lệnh `unopkg add -f ReportFormatter.oxt`.)*

### Cách 2: Cài đặt qua giao diện đồ họa (GUI)

1. Mở **LibreOffice Writer** → chọn **Tools → Extension Manager…** (`Ctrl + Alt + E`).
2. Bấm **Add…**, chọn file `ReportFormatter.oxt`.
3. Khởi động lại LibreOffice Writer để nút **"Chuẩn hóa định dạng báo cáo"** hiển thị trên thanh công cụ **Standard**.

---

## 4. Hướng dẫn Demo nhanh (Quick Demo)

1. Mở file mẫu `mau_demo_loi_dinh_dang.odt` bằng **LibreOffice Writer** (gồm nhiều đoạn văn & bảng bị lộn xộn font, cỡ chữ, căn lề và giãn dòng).
2. Bấm biểu tượng **"Chuẩn hóa định dạng báo cáo (1-Click Format)"** trên thanh công cụ **Standard** (biểu tượng trang giấy có dấu tích màu xanh lá ngay cạnh nút chổi sơn *Clone Formatting*).
3. Toàn bộ tài liệu lập tức chuẩn hóa về **Times New Roman, 13pt, Justify, giãn dòng 130%**. Nhấn `Ctrl + Z` nếu muốn so sánh lại trạng thái trước khi chuẩn hóa.

Xem thêm kịch bản kiểm thử chi tiết tại [TEST_CASES.md](TEST_CASES.md).

---

## 5. Tùy chỉnh cấu hình `config.json`

Bạn có thể chỉnh sửa trực tiếp file `config.json` ở thư mục gốc dự án:

```json
{
  "font_name": "Times New Roman",
  "font_size": 13,
  "alignment": "justify",
  "line_spacing_percent": 130
}
```

| Khóa cấu hình | Kiểu dữ liệu | Giá trị hợp lệ | Mặc định |
| :--- | :--- | :--- | :--- |
| `font_name` | `string` | Tên bất kỳ font đã cài trên hệ thống (vd: `"Arial"`, `"Calibri"`) | `"Times New Roman"` |
| `font_size` | `number` | Cỡ chữ theo điểm (`pt`), từ `4` đến `200` | `13` |
| `alignment` | `string` | `"left"`, `"right"`, `"center"`, `"justify"` | `"justify"` |
| `line_spacing_percent` | `integer` | Giãn dòng Proportional tính theo `%`, từ `50` đến `500` (`130` = `1.3`) | `130` |

### Hoặc dùng script CLI chỉnh sửa nhanh (`scripts/configure.py`):

```powershell
# Xem cấu hình đang hiệu lực
python scripts/configure.py --show

# Đổi nhanh sang Arial 12pt, căn trái, giãn dòng 1.5 (150%)
python scripts/configure.py --font "Arial" --size 12 --align left --spacing 150

# Khôi phục lại cấu hình mặc định
python scripts/configure.py --reset
```

> **Thứ tự ưu tiên tìm `config.json`:**
> 1. Biến môi trường `REPORT_FORMATTER_CONFIG` (nếu có)
> 2. `%APPDATA%\LibreOffice\4\user\report_formatter\config.json` (hoặc `~/.config/libreoffice/4/user/report_formatter/config.json`)
> 3. File con trỏ `config_path.txt` trong thư mục `report_formatter/` (tạo bởi `--link-profile`)
> 4. File `config.json` đóng gói sẵn trong `.oxt`
> 5. Giá trị mặc định tích hợp sẵn trong mã nguồn (`DEFAULT_CONFIG`)

---

## 6. Xây dựng lại từ mã nguồn & Kiểm thử

```powershell
# Đóng gói lại ReportFormatter.oxt (tự động tạo icon và kiểm tra XML)
python scripts/build_oxt.py

# Chạy bộ unit test
python -m unittest discover -s tests -v

# Tạo lại file mẫu lỗi định dạng
python scripts/generate_demo_odt.py
```

---

## 7. Đóng góp & Giấy phép

- Hướng dẫn đóng góp mã nguồn, gửi Pull Request và báo lỗi xem tại [CONTRIBUTING.md](CONTRIBUTING.md).
- Lịch sử phiên bản xem tại [CHANGELOG.md](CHANGELOG.md).
- Dự án được phát hành theo giấy phép **Mozilla Public License Version 2.0 (MPL 2.0)** — hoàn toàn tương thích với giấy phép của LibreOffice. Xem chi tiết tại [LICENSE](LICENSE).
