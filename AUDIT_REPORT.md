# Báo cáo Kiểm tra Mã nguồn gốc (Source Code & Environment Audit Report)

- **Dự án:** LibreOffice Writer 1-Click Report Formatter (`libreoffice-report-formatter`)
- **Ngày kiểm tra:** 2026-12-24
- **Phiên bản LibreOffice cục bộ:** `LibreOffice 26.8.4.1` (`5c56e20be6e87f32decd2f2b2a1193561a2fb49b`)
- **Mã nguồn tham chiếu:** `https://github.com/LibreOffice/core.git` (shallow sparse checkout, commit `b45288a`)

---

## 1. Mục tiêu kiểm tra (Audit Scope)

Trước khi thiết kế và lập trình tiện ích mở rộng **Chuẩn hóa định dạng báo cáo (1-Click Format)** cho LibreOffice Writer, tiến hành rà soát toàn diện mã nguồn gốc `LibreOffice/core` và cấu hình LibreOffice trên máy cục bộ nhằm xác minh:

1. Đã có sẵn lệnh UNO, nút bấm thanh công cụ (toolbar), menu hay macro nào cho phép **gộp đồng thời 4 thông số định dạng báo cáo** trong 1 lần bấm hay chưa:
   - Font chữ: **Times New Roman**
   - Cỡ chữ: **13pt**
   - Căn lề: **Căn đều 2 bên (Justify)**
   - Giãn dòng: **1.3 (Proportional 130%)**
2. Đã có cơ chế đọc cấu hình định dạng động từ file `config.json` bên ngoài mà không phải sửa mã nguồn hay chưa.

---

## 2. Danh sách đường dẫn & Thành phần đã kiểm tra

### 2.1. Mã nguồn gốc `LibreOffice/core` (`reference/libreoffice-core/`)

| Thành phần | Đường dẫn đã kiểm tra | Kết quả rà soát |
| :--- | :--- | :--- |
| **Thanh công cụ Standard (Writer)** | `sw/uiconfig/swriter/toolbar/standardbar.xml` | Chỉ chứa các lệnh tệp/soạn thảo chung (`.uno:OpenFromWriter`, `.uno:Save`, `.uno:ExportDirectToPDF`, `.uno:FormatPaintbrush`, `.uno:ResetAttributes`, v.v.). **Không có** nút chuẩn hóa định dạng báo cáo gộp 4 thông số. |
| **Thanh công cụ Formatting (Writer)** | `sw/uiconfig/swriter/toolbar/textobjectbar.xml` | Chỉ chứa các lệnh định dạng **rời rạc**: `.uno:CharFontName` (font), `.uno:FontHeight` (cỡ chữ), `.uno:StartPara` / `.uno:CenterPara` / `.uno:EndPara` / `.uno:JustifyPara` (căn lề), `.uno:LineSpacing` (mở hộp chọn giãn dòng). |
| **Thanh thực đơn (Menu bar)** | `sw/uiconfig/swriter/menubar/menubar.xml` | Menu `.uno:FormatSpacingMenu` chỉ có các mức giãn dòng cố định `.uno:SpacePara1` (1.0), `.uno:SpacePara115` (1.15), `.uno:SpacePara15` (1.5), `.uno:SpacePara2` (2.0). **Không có sẵn cả mức giãn dòng 1.3 (130%)** chứ chưa nói đến lệnh gộp. |
| **Định nghĩa lệnh UI & Slot** | `officecfg/registry/data/org/openoffice/Office/UI/GenericCommands.xcu`<br>`officecfg/registry/data/org/openoffice/Office/UI/WriterCommands.xcu`<br>`sw/sdi/_textsh.sdi`, `sw/sdi/drwtxtsh.sdi`, `sw/sdi/_annotsh.sdi` | Xác nhận các lệnh `.uno:CharFontName` (dòng 1605), `.uno:FontHeight` (dòng 1801), `.uno:JustifyPara` (dòng 1976), `.uno:LineSpacing` (dòng 1992) và các slot `SID_ATTR_CHAR_FONTHEIGHT` đều hoạt động **độc lập từng thuộc tính**. Không có lệnh UNO tích hợp. |
| **Thư viện Script / Macro mẫu** | `scripting/examples/python/`<br>`scripting/examples/basic/`<br>`scripting/examples/beanshell/Writer/`<br>`scripting/examples/javascript/`<br>`scripting/examples/java/` | Script Python chỉ có 6 file mẫu cơ bản (`Capitalise.py`, `HelloWorld.py`, `InsertText.py`, `NamedRanges.py`, `SetCellColor.py`, `TableSample.py`). BeanShell chỉ có ví dụ tách lẻ `ChangeFont.bsh` và `ChangeParaAdjust.bsh`. **Không có** macro chuẩn hóa báo cáo hay đọc `config.json`. |
| **Thư viện Wizards & ScriptForge** | `wizards/source/` (`scriptforge`, `sfdocuments`, `template`, `tools`, ...)<br>`wizards/com/sun/star/wizards/` (`letter`, `fax`, `agenda`, `report`, `reportbuilder`, ...) | `report` và `reportbuilder` phục vụ tạo báo cáo cơ sở dữ liệu cho **LibreOffice Base**, không phải công cụ định dạng văn bản cho Writer. Không có wizard/macro 1-click chuẩn hóa 4 thông số văn bản. |

### 2.2. Môi trường & Cấu hình LibreOffice cục bộ

| Thành phần cục bộ | Đường dẫn / Lệnh kiểm tra | Kết quả rà soát |
| :--- | :--- | :--- |
| **Python Scripts dùng chung của hệ thống** | `C:\Program Files\LibreOffice\share\Scripts\python\` | Chỉ gồm các script mặc định đi kèm bộ cài: `LibreLogo`, `Capitalise.py`, `HelloWorld.py`, `InsertText.py`, `NamedRanges.py`, `ScriptForgeHelper.py`, `SetCellColor.py`, `TableSample.py`. |
| **Extension đã cài đặt của người dùng** | `unopkg.com list` | Kết quả: `<none>` (chưa cài bất kỳ extension bên thứ ba nào). |
| **Thư mục hồ sơ người dùng (User Profile)** | `%APPDATA%\LibreOffice\4\user\` | Chưa có thư mục `Scripts/` hay macro cá nhân nào cho tác vụ chuẩn hóa định dạng báo cáo. |

---

## 3. Kết luận (Audit Conclusion)

1. **Chưa tồn tại tính năng gộp (Confirmed Gap):** Cả mã nguồn gốc `LibreOffice/core` lẫn bản cài đặt LibreOffice `26.8.4.1` trên máy đều **chưa có sẵn** nút bấm, lệnh UNO hay macro 1-click nào gộp đồng thời 4 thông số định dạng báo cáo (`Times New Roman`, `13pt`, `Justify`, `Proportional 130%`).
2. **Chỉ có các lệnh định dạng rời rạc:** Để chuẩn hóa một tài liệu báo cáo theo quy chuẩn trên, người dùng hiện phải chọn toàn bộ văn bản (`Ctrl+A`) và thao tác thủ công qua ít nhất 4 bước rời rạc (đặc biệt phải mở hộp thoại *Paragraph* để nhập tay giãn dòng `130%` vì menu nhanh chỉ có `1.0`, `1.15`, `1.5`, `2.0`).
3. **Đề xuất hướng phát triển:** Phát triển tiện ích mở rộng (`.oxt`) độc lập cho LibreOffice Writer sử dụng **Python UNO API** (`ProtocolHandler` + `Addons.xcu`), tích hợp nút **"Chuẩn hóa định dạng báo cáo"** lên thanh công cụ **Standard** và hỗ trợ đọc cấu hình động từ `config.json` (kèm cơ chế fallback an toàn về giá trị mặc định).

---

## 4. Delta Audit cho phiên bản `v1.1.0` — Sidebar Deck & Định dạng bảng hàng loạt

- **Ngày kiểm tra bổ sung:** 2026-12-24
- **Phạm vi kiểm tra:** `C:\Program Files\LibreOffice\share\registry\main.xcd` (schema `org.openoffice.Office.UI.Sidebar` và `org.openoffice.Office.UI.Factories`).

### Kết quả rà soát
| Thành phần kiểm tra | Đường dẫn / Node cấu hình | Kết quả |
| :--- | :--- | :--- |
| **Danh sách Sidebar Deck của Writer** | `main.xcd` → `Sidebar/Content/DeckList` | Chỉ có các Deck tích hợp sẵn: `PropertyDeck`, `StyleListDeck`, `GalleryDeck`, `NavigatorDeck`, `WriterPageDeck`, `InspectorDeck`, `ManageChangesDeck`, `A11yCheckDeck`, `FindDeck`. **Không có** Deck nào cho phép cấu hình nhanh bộ chuẩn báo cáo hay áp dụng định dạng hàng loạt toàn bộ văn bản & bảng. |
| **Cơ chế mở rộng Sidebar cho bên thứ ba** | `main.xcd` → `Sidebar` (`WantsAWT = true`) & `Factories/Registered/UIElementFactories` | LibreOffice hỗ trợ chính thức đăng ký Sidebar Deck + Panel cho extension bên thứ ba qua `Sidebar.xcu` + `Factories.xcu` + UNO `XUIElementFactory` / `XToolPanel` / `XSidebarPanel`. |
| **Định dạng hàng loạt nhiều bảng (Batch Table Formatting)** | `sw/uiconfig/swriter/toolbar/tableobjectbar.xml` & `menubar.xml` | Các lệnh định dạng bảng sẵn có (`.uno:AutoFormat`, viền, màu nền) chỉ tác động lên **một bảng đang đặt con trỏ**, không hỗ trợ áp dụng đồng loạt 1 kiểu chuẩn cho toàn bộ các bảng trong tài liệu cùng lúc với chuẩn hóa văn bản. |

### Kết luận Delta Audit (`v1.1.0`)
- Đề xuất bổ sung **Sidebar Deck cấu hình trực quan** và tính năng **định dạng hàng loạt toàn bộ bảng biểu** trong `v1.1.0` (chi tiết tại [docs/RFC-001-sidebar-and-batch-table-formatting.md](docs/RFC-001-sidebar-and-batch-table-formatting.md)) giải quyết khoảng trống thực tế chưa có trong LibreOffice Writer và tuân thủ đúng API mở rộng chính thức của LibreOffice.
