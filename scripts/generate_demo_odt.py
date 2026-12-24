#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# This Source Code Form is subject to the terms of the Mozilla Public
# License, v. 2.0. If a copy of the MPL was not distributed with this
# file, You can obtain one at https://mozilla.org/MPL/2.0/.
"""
Generate a valid OpenDocument Text (`mau_demo_loi_dinh_dang.odt`) sample file
with intentionally inconsistent fonts, font sizes, paragraph alignments, line
spacings, inline text spans, and a table for 1-Click Report Formatter demos.
"""

import os
import zipfile

ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUTPUT_ODT = os.path.join(ROOT_DIR, "mau_demo_loi_dinh_dang.odt")

MIMETYPE = "application/vnd.oasis.opendocument.text"

MANIFEST_XML = """<?xml version="1.0" encoding="UTF-8"?>
<manifest:manifest xmlns:manifest="urn:oasis:names:tc:opendocument:xmlns:manifest:1.0" manifest:version="1.2">
  <manifest:file-entry manifest:full-path="/" manifest:version="1.2" manifest:media-type="application/vnd.oasis.opendocument.text"/>
  <manifest:file-entry manifest:full-path="content.xml" manifest:media-type="text/xml"/>
  <manifest:file-entry manifest:full-path="styles.xml" manifest:media-type="text/xml"/>
  <manifest:file-entry manifest:full-path="meta.xml" manifest:media-type="text/xml"/>
</manifest:manifest>
"""

META_XML = """<?xml version="1.0" encoding="UTF-8"?>
<office:document-meta
    xmlns:office="urn:oasis:names:tc:opendocument:xmlns:office:1.0"
    xmlns:dc="http://purl.org/dc/elements/1.1/"
    office:version="1.2">
  <office:meta>
    <dc:title>Mẫu Báo Cáo Lỗi Định Dạng (Demo 1-Click Formatter)</dc:title>
    <dc:description>Tài liệu mẫu chứa nhiều đoạn văn lộn xộn font, cỡ chữ, căn lề và giãn dòng dùng để kiểm thử tiện ích Chuẩn hóa định dạng báo cáo.</dc:description>
  </office:meta>
</office:document-meta>
"""

STYLES_XML = """<?xml version="1.0" encoding="UTF-8"?>
<office:document-styles
    xmlns:office="urn:oasis:names:tc:opendocument:xmlns:office:1.0"
    xmlns:style="urn:oasis:names:tc:opendocument:xmlns:style:1.0"
    xmlns:fo="urn:oasis:names:tc:opendocument:xmlns:xsl-fo-compatible:1.0"
    office:version="1.2">
  <office:styles>
    <style:default-style style:family="paragraph">
      <style:paragraph-properties fo:text-align="start" fo:line-height="100%"/>
      <style:text-properties style:font-name="Arial" fo:font-size="11pt"/>
    </style:default-style>
  </office:styles>
</office:document-styles>
"""

CONTENT_XML = """<?xml version="1.0" encoding="UTF-8"?>
<office:document-content
    xmlns:office="urn:oasis:names:tc:opendocument:xmlns:office:1.0"
    xmlns:style="urn:oasis:names:tc:opendocument:xmlns:style:1.0"
    xmlns:text="urn:oasis:names:tc:opendocument:xmlns:text:1.0"
    xmlns:table="urn:oasis:names:tc:opendocument:xmlns:table:1.0"
    xmlns:fo="urn:oasis:names:tc:opendocument:xmlns:xsl-fo-compatible:1.0"
    xmlns:svg="urn:oasis:names:tc:opendocument:xmlns:svg-compatible:1.0"
    office:version="1.2">
  <office:font-face-decls>
    <style:font-face style:name="Comic Sans MS" svg:font-family="'Comic Sans MS'"/>
    <style:font-face style:name="Arial" svg:font-family="Arial"/>
    <style:font-face style:name="Courier New" svg:font-family="'Courier New'"/>
    <style:font-face style:name="Calibri" svg:font-family="Calibri"/>
    <style:font-face style:name="Verdana" svg:font-family="Verdana"/>
    <style:font-face style:name="Tahoma" svg:font-family="Tahoma"/>
    <style:font-face style:name="Georgia" svg:font-family="Georgia"/>
    <style:font-face style:name="Times New Roman" svg:font-family="'Times New Roman'"/>
  </office:font-face-decls>

  <office:automatic-styles>
    <!-- P1: Comic Sans MS, 20pt, Right align, 200% line spacing -->
    <style:style style:name="P_TitleMessy" style:family="paragraph">
      <style:paragraph-properties fo:text-align="end" fo:line-height="200%" fo:margin-bottom="0.3cm"/>
      <style:text-properties style:font-name="Comic Sans MS" fo:font-size="20pt" fo:font-weight="bold"/>
    </style:style>

    <!-- P2: Arial, 10pt, Left align, 100% single spacing -->
    <style:style style:name="P_ArialSmall" style:family="paragraph">
      <style:paragraph-properties fo:text-align="start" fo:line-height="100%" fo:margin-bottom="0.2cm"/>
      <style:text-properties style:font-name="Arial" fo:font-size="10pt"/>
    </style:style>

    <!-- P3: Courier New, 16pt, Center align, 220% spacing -->
    <style:style style:name="P_CourierHuge" style:family="paragraph">
      <style:paragraph-properties fo:text-align="center" fo:line-height="220%" fo:margin-bottom="0.2cm"/>
      <style:text-properties style:font-name="Courier New" fo:font-size="16pt"/>
    </style:style>

    <!-- P4: Tahoma, 11pt, Right align, 100% spacing -->
    <style:style style:name="P_TahomaRight" style:family="paragraph">
      <style:paragraph-properties fo:text-align="end" fo:line-height="100%" fo:margin-bottom="0.2cm"/>
      <style:text-properties style:font-name="Tahoma" fo:font-size="11pt"/>
    </style:style>

    <!-- P5: Georgia, 17pt, Left align, 180% spacing -->
    <style:style style:name="P_GeorgiaBig" style:family="paragraph">
      <style:paragraph-properties fo:text-align="start" fo:line-height="180%" fo:margin-bottom="0.2cm"/>
      <style:text-properties style:font-name="Georgia" fo:font-size="17pt"/>
    </style:style>

    <!-- Table cell messy paragraph styles -->
    <style:style style:name="P_Cell1" style:family="paragraph">
      <style:paragraph-properties fo:text-align="end" fo:line-height="100%"/>
      <style:text-properties style:font-name="Calibri" fo:font-size="9pt"/>
    </style:style>
    <style:style style:name="P_Cell2" style:family="paragraph">
      <style:paragraph-properties fo:text-align="center" fo:line-height="180%"/>
      <style:text-properties style:font-name="Verdana" fo:font-size="15pt"/>
    </style:style>

    <!-- Inline spans with mismatched fonts & sizes -->
    <style:style style:name="T_CalibriTiny" style:family="text">
      <style:text-properties style:font-name="Calibri" fo:font-size="9pt"/>
    </style:style>
    <style:style style:name="T_VerdanaLarge" style:family="text">
      <style:text-properties style:font-name="Verdana" fo:font-size="18pt"/>
    </style:style>

    <style:style style:name="DemoTable" style:family="table">
      <style:table-properties style:width="16cm" table:align="margins"/>
    </style:style>
    <style:style style:name="DemoTable.A" style:family="table-column">
      <style:table-column-properties style:column-width="8cm"/>
    </style:style>
    <style:style style:name="DemoTable.Cell" style:family="table-cell">
      <style:table-cell-properties fo:padding="0.15cm" fo:border="0.5pt solid #666666"/>
    </style:style>
  </office:automatic-styles>

  <office:body>
    <office:text>
      <text:p text:style-name="P_TitleMessy">BÁO CÁO TỔNG KẾT THỰC HÀNH PHÁT TRIỂN PHẦN MỀM MÃ NGUỒN MỞ</text:p>

      <text:p text:style-name="P_ArialSmall">Đoạn 1 (Font Arial, cỡ 10pt, căn trái, giãn dòng 100%): Trong quá trình tổng hợp báo cáo từ nhiều thành viên trong nhóm, tài liệu thường xuyên gặp tình trạng mỗi đoạn dùng một kiểu font chữ, cỡ chữ, căn lề và giãn dòng khác nhau hoàn toàn. Việc chỉnh sửa thủ công từng thuộc tính trong LibreOffice Writer tốn nhiều thời gian và dễ bỏ sót.</text:p>

      <text:p text:style-name="P_CourierHuge">Đoạn 2 (Font Courier New 16pt, căn giữa, giãn dòng 220%): Đoạn văn này còn cố tình chèn thêm <text:span text:style-name="T_CalibriTiny">cụm từ dùng font Calibri 9pt siêu nhỏ</text:span> xen lẫn với <text:span text:style-name="T_VerdanaLarge">cụm từ dùng font Verdana 18pt phóng đại</text:span> để kiểm chứng rằng nút 1-Click Format xử lý triệt để cả định dạng trực tiếp ở mức ký tự (character runs).</text:p>

      <text:p text:style-name="P_TahomaRight">Đoạn 3 (Font Tahoma, cỡ 11pt, căn phải, giãn dòng 100%): Sau khi bấm nút "Chuẩn hóa định dạng báo cáo" trên thanh công cụ Standard, toàn bộ văn bản này phải đồng loạt chuyển sang font chữ, cỡ chữ, kiểu căn lề và độ giãn dòng được khai báo trong file config.json (mặc định: Times New Roman, 13pt, Căn đều 2 bên, giãn dòng 130%).</text:p>

      <table:table table:name="BangThongSo" table:style-name="DemoTable">
        <table:table-column table:style-name="DemoTable.A" table:number-columns-repeated="2"/>
        <table:table-row>
          <table:table-cell table:style-name="DemoTable.Cell" office:value-type="string">
            <text:p text:style-name="P_Cell1">Hạng mục kiểm thử (Bảng 1 - Calibri 9pt)</text:p>
          </table:table-cell>
          <table:table-cell table:style-name="DemoTable.Cell" office:value-type="string">
            <text:p text:style-name="P_Cell2">Kết quả mong đợi (Verdana 15pt)</text:p>
          </table:table-cell>
        </table:table-row>
        <table:table-row>
          <table:table-cell table:style-name="DemoTable.Cell" office:value-type="string">
            <text:p text:style-name="P_Cell1">Định dạng đồng nhất cả nội dung ô bảng</text:p>
          </table:table-cell>
          <table:table-cell table:style-name="DemoTable.Cell" office:value-type="string">
            <text:p text:style-name="P_Cell2">Chuẩn hóa đồng loạt viền, màu tiêu đề và chữ</text:p>
          </table:table-cell>
        </table:table-row>
        <table:table-row>
          <table:table-cell table:style-name="DemoTable.Cell" office:value-type="string">
            <text:p text:style-name="P_Cell1">Tô sọc hàng xen kẽ (khi chọn preset Hiện đại)</text:p>
          </table:table-cell>
          <table:table-cell table:style-name="DemoTable.Cell" office:value-type="string">
            <text:p text:style-name="P_Cell2">Áp dụng tức thì từ Sidebar Deck</text:p>
          </table:table-cell>
        </table:table-row>
      </table:table>

      <text:p text:style-name="P_GeorgiaBig">Đoạn 4 - Kết luận &amp; Bảng tổng hợp thứ 2 (Font Georgia, cỡ 17pt, căn trái, giãn dòng 180%): Bảng thứ hai bên dưới dùng để minh họa tính năng định dạng hàng loạt cho TẤT CẢ các bảng trong tài liệu cùng một lúc từ Sidebar Panel mới ở phiên bản v1.1.0.</text:p>

      <table:table table:name="BangKetQua" table:style-name="DemoTable">
        <table:table-column table:style-name="DemoTable.A" table:number-columns-repeated="2"/>
        <table:table-row>
          <table:table-cell table:style-name="DemoTable.Cell" office:value-type="string">
            <text:p text:style-name="P_Cell2">Phiên bản (Bảng 2)</text:p>
          </table:table-cell>
          <table:table-cell table:style-name="DemoTable.Cell" office:value-type="string">
            <text:p text:style-name="P_Cell1">Tính năng nổi bật</text:p>
          </table:table-cell>
        </table:table-row>
        <table:table-row>
          <table:table-cell table:style-name="DemoTable.Cell" office:value-type="string">
            <text:p text:style-name="P_Cell1">v1.0.0</text:p>
          </table:table-cell>
          <table:table-cell table:style-name="DemoTable.Cell" office:value-type="string">
            <text:p text:style-name="P_Cell2">Nút 1-Click Standard Toolbar + config.json</text:p>
          </table:table-cell>
        </table:table-row>
        <table:table-row>
          <table:table-cell table:style-name="DemoTable.Cell" office:value-type="string">
            <text:p text:style-name="P_Cell1">v1.1.0</text:p>
          </table:table-cell>
          <table:table-cell table:style-name="DemoTable.Cell" office:value-type="string">
            <text:p text:style-name="P_Cell2">Sidebar cấu hình trực quan + Định dạng hàng loạt bảng</text:p>
          </table:table-cell>
        </table:table-row>
      </table:table>
    </office:text>
  </office:body>
</office:document-content>
"""


def build_demo_odt(output_path=OUTPUT_ODT):
    with zipfile.ZipFile(output_path, "w") as zf:
        # Per ODF specification, `mimetype` MUST be the first entry and stored uncompressed
        zf.writestr("mimetype", MIMETYPE, compress_type=zipfile.ZIP_STORED)
        zf.writestr("META-INF/manifest.xml", MANIFEST_XML, compress_type=zipfile.ZIP_DEFLATED)
        zf.writestr("meta.xml", META_XML, compress_type=zipfile.ZIP_DEFLATED)
        zf.writestr("styles.xml", STYLES_XML, compress_type=zipfile.ZIP_DEFLATED)
        zf.writestr("content.xml", CONTENT_XML, compress_type=zipfile.ZIP_DEFLATED)
    print(f"[demo] Created {output_path} ({os.path.getsize(output_path)} bytes)")


if __name__ == "__main__":
    build_demo_odt()
