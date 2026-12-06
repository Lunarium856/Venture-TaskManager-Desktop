import Themes, Protocols
from typing import Optional
from CustomWidgets import (
    HoverButton, CustomDropdown, ColourBubble, CustomTabWidget, CustomTabBar,
    SmoothGradientWidget, RoundedScrollBar, _NoFocusRectStyle, 
    get_resolved_icon_path, tint_pixmap)
from PyQt6.QtCore import Qt, QEvent, QPoint, QSize, QModelIndex
from PyQt6.QtWidgets import QApplication, QFrame, QWidget, QLabel, QSpacerItem, QSizePolicy, QTabWidget, QVBoxLayout, QHBoxLayout, QGridLayout, QScrollArea
from PyQt6.QtGui import QColor, QFont, QPixmap, QIcon

class SettingsPage(QWidget):
    def __init__(self, controller):
        super().__init__()
        self.controller = controller
        self.activeFont = self.controller.activeJetFamFont
        self.animator = self.controller.animator
        self.theme = self.controller.current_theme
        self.json_handler = self.controller.json_handler
        self.settings_handler = self.controller.settingsFunctions

        # Page base
        self.viewContainer = SmoothGradientWidget(
            self.theme.core_main_bg.hex1,
            self.theme.core_main_bg.hex2,
            border_colour="black",
            border_width=4,
            parent=self
        )

        baseLayout = QVBoxLayout(self)
        baseLayout.setContentsMargins(0, 0, 0, 0)
        baseLayout.addWidget(self.viewContainer)

        mainLayout = QHBoxLayout(self.viewContainer)
        mainLayout.setContentsMargins(20,20,20,20)
        mainLayout.setSpacing(15)

        # Reusables
        def make_section_ss(object_name: str) -> str:
            panel_bg = self.theme.core_panel_bg if self.theme.core_panel_bg else "rgba(10, 10, 10, 0.5)"
            return (
                f"QWidget#{object_name} {{"
                f"    color: {self.theme.core_text};"
                f"    background-color: {panel_bg};"
                f"    border: none;"
                f"    border-radius: 40px;"
                f"}}"
            )
        sectionHeaderSS = (
            f"color: {self.theme.core_text};"
            f"background: qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 {self.theme.core_header_bg.hex1}, stop:1 {self.theme.core_header_bg.hex2});"
            f"border: 3px solid {self.theme.core_border}; border-radius: 20px; outline: none;"
        )

        # Colours & Themes section
        themeSection = QWidget(self)
        themeSection.setObjectName("themeSection")
        themeSection.setMaximumWidth(520)
        themeSection.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
        themeSection.setStyleSheet(make_section_ss("themeSection"))
        themeSectionLayout = QVBoxLayout(themeSection)
        themeSectionLayout.setContentsMargins(20, 20, 20, 20)
        themeSectionLayout.setSpacing(14)

        theme_titleLbl = QLabel("COLOURS & THEMES", themeSection)
        theme_titleLbl.setFont(QFont(self.activeFont, 20, QFont.Weight.Bold))
        theme_titleLbl.setFixedHeight(46)
        theme_titleLbl.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        theme_titleLbl.setStyleSheet(sectionHeaderSS)
        theme_titleLbl.setAlignment(Qt.AlignmentFlag.AlignCenter)

        theme_selectContainer = QWidget(themeSection)
        theme_selectContainer.setFixedSize(310, 84)
        theme_selectContainer.setSizePolicy(QSizePolicy.Policy.Fixed, QSizePolicy.Policy.Fixed)
        theme_selectContainer.setStyleSheet("background: transparent; border: none;")

        theme_selectLayout = QHBoxLayout(theme_selectContainer)
        theme_selectLayout.setContentsMargins(8, 4, 8, 4)
        theme_selectLayout.setSpacing(6)
        theme_selectLayout.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)

        theme_iconLbl = QLabel()
        theme_icon = get_resolved_icon_path("icon_settings_theme.png")
        if theme_icon:
            pixmap = QPixmap(theme_icon)
            scaledPM = pixmap.scaled(QSize(64, 64), Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation)
            tintedPM = tint_pixmap(scaledPM, QColor(self.theme.card_project_text))
            theme_iconLbl.setPixmap(tintedPM)
        theme_iconLbl.setFixedSize(68, 68)
        theme_iconLbl.setAlignment(Qt.AlignmentFlag.AlignRight)
        theme_iconLbl.setStyleSheet("background: transparent; border: none;")

        theme_info = QVBoxLayout()
        theme_info.setContentsMargins(0, 0, 0, 0)
        theme_info.setSpacing(6)

        theme_lbl = QLabel("PRESETS")
        theme_lbl.setFont(QFont(self.activeFont, 16, QFont.Weight.Bold))
        theme_lbl.setAlignment(Qt.AlignmentFlag.AlignLeft)
        theme_lbl.setStyleSheet(f"color: {self.theme.core_text}; background: transparent; border: none; outline: none;")

        theme_dropdown = CustomDropdown(controller=self.controller, parent=theme_selectContainer)
        theme_dropdown.setFixedWidth(200)
        theme_dropdown.setFont(QFont(self.activeFont, 10, QFont.Weight.Bold))
        theme_dropdown.addItems(Themes.AVAILABLE_THEMES.keys())
        if getattr(self.controller, "_popup_style", None) is not None:
            theme_dropdown.view().setStyle(getattr(self.controller, "_popup_style", None))
        current_idx = theme_dropdown.findText(self.theme.name)
        if current_idx >= 0:
            theme_dropdown.blockSignals(True)
            theme_dropdown.setCurrentIndex(current_idx)
            theme_dropdown.blockSignals(False)
        theme_dropdown.currentTextChanged.connect(self.controller.apply_theme)

        theme_info.addWidget(theme_lbl)
        theme_info.addWidget(theme_dropdown)

        theme_selectLayout.addWidget(theme_iconLbl)
        theme_selectLayout.addLayout(theme_info)

        # Colour Hexes
        self.active_theme = self.controller.current_theme

        theme_colourTabs = CustomTabWidget(controller=self.controller)
        theme_colourTabs.setMaximumWidth(450)

        tab_spacing = 10

        theme_tab_core = QScrollArea()
        theme_tab_coreScroll = QWidget(theme_tab_core)
        theme_tab_coreScroll.setStyleSheet("background: transparent; border: none;")
        theme_tab_coreLayout = QVBoxLayout(theme_tab_coreScroll)
        theme_tab_coreLayout.setSpacing(tab_spacing)
        theme_tab_coreLayout.setContentsMargins(15, 10, 15, 10)

        theme_tab_states = QScrollArea()
        theme_tab_statesScroll = QWidget(theme_tab_states)
        theme_tab_statesScroll.setStyleSheet("background: transparent; border: none;")
        theme_tab_statesLayout = QVBoxLayout(theme_tab_statesScroll)
        theme_tab_statesLayout.setSpacing(tab_spacing)
        theme_tab_statesLayout.setContentsMargins(15, 10, 15, 10)

        theme_tab_side = QScrollArea()
        theme_tab_sideScroll = QWidget(theme_tab_side)
        theme_tab_sideScroll.setStyleSheet("background: transparent; border: none;")
        theme_tab_sideLayout = QVBoxLayout(theme_tab_sideScroll)
        theme_tab_sideLayout.setSpacing(tab_spacing)
        theme_tab_sideLayout.setContentsMargins(15, 10, 15, 10)

        theme_tab_sbars = QScrollArea()
        theme_tab_sbarsScroll = QWidget(theme_tab_sbars)
        theme_tab_sbarsScroll.setStyleSheet("background: transparent; border: none;")
        theme_tab_sbarsLayout = QVBoxLayout(theme_tab_sbarsScroll)
        theme_tab_sbarsLayout.setSpacing(tab_spacing)
        theme_tab_sbarsLayout.setContentsMargins(15, 10, 15, 10)

        theme_tab_proj = QScrollArea()
        theme_tab_projScroll = QWidget(theme_tab_proj)
        theme_tab_projScroll.setStyleSheet("background: transparent; border: none;")
        theme_tab_projLayout = QVBoxLayout(theme_tab_projScroll)
        theme_tab_projLayout.setSpacing(tab_spacing)
        theme_tab_projLayout.setContentsMargins(15, 10, 15, 10)

        for tab, scrollable in (
            (theme_tab_core,   theme_tab_coreScroll),
            (theme_tab_states, theme_tab_statesScroll),
            (theme_tab_side,   theme_tab_sideScroll),
            (theme_tab_sbars,  theme_tab_sbarsScroll),
            (theme_tab_proj,   theme_tab_projScroll)
        ):
            tab.setWidgetResizable(True)
            tab.setFrameShape(QFrame.Shape.NoFrame)
            tab.setStyleSheet("QScrollArea { background: transparent; border: none; }")
            tab.viewport().setStyleSheet("background: transparent; border: none;")
            tab.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
            tab.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
            scrollbar = RoundedScrollBar(Qt.Orientation.Vertical, parent=tab, controller=self.controller)
            scrollbar.setFixedWidth(14)
            scrollbar.setStyle(self.controller._popup_style)
            scrollbar.setStyleSheet("background: transparent; border: none;")
            scrollable.setSizePolicy(QSizePolicy.Policy.Minimum, QSizePolicy.Policy.Fixed)
            scrollable.setStyleSheet("background: transparent; border: none; outline: none;")
            tab.setVerticalScrollBar(scrollbar)

        # Core Tab Items
        self.populateRow(theme_tab_coreScroll, Themes.ThemeItems.CORE, theme_tab_coreLayout)
        self.populateRow(theme_tab_statesScroll, Themes.ThemeItems.STATES, theme_tab_statesLayout)
        self.populateRow(theme_tab_sideScroll, Themes.ThemeItems.SIDEBAR, theme_tab_sideLayout)
        self.populateRow(theme_tab_sbarsScroll, Themes.ThemeItems.SCROLLBAR, theme_tab_sbarsLayout)
        self.populateRow(theme_tab_projScroll, Themes.ThemeItems.DATACARDS, theme_tab_projLayout)

        theme_tab_core.setWidget(theme_tab_coreScroll)
        theme_tab_states.setWidget(theme_tab_statesScroll)
        theme_tab_side.setWidget(theme_tab_sideScroll)
        theme_tab_sbars.setWidget(theme_tab_sbarsScroll)
        theme_tab_proj.setWidget(theme_tab_projScroll)

        theme_colourTabs.addTab(theme_tab_core, "CORE")
        theme_colourTabs.addTab(theme_tab_states, "STATES")
        theme_colourTabs.addTab(theme_tab_side, "SIDEBAR")
        theme_colourTabs.addTab(theme_tab_sbars, "SCROLLBARS")
        theme_colourTabs.addTab(theme_tab_proj, "DATA CARDS")

        themeSectionLayout.addWidget(theme_titleLbl, 0)
        themeSectionLayout.addWidget(theme_selectContainer, 0, Qt.AlignmentFlag.AlignHCenter)
        themeSectionLayout.addWidget(theme_colourTabs, 0, Qt.AlignmentFlag.AlignHCenter)

        # Accessibility
        righthandSections = QVBoxLayout()
        accessSection = QWidget(self)
        accessSection.setObjectName("accessSection")
        accessSection.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
        accessSection.setStyleSheet(make_section_ss("accessSection"))
        accessSectionLayout = QVBoxLayout(accessSection)
        accessSectionLayout.setContentsMargins(20, 20, 20, 20)

        access_titleLbl = QLabel("ACCESSIBILITY", accessSection)
        access_titleLbl.setFont(QFont(self.activeFont, 20, QFont.Weight.Bold))
        access_titleLbl.setFixedHeight(46)
        access_titleLbl.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        access_titleLbl.setStyleSheet(sectionHeaderSS)
        access_titleLbl.setAlignment(Qt.AlignmentFlag.AlignCenter)

        accessSectionLayout.addWidget(access_titleLbl)
        accessSectionLayout.addStretch(1)

        # File Handling Section
        fileSection = QWidget(self)
        fileSection.setObjectName("fileSection")
        fileSection.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
        fileSection.setStyleSheet(make_section_ss("fileSection"))
        fileSectionLayout = QVBoxLayout(fileSection)
        fileSectionLayout.setContentsMargins(20, 20, 20, 20)

        file_titleLbl = QLabel("FILE HANDLING", fileSection)
        file_titleLbl.setFont(QFont(self.activeFont, 20, QFont.Weight.Bold))
        file_titleLbl.setFixedHeight(46)
        file_titleLbl.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        file_titleLbl.setStyleSheet(sectionHeaderSS)
        file_titleLbl.setAlignment(Qt.AlignmentFlag.AlignCenter)

        fileSectionLayout.addWidget(file_titleLbl)
        fileSectionLayout.addStretch(1)

        righthandSections.addWidget(accessSection)
        righthandSections.addWidget(fileSection)
        mainLayout.addWidget(themeSection)
        mainLayout.addLayout(righthandSections)

    def build_colour_bubbles(self, attr_name: str, parent_widget: Optional[QWidget] = None) -> list[QWidget]:
        val = getattr(self.theme, attr_name, None)
        circle_size = 50
        grad_circle_size = 36

        if isinstance(val, Themes.GradientColourLayer):
            grad_css = (
                f"background: qlineargradient(x1:0, y1:0, x2:1, y2:1, "
                f"stop:0.2 {val.hex1}, stop:0.8 {val.hex2});"
            )
            return [
                ColourBubble(grad_css, "", controller=self.controller, circle_size=grad_circle_size, parent=parent_widget),
                ColourBubble(f"background-color: {val.hex1};", val.hex1, controller=self.controller, circle_size=circle_size, parent=parent_widget),
                ColourBubble(f"background-color: {val.hex2};", val.hex2, controller=self.controller, circle_size=circle_size, parent=parent_widget),
            ]

        hex_val = val if isinstance(val, str) and val else "transparent"
        return [
            ColourBubble.make_blank_bubble_slot(circle_size=grad_circle_size, parent=parent_widget),
            ColourBubble.make_blank_bubble_slot(circle_size=circle_size, parent=parent_widget),
            ColourBubble(f"background-color: {hex_val};", hex_val, controller=self.controller, circle_size=circle_size, parent=parent_widget),
        ]

    def populateRow(self, parent, dict, target_layout):
        for attr, name in dict.items():
            row = QHBoxLayout()
            row.setSpacing(6)
            for bubble in self.build_colour_bubbles(attr, parent):
                row.addWidget(bubble)
            
            space = QSpacerItem(12, 12)
            lbl = QLabel(name + "\n")
            lbl.setFixedWidth(110)
            lbl.setWordWrap(True)
            lbl.setFont(QFont(self.activeFont, 10, QFont.Weight.Bold))
            lbl.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)
            lbl.setStyleSheet(f"color: {self.theme.core_text}; background: transparent; border: none; outline: none;")
            row.addSpacerItem(space)
            row.addWidget(lbl, 0, Qt.AlignmentFlag.AlignVCenter)
            row.addStretch()
            target_layout.addLayout(row)

        target_layout.addStretch()

# SETTINGS
#   Hints (On / Off)
#      def checkHint(widget):
#          if "HINT_" in widget.objectName():
#              # Do not add to content stack
#   Animations (On / Off)]
#   Animation Speed (Slider from 0.25s to 2s) (only available if Animations are on)
#   JSON Save path
#   Theme (Choose from Stock / Custom)