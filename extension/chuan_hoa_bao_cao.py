# -*- coding: utf-8 -*-
# This Source Code Form is subject to the terms of the Mozilla Public
# License, v. 2.0. If a copy of the MPL was not distributed with this
# file, You can obtain one at https://mozilla.org/MPL/2.0/.
"""
LibreOffice Writer 1-Click Report Formatter Extension & Macro.

Standardizes all text in the active LibreOffice Writer document using
configurable formatting rules loaded from `config.json`, with automatic
fallback to standard report defaults:
  - Font: Times New Roman
  - Font size: 13pt
  - Alignment: Justify (ParagraphAdjust.BLOCK)
  - Line spacing: Proportional 130% (1.3x)

Works both as:
  1. A UNO ProtocolHandler extension (invoked from the Standard toolbar button
     via `org.libreoffice.reportformatter:FormatReport`).
  2. A standalone LibreOffice Python macro (`chuan_hoa_bao_cao`).
"""

import json
import os
import sys

try:
    import uno
    import unohelper
    from com.sun.star.frame import XDispatch, XDispatchProvider
    from com.sun.star.lang import XInitialization, XServiceInfo
    from com.sun.star.style.LineSpacingMode import PROP as LINE_SPACING_PROP
    HAS_UNO = True
except ImportError:  # Allows importing config/validation helpers in pure Python tests
    uno = None
    unohelper = None
    HAS_UNO = False


EXTENSION_ID = "org.libreoffice.reportformatter"
IMPL_NAME = "org.libreoffice.reportformatter.ReportFormatterHandler"
SERVICE_NAMES = ("com.sun.star.frame.ProtocolHandler",)
COMMAND_FORMAT_REPORT = "org.libreoffice.reportformatter:FormatReport"

DEFAULT_CONFIG = {
    "font_name": "Times New Roman",
    "font_size": 13.0,
    "alignment": "justify",
    "line_spacing_percent": 130,
}

ALIGNMENT_TO_UNO_ENUM = {
    "left": "LEFT",
    "right": "RIGHT",
    "justify": "BLOCK",
    "block": "BLOCK",
    "center": "CENTER",
    "centre": "CENTER",
}

ALIGNMENT_LABELS_VI = {
    "left": "Căn trái",
    "right": "Căn phải",
    "justify": "Căn đều 2 bên",
    "block": "Căn đều 2 bên",
    "center": "Căn giữa",
    "centre": "Căn giữa",
}


def validate_and_normalize_config(raw_data):
    """Validate raw config dict and safely fall back to DEFAULT_CONFIG per field."""
    config = dict(DEFAULT_CONFIG)
    if not isinstance(raw_data, dict):
        return config

    # 1. font_name
    font_name = raw_data.get("font_name")
    if isinstance(font_name, str) and font_name.strip():
        config["font_name"] = font_name.strip()

    # 2. font_size (points, 4..200)
    font_size = raw_data.get("font_size")
    if isinstance(font_size, (int, float)) and not isinstance(font_size, bool):
        if 4.0 <= float(font_size) <= 200.0:
            config["font_size"] = float(font_size)

    # 3. alignment
    alignment = raw_data.get("alignment")
    if isinstance(alignment, str):
        norm_align = alignment.strip().lower()
        if norm_align in ALIGNMENT_TO_UNO_ENUM:
            config["alignment"] = "justify" if norm_align == "block" else (
                "center" if norm_align == "centre" else norm_align
            )

    # 4. line_spacing_percent (50..500); also supports legacy float `line_spacing` (e.g. 1.3)
    spacing = raw_data.get("line_spacing_percent")
    if isinstance(spacing, (int, float)) and not isinstance(spacing, bool):
        spacing_int = int(round(float(spacing)))
        if 50 <= spacing_int <= 500:
            config["line_spacing_percent"] = spacing_int
    else:
        ratio = raw_data.get("line_spacing")
        if isinstance(ratio, (int, float)) and not isinstance(ratio, bool):
            spacing_int = int(round(float(ratio) * 100))
            if 50 <= spacing_int <= 500:
                config["line_spacing_percent"] = spacing_int

    return config


def _get_libreoffice_user_dir(ctx=None):
    """Resolve LibreOffice user profile directory via PathSubstitution or OS default."""
    if HAS_UNO and ctx is not None:
        try:
            smgr = ctx.getServiceManager()
            path_sub = smgr.createInstanceWithContext(
                "com.sun.star.util.PathSubstitution", ctx
            )
            user_url = path_sub.substituteVariables("$(user)", True)
            if user_url:
                return uno.fileUrlToSystemPath(user_url)
        except Exception:
            pass

    if sys.platform.startswith("win"):
        appdata = os.environ.get("APPDATA", "")
        if appdata:
            return os.path.join(appdata, "LibreOffice", "4", "user")
    elif sys.platform == "darwin":
        return os.path.expanduser("~/Library/Application Support/LibreOffice/4/user")
    else:
        return os.path.expanduser("~/.config/libreoffice/4/user")
    return ""


def discover_config_candidates(ctx=None, module_file=None):
    """Return ordered list of candidate paths for `config.json`."""
    candidates = []

    # 1. Explicit environment variable override
    env_path = os.environ.get("REPORT_FORMATTER_CONFIG", "").strip()
    if env_path:
        candidates.append(env_path)

    # 2. User profile directory (`$(user)/report_formatter/config.json`)
    user_dir = _get_libreoffice_user_dir(ctx)
    if user_dir:
        rf_dir = os.path.join(user_dir, "report_formatter")
        candidates.append(os.path.join(rf_dir, "config.json"))

        # 3. Optional pointer file (`$(user)/report_formatter/config_path.txt`)
        #    Allows linking directly to a developer/workspace `config.json`.
        pointer_file = os.path.join(rf_dir, "config_path.txt")
        if os.path.isfile(pointer_file):
            try:
                with open(pointer_file, "r", encoding="utf-8") as fp:
                    pointed = fp.read().strip()
                if pointed:
                    candidates.append(pointed)
            except OSError:
                pass

    # 4. Bundled `config.json` alongside this script
    base_file = module_file or __file__
    if base_file:
        candidates.append(
            os.path.join(os.path.dirname(os.path.abspath(base_file)), "config.json")
        )

    return candidates


def load_config(config_path=None, ctx=None, module_file=None):
    """
    Load formatting configuration from `config.json`.

    Returns `(config_dict, source_path_or_none)`.
    If no valid config file exists or JSON parsing fails, safely falls back
    to `DEFAULT_CONFIG`.
    """
    paths = [config_path] if config_path else discover_config_candidates(ctx, module_file)

    for path in paths:
        if not path or not os.path.isfile(path):
            continue
        try:
            with open(path, "r", encoding="utf-8") as fp:
                raw = json.load(fp)
            return validate_and_normalize_config(raw), path
        except (OSError, ValueError, TypeError):
            # Malformed JSON or unreadable file -> fall back safely
            return dict(DEFAULT_CONFIG), None

    return dict(DEFAULT_CONFIG), None


def _make_line_spacing(percent):
    """Build UNO `com.sun.star.style.LineSpacing` struct in PROPORTIONAL mode."""
    ls = uno.createUnoStruct("com.sun.star.style.LineSpacing")
    ls.Mode = LINE_SPACING_PROP
    ls.Height = int(percent)
    return ls


def _make_para_adjust(alignment):
    """Build UNO `com.sun.star.style.ParagraphAdjust` enum instance."""
    enum_name = ALIGNMENT_TO_UNO_ENUM.get(alignment.lower(), "BLOCK")
    return uno.Enum("com.sun.star.style.ParagraphAdjust", enum_name)


def _apply_format_to_text_object(text_obj, font_name, font_size, para_adjust, line_spacing):
    """Apply character and paragraph formatting across an XText container."""
    cursor = text_obj.createTextCursor()
    cursor.gotoStart(False)
    cursor.gotoEnd(True)

    # Apply to full text range (covers runs and direct character formatting)
    for prop_name, prop_val in (
        ("CharFontName", font_name),
        ("CharFontNameAsian", font_name),
        ("CharFontNameComplex", font_name),
        ("CharHeight", font_size),
        ("CharHeightAsian", font_size),
        ("CharHeightComplex", font_size),
        ("ParaAdjust", para_adjust),
        ("ParaLineSpacing", line_spacing),
    ):
        try:
            cursor.setPropertyValue(prop_name, prop_val)
        except Exception:
            pass

    # Also traverse paragraphs & embedded tables so table cells are formatted too
    try:
        enum = text_obj.createEnumeration()
        while enum.hasMoreElements():
            elem = enum.nextElement()
            if elem.supportsService("com.sun.star.text.Paragraph"):
                try:
                    elem.setPropertyValue("ParaAdjust", para_adjust)
                    elem.setPropertyValue("ParaLineSpacing", line_spacing)
                except Exception:
                    pass
                try:
                    portion_enum = elem.createEnumeration()
                    while portion_enum.hasMoreElements():
                        portion = portion_enum.nextElement()
                        for prop_name, prop_val in (
                            ("CharFontName", font_name),
                            ("CharFontNameAsian", font_name),
                            ("CharFontNameComplex", font_name),
                            ("CharHeight", font_size),
                            ("CharHeightAsian", font_size),
                            ("CharHeightComplex", font_size),
                        ):
                            try:
                                portion.setPropertyValue(prop_name, prop_val)
                            except Exception:
                                pass
                except Exception:
                    pass
            elif elem.supportsService("com.sun.star.text.TextTable"):
                for cell_name in elem.getCellNames():
                    try:
                        cell = elem.getCellByName(cell_name)
                        _apply_format_to_text_object(
                            cell.getText(),
                            font_name,
                            font_size,
                            para_adjust,
                            line_spacing,
                        )
                    except Exception:
                        pass
    except Exception:
        pass


def format_writer_document(doc, config=None, ctx=None):
    """Apply report formatting configuration to a LibreOffice Writer document."""
    if doc is None or not doc.supportsService("com.sun.star.text.TextDocument"):
        return None

    if config is None:
        config, _ = load_config(ctx=ctx)
    else:
        config = validate_and_normalize_config(config)

    font_name = config["font_name"]
    font_size = float(config["font_size"])
    para_adjust = _make_para_adjust(config["alignment"])
    line_spacing = _make_line_spacing(config["line_spacing_percent"])

    undo_mgr = None
    undo_entered = False
    try:
        undo_mgr = doc.getUndoManager()
        if undo_mgr is not None:
            undo_mgr.enterUndoContext("Chuẩn hóa định dạng báo cáo")
            undo_entered = True
    except Exception:
        pass

    doc.lockControllers()
    try:
        _apply_format_to_text_object(
            doc.getText(), font_name, font_size, para_adjust, line_spacing
        )
    finally:
        doc.unlockControllers()
        if undo_entered and undo_mgr is not None:
            try:
                undo_mgr.leaveUndoContext()
            except Exception:
                pass

    return config


def _notify_status(frame, config):
    """Display a brief non-blocking status bar message after formatting."""
    if frame is None or config is None:
        return
    try:
        indicator = frame.createStatusIndicator()
        align_vi = ALIGNMENT_LABELS_VI.get(config["alignment"], config["alignment"])
        size_str = (
            str(int(config["font_size"]))
            if float(config["font_size"]).is_integer()
            else f"{config['font_size']:.1f}"
        )
        msg = (
            f"Đã chuẩn hóa báo cáo: {config['font_name']}, "
            f"{size_str}pt, {align_vi}, giãn dòng {config['line_spacing_percent']}%"
        )
        indicator.start(msg, 100)
        indicator.setValue(100)
        indicator.end()
    except Exception:
        pass


def chuan_hoa_bao_cao(*_args):
    """Entry point when executed as a LibreOffice Python Macro."""
    if not HAS_UNO:
        raise RuntimeError("Hàm này yêu cầu môi trường LibreOffice UNO.")

    ctx = uno.getComponentContext()
    try:
        doc = XSCRIPTCONTEXT.getDocument()  # noqa: F821 (injected by LibreOffice)
    except NameError:
        smgr = ctx.getServiceManager()
        desktop = smgr.createInstanceWithContext("com.sun.star.frame.Desktop", ctx)
        doc = desktop.getCurrentComponent()

    config = format_writer_document(doc, ctx=ctx)
    if doc is not None and config is not None:
        try:
            frame = doc.getCurrentController().getFrame()
            _notify_status(frame, config)
        except Exception:
            pass
    return config


if HAS_UNO:

    class ReportFormatterHandler(
        unohelper.Base,
        XServiceInfo,
        XInitialization,
        XDispatchProvider,
        XDispatch,
    ):
        """UNO ProtocolHandler handling `org.libreoffice.reportformatter:*`."""

        def __init__(self, ctx):
            self.ctx = ctx
            self.frame = None

        # XInitialization
        def initialize(self, args):
            if args:
                self.frame = args[0]

        # XServiceInfo
        def getImplementationName(self):
            return IMPL_NAME

        def supportsService(self, service_name):
            return service_name in SERVICE_NAMES

        def getSupportedServiceNames(self):
            return SERVICE_NAMES

        # XDispatchProvider
        def queryDispatch(self, url, _target_frame_name, _search_flags):
            if url.Protocol == "org.libreoffice.reportformatter:":
                return self
            return None

        def queryDispatches(self, requests):
            return tuple(
                self.queryDispatch(
                    req.FeatureURL, req.FrameName, req.SearchFlags
                )
                for req in requests
            )

        # XDispatch
        def dispatch(self, url, _args):
            if url.Path == "FormatReport":
                doc = None
                if self.frame is not None:
                    controller = self.frame.getController()
                    if controller is not None:
                        doc = controller.getModel()
                if doc is None:
                    smgr = self.ctx.getServiceManager()
                    desktop = smgr.createInstanceWithContext(
                        "com.sun.star.frame.Desktop", self.ctx
                    )
                    doc = desktop.getCurrentComponent()

                config = format_writer_document(doc, ctx=self.ctx)
                _notify_status(self.frame, config)

        def addStatusListener(self, _control, _url):
            pass

        def removeStatusListener(self, _control, _url):
            pass


    g_ImplementationHelper = unohelper.ImplementationHelper()
    g_ImplementationHelper.addImplementation(
        ReportFormatterHandler,
        IMPL_NAME,
        SERVICE_NAMES,
    )


g_exportedScripts = (chuan_hoa_bao_cao,)
