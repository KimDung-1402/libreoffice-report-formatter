# LibreOffice Writer — Chuẩn hóa định dạng báo cáo (1-Click Report Formatter)

[![License: MPL 2.0](https://img.shields.io/badge/License-MPL_2.0-brightgreen.svg)](LICENSE)
[![Release: v1.1.0](https://img.shields.io/badge/Release-v1.1.0-blue.svg)](CHANGELOG.md)
[![LibreOffice: 7.0+](https://img.shields.io/badge/LibreOffice-7.0%2B-green.svg)](https://www.libreoffice.org/)

Tiện ích mở rộng (**LibreOffice Extension — `.oxt`**) mã nguồn mở cho **LibreOffice Writer**, tích hợp đồng thời nút **"Chuẩn hóa định dạng báo cáo (1-Click Format)"** trên thanh công cụ **Standard** và bảng cấu hình trực quan **Sidebar Deck ("Chuẩn hóa báo cáo")** ngay trên thanh bên của Writer. Chỉ với **1 lần bấm**, toàn bộ văn bản, đoạn văn và **tất cả các bảng** trong tài liệu được chuẩn hóa đồng loạt theo cấu hình trong `config.json`.

---

## 1. Tính năng nổi bật

- **Sidebar Deck trực quan (`v1.1.0`):** Xuất hiện ngay trên thanh công cụ bên (Sidebar) của LibreOffice Writer cùng hàng với *Properties / Styles / Manage Changes*. Cho phép chọn nhanh Font chữ, Cỡ chữ, Căn lề, Giãn dòng (%), Thụt đầu dòng (cm), Khoảng cách đoạn (pt) và kiểu bảng — đồng bộ 2 chiều với `config.json`.
- **Định dạng hàng loạt tất cả các bảng (`v1.1.0`):** Tự động chuẩn hóa đồng loạt mọi bảng biểu trong tài liệu với 4 preset (*Chuẩn học thuật xanh*, *Lưới tối giản đen trắng*, *Báo cáo hiện đại sọc xen kẽ*, *Chỉ chuẩn hóa chữ*), viền đồng bộ, in đậm & căn giữa hàng tiêu đề, cỡ chữ bảng riêng.
- **1-Click Format trên thanh công cụ Standard:** Gắn trực tiếp ngay sau nút *Clone Formatting* (`.uno:FormatPaintbrush`) trong LibreOffice Writer, đồng thời có mặt trong menu *Tools → Add-Ons*.
- **Thông số mặc định chuẩn báo cáo học thuật/hành chính:**
  - **Font chữ:** `Times New Roman` | **Cỡ chữ:** `13 pt` | **Căn lề:** `Justify` | **Giãn dòng:** `130% (1.3)` | **Bảng:** Preset `academic_blue`, cỡ `12 pt`, tiêu đề đậm.
- **An toàn & Hỗ trợ Hoàn tác (Undo):**
  - Tự động **fallback** về giá trị mặc định nếu `config.json` thiếu/lỗi JSON; tương thích ngược 100% với `config.json` của `v1.0.0`.
  - Gộp toàn bộ thay đổi (văn bản + tất cả bảng) vào 1 ngữ cảnh Undo duy nhất (`Ctrl + Z`).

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
  "line_spacing_percent": 130,
  "first_line_indent_cm": 0.0,
  "para_bottom_margin_pt": 6.0,
  "table_format_enabled": true,
  "table_style": "academic_blue",
  "table_font_size": 12,
  "table_header_bold": true
}
```

| Khóa cấu hình | Kiểu dữ liệu | Giá trị hợp lệ | Mặc định |
| :--- | :--- | :--- | :--- |
| `font_name` | `string` | Tên bất kỳ font đã cài trên hệ thống (vd: `"Arial"`, `"Calibri"`) | `"Times New Roman"` |
| `font_size` | `number` | Cỡ chữ theo điểm (`pt`), từ `4` đến `200` | `13` |
| `alignment` | `string` | `"left"`, `"right"`, `"center"`, `"justify"` | `"justify"` |
| `line_spacing_percent` | `integer` | Giãn dòng Proportional tính theo `%`, từ `50` đến `500` (`130` = `1.3`) | `130` |
| `first_line_indent_cm` | `number` | Thụt đầu dòng đầu đoạn theo `cm` (`0.0` đến `5.0`) | `0.0` |
| `para_bottom_margin_pt` | `number` | Khoảng cách sau mỗi đoạn theo `pt` (`0.0` đến `72.0`) | `6.0` |
| `table_format_enabled` | `boolean` | Bật/tắt định dạng hàng loạt tất cả các bảng | `true` |
| `table_style` | `string` | `"academic_blue"`, `"classic_grid"`, `"modern_striped"`, `"text_only"` | `"academic_blue"` |
| `table_font_size` | `number` | Cỡ chữ trong bảng theo `pt` (`6` đến `72`) | `12` |
| `table_header_bold` | `boolean` | In đậm & căn giữa hàng tiêu đề đầu tiên của mọi bảng | `true` |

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
