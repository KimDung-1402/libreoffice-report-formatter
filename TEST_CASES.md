# Kịch bản Kiểm thử nhanh (Test Cases)

Tài liệu này mô tả quy trình kiểm thử nhanh tiện ích mở rộng **Chuẩn hóa định dạng báo cáo (1-Click Format)** trên LibreOffice Writer với file mẫu `mau_demo_loi_dinh_dang.odt`.

---

## Điều kiện tiên quyết (Prerequisites)

1. Extension `ReportFormatter.oxt` đã được cài đặt thành công (`unopkg.com list` hiển thị `org.libreoffice.reportformatter`).
2. Cấu hình hồ sơ LibreOffice đã liên kết với file `config.json` tại thư mục gốc dự án (`python scripts/configure.py --link-profile`).
3. File mẫu `mau_demo_loi_dinh_dang.odt` chứa 4 đoạn văn và 1 bảng với các font hỗn tạp (`Comic Sans MS 20pt`, `Arial 10pt`, `Courier New 16pt`, `Calibri 9pt`, `Verdana 18pt`, `Tahoma 11pt`, `Georgia 17pt`), căn lề trái/phải/giữa và giãn dòng từ `100%` đến `220%`.

---

## TC-01: Chạy với cấu hình mặc định (`config.json` chuẩn)

**Mục tiêu:** Xác minh nút 1-Click áp dụng chính xác bộ 4 thông số chuẩn báo cáo mặc định.

**Dữ liệu đầu vào (`config.json`):**
```json
{
  "font_name": "Times New Roman",
  "font_size": 13,
  "alignment": "justify",
  "line_spacing_percent": 130
}
```

**Các bước thực hiện:**
1. Mở file `mau_demo_loi_dinh_dang.odt` bằng **LibreOffice Writer**.
2. Quan sát thanh công cụ **Standard** (ngay cạnh nút *Clone Formatting / Format Paintbrush*) có biểu tượng nút **"Chuẩn hóa định dạng báo cáo (1-Click Format)"**.
3. Bấm **1 lần** vào nút **"Chuẩn hóa định dạng báo cáo"**.
4. Đặt con trỏ vào từng đoạn văn (Đoạn 1, 2, 3, 4 và các ô trong bảng) để kiểm tra trên thanh định dạng và hộp thoại *Format → Paragraph → Indents & Spacing*.

**Kết quả mong đợi (Expected Result):**
- Toàn bộ văn bản (kể cả cụm chữ *Calibri 9pt* / *Verdana 18pt* và nội dung trong bảng) chuyển đồng loạt sang:
  - Font chữ: **Times New Roman**
  - Cỡ chữ: **13 pt**
  - Căn lề: **Justified (Căn đều 2 bên)**
  - Giãn dòng: **Proportional 130%** (tương đương 1.3)
- Nhấn `Ctrl + Z` đúng **1 lần** có thể hoàn tác toàn bộ thao tác về nguyên trạng lỗi ban đầu.

---

## TC-02: Chạy sau khi người dùng tùy chỉnh thông số trong `config.json`

**Mục tiêu:** Xác minh extension đọc cấu hình động từ `config.json` mà **không cần sửa mã nguồn Python** và **không cần cài lại `.oxt`**.

**Các bước thực hiện:**
1. Mở file `config.json` (hoặc chạy lệnh nhanh trong PowerShell):
   ```powershell
   python scripts/configure.py --font "Arial" --size 12 --align left --spacing 150
   ```
   Nội dung `config.json` sau khi đổi:
   ```json
   {
     "font_name": "Arial",
     "font_size": 12,
     "alignment": "left",
     "line_spacing_percent": 150
   }
   ```
2. Quay lại cửa sổ **LibreOffice Writer** đang mở `mau_demo_loi_dinh_dang.odt` (không cần khởi động lại LibreOffice).
3. Bấm **1 lần** vào nút **"Chuẩn hóa định dạng báo cáo"**.
4. Kiểm tra lại thuộc tính đoạn văn và ký tự.

**Kết quả mong đợi (Expected Result):**
- Toàn bộ tài liệu chuyển sang:
  - Font chữ: **Arial**
  - Cỡ chữ: **12 pt**
  - Căn lề: **Left (Căn trái)**
  - Giãn dòng: **Proportional 150%** (1.5)
- Khôi phục lại cấu hình mặc định sau khi test bằng lệnh:
  ```powershell
  python scripts/configure.py --reset
  ```

---

## TC-03: Kiểm thử cơ chế Fallback an toàn khi `config.json` lỗi hoặc bị xóa (Automated + Manual)

**Mục tiêu:** Đảm bảo extension không bao giờ bị crash khi người dùng nhập sai cú pháp JSON hoặc xóa mất file `config.json`.

**Các bước thực hiện:**
1. Chạy bộ kiểm thử tự động:
   ```powershell
   python -m unittest discover -s tests -v
   ```
2. Hoặc thử cố tình ghi nội dung sai cú pháp (`{ invalid json`) vào `config.json` rồi bấm nút trong Writer.

**Kết quả mong đợi (Expected Result):**
- Extension tự động fallback an toàn về giá trị mặc định: **Times New Roman, 13pt, Justify, 130%**.
- Toàn bộ 8/8 unit test đều đạt (`OK`).

---

## TC-04: Tùy chỉnh trực tiếp trên Sidebar Deck của LibreOffice Writer (`v1.1.0`)

**Mục tiêu:** Xác minh người dùng có thể đổi cấu hình trực tiếp trên thanh Sidebar bên cạnh của Writer mà không cần mở Notepad/CLI, và giá trị tự động đồng bộ xuống `config.json`.

**Các bước thực hiện:**
1. Mở `mau_demo_loi_dinh_dang.odt` bằng LibreOffice Writer.
2. Trên thanh Sidebar bên phải (cùng cột với *Properties / Styles / Manage Changes*), bấm biểu tượng **tờ giấy có dấu tích xanh** (*Chuẩn hóa báo cáo*).
3. Đổi **Font chữ** sang `Arial`, **Cỡ chữ** sang `12`, **Thụt dòng (cm)** sang `1.00`, **Kiểu bảng** sang `Hiện đại (Sọc xen kẽ)`, **Cỡ chữ bảng** sang `11`.
4. Bấm **"Chuẩn hóa toàn bộ (1-Click)"**.

**Kết quả mong đợi (Expected Result):**
- Toàn bộ văn bản chuyển sang **Arial 12pt**, thụt đầu dòng `1.0 cm`.
- Cả **2 bảng** (`BangThongSo` và `BangKetQua`) đồng loạt đổi sang kiểu sọc xen kẽ (hàng tiêu đề nền xanh nhạt in đậm căn giữa, hàng lẻ tô nền xám rất nhẹ, cỡ chữ 11pt).
- File `config.json` tự động được cập nhật giá trị mới; bấm nút **"Mặc định"** trên Sidebar sẽ khôi phục toàn bộ về chuẩn báo cáo mặc định.
