# Changelog

Mọi thay đổi đáng chú ý của dự án **LibreOffice Writer 1-Click Report Formatter** được ghi nhận trong tệp này theo định dạng [Keep a Changelog](https://keepachangelog.com/en/1.1.0/) và quy ước đánh phiên bản [Semantic Versioning](https://semver.org/).

## [1.1.2] - 2026-12-24

### Fixed
- **Sửa bố cục Sidebar bị chật và cắt chữ trên màn hình HiDPI (`fix/sidebar-hidpi-layout`):**
  - Tự động đo kích thước hiển thị thực tế qua AWT `getPreferredSize()` cho nhãn, hộp chọn, ô số, hộp kiểm và nút bấm để giãn dòng thoáng, không chồng chéo ở mọi mức phóng to màn hình Windows (100%–200%).
  - In đậm tiêu đề các nhóm và nút chính **"Chuẩn hóa toàn bộ (1-Click)"**, tăng chiều cao nút bấm dễ thao tác hơn và trả về chiều cao động chính xác qua `getHeightForWidth()`.

## [1.1.1] - 2026-12-24

### Fixed
- **Khắc phục lỗi bảng Sidebar bị trôi lơ lửng ở góc trên bên trái trên Windows (`fix/sidebar-panel-docking`):**
  - Nguyên nhân gốc: `ContainerWindowProvider.createContainerWindow` khởi tạo `UnoControlDialog` (`ModelessDialog`), không thể nhúng làm widget con vào `VclBin` của LibreOffice Sidebar (`SalInstanceContainer::CreateChildFrame`).
  - Giải pháp: Chuyển `extension/sidebar_panel.py` sang sử dụng cửa sổ con thuần **`com.sun.star.awt.UnoControlContainer`** (`createPeer(toolkit, parent_window)`), triển khai đầy đủ `XComponent` (`dispose`) và `XWindowListener` để tự co giãn theo độ rộng Sidebar và đóng/ẩn gọn khi chuyển Deck.
  - Bật `TitleBarIsOptional = true` trong `extension/Sidebar.xcu` để nội dung hiển thị ngay lập tức trong Deck `Chuẩn hóa báo cáo` ở thanh bên phải.

## [1.1.0] - 2026-12-24

### Added
- **Writer Sidebar Deck & Panel (`ReportFormatterDeck` / `ReportFormatterPanel`):**
  - Thêm biểu tượng **Chuẩn hóa báo cáo** trực tiếp trên thanh Sidebar bên cạnh của LibreOffice Writer (`extension/Sidebar.xcu`, `extension/Factories.xcu`, `extension/dialogs/ReportFormatterPanel.xdl`, `extension/sidebar_panel.py`).
  - Cho phép chỉnh trực quan Font chữ, Cỡ chữ, Căn lề, Giãn dòng (%), Thụt đầu dòng (cm), Khoảng cách sau đoạn (pt) và tùy chọn bảng biểu ngay trong Writer với 3 nút: **Chuẩn hóa toàn bộ (1-Click)**, **Lưu config.json**, và **Mặc định** (đồng bộ 2 chiều với `config.json` và nút 1-Click trên thanh Standard).
- **Định dạng hàng loạt tất cả các bảng (Batch Table Formatting):**
  - Áp dụng đồng loạt chuẩn trình bày cho toàn bộ `TextTable` trong tài liệu với 4 preset (`academic_blue`, `classic_grid`, `modern_striped`, `text_only`), hỗ trợ viền chuẩn, tô màu nền + in đậm & căn giữa hàng tiêu đề và cỡ chữ riêng cho bảng.
- **Tài liệu quy trình OSSD mở rộng:**
  - Lập đề xuất thiết kế kỹ thuật [docs/RFC-001-sidebar-and-batch-table-formatting.md](docs/RFC-001-sidebar-and-batch-table-formatting.md) và bổ sung phần Delta Audit `v1.1.0` vào [AUDIT_REPORT.md](AUDIT_REPORT.md).
  - Mở rộng `mau_demo_loi_dinh_dang.odt` lên 2 bảng biểu lộn xộn và nâng tổng số unit test lên 8/8 (bao gồm kiểm thử tương thích ngược `config.json` `v1.0.0`).

### Changed
- Mở rộng schema `config.json` (tương thích ngược 100% với `v1.0.0`) và bổ sung cờ CLI mới trong `scripts/configure.py` (`--indent`, `--bottom-margin`, `--table-style`, `--table-size`, `--no-table-format`).

## [1.0.0] - 2026-12-24

### Added
- Hoàn thành kiểm tra mã nguồn gốc `LibreOffice/core` (commit `b45288a`) và môi trường LibreOffice `26.8.4.1`, xuất báo cáo kiểm chứng [AUDIT_REPORT.md](AUDIT_REPORT.md).
- Xây dựng tiện ích mở rộng LibreOffice Writer (`ReportFormatter.oxt`) sử dụng Python UNO API (`ProtocolHandler` + hỗ trợ chạy như Macro độc lập `chuan_hoa_bao_cao`):
  - Tích hợp nút **"Chuẩn hóa định dạng báo cáo (1-Click Format)"** kèm biểu tượng tùy chỉnh (`16x16`, `26x26`) trực tiếp trên thanh công cụ **Standard** (`Addons.xcu`) và trong menu *Tools → Add-Ons*.
  - Chuẩn hóa toàn bộ văn bản (bao gồm đoạn văn, định dạng ký tự trực tiếp và nội dung trong bảng) với ngữ cảnh Hoàn tác (`Ctrl + Z`) gộp 1 bước.
- Hỗ trợ cấu hình động từ `config.json` (font chữ, cỡ chữ, kiểu căn lề, giãn dòng Proportional `%`) kèm cơ chế tự động fallback an toàn về giá trị mặc định (`Times New Roman`, `13pt`, `Justify`, `130%`) khi thiếu hoặc lỗi định dạng file.
- Bổ sung bộ công cụ hỗ trợ:
  - `scripts/build_oxt.py`: tạo icon PNG, kiểm tra hợp lệ XML và đóng gói `ReportFormatter.oxt`.
  - `scripts/configure.py`: công cụ CLI xem, chỉnh sửa, khôi phục mặc định và liên kết `config.json` với hồ sơ LibreOffice.
  - `scripts/generate_demo_odt.py` & `mau_demo_loi_dinh_dang.odt`: tài liệu mẫu nhiều lỗi định dạng phục vụ demo 1-Click.
- Bổ sung kiểm thử tự động (`tests/test_formatter_logic.py`), kịch bản kiểm thử nhanh ([TEST_CASES.md](TEST_CASES.md)) và kiểm thử tích hợp trực tiếp trên LibreOffice UNO.
- Hoàn thiện bộ tài liệu mã nguồn mở chuẩn: `LICENSE` (MPL 2.0), `README.md`, `CONTRIBUTING.md`, `CHANGELOG.md`.

### Fixed
- Sử dụng đúng namespace `xmlns:lo="http://libreoffice.org/extensions/description/2011"` cho thẻ `<lo:LibreOffice-minimal-version>` trong `extension/description.xml` để tương thích hoàn toàn với `unopkg` trên LibreOffice 7.0+ / 26.8+.
