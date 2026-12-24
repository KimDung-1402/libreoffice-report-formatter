#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# This Source Code Form is subject to the terms of the Mozilla Public
# License, v. 2.0. If a copy of the MPL was not distributed with this
# file, You can obtain one at https://mozilla.org/MPL/2.0/.
"""
Quick configuration utility for LibreOffice Writer Report Formatter (v1.1.0).

Allows viewing, modifying, resetting `config.json`, and linking it into
LibreOffice's user profile so changes sync both ways with the Sidebar panel
and the 1-Click Standard toolbar button.
"""

import argparse
import json
import os
import sys

ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT_DIR, "extension"))

from chuan_hoa_bao_cao import (  # noqa: E402
    ALIGNMENT_TO_UNO_ENUM,
    DEFAULT_CONFIG,
    TABLE_STYLE_PRESETS,
    _get_libreoffice_user_dir,
    load_config,
    save_active_config,
)

REPO_CONFIG_PATH = os.path.join(ROOT_DIR, "config.json")


def get_profile_rf_dir():
    user_dir = _get_libreoffice_user_dir()
    if not user_dir:
        return ""
    return os.path.join(user_dir, "report_formatter")


def link_profile_to_repo_config():
    """Write `config_path.txt` in LibreOffice user profile pointing to repo config.json."""
    rf_dir = get_profile_rf_dir()
    if not rf_dir:
        raise RuntimeError("Không xác định được thư mục User Profile của LibreOffice.")
    os.makedirs(rf_dir, exist_ok=True)

    stale_copy = os.path.join(rf_dir, "config.json")
    if os.path.isfile(stale_copy):
        os.remove(stale_copy)

    pointer_file = os.path.join(rf_dir, "config_path.txt")
    with open(pointer_file, "w", encoding="utf-8") as fp:
        fp.write(REPO_CONFIG_PATH + "\n")
    return pointer_file


def main():
    parser = argparse.ArgumentParser(
        description="Tùy chỉnh nhanh file config.json cho Report Formatter (v1.1.0)."
    )
    parser.add_argument("--font", help='Tên font chữ (vd: "Times New Roman", "Arial")')
    parser.add_argument("--size", type=float, help="Cỡ chữ tính theo pt (4..200, vd: 13)")
    parser.add_argument(
        "--align",
        choices=["left", "right", "center", "justify"],
        help="Kiểu căn lề (left, right, center, justify)",
    )
    parser.add_argument(
        "--spacing",
        type=int,
        help="Độ giãn dòng Proportional tính theo %% (50..500, vd: 130 cho 1.3)",
    )
    parser.add_argument("--indent", type=float, help="Thụt đầu dòng đầu đoạn theo cm (0..5)")
    parser.add_argument(
        "--bottom-margin",
        type=float,
        help="Khoảng cách sau mỗi đoạn theo pt (0..72)",
    )
    parser.add_argument(
        "--table-style",
        choices=sorted(TABLE_STYLE_PRESETS.keys()),
        help="Kiểu định dạng hàng loạt cho tất cả các bảng",
    )
    parser.add_argument("--table-size", type=float, help="Cỡ chữ trong bảng theo pt (6..72)")
    parser.add_argument(
        "--no-table-format",
        action="store_true",
        help="Tắt định dạng bảng hàng loạt",
    )
    parser.add_argument(
        "--enable-table-format",
        action="store_true",
        help="Bật định dạng bảng hàng loạt",
    )
    parser.add_argument(
        "--reset",
        action="store_true",
        help="Khôi phục cấu hình mặc định (v1.1.0)",
    )
    parser.add_argument(
        "--link-profile",
        action="store_true",
        help="Liên kết LibreOffice user profile trỏ trực tiếp tới config.json trong repo",
    )
    parser.add_argument("--show", action="store_true", help="Hiển thị cấu hình đang hiệu lực")
    args = parser.parse_args()

    if args.link_profile:
        pointer = link_profile_to_repo_config()
        print(f"[linked] {pointer} -> {REPO_CONFIG_PATH}")

    if args.reset:
        cfg, path = save_active_config(DEFAULT_CONFIG, config_path=REPO_CONFIG_PATH)
        print(f"[reset] Đã khôi phục cấu hình mặc định tại {path}:")
        print(json.dumps(cfg, indent=2, ensure_ascii=False))
        return

    updated = False
    current, _ = load_config(config_path=REPO_CONFIG_PATH)

    if args.font is not None:
        current["font_name"] = args.font
        updated = True
    if args.size is not None:
        current["font_size"] = args.size
        updated = True
    if args.align is not None:
        if args.align.lower() not in ALIGNMENT_TO_UNO_ENUM:
            parser.error(f"Kiểu căn lề không hợp lệ: {args.align}")
        current["alignment"] = args.align.lower()
        updated = True
    if args.spacing is not None:
        current["line_spacing_percent"] = args.spacing
        updated = True
    if args.indent is not None:
        current["first_line_indent_cm"] = args.indent
        updated = True
    if args.bottom_margin is not None:
        current["para_bottom_margin_pt"] = args.bottom_margin
        updated = True
    if args.table_style is not None:
        current["table_style"] = args.table_style
        updated = True
    if args.table_size is not None:
        current["table_font_size"] = args.table_size
        updated = True
    if args.no_table_format:
        current["table_format_enabled"] = False
        updated = True
    if args.enable_table_format:
        current["table_format_enabled"] = True
        updated = True

    if updated:
        cfg, path = save_active_config(current, config_path=REPO_CONFIG_PATH)
        print(f"[saved] Đã cập nhật {path}:")
        print(json.dumps(cfg, indent=2, ensure_ascii=False))
        print("-> Bạn có thể bấm nút 'Chuẩn hóa định dạng báo cáo' hoặc Sidebar ngay.")
        return

    effective, source = load_config()
    print(f"Nguồn cấu hình đang hiệu lực: {source or '(mặc định tích hợp)'}")
    print(json.dumps(effective, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
