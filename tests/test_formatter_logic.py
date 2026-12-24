#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# This Source Code Form is subject to the terms of the Mozilla Public
# License, v. 2.0. If a copy of the MPL was not distributed with this
# file, You can obtain one at https://mozilla.org/MPL/2.0/.
"""Unit tests for LibreOffice Report Formatter v1.1.0 (config, text, & batch tables)."""

import json
import os
import sys
import tempfile
import unittest
from unittest.mock import MagicMock, patch

ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT_DIR, "extension"))

import chuan_hoa_bao_cao as formatter  # noqa: E402


class FakeEnumeration:
    def __init__(self, items):
        self._items = list(items)
        self._idx = 0

    def hasMoreElements(self):
        return self._idx < len(self._items)

    def nextElement(self):
        item = self._items[self._idx]
        self._idx += 1
        return item


class FakePropertyHolder:
    def __init__(self, services=None, portions=None):
        self.props = {}
        self._services = set(services or [])
        self._portions = list(portions or [])

    def supportsService(self, name):
        return name in self._services

    def setPropertyValue(self, name, value):
        self.props[name] = value

    def createEnumeration(self):
        return FakeEnumeration(self._portions)


class FakeCursor(FakePropertyHolder):
    def __init__(self):
        super().__init__()
        self.started = False
        self.ended = False

    def gotoStart(self, expand):
        self.started = not expand

    def gotoEnd(self, expand):
        self.ended = bool(expand)


class FakeText:
    def __init__(self, elements):
        self.cursor = FakeCursor()
        self._elements = elements

    def createTextCursor(self):
        return self.cursor

    def createEnumeration(self):
        return FakeEnumeration(self._elements)


class FakeCell(FakePropertyHolder):
    def __init__(self):
        super().__init__()
        self.portion = FakePropertyHolder()
        self.para = FakePropertyHolder(
            services={"com.sun.star.text.Paragraph"},
            portions=[self.portion],
        )
        self._text = FakeText([self.para])

    def getText(self):
        return self._text


class FakeTable(FakePropertyHolder):
    def __init__(self, cell_names):
        super().__init__(services={"com.sun.star.text.TextTable"})
        self.cells = {name: FakeCell() for name in cell_names}

    def getCellNames(self):
        return tuple(self.cells.keys())

    def getCellByName(self, name):
        return self.cells[name]


class TestConfigLoading(unittest.TestCase):
    def test_load_default_repo_config(self):
        repo_cfg = os.path.join(ROOT_DIR, "config.json")
        cfg, src = formatter.load_config(config_path=repo_cfg)
        self.assertEqual(src, repo_cfg)
        self.assertEqual(cfg["font_name"], "Times New Roman")
        self.assertEqual(cfg["font_size"], 13.0)
        self.assertEqual(cfg["alignment"], "justify")
        self.assertEqual(cfg["line_spacing_percent"], 130)
        self.assertTrue(cfg["table_format_enabled"])
        self.assertEqual(cfg["table_style"], "academic_blue")
        self.assertEqual(cfg["table_font_size"], 12.0)

    def test_backward_compatibility_with_v1_0_config(self):
        v1_raw = {
            "font_name": "Arial",
            "font_size": 12,
            "alignment": "left",
            "line_spacing_percent": 150,
        }
        cfg = formatter.validate_and_normalize_config(v1_raw)
        self.assertEqual(cfg["font_name"], "Arial")
        self.assertEqual(cfg["font_size"], 12.0)
        self.assertEqual(cfg["alignment"], "left")
        self.assertEqual(cfg["line_spacing_percent"], 150)
        # v1.1 fields safely populated from defaults
        self.assertEqual(cfg["table_style"], "academic_blue")
        self.assertTrue(cfg["table_format_enabled"])

    def test_fallback_when_file_missing(self):
        cfg, src = formatter.load_config(config_path="/nonexistent/path/config.json")
        self.assertIsNone(src)
        self.assertEqual(cfg, formatter.DEFAULT_CONFIG)

    def test_fallback_when_json_corrupted(self):
        with tempfile.TemporaryDirectory() as tmp:
            bad_path = os.path.join(tmp, "config.json")
            with open(bad_path, "w", encoding="utf-8") as fp:
                fp.write("{ broken json !!!")
            cfg, src = formatter.load_config(config_path=bad_path)
            self.assertIsNone(src)
            self.assertEqual(cfg, formatter.DEFAULT_CONFIG)

    def test_partial_invalid_fields_fallback_safely(self):
        normalized = formatter.validate_and_normalize_config(
            {
                "font_name": "   ",
                "font_size": -5,
                "alignment": "diagonal",
                "line_spacing_percent": 9999,
                "first_line_indent_cm": -2.0,
                "para_bottom_margin_pt": 999,
                "table_style": "unknown_preset",
                "table_font_size": 2,
            }
        )
        self.assertEqual(normalized, formatter.DEFAULT_CONFIG)

    def test_save_and_reload_active_config(self):
        with tempfile.TemporaryDirectory() as tmp:
            target = os.path.join(tmp, "config.json")
            custom = {
                "font_name": "Calibri",
                "font_size": 12,
                "alignment": "left",
                "line_spacing_percent": 140,
                "first_line_indent_cm": 1.27,
                "para_bottom_margin_pt": 8.0,
                "table_format_enabled": True,
                "table_style": "modern_striped",
                "table_font_size": 11,
                "table_header_bold": True,
            }
            saved, path = formatter.save_active_config(custom, config_path=target)
            self.assertEqual(path, target)
            loaded, src = formatter.load_config(config_path=target)
            self.assertEqual(src, target)
            self.assertEqual(loaded, saved)
            self.assertEqual(loaded["table_style"], "modern_striped")
            self.assertEqual(loaded["first_line_indent_cm"], 1.27)


class TestDocumentAndBatchTableFormatting(unittest.TestCase):
    def test_format_paragraphs_and_multiple_tables(self):
        portion = FakePropertyHolder()
        para = FakePropertyHolder(
            services={"com.sun.star.text.Paragraph"},
            portions=[portion],
        )
        table1 = FakeTable(["A1", "B1", "A2", "B2", "A3", "B3"])
        table2 = FakeTable(["A1", "B1", "A2", "B2"])
        fake_text = FakeText([para, table1, table2])

        doc = MagicMock()
        doc.supportsService.side_effect = lambda s: s == "com.sun.star.text.TextDocument"
        doc.getText.return_value = fake_text
        undo_mgr = MagicMock()
        doc.getUndoManager.return_value = undo_mgr

        cfg = dict(formatter.DEFAULT_CONFIG)
        cfg["first_line_indent_cm"] = 1.0
        cfg["para_bottom_margin_pt"] = 6.0
        cfg["table_style"] = "modern_striped"
        cfg["table_font_size"] = 11.0

        with patch.object(formatter, "_make_para_adjust", side_effect=lambda a: f"ADJ_{a.upper()}"), \
             patch.object(formatter, "_make_line_spacing", return_value="PROP_130"), \
             patch.object(formatter, "_make_table_border2", return_value="BORDER_SOLID"):
            result = formatter.format_writer_document(doc, config=cfg)

        self.assertEqual(result["_stats"]["paragraphs"], 1)
        self.assertEqual(result["_stats"]["tables"], 2)
        self.assertEqual(para.props["ParaFirstLineIndent"], 1000)
        self.assertEqual(para.props["ParaBottomMargin"], round(6.0 * 35.2778))
        self.assertEqual(portion.props["CharFontName"], "Times New Roman")
        self.assertEqual(portion.props["CharHeight"], 13.0)

        # Verify BOTH tables got borders, header bold+blue bg, striped odd row, 11pt font
        for tbl in (table1, table2):
            self.assertEqual(tbl.props["TableBorder2"], "BORDER_SOLID")
            self.assertEqual(tbl.cells["A1"].props["BackColor"], 0xBFDBFE)
            self.assertEqual(tbl.cells["A1"].portion.props["CharWeight"], formatter.FONT_WEIGHT_BOLD)
            self.assertEqual(tbl.cells["A1"].portion.props["CharHeight"], 11.0)
            self.assertEqual(tbl.cells["A1"].para.props["ParaAdjust"], "ADJ_CENTER")
            self.assertEqual(tbl.cells["A2"].props["BackColor"], 0xFFFFFF)
            self.assertEqual(tbl.cells["A2"].portion.props["CharWeight"], formatter.FONT_WEIGHT_NORMAL)
        self.assertEqual(table1.cells["A3"].props["BackColor"], 0xF8FAFC)

        doc.lockControllers.assert_called_once()
        doc.unlockControllers.assert_called_once()
        undo_mgr.enterUndoContext.assert_called_once()
        undo_mgr.leaveUndoContext.assert_called_once()

    def test_table_formatting_skipped_when_disabled(self):
        table1 = FakeTable(["A1", "A2"])
        fake_text = FakeText([table1])
        doc = MagicMock()
        doc.supportsService.side_effect = lambda s: s == "com.sun.star.text.TextDocument"
        doc.getText.return_value = fake_text
        doc.getUndoManager.return_value = MagicMock()

        cfg = dict(formatter.DEFAULT_CONFIG)
        cfg["table_format_enabled"] = False
        with patch.object(formatter, "_make_para_adjust", return_value="ADJ_BLOCK"), \
             patch.object(formatter, "_make_line_spacing", return_value="PROP_130"):
            result = formatter.format_writer_document(doc, config=cfg)

        self.assertEqual(result["_stats"]["tables"], 0)
        self.assertNotIn("TableBorder2", table1.props)


if __name__ == "__main__":
    unittest.main(verbosity=2)
