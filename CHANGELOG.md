# Changelog

Mọi thay đổi đáng chú ý của dự án **LibreOffice Writer 1-Click Report Formatter** được ghi nhận trong tệp này theo định dạng [Keep a Changelog](https://keepachangelog.com/en/1.1.0/) và quy ước đánh phiên bản [Semantic Versioning](https://semver.org/).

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
