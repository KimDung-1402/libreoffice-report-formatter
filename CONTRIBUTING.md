# Hướng dẫn Đóng góp (Contributing Guide)

Cảm ơn bạn đã quan tâm và đóng góp cho dự án **LibreOffice Writer 1-Click Report Formatter**! Dự án tuân thủ quy trình phát triển phần mềm mã nguồn mở chuẩn mực và mọi đóng góp đều được phát hành theo giấy phép **MPL 2.0**.

---

## 1. Quy trình đóng góp qua Fork & Pull Request

### Bước 1: Fork và Clone kho lưu trữ
1. Nhấn nút **Fork** trên trang repository để tạo bản sao về tài khoản GitHub của bạn.
2. Clone repository vừa fork về máy:
   ```bash
   git clone https://github.com/<tai-khoan-cua-ban>/libreoffice-report-formatter.git
   cd libreoffice-report-formatter
   git remote add upstream https://github.com/<org>/libreoffice-report-formatter.git
   ```

### Bước 2: Tạo nhánh làm việc riêng (Branching)
Luôn tạo nhánh mới từ `main` trước khi chỉnh sửa, đặt tên nhánh theo tiền tố rõ ràng:
- Tính năng mới: `feature/<ten-tinh-nang>` (ví dụ: `feature/table-header-style`)
- Sửa lỗi: `fix/<mo-ta-loi>` (ví dụ: `fix/utf8-font-name`)
- Tài liệu: `docs/<noi-dung>`

```bash
git checkout main
git pull upstream main
git checkout -b feature/<ten-tinh-nang>
```

### Bước 3: Lập trình, đóng gói & chạy kiểm thử
1. Chỉnh sửa mã nguồn trong `extension/` hoặc `scripts/`.
2. Đóng gói lại extension và chạy unit test để đảm bảo không có lỗi hồi quy:
   ```bash
   python scripts/build_oxt.py
   python -m unittest discover -s tests -v
   ```
3. Kiểm thử thực tế trên LibreOffice Writer bằng `unopkg add -f ReportFormatter.oxt` và các kịch bản trong [TEST_CASES.md](TEST_CASES.md).

### Bước 4: Commit theo chuẩn Conventional Commits
Sử dụng định dạng thông điệp commit chuẩn:
- `feat: ...` — thêm tính năng mới
- `fix: ...` — sửa lỗi
- `docs: ...` — cập nhật tài liệu
- `test: ...` — bổ sung hoặc chỉnh sửa kiểm thử
- `build: ...` / `refactor: ...` / `chore: ...`

Ví dụ:
```bash
git add .
git commit -m "feat: support custom paragraph margins in config.json"
```

### Bước 5: Đẩy nhánh & Gửi Pull Request (PR)
```bash
git push -u origin feature/<ten-tinh-nang>
```
Sau đó mở **Pull Request** hướng về nhánh `main` của kho lưu trữ gốc, mô tả rõ:
- Vấn đề được giải quyết hoặc tính năng mới.
- Cách kiểm thử đã thực hiện (kèm phiên bản LibreOffice và hệ điều hành).
- Tham chiếu Issue liên quan (ví dụ: `Closes #12`).

---

## 2. Báo lỗi (Reporting Issues) & Đề xuất tính năng

Khi tạo một **Issue** mới để báo lỗi, vui lòng cung cấp đầy đủ thông tin sau để đội ngũ bảo trì tái hiện nhanh chóng:
1. **Môi trường:** Hệ điều hành (Windows/Linux/macOS), phiên bản LibreOffice (`soffice --version`), phiên bản extension (`unopkg list`).
2. **File `config.json`** đang sử dụng.
3. **Các bước tái hiện lỗi** (Steps to Reproduce).
4. **Kết quả mong đợi** vs **Kết quả thực tế** (kèm ảnh chụp màn hình hoặc file `.odt` tối giản nếu có).

---

## 3. Tiêu chuẩn mã nguồn & Giấy phép

- Mọi file mã nguồn mới trong `extension/` và `scripts/` phải kèm tiêu đề giấy phép **MPL 2.0**.
- Không đóng cứng (hard-code) đường dẫn cục bộ của máy cá nhân hay thông số định dạng cố định bỏ qua `config.json`.
- Giữ mã nguồn Python tương thích với phiên bản Python đi kèm LibreOffice (`3.8+`) và không phụ thuộc thư viện bên thứ ba ngoài thư viện chuẩn của Python + UNO API.
