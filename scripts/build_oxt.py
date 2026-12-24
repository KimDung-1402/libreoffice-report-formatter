#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# This Source Code Form is subject to the terms of the Mozilla Public
# License, v. 2.0. If a copy of the MPL was not distributed with this
# file, You can obtain one at https://mozilla.org/MPL/2.0/.
"""
Build script for packaging the LibreOffice Writer Extension `ReportFormatter.oxt`.

Actions performed:
  1. Generates 16x16 and 26x26 PNG toolbar icons (no third-party dependencies).
  2. Copies root `config.json` into `extension/config.json` as bundled default.
  3. Validates all XML manifests/descriptors in `extension/`.
  4. Packages everything cleanly into `ReportFormatter.oxt` at the project root.
"""

import os
import shutil
import struct
import xml.etree.ElementTree as ET
import zipfile
import zlib

ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EXT_DIR = os.path.join(ROOT_DIR, "extension")
ICONS_DIR = os.path.join(EXT_DIR, "icons")
OUTPUT_OXT = os.path.join(ROOT_DIR, "ReportFormatter.oxt")


def _png_chunk(chunk_type, data):
    chunk = chunk_type + data
    return (
        struct.pack(">I", len(data))
        + chunk
        + struct.pack(">I", zlib.crc32(chunk) & 0xFFFFFFFF)
    )


def _write_rgba_png(path, width, height, pixels):
    """Write an RGBA PNG from a 2D list [y][x] = (r, g, b, a)."""
    raw_rows = []
    for y in range(height):
        row = bytearray([0])  # filter type 0 (None)
        for x in range(width):
            row.extend(pixels[y][x])
        raw_rows.append(bytes(row))
    raw_data = b"".join(raw_rows)

    signature = b"\x89PNG\r\n\x1a\n"
    ihdr = struct.pack(">IIBBBBB", width, height, 8, 6, 0, 0, 0)
    idat = zlib.compress(raw_data, level=9)
    png_bytes = (
        signature
        + _png_chunk(b"IHDR", ihdr)
        + _png_chunk(b"IDAT", idat)
        + _png_chunk(b"IEND", b"")
    )
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "wb") as fp:
        fp.write(png_bytes)


def _render_icon(size):
    """Render a crisp document + report-check icon at `size x size`."""
    transparent = (0, 0, 0, 0)
    border = (30, 64, 175, 255)      # Deep royal blue
    paper = (255, 255, 255, 255)     # Clean white page
    header = (37, 99, 235, 255)      # Accent blue header line
    line_col = (100, 116, 139, 255)  # Slate gray text lines
    badge = (16, 185, 129, 255)      # Emerald green badge
    badge_dark = (5, 150, 105, 255)
    check = (255, 255, 255, 255)     # White checkmark

    grid = [[transparent for _ in range(size)] for _ in range(size)]

    # Page bounds
    p_left = max(1, round(size * 0.12))
    p_right = size - max(2, round(size * 0.22))
    p_top = max(1, round(size * 0.08))
    p_bottom = size - max(2, round(size * 0.12))

    # Draw page fill & border
    for y in range(p_top, p_bottom + 1):
        for x in range(p_left, p_right + 1):
            if x in (p_left, p_right) or y in (p_top, p_bottom):
                grid[y][x] = border
            else:
                grid[y][x] = paper

    # Draw justified text lines inside page
    line_x1 = p_left + max(2, round(size * 0.12))
    line_x2 = p_right - max(2, round(size * 0.12))
    step = max(2, round(size * 0.15))
    first_y = p_top + max(2, round(size * 0.16))
    for idx in range(4):
        ly = first_y + idx * step
        if ly >= p_bottom - 1:
            break
        col = header if idx == 0 else line_col
        for x in range(line_x1, line_x2 + 1):
            grid[ly][x] = col

    # Draw emerald circle badge at bottom-right
    cx = size - round(size * 0.28)
    cy = size - round(size * 0.28)
    r = max(3, round(size * 0.24))
    for y in range(size):
        for x in range(size):
            dist_sq = (x - cx) ** 2 + (y - cy) ** 2
            if dist_sq <= (r - 0.6) ** 2:
                grid[y][x] = badge
            elif dist_sq <= (r + 0.4) ** 2:
                grid[y][x] = badge_dark

    # Draw crisp white checkmark inside badge
    if size <= 16:
        pts = [(cx - 2, cy), (cx - 1, cy + 1), (cx, cy), (cx + 1, cy - 1), (cx + 2, cy - 2)]
    else:
        pts = [
            (cx - 3, cy), (cx - 2, cy + 1), (cx - 1, cy + 2),
            (cx, cy + 1), (cx + 1, cy), (cx + 2, cy - 1), (cx + 3, cy - 2),
            (cx - 3, cy + 1), (cx - 2, cy + 2), (cx - 1, cy + 3),
            (cx, cy + 2), (cx + 1, cy + 1), (cx + 2, cy), (cx + 3, cy - 1),
        ]
    for x, y in pts:
        if 0 <= x < size and 0 <= y < size:
            grid[y][x] = check

    return grid


def generate_icons():
    os.makedirs(ICONS_DIR, exist_ok=True)
    for size in (16, 26):
        out_path = os.path.join(ICONS_DIR, f"format_report_{size}.png")
        _write_rgba_png(out_path, size, size, _render_icon(size))
        print(f"[icon] Generated {os.path.relpath(out_path, ROOT_DIR)}")


def validate_xml_files():
    xml_exts = (".xml", ".xcu", ".xdl")
    for dirpath, _, filenames in os.walk(EXT_DIR):
        for fname in sorted(filenames):
            if fname.lower().endswith(xml_exts):
                full_path = os.path.join(dirpath, fname)
                ET.parse(full_path)
                print(f"[xml ] Validated {os.path.relpath(full_path, ROOT_DIR)}")


def sync_default_config():
    src = os.path.join(ROOT_DIR, "config.json")
    dst = os.path.join(EXT_DIR, "config.json")
    if os.path.isfile(src):
        shutil.copy2(src, dst)
        print(f"[cfg ] Synced {os.path.relpath(dst, ROOT_DIR)}")


def package_oxt():
    if os.path.exists(OUTPUT_OXT):
        os.remove(OUTPUT_OXT)

    with zipfile.ZipFile(OUTPUT_OXT, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for dirpath, dirnames, filenames in os.walk(EXT_DIR):
            dirnames[:] = [d for d in sorted(dirnames) if d != "__pycache__"]
            for fname in sorted(filenames):
                if fname.endswith((".pyc", ".pyo")):
                    continue
                full_path = os.path.join(dirpath, fname)
                arcname = os.path.relpath(full_path, EXT_DIR).replace(os.sep, "/")
                zf.write(full_path, arcname)
                print(f"[pack] + {arcname}")

    size_kb = os.path.getsize(OUTPUT_OXT) / 1024.0
    print(f"\n[done] Built {os.path.relpath(OUTPUT_OXT, ROOT_DIR)} ({size_kb:.1f} KB)")


def main():
    generate_icons()
    sync_default_config()
    validate_xml_files()
    package_oxt()


if __name__ == "__main__":
    main()
