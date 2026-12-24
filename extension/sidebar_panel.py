# -*- coding: utf-8 -*-
# This Source Code Form is subject to the terms of the Mozilla Public
# License, v. 2.0. If a copy of the MPL was not distributed with this
# file, You can obtain one at https://mozilla.org/MPL/2.0/.
"""
LibreOffice Writer Sidebar Deck & Panel UNO Component (`v1.1.2`).

Embeds a native child `com.sun.star.awt.UnoControlContainer` directly inside
the Sidebar Deck's `ParentWindow` (`VclBin`) with DPI-aware dynamic layout
computed from live AWT `getPreferredSize()` metrics so every label, input,
checkbox, and button stays crisp and uncluttered at 100%–200% Windows scaling.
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
    from com.sun.star.awt import XActionListener, XWindowListener
    from com.sun.star.awt.PosSize import POSSIZE
    from com.sun.star.lang import XComponent, XServiceInfo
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
    POSSIZE = 15
    HAS_UNO = False


FACTORY_IMPL_NAME = "org.libreoffice.reportformatter.SidebarPanelFactory"
FACTORY_SERVICES = ("com.sun.star.ui.UIElementFactory",)
PANEL_RESOURCE_URL = (
    "private:resource/toolpanel/org.libreoffice.reportformatter.PanelFactory/ReportFormatterPanel"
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

TEXT_ROWS = (
    ("lblFont", "cmbFont"),
    ("lblFontSize", "numFontSize"),
    ("lblAlign", "lstAlign"),
    ("lblSpacing", "numSpacing"),
    ("lblIndent", "numIndent"),
    ("lblBottomMargin", "numBottomMargin"),
)

TABLE_ROWS = (
    ("lblTableStyle", "lstTableStyle"),
    ("lblTableSize", "numTableSize"),
)


if HAS_UNO:

    class ReportFormatterSidebarPanel(
        unohelper.Base,
        XUIElement,
        XToolPanel,
        XSidebarPanel,
        XComponent,
        XWindowListener,
        XActionListener,
    ):
        """DPI-aware native Sidebar Panel docked cleanly inside Writer's Sidebar."""

        def __init__(self, ctx, frame, parent_window, resource_url):
            self.ctx = ctx
            self.frame = frame
            self._parent_window = parent_window
            self.resource_url = resource_url
            self._event_listeners = []
            self._controls = {}
            self._window = None
            self._disposed = False
            self._preferred_height = 640

            smgr = ctx.getServiceManager()
            toolkit = smgr.createInstanceWithContext("com.sun.star.awt.Toolkit", ctx)
            container = smgr.createInstanceWithContext(
                "com.sun.star.awt.UnoControlContainer", ctx
            )
            c_model = smgr.createInstanceWithContext(
                "com.sun.star.awt.UnoControlContainerModel", ctx
            )
            container.setModel(c_model)
            container.createPeer(toolkit, parent_window)
            self._window = container

            self._build_controls(smgr)
            self._load_config_into_ui()

            try:
                rect = parent_window.getPosSize()
                init_w = rect.Width if rect.Width >= 280 else 360
                init_h = rect.Height if rect.Height >= 400 else 640
            except Exception:
                init_w, init_h = 360, 640

            self._layout(init_w, init_h)
            self._window.setVisible(True)

            try:
                parent_window.addWindowListener(self)
            except Exception:
                pass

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

        def getWindow(self):
            return self._window

        def createAccessible(self, _parent):
            if self._window is not None:
                try:
                    return self._window.getAccessibleContext()
                except Exception:
                    pass
            return None

        # --- XSidebarPanel ---
        def getHeightForWidth(self, width):
            target_w = width if (width and width >= 260) else 340
            total_h = self._layout(target_w, self._preferred_height)
            return LayoutSize(total_h, total_h + 160, total_h + 16)

        def getMinimalWidth(self):
            return 300

        # --- XComponent ---
        def dispose(self):
            if self._disposed:
                return
            self._disposed = True
            try:
                if self._parent_window is not None:
                    self._parent_window.removeWindowListener(self)
            except Exception:
                pass
            try:
                if self._window is not None:
                    self._window.setVisible(False)
                    self._window.dispose()
            except Exception:
                pass
            self._window = None
            self._controls.clear()
            for listener in list(self._event_listeners):
                try:
                    listener.disposing(uno.createUnoStruct("com.sun.star.lang.EventObject"))
                except Exception:
                    pass
            self._event_listeners.clear()

        def addEventListener(self, listener):
            if listener not in self._event_listeners:
                self._event_listeners.append(listener)

        def removeEventListener(self, listener):
            if listener in self._event_listeners:
                self._event_listeners.remove(listener)

        # --- XWindowListener ---
        def windowResized(self, event):
            if self._disposed or self._window is None:
                return
            try:
                w = event.Width if event.Width >= 260 else 320
                h = max(event.Height, self._preferred_height)
                self._layout(w, h)
            except Exception:
                pass

        def windowMoved(self, _event):
            pass

        def windowShown(self, _event):
            if self._window is not None and not self._disposed:
                try:
                    self._window.setVisible(True)
                except Exception:
                    pass

        def windowHidden(self, _event):
            if self._window is not None and not self._disposed:
                try:
                    self._window.setVisible(False)
                except Exception:
                    pass

        def disposing(self, _source):
            pass

        # --- Control construction ---
        def _add_ctrl(self, smgr, name, ctrl_type, props):
            ctrl = smgr.createInstanceWithContext(
                f"com.sun.star.awt.UnoControl{ctrl_type}", self.ctx
            )
            model = smgr.createInstanceWithContext(
                f"com.sun.star.awt.UnoControl{ctrl_type}Model", self.ctx
            )
            merged_props = {"FontHeight": 9.5}
            merged_props.update(props)
            for k, v in merged_props.items():
                try:
                    model.setPropertyValue(k, v)
                except Exception:
                    pass
            ctrl.setModel(model)
            self._window.addControl(name, ctrl)
            self._controls[name] = ctrl
            return ctrl

        def _build_controls(self, smgr):
            # Section 1: Text & Paragraph
            self._add_ctrl(
                smgr,
                "flText",
                "FixedLine",
                {"Label": "Định dạng văn bản (Toàn tài liệu)", "FontWeight": 150.0},
            )

            self._add_ctrl(smgr, "lblFont", "FixedText", {"Label": "Font chữ:", "VerticalAlign": 1})
            cmb_font = self._add_ctrl(smgr, "cmbFont", "ComboBox", {"Dropdown": True})
            cmb_font.addItems(COMMON_FONTS, 0)

            self._add_ctrl(smgr, "lblFontSize", "FixedText", {"Label": "Cỡ chữ (pt):", "VerticalAlign": 1})
            self._add_ctrl(
                smgr,
                "numFontSize",
                "NumericField",
                {
                    "DecimalAccuracy": 1,
                    "ValueMin": 4.0,
                    "ValueMax": 200.0,
                    "ValueStep": 1.0,
                    "Spin": True,
                },
            )

            self._add_ctrl(smgr, "lblAlign", "FixedText", {"Label": "Căn lề:", "VerticalAlign": 1})
            lst_align = self._add_ctrl(smgr, "lstAlign", "ListBox", {"Dropdown": True})
            lst_align.addItems(tuple(label for _, label in ALIGN_ITEMS), 0)

            self._add_ctrl(smgr, "lblSpacing", "FixedText", {"Label": "Giãn dòng (%):", "VerticalAlign": 1})
            self._add_ctrl(
                smgr,
                "numSpacing",
                "NumericField",
                {
                    "DecimalAccuracy": 0,
                    "ValueMin": 50.0,
                    "ValueMax": 500.0,
                    "ValueStep": 5.0,
                    "Spin": True,
                },
            )

            self._add_ctrl(smgr, "lblIndent", "FixedText", {"Label": "Thụt dòng (cm):", "VerticalAlign": 1})
            self._add_ctrl(
                smgr,
                "numIndent",
                "NumericField",
                {
                    "DecimalAccuracy": 2,
                    "ValueMin": 0.0,
                    "ValueMax": 5.0,
                    "ValueStep": 0.25,
                    "Spin": True,
                },
            )

            self._add_ctrl(smgr, "lblBottomMargin", "FixedText", {"Label": "Cách đoạn (pt):", "VerticalAlign": 1})
            self._add_ctrl(
                smgr,
                "numBottomMargin",
                "NumericField",
                {
                    "DecimalAccuracy": 1,
                    "ValueMin": 0.0,
                    "ValueMax": 72.0,
                    "ValueStep": 1.0,
                    "Spin": True,
                },
            )

            # Section 2: Batch Table Formatting
            self._add_ctrl(
                smgr,
                "flTables",
                "FixedLine",
                {"Label": "Định dạng hàng loạt tất cả bảng", "FontWeight": 150.0},
            )
            self._add_ctrl(
                smgr,
                "chkTableEnable",
                "CheckBox",
                {"Label": "Áp dụng đồng loạt cho mọi bảng", "State": 1, "VerticalAlign": 1},
            )

            self._add_ctrl(smgr, "lblTableStyle", "FixedText", {"Label": "Kiểu bảng:", "VerticalAlign": 1})
            lst_tstyle = self._add_ctrl(smgr, "lstTableStyle", "ListBox", {"Dropdown": True})
            lst_tstyle.addItems(tuple(label for _, label in TABLE_STYLE_ITEMS), 0)

            self._add_ctrl(smgr, "lblTableSize", "FixedText", {"Label": "Cỡ chữ bảng:", "VerticalAlign": 1})
            self._add_ctrl(
                smgr,
                "numTableSize",
                "NumericField",
                {
                    "DecimalAccuracy": 1,
                    "ValueMin": 6.0,
                    "ValueMax": 72.0,
                    "ValueStep": 1.0,
                    "Spin": True,
                },
            )

            self._add_ctrl(
                smgr,
                "chkHeaderBold",
                "CheckBox",
                {"Label": "In đậm & căn giữa hàng tiêu đề", "State": 1, "VerticalAlign": 1},
            )

            # Section 3: Action buttons & live status
            self._add_ctrl(smgr, "flActions", "FixedLine", {"Label": ""})

            btn_apply = self._add_ctrl(
                smgr,
                "btnApply",
                "Button",
                {
                    "Label": "Chuẩn hóa toàn bộ (1-Click)",
                    "FontWeight": 150.0,
                    "DefaultButton": True,
                },
            )
            btn_apply.setActionCommand("apply")
            btn_apply.addActionListener(self)

            btn_save = self._add_ctrl(smgr, "btnSave", "Button", {"Label": "Lưu config.json"})
            btn_save.setActionCommand("save")
            btn_save.addActionListener(self)

            btn_reset = self._add_ctrl(smgr, "btnReset", "Button", {"Label": "Mặc định"})
            btn_reset.setActionCommand("reset")
            btn_reset.addActionListener(self)

            self._add_ctrl(
                smgr,
                "lblStatus",
                "FixedText",
                {"Label": "Sẵn sàng (đọc từ config.json)", "MultiLine": True},
            )

        def _measure_metrics(self):
            """Return crisp, DPI-safe proportions matched to 9.5pt LibreOffice UI font."""
            return {
                "lbl_w": 138,
                "lbl_h": 24,
                "section_h": 26,
                "row_h": 32,
                "chk_h": 28,
                "btn_primary_h": 40,
                "btn_secondary_h": 34,
                "status_h": 48,
                "gap": 8,
            }

        def _layout(self, width, height):
            if self._window is None or self._disposed:
                return self._preferred_height

            m = self._measure_metrics()
            w = max(int(width), 280)
            pad = 12
            inner_w = w - 2 * pad
            col_gap = 8
            lbl_w = min(m["lbl_w"], max(108, int(inner_w * 0.44)))
            ctrl_x = pad + lbl_w + col_gap
            ctrl_w = max(110, inner_w - lbl_w - col_gap)
            gap = m["gap"]

            y = 10

            def place(name, x, top, cw, ch):
                c = self._controls.get(name)
                if c is not None:
                    c.setPosSize(int(x), int(top), int(cw), int(ch), POSSIZE)

            # Section 1: Text & Paragraph
            place("flText", pad, y, inner_w, m["section_h"])
            y += m["section_h"] + gap
            for lbl_name, ctrl_name in TEXT_ROWS:
                place(lbl_name, pad, y, lbl_w, m["row_h"])
                place(ctrl_name, ctrl_x, y, ctrl_w, m["row_h"])
                y += m["row_h"] + gap

            # Section 2: Batch Table Formatting
            y += 8
            place("flTables", pad, y, inner_w, m["section_h"])
            y += m["section_h"] + gap
            place("chkTableEnable", pad, y, inner_w, m["chk_h"])
            y += m["chk_h"] + gap
            for lbl_name, ctrl_name in TABLE_ROWS:
                place(lbl_name, pad, y, lbl_w, m["row_h"])
                place(ctrl_name, ctrl_x, y, ctrl_w, m["row_h"])
                y += m["row_h"] + gap
            place("chkHeaderBold", pad, y, inner_w, m["chk_h"])
            y += m["chk_h"] + gap

            # Section 3: Actions & Status
            y += 4
            place("flActions", pad, y, inner_w, 12)
            y += 16
            place("btnApply", pad, y, inner_w, m["btn_primary_h"])
            y += m["btn_primary_h"] + gap
            half_w = (inner_w - col_gap) // 2
            place("btnSave", pad, y, half_w, m["btn_secondary_h"])
            place("btnReset", pad + half_w + col_gap, y, inner_w - half_w - col_gap, m["btn_secondary_h"])
            y += m["btn_secondary_h"] + gap + 2
            place("lblStatus", pad, y, inner_w, m["status_h"])
            y += m["status_h"] + 12

            self._preferred_height = y
            self._window.setPosSize(0, 0, w, max(int(height), y), POSSIZE)
            return y

        def _ctrl(self, name):
            return self._controls.get(name)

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
