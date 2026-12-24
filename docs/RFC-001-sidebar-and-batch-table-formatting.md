# RFC-001: Writer Sidebar Panel & Batch Table Formatting (`v1.1.0`)

- **Trạng thái:** Approved for Implementation
- **Phiên bản mục tiêu:** `v1.1.0` (Minor release theo Semantic Versioning — hoàn toàn tương thích ngược với `v1.0.0`)
- **Nhánh phát triển:** `feature/sidebar-panel-and-table-formatter`
- **Ngày đề xuất:** 2026-12-24

---

## 1. Bối cảnh & Động lực (Motivation)

Ở phiên bản `v1.0.0`, tiện ích đã cung cấp nút **1-Click Format** trên thanh công cụ **Standard** đọc cấu hình từ `config.json`. Tuy nhiên qua thực tế sử dụng và phản hồi demo, phát sinh 2 nhu cầu nâng cao quan trọng:

1. **Tùy chỉnh trực quan ngay trong LibreOffice Writer (Sidebar Panel):**
   - Người dùng cuối không muốn phải mở Notepad hoặc dòng lệnh mỗi lần muốn đổi nhanh Font chữ, Cỡ chữ, Căn lề, Giãn dòng, Thụt đầu dòng hay Khoảng cách đoạn.
   - Đưa toàn bộ bảng cấu hình + nút áp dụng lên một **Sidebar Deck** riêng ngay cạnh các bảng *Properties / Styles / Manage Changes* giúp thao tác trực quan trong cùng cửa sổ soạn thảo, đồng thời vẫn đồng bộ 2 chiều với `config.json` và nút 1-Click trên thanh **Standard**.
2. **Định dạng hàng loạt mở rộng (Đoạn văn nâng cao & Tất cả các bảng):**
   - Báo cáo học thuật/kỹ thuật thường chứa nhiều bảng biểu lộn xộn kích thước chữ, viền bảng và hàng tiêu đề.
   - Cần cho phép chọn **kiểu định dạng bảng (Table Preset)** và **áp dụng đồng loạt cho mọi `TextTable`** trong tài liệu chỉ bằng 1 lần bấm.

---

## 2. Thiết kế Schema `config.json` (`v1.1.0` — Tương thích ngược 100%)

Mọi file `config.json` từ `v1.0.0` (chỉ có 4 khóa gốc) vẫn hoạt động nguyên vẹn; các trường mới tự động fallback về giá trị mặc định hợp lệ:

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

### Các kiểu định dạng bảng hàng loạt (`table_style`)
| Mã preset (`table_style`) | Tên hiển thị trên Sidebar | Quy chuẩn áp dụng cho tất cả bảng |
| :--- | :--- | :--- |
| `academic_blue` | Chuẩn học thuật (Tiêu đề xanh nhạt) | Viền liền mảnh màu xám đậm (`#475569`), dòng đầu in đậm + căn giữa + nền xanh nhạt (`#DBEAFE`), các dòng dữ liệu nền trắng. |
| `classic_grid` | Lưới tối giản (Đen trắng) | Viền liền đen (`#1E293B`), dòng đầu in đậm + căn giữa + nền xám nhạt (`#F1F5F9`), các dòng dữ liệu nền trắng. |
| `modern_striped` | Báo cáo hiện đại (Sọc xen kẽ) | Viền mảnh mềm (`#94A3B8`), dòng đầu in đậm + căn giữa + nền xanh đậm nhạt (`#BFDBFE`), các hàng chẵn tô nền xám rất nhẹ (`#F8FAFC`). |
| `text_only` | Chỉ chuẩn hóa chữ trong bảng | Chỉ áp dụng font & cỡ chữ bảng, giữ nguyên viền và màu nền hiện có. |

---

## 3. Kiến trúc tích hợp LibreOffice Sidebar

- **`extension/Sidebar.xcu`:** Khai báo Deck mới `ReportFormatterDeck` (hiển thị icon custom trên thanh Sidebar bên phải của Writer cho ngữ cảnh `WriterVariants, any, visible`) và Panel `ReportFormatterPanel` (`WantsAWT = true`, `ImplementationURL = private:resource/toolpanel/org.libreoffice.reportformatter.PanelFactory/ReportFormatterPanel`).
- **`extension/Factories.xcu`:** Đăng ký `UIElementFactory` (`Type = toolpanel`, `Name = org.libreoffice.reportformatter.PanelFactory`) trỏ tới lớp Python UNO `ReportFormatterPanelFactory`.
- **`extension/dialogs/ReportFormatterPanel.xdl`:** Định nghĩa bố cục giao diện điều khiển chuẩn LibreOffice Dialog XML (đảm bảo tự động tương thích DPI cao và giao diện Sáng/Tối của hệ điều hành).
- **`extension/sidebar_panel.py`:** Triển khai `XUIElementFactory`, `XUIElement`, `XToolPanel`, `XSidebarPanel` và `XActionListener`:
  - Tự động nạp giá trị từ `config.json` khi mở Sidebar.
  - Nút **"Chuẩn hóa toàn bộ (1-Click)"**: lưu cấu hình vào `config.json` và áp dụng đồng thời cho văn bản + toàn bộ bảng trong tài liệu hiện tại (gộp 1 bước Undo `Ctrl + Z`).
  - Nút **"Lưu cấu hình"**: lưu thay đổi xuống `config.json` (đồng bộ cho cả nút trên thanh Standard).
  - Nút **"Mặc định"**: khôi phục toàn bộ thông số về chuẩn báo cáo mặc định.

---

## 4. Kế hoạch Kiểm thử & Phát hành

1. Mở rộng `tests/test_formatter_logic.py` kiểm thử: tương thích ngược `config.json` v1.0, chuẩn hóa các trường mới (`first_line_indent_cm`, `para_bottom_margin_pt`, `table_*`), và áp dụng preset bảng hàng loạt trên nhiều bảng.
2. Cập nhật `mau_demo_loi_dinh_dang.odt` bổ sung thêm bảng thứ 2 có cấu trúc lộn xộn để minh họa rõ tính năng **định dạng hàng loạt tất cả các bảng**.
3. Kiểm thử tích hợp trực tiếp trên **LibreOffice 26.8.4.1 UNO**: xác minh cả `ReportFormatterPanelFactory` lẫn `org.libreoffice.reportformatter:FormatReport` chạy không lỗi.
4. Merge `--no-ff` vào `main`, cập nhật `CHANGELOG.md` / `README.md` / `TEST_CASES.md` và phát hành tag **`v1.1.0`**.
