# -*- coding: utf-8 -*-
# This Source Code Form is subject to the terms of the Mozilla Public
# License, v. 2.0. If a copy of the MPL was not distributed with this
# file, You can obtain one at https://mozilla.org/MPL/2.0/.
"""
LibreOffice Writer Sidebar Deck & Panel UNO Component (`v1.1.0`).

Provides an interactive native Sidebar panel inside LibreOffice Writer
allowing users to configure text, paragraph, and batch table formatting
options directly in the UI, save them to `config.json`, and execute 1-Click
batch formatting across the active document.
"""

import os
import sys

_THIS_DIR = os.path.dirname(os.path.abspath(__file__))
if _THIS_DIR not in sys.path:
    sys.path.insert(0, _THIS_DIR)

import chuan_hoa_bao_cao as formatter  # noqa: E402

try:
    import uno
    import unohelper
    from com.sun.star.awt import XActionListener, XDialogEventHandler
    from com.sun.star.lang import XServiceInfo
    from com.sun.star.ui import (
        LayoutSize,
        XSidebarPanel,
        XToolPanel,
        XUIElement,
        XUIElementFactory,
    )
    from com.sun.star.ui.UIElementType import TOOLPANEL
    HAS_UNO = True
except ImportError:
    uno = None
    unohelper = None
    HAS_UNO = False


FACTORY_IMPL_NAME = "org.libreoffice.reportformatter.SidebarPanelFactory"
FACTORY_SERVICES = ("com.sun.star.ui.UIElementFactory",)
PANEL_RESOURCE_URL = (
    "private:resource/toolpanel/org.libreoffice.reportformatter.PanelFactory/ReportFormatterPanel"
)
PANEL_XDL_URL = (
    "vnd.sun.star.extension://org.libreoffice.reportformatter/dialogs/ReportFormatterPanel.xdl"
)

COMMON_FONTS = (
    "Times New Roman",
    "Arial",
    "Calibri",
    "Tahoma",
    "Georgia",
    "Verdana",
    "Liberation Serif",
    "Liberation Sans",
)

ALIGN_ITEMS = (
    ("justify", "Căn đều 2 bên (Justify)"),
    ("left", "Căn trái (Left)"),
    ("center", "Căn giữa (Center)"),
    ("right", "Căn phải (Right)"),
)

TABLE_STYLE_ITEMS = (
    ("academic_blue", "Chuẩn học thuật (Xanh)"),
    ("classic_grid", "Lưới tối giản (Đen)"),
    ("modern_striped", "Hiện đại (Sọc xen kẽ)"),
    ("text_only", "Chỉ chuẩn hóa chữ"),
)


if HAS_UNO:

    class _DummyDialogHandler(unohelper.Base, XDialogEventHandler):
        def callHandlerMethod(self, _dialog, _event, _method_name):
            return False

        def getSupportedMethodNames(self):
            return ()


    class ReportFormatterSidebarPanel(
        unohelper.Base,
        XUIElement,
        XToolPanel,
        XSidebarPanel,
        XActionListener,
    ):
        """Interactive Sidebar Panel bound to `config.json` and active Writer doc."""

        def __init__(self, ctx, frame, parent_window, resource_url):
            self.ctx = ctx
            self.frame = frame
            self.resource_url = resource_url
            self._window = None

            smgr = ctx.getServiceManager()
            cwp = smgr.createInstanceWithContext(
                "com.sun.star.awt.ContainerWindowProvider", ctx
            )
            self._window = cwp.createContainerWindow(
                PANEL_XDL_URL, "", parent_window, _DummyDialogHandler()
            )
            self._init_controls()
            self._load_config_into_ui()
            self._window.setVisible(True)

        # --- XUIElement ---
        @property
        def Frame(self):
            return self.frame

        @property
        def ResourceURL(self):
            return self.resource_url

        @property
        def Type(self):
            return TOOLPANEL

        def getRealInterface(self):
            return self

        # --- XToolPanel ---
        @property
        def Window(self):
            return self._window

        def createAccessible(self, _parent):
            if self._window is not None:
                try:
                    return self._window.getAccessibleContext()
                except Exception:
                    pass
            return None

        # --- XSidebarPanel ---
        def getHeightForWidth(self, _width):
            return LayoutSize(440, 620, 480)

        def getMinimalWidth(self):
            return 250

        # --- UI setup & synchronization ---
        def _ctrl(self, name):
            if self._window is None:
                return None
            return self._window.getControl(name)

        def _init_controls(self):
            cmb_font = self._ctrl("cmbFont")
            if cmb_font is not None:
                cmb_font.addItems(COMMON_FONTS, 0)

            lst_align = self._ctrl("lstAlign")
            if lst_align is not None:
                lst_align.addItems(tuple(label for _, label in ALIGN_ITEMS), 0)

            lst_tstyle = self._ctrl("lstTableStyle")
            if lst_tstyle is not None:
                lst_tstyle.addItems(tuple(label for _, label in TABLE_STYLE_ITEMS), 0)

            for btn_name, cmd in (
                ("btnApply", "apply"),
                ("btnSave", "save"),
                ("btnReset", "reset"),
            ):
                btn = self._ctrl(btn_name)
                if btn is not None:
                    btn.setActionCommand(cmd)
                    btn.addActionListener(self)

        def _apply_config_to_controls(self, cfg):
            cmb_font = self._ctrl("cmbFont")
            if cmb_font is not None:
                cmb_font.setText(str(cfg["font_name"]))

            num_size = self._ctrl("numFontSize")
            if num_size is not None:
                num_size.setValue(float(cfg["font_size"]))

            lst_align = self._ctrl("lstAlign")
            if lst_align is not None:
                align_keys = [k for k, _ in ALIGN_ITEMS]
                idx = align_keys.index(cfg["alignment"]) if cfg["alignment"] in align_keys else 0
                lst_align.selectItemPos(idx, True)

            num_spacing = self._ctrl("numSpacing")
            if num_spacing is not None:
                num_spacing.setValue(int(cfg["line_spacing_percent"]))

            num_indent = self._ctrl("numIndent")
            if num_indent is not None:
                num_indent.setValue(float(cfg["first_line_indent_cm"]))

            num_bottom = self._ctrl("numBottomMargin")
            if num_bottom is not None:
                num_bottom.setValue(float(cfg["para_bottom_margin_pt"]))

            chk_table = self._ctrl("chkTableEnable")
            if chk_table is not None:
                chk_table.setState(1 if cfg["table_format_enabled"] else 0)

            lst_tstyle = self._ctrl("lstTableStyle")
            if lst_tstyle is not None:
                style_keys = [k for k, _ in TABLE_STYLE_ITEMS]
                idx = style_keys.index(cfg["table_style"]) if cfg["table_style"] in style_keys else 0
                lst_tstyle.selectItemPos(idx, True)

            num_tsize = self._ctrl("numTableSize")
            if num_tsize is not None:
                num_tsize.setValue(float(cfg["table_font_size"]))

            chk_bold = self._ctrl("chkHeaderBold")
            if chk_bold is not None:
                chk_bold.setState(1 if cfg["table_header_bold"] else 0)

        def _load_config_into_ui(self):
            cfg, src = formatter.load_config(ctx=self.ctx)
            self._apply_config_to_controls(cfg)
            self._set_status(
                "Đã tải cấu hình từ config.json" if src else "Đang dùng cấu hình mặc định"
            )

        def _read_config_from_ui(self):
            raw = {}
            cmb_font = self._ctrl("cmbFont")
            if cmb_font is not None:
                raw["font_name"] = cmb_font.getText()

            num_size = self._ctrl("numFontSize")
            if num_size is not None:
                raw["font_size"] = float(num_size.getValue())

            lst_align = self._ctrl("lstAlign")
            if lst_align is not None:
                pos = lst_align.getSelectedItemPos()
                if 0 <= pos < len(ALIGN_ITEMS):
                    raw["alignment"] = ALIGN_ITEMS[pos][0]

            num_spacing = self._ctrl("numSpacing")
            if num_spacing is not None:
                raw["line_spacing_percent"] = int(round(num_spacing.getValue()))

            num_indent = self._ctrl("numIndent")
            if num_indent is not None:
                raw["first_line_indent_cm"] = round(float(num_indent.getValue()), 2)

            num_bottom = self._ctrl("numBottomMargin")
            if num_bottom is not None:
                raw["para_bottom_margin_pt"] = round(float(num_bottom.getValue()), 1)

            chk_table = self._ctrl("chkTableEnable")
            if chk_table is not None:
                raw["table_format_enabled"] = bool(chk_table.getState())

            lst_tstyle = self._ctrl("lstTableStyle")
            if lst_tstyle is not None:
                pos = lst_tstyle.getSelectedItemPos()
                if 0 <= pos < len(TABLE_STYLE_ITEMS):
                    raw["table_style"] = TABLE_STYLE_ITEMS[pos][0]

            num_tsize = self._ctrl("numTableSize")
            if num_tsize is not None:
                raw["table_font_size"] = float(num_tsize.getValue())

            chk_bold = self._ctrl("chkHeaderBold")
            if chk_bold is not None:
                raw["table_header_bold"] = bool(chk_bold.getState())

            return formatter.validate_and_normalize_config(raw)

        def _set_status(self, message):
            lbl = self._ctrl("lblStatus")
            if lbl is not None:
                try:
                    lbl.setText(str(message))
                except Exception:
                    pass

        def _get_active_document(self):
            if self.frame is not None:
                controller = self.frame.getController()
                if controller is not None:
                    return controller.getModel()
            smgr = self.ctx.getServiceManager()
            desktop = smgr.createInstanceWithContext("com.sun.star.frame.Desktop", self.ctx)
            return desktop.getCurrentComponent()

        # --- XActionListener ---
        def actionPerformed(self, event):
            cmd = getattr(event, "ActionCommand", "")
            try:
                if cmd == "apply":
                    cfg = self._read_config_from_ui()
                    try:
                        formatter.save_active_config(cfg, ctx=self.ctx)
                    except Exception:
                        pass
                    doc = self._get_active_document()
                    result = formatter.format_writer_document(doc, config=cfg, ctx=self.ctx)
                    if result is not None:
                        msg = formatter.format_summary_vi(result)
                        self._set_status(msg)
                        formatter._notify_status(self.frame, result)
                    else:
                        self._set_status("Không tìm thấy tài liệu Writer đang mở.")
                elif cmd == "save":
                    cfg = self._read_config_from_ui()
                    saved, _ = formatter.save_active_config(cfg, ctx=self.ctx)
                    self._apply_config_to_controls(saved)
                    self._set_status("Đã lưu cấu hình mới vào config.json!")
                elif cmd == "reset":
                    saved, _ = formatter.save_active_config(
                        formatter.DEFAULT_CONFIG, ctx=self.ctx
                    )
                    self._apply_config_to_controls(saved)
                    self._set_status("Đã khôi phục mặc định (Times New Roman 13pt, 130%).")
            except Exception as exc:
                self._set_status(f"Lỗi: {exc}")

        def disposing(self, _source):
            pass


    class ReportFormatterPanelFactory(
        unohelper.Base,
        XServiceInfo,
        XUIElementFactory,
    ):
        """UNO UIElementFactory creating `ReportFormatterSidebarPanel`."""

        def __init__(self, ctx):
            self.ctx = ctx

        def getImplementationName(self):
            return FACTORY_IMPL_NAME

        def supportsService(self, service_name):
            return service_name in FACTORY_SERVICES

        def getSupportedServiceNames(self):
            return FACTORY_SERVICES

        def createUIElement(self, resource_url, args):
            frame = None
            parent_window = None
            for arg in args:
                if arg.Name == "Frame":
                    frame = arg.Value
                elif arg.Name == "ParentWindow":
                    parent_window = arg.Value

            if resource_url == PANEL_RESOURCE_URL and parent_window is not None:
                return ReportFormatterSidebarPanel(
                    self.ctx, frame, parent_window, resource_url
                )
            return None


    g_ImplementationHelper = unohelper.ImplementationHelper()
    g_ImplementationHelper.addImplementation(
        ReportFormatterPanelFactory,
        FACTORY_IMPL_NAME,
        FACTORY_SERVICES,
    )
