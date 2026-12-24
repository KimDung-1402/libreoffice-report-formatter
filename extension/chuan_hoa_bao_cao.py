# -*- coding: utf-8 -*-
# This Source Code Form is subject to the terms of the Mozilla Public
# License, v. 2.0. If a copy of the MPL was not distributed with this
# file, You can obtain one at https://mozilla.org/MPL/2.0/.
"""
LibreOffice Writer 1-Click Report Formatter Extension & Macro (v1.1.0).

Standardizes all paragraphs and tables in the active LibreOffice Writer
document using customizable settings loaded from `config.json`, with safe
automatic fallback to report defaults:
  - Font: Times New Roman, 13pt
  - Alignment: Justify (ParagraphAdjust.BLOCK)
  - Line spacing: Proportional 130% (1.3x)
  - Optional first-line indent (cm) & paragraph bottom spacing (pt)
  - Batch table formatting across ALL tables in the document (presets,
    borders, header bold/centering/shading, uniform table font size)

Works as:
  1. UNO ProtocolHandler (`org.libreoffice.reportformatter:FormatReport`)
  2. Backend engine for the Writer Sidebar Panel (`sidebar_panel.py`)
  3. Standalone LibreOffice Python Macro (`chuan_hoa_bao_cao`)
"""

import json
import os
import re
import sys

try:
    import uno
    import unohelper
    from com.sun.star.frame import XDispatch, XDispatchProvider
    from com.sun.star.lang import XInitialization, XServiceInfo
    from com.sun.star.style.LineSpacingMode import PROP as LINE_SPACING_PROP
    from com.sun.star.table.BorderLineStyle import SOLID as BORDER_SOLID
    HAS_UNO = True
except ImportError:
    uno = None
    unohelper = None
    LINE_SPACING_PROP = 0
    BORDER_SOLID = 0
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
    "first_line_indent_cm": 0.0,
    "para_bottom_margin_pt": 6.0,
    "table_format_enabled": True,
    "table_style": "academic_blue",
    "table_font_size": 12.0,
    "table_header_bold": True,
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

TABLE_STYLE_PRESETS = {
    "academic_blue": {
        "label_vi": "Chuẩn học thuật (Tiêu đề xanh nhạt)",
        "apply_visuals": True,
        "border_color": 0x475569,
        "border_width": 35,
        "header_bg": 0xDBEAFE,
        "body_bg": 0xFFFFFF,
        "alt_bg": 0xFFFFFF,
    },
    "classic_grid": {
        "label_vi": "Lưới tối giản (Đen trắng)",
        "apply_visuals": True,
        "border_color": 0x1E293B,
        "border_width": 35,
        "header_bg": 0xF1F5F9,
        "body_bg": 0xFFFFFF,
        "alt_bg": 0xFFFFFF,
    },
    "modern_striped": {
        "label_vi": "Báo cáo hiện đại (Sọc xen kẽ)",
        "apply_visuals": True,
        "border_color": 0x94A3B8,
        "border_width": 26,
        "header_bg": 0xBFDBFE,
        "body_bg": 0xFFFFFF,
        "alt_bg": 0xF8FAFC,
    },
    "text_only": {
        "label_vi": "Chỉ chuẩn hóa chữ trong bảng",
        "apply_visuals": False,
        "border_color": 0x000000,
        "border_width": 0,
        "header_bg": 0xFFFFFF,
        "body_bg": 0xFFFFFF,
        "alt_bg": 0xFFFFFF,
    },
}

FONT_WEIGHT_NORMAL = 100.0
FONT_WEIGHT_BOLD = 150.0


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

    # 4. line_spacing_percent (50..500); also accepts legacy float `line_spacing`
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

    # 5. first_line_indent_cm (0.0..5.0 cm)
    indent_cm = raw_data.get("first_line_indent_cm")
    if isinstance(indent_cm, (int, float)) and not isinstance(indent_cm, bool):
        if 0.0 <= float(indent_cm) <= 5.0:
            config["first_line_indent_cm"] = round(float(indent_cm), 2)

    # 6. para_bottom_margin_pt (0.0..72.0 pt)
    bottom_pt = raw_data.get("para_bottom_margin_pt")
    if isinstance(bottom_pt, (int, float)) and not isinstance(bottom_pt, bool):
        if 0.0 <= float(bottom_pt) <= 72.0:
            config["para_bottom_margin_pt"] = round(float(bottom_pt), 1)

    # 7. Batch table formatting options
    if isinstance(raw_data.get("table_format_enabled"), bool):
        config["table_format_enabled"] = raw_data["table_format_enabled"]

    table_style = raw_data.get("table_style")
    if isinstance(table_style, str):
        norm_style = table_style.strip().lower()
        if norm_style in TABLE_STYLE_PRESETS:
            config["table_style"] = norm_style

    table_size = raw_data.get("table_font_size")
    if isinstance(table_size, (int, float)) and not isinstance(table_size, bool):
        if 6.0 <= float(table_size) <= 72.0:
            config["table_font_size"] = float(table_size)

    if isinstance(raw_data.get("table_header_bold"), bool):
        config["table_header_bold"] = raw_data["table_header_bold"]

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

    env_path = os.environ.get("REPORT_FORMATTER_CONFIG", "").strip()
    if env_path:
        candidates.append(env_path)

    user_dir = _get_libreoffice_user_dir(ctx)
    if user_dir:
        rf_dir = os.path.join(user_dir, "report_formatter")
        candidates.append(os.path.join(rf_dir, "config.json"))

        pointer_file = os.path.join(rf_dir, "config_path.txt")
        if os.path.isfile(pointer_file):
            try:
                with open(pointer_file, "r", encoding="utf-8") as fp:
                    pointed = fp.read().strip()
                if pointed:
                    candidates.append(pointed)
            except OSError:
                pass

    base_file = module_file or __file__
    if base_file:
        candidates.append(
            os.path.join(os.path.dirname(os.path.abspath(base_file)), "config.json")
        )

    return candidates


def resolve_writable_config_path(ctx=None):
    """Determine the active writable `config.json` path for saving UI changes."""
    env_path = os.environ.get("REPORT_FORMATTER_CONFIG", "").strip()
    if env_path:
        return env_path

    user_dir = _get_libreoffice_user_dir(ctx)
    if user_dir:
        rf_dir = os.path.join(user_dir, "report_formatter")
        direct_cfg = os.path.join(rf_dir, "config.json")
        if os.path.isfile(direct_cfg):
            return direct_cfg

        pointer_file = os.path.join(rf_dir, "config_path.txt")
        if os.path.isfile(pointer_file):
            try:
                with open(pointer_file, "r", encoding="utf-8") as fp:
                    pointed = fp.read().strip()
                if pointed:
                    return pointed
            except OSError:
                pass
        return direct_cfg

    return os.path.join(os.path.dirname(os.path.abspath(__file__)), "config.json")


def save_active_config(config, config_path=None, ctx=None):
    """Persist normalized configuration to the active `config.json` path."""
    normalized = validate_and_normalize_config(config)
    to_write = dict(normalized)
    for key in ("font_size", "table_font_size"):
        if float(to_write[key]).is_integer():
            to_write[key] = int(to_write[key])

    target_path = config_path or resolve_writable_config_path(ctx=ctx)
    os.makedirs(os.path.dirname(os.path.abspath(target_path)), exist_ok=True)
    with open(target_path, "w", encoding="utf-8") as fp:
        json.dump(to_write, fp, indent=2, ensure_ascii=False)
        fp.write("\n")
    return normalized, target_path


def load_config(config_path=None, ctx=None, module_file=None):
    """
    Load formatting configuration from `config.json`.

    Returns `(config_dict, source_path_or_none)`.
    Falls back safely to `DEFAULT_CONFIG` if missing or invalid JSON.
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


def _make_table_border2(border_color, border_width):
    """Build UNO `com.sun.star.table.TableBorder2` for uniform table gridlines."""
    line = uno.createUnoStruct("com.sun.star.table.BorderLine2")
    line.Color = int(border_color)
    line.LineStyle = BORDER_SOLID
    line.LineWidth = int(border_width)

    tb = uno.createUnoStruct("com.sun.star.table.TableBorder2")
    tb.TopLine = line
    tb.BottomLine = line
    tb.LeftLine = line
    tb.RightLine = line
    tb.HorizontalLine = line
    tb.VerticalLine = line
    tb.IsTopLineValid = True
    tb.IsBottomLineValid = True
    tb.IsLeftLineValid = True
    tb.IsRightLineValid = True
    tb.IsHorizontalLineValid = True
    tb.IsVerticalLineValid = True
    return tb


def _extract_cell_row_index(cell_name):
    """Parse 1-based row index from Writer cell names like 'A1', 'C12', 'A1.1.1'."""
    match = re.search(r"^[A-Za-z]+(\d+)", str(cell_name))
    if match:
        return int(match.group(1))
    return 2


def _apply_char_props(target, font_name, font_size, font_weight=None):
    """Set Western/Asian/Complex font properties (and optional weight) safely."""
    props = [
        ("CharFontName", font_name),
        ("CharFontNameAsian", font_name),
        ("CharFontNameComplex", font_name),
        ("CharHeight", font_size),
        ("CharHeightAsian", font_size),
        ("CharHeightComplex", font_size),
    ]
    if font_weight is not None:
        props.extend([
            ("CharWeight", font_weight),
            ("CharWeightAsian", font_weight),
            ("CharWeightComplex", font_weight),
        ])
    for prop_name, prop_val in props:
        try:
            target.setPropertyValue(prop_name, prop_val)
        except Exception:
            pass


def _format_cell_text(cell_text, font_name, font_size, para_adjust, line_spacing, font_weight=None):
    """Apply consistent character & paragraph formatting inside a table cell."""
    cursor = cell_text.createTextCursor()
    cursor.gotoStart(False)
    cursor.gotoEnd(True)
    _apply_char_props(cursor, font_name, font_size, font_weight=font_weight)
    for prop_name, prop_val in (
        ("ParaAdjust", para_adjust),
        ("ParaLineSpacing", line_spacing),
        ("ParaFirstLineIndent", 0),
        ("ParaBottomMargin", 0),
    ):
        try:
            cursor.setPropertyValue(prop_name, prop_val)
        except Exception:
            pass

    try:
        enum = cell_text.createEnumeration()
        while enum.hasMoreElements():
            elem = enum.nextElement()
            if elem.supportsService("com.sun.star.text.Paragraph"):
                for prop_name, prop_val in (
                    ("ParaAdjust", para_adjust),
                    ("ParaLineSpacing", line_spacing),
                    ("ParaFirstLineIndent", 0),
                    ("ParaBottomMargin", 0),
                ):
                    try:
                        elem.setPropertyValue(prop_name, prop_val)
                    except Exception:
                        pass
                try:
                    pe = elem.createEnumeration()
                    while pe.hasMoreElements():
                        _apply_char_props(
                            pe.nextElement(), font_name, font_size, font_weight=font_weight
                        )
                except Exception:
                    pass
    except Exception:
        pass


def _format_text_table(table, config, body_para_adjust, line_spacing):
    """Format a Writer TextTable according to the selected batch table preset."""
    preset = TABLE_STYLE_PRESETS.get(
        config.get("table_style", "academic_blue"),
        TABLE_STYLE_PRESETS["academic_blue"],
    )
    font_name = config["font_name"]
    table_font_size = float(config.get("table_font_size", config["font_size"]))
    header_bold = bool(config.get("table_header_bold", True))
    center_adjust = _make_para_adjust("center")

    if preset["apply_visuals"]:
        try:
            tb = _make_table_border2(preset["border_color"], preset["border_width"])
            table.setPropertyValue("TableBorder2", tb)
        except Exception:
            pass

    for cell_name in table.getCellNames():
        try:
            cell = table.getCellByName(cell_name)
            row_idx = _extract_cell_row_index(cell_name)
            is_header = row_idx == 1

            if preset["apply_visuals"]:
                bg_color = (
                    preset["header_bg"]
                    if is_header
                    else (preset["alt_bg"] if row_idx % 2 == 1 else preset["body_bg"])
                )
                try:
                    cell.setPropertyValue("BackTransparent", False)
                    cell.setPropertyValue("BackColor", int(bg_color))
                except Exception:
                    pass

            cell_align = center_adjust if (is_header and header_bold) else body_para_adjust
            cell_weight = (
                FONT_WEIGHT_BOLD
                if (is_header and header_bold)
                else (FONT_WEIGHT_NORMAL if preset["apply_visuals"] else None)
            )
            _format_cell_text(
                cell.getText(),
                font_name,
                table_font_size,
                cell_align,
                line_spacing,
                font_weight=cell_weight,
            )
        except Exception:
            pass


def _apply_format_to_body_text(text_obj, config, para_adjust, line_spacing):
    """Format all body paragraphs and optionally all tables inside `text_obj`."""
    font_name = config["font_name"]
    font_size = float(config["font_size"])
    first_line_indent = int(round(float(config.get("first_line_indent_cm", 0.0)) * 1000))
    bottom_margin = int(round(float(config.get("para_bottom_margin_pt", 6.0)) * 35.2778))
    table_enabled = bool(config.get("table_format_enabled", True))

    cursor = text_obj.createTextCursor()
    cursor.gotoStart(False)
    cursor.gotoEnd(True)
    _apply_char_props(cursor, font_name, font_size)
    for prop_name, prop_val in (
        ("ParaAdjust", para_adjust),
        ("ParaLineSpacing", line_spacing),
    ):
        try:
            cursor.setPropertyValue(prop_name, prop_val)
        except Exception:
            pass

    para_count = 0
    table_count = 0
    try:
        enum = text_obj.createEnumeration()
        while enum.hasMoreElements():
            elem = enum.nextElement()
            if elem.supportsService("com.sun.star.text.Paragraph"):
                para_count += 1
                for prop_name, prop_val in (
                    ("ParaAdjust", para_adjust),
                    ("ParaLineSpacing", line_spacing),
                    ("ParaFirstLineIndent", first_line_indent),
                    ("ParaBottomMargin", bottom_margin),
                ):
                    try:
                        elem.setPropertyValue(prop_name, prop_val)
                    except Exception:
                        pass
                try:
                    portion_enum = elem.createEnumeration()
                    while portion_enum.hasMoreElements():
                        _apply_char_props(portion_enum.nextElement(), font_name, font_size)
                except Exception:
                    pass
            elif elem.supportsService("com.sun.star.text.TextTable"):
                if table_enabled:
                    _format_text_table(elem, config, para_adjust, line_spacing)
                    table_count += 1
    except Exception:
        pass

    return para_count, table_count


def format_writer_document(doc, config=None, ctx=None):
    """Apply full report + batch table formatting to a LibreOffice Writer document."""
    if doc is None or not doc.supportsService("com.sun.star.text.TextDocument"):
        return None

    if config is None:
        config, _ = load_config(ctx=ctx)
    else:
        config = validate_and_normalize_config(config)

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

    stats = {"paragraphs": 0, "tables": 0}
    doc.lockControllers()
    try:
        p_count, t_count = _apply_format_to_body_text(
            doc.getText(), config, para_adjust, line_spacing
        )
        stats["paragraphs"] = p_count
        stats["tables"] = t_count
    finally:
        doc.unlockControllers()
        if undo_entered and undo_mgr is not None:
            try:
                undo_mgr.leaveUndoContext()
            except Exception:
                pass

    result = dict(config)
    result["_stats"] = stats
    return result


def format_summary_vi(config):
    """Build a concise Vietnamese summary string of the applied settings."""
    align_vi = ALIGNMENT_LABELS_VI.get(config["alignment"], config["alignment"])
    size_str = (
        str(int(config["font_size"]))
        if float(config["font_size"]).is_integer()
        else f"{config['font_size']:.1f}"
    )
    stats = config.get("_stats") or {}
    t_count = stats.get("tables", 0)
    extra = f", {t_count} bảng" if config.get("table_format_enabled") and t_count else ""
    return (
        f"Đã chuẩn hóa: {config['font_name']} {size_str}pt, "
        f"{align_vi}, giãn dòng {config['line_spacing_percent']}%{extra}"
    )


def _notify_status(frame, config):
    """Display a brief non-blocking status bar message after formatting."""
    if frame is None or config is None:
        return
    try:
        indicator = frame.createStatusIndicator()
        indicator.start(format_summary_vi(config), 100)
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
        doc = XSCRIPTCONTEXT.getDocument()  # noqa: F821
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

        def initialize(self, args):
            if args:
                self.frame = args[0]

        def getImplementationName(self):
            return IMPL_NAME

        def supportsService(self, service_name):
            return service_name in SERVICE_NAMES

        def getSupportedServiceNames(self):
            return SERVICE_NAMES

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
