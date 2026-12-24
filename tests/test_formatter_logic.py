#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# This Source Code Form is subject to the terms of the Mozilla Public
# License, v. 2.0. If a copy of the MPL was not distributed with this
# file, You can obtain one at https://mozilla.org/MPL/2.0/.
"""Unit tests for LibreOffice Report Formatter configuration and formatting logic."""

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


class TestConfigLoading(unittest.TestCase):
    def test_load_default_repo_config(self):
        repo_cfg = os.path.join(ROOT_DIR, "config.json")
        cfg, src = formatter.load_config(config_path=repo_cfg)
        self.assertEqual(src, repo_cfg)
        self.assertEqual(cfg["font_name"], "Times New Roman")
        self.assertEqual(cfg["font_size"], 13.0)
        self.assertEqual(cfg["alignment"], "justify")
        self.assertEqual(cfg["line_spacing_percent"], 130)

    def test_load_custom_config(self):
        with tempfile.TemporaryDirectory() as tmp:
            cfg_path = os.path.join(tmp, "config.json")
            with open(cfg_path, "w", encoding="utf-8") as fp:
                json.dump(
                    {
                        "font_name": "Arial",
                        "font_size": 12,
                        "alignment": "left",
                        "line_spacing_percent": 150,
                    },
                    fp,
                )
            cfg, src = formatter.load_config(config_path=cfg_path)
            self.assertEqual(src, cfg_path)
            self.assertEqual(cfg["font_name"], "Arial")
            self.assertEqual(cfg["font_size"], 12.0)
            self.assertEqual(cfg["alignment"], "left")
            self.assertEqual(cfg["line_spacing_percent"], 150)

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
            }
        )
        self.assertEqual(normalized, formatter.DEFAULT_CONFIG)

    def test_legacy_float_line_spacing_supported(self):
        normalized = formatter.validate_and_normalize_config(
            {"font_name": "Calibri", "font_size": 11, "alignment": "center", "line_spacing": 1.5}
        )
        self.assertEqual(normalized["font_name"], "Calibri")
        self.assertEqual(normalized["font_size"], 11.0)
        self.assertEqual(normalized["alignment"], "center")
        self.assertEqual(normalized["line_spacing_percent"], 150)


class TestDocumentFormatting(unittest.TestCase):
    def test_format_writer_document_applies_all_four_properties(self):
        portion = FakePropertyHolder()
        para = FakePropertyHolder(
            services={"com.sun.star.text.Paragraph"},
            portions=[portion],
        )
        fake_text = FakeText([para])

        doc = MagicMock()
        doc.supportsService.side_effect = lambda s: s == "com.sun.star.text.TextDocument"
        doc.getText.return_value = fake_text
        undo_mgr = MagicMock()
        doc.getUndoManager.return_value = undo_mgr

        with patch.object(formatter, "_make_para_adjust", return_value="MOCK_BLOCK"), \
             patch.object(formatter, "_make_line_spacing", return_value="MOCK_PROP_130"):
            applied = formatter.format_writer_document(doc, config=formatter.DEFAULT_CONFIG)

        self.assertEqual(applied, formatter.DEFAULT_CONFIG)
        self.assertTrue(fake_text.cursor.started)
        self.assertTrue(fake_text.cursor.ended)
        self.assertEqual(fake_text.cursor.props["CharFontName"], "Times New Roman")
        self.assertEqual(fake_text.cursor.props["CharHeight"], 13.0)
        self.assertEqual(fake_text.cursor.props["ParaAdjust"], "MOCK_BLOCK")
        self.assertEqual(fake_text.cursor.props["ParaLineSpacing"], "MOCK_PROP_130")
        self.assertEqual(para.props["ParaAdjust"], "MOCK_BLOCK")
        self.assertEqual(para.props["ParaLineSpacing"], "MOCK_PROP_130")
        self.assertEqual(portion.props["CharFontName"], "Times New Roman")
        self.assertEqual(portion.props["CharHeight"], 13.0)
        doc.lockControllers.assert_called_once()
        doc.unlockControllers.assert_called_once()
        undo_mgr.enterUndoContext.assert_called_once()
        undo_mgr.leaveUndoContext.assert_called_once()


if __name__ == "__main__":
    unittest.main(verbosity=2)
