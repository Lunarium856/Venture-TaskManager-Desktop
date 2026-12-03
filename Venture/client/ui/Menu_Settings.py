import Themes, Protocols
from typing import Optional
from CustomWidgets import (
    HoverButton, CustomDropdown, ColourBubble, 
    SmoothGradientWidget, RoundedScrollBar, _NoFocusRectStyle, 
    get_resolved_icon_path, tint_pixmap)
from PyQt6.QtCore import Qt, QEvent, QPoint, QSize
from PyQt6.QtWidgets import QApplication, QFrame, QWidget, QLabel, QSizePolicy, QTabWidget, QVBoxLayout, QHBoxLayout, QGridLayout, QScrollArea
from PyQt6.QtGui import QColor, QFont, QPixmap, QIcon

class SettingsPage(QWidget):
    def __init__(self, controller):
        super().__init__()
        self.controller = controller
        self.activeFont = self.controller.activeJetFamFont
        self.animator = self.controller.animator
        self.theme = self.controller.current_theme
        self.json_handler = self.controller.json_handler

        # Page base
        self.viewContainer = SmoothGradientWidget(
            self.theme.core_bg_main.hex1,
            self.theme.core_bg_main.hex2,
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
        sectionSS = (
            f"color: {self.theme.core_widgets_gentext};"
            f"background-color: {self.theme.core_bg_lists if self.theme.core_bg_lists else 'rgba(10, 10, 10, 0.5)'};"
            f"border: none; border-radius: 40px;"
        )
        sectionHeaderSS = (
            f"color: {self.theme.core_widgets_gentext};"
            f"background: qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 {self.theme.core_tertiary_bg.hex1}, stop:1 {self.theme.core_tertiary_bg.hex2});"
            f"border: 3px solid {self.theme.core_widgets_border}; border-radius: 20px; outline: none;"
        )

        # Colours & Themes section
        def build_colour_bubbles(attr_name: str, parent_widget: Optional[QWidget] = None) -> list[QWidget]:
            val = getattr(self.theme, attr_name, None)
            circle_size = 80
            grad_circle_size = 64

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
                ColourBubble.make_blank_bubble_slot(circle_size=circle_size, parent=parent_widget),
                ColourBubble.make_blank_bubble_slot(circle_size=circle_size, parent=parent_widget),
                ColourBubble(f"background-color: {hex_val};", hex_val, controller=self.controller, circle_size=circle_size, parent=parent_widget),
            ]
        
        themeSection = QWidget(self)
        themeSection.setStyleSheet(sectionSS)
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
            tintedPM = tint_pixmap(scaledPM, QColor(self.theme.project_text))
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
        theme_lbl.setStyleSheet(f"color: {self.theme.core_widgets_gentext}; background: transparent; border: none; outline: none;")

        theme_dropdown = CustomDropdown(controller=self.controller, parent=theme_selectContainer)
        theme_dropdown.setFixedWidth(200)
        theme_dropdown.setFont(QFont(self.activeFont, 10, QFont.Weight.Bold))
        theme_dropdown.addItems(Themes.AVAILABLE_THEMES.keys())
        if getattr(self.controller, "_popup_style", None) is not None:
            theme_dropdown.view().setStyle(getattr(self.controller, "_popup_style", None))
        theme_dropdown.view().window().setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground, True)

        theme_info.addWidget(theme_lbl)
        theme_info.addWidget(theme_dropdown)

        theme_selectLayout.addWidget(theme_iconLbl)
        theme_selectLayout.addLayout(theme_info)

        # Colour Hexes
        self.active_theme = self.controller.current_theme

        theme_colourTabs = QTabWidget()
        theme_colourTabs.setTabPosition(QTabWidget.TabPosition.West)
        theme_colourTabs.setMovable(False)
        theme_colourTabs.setTabsClosable(False)
        theme_colourTabs.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        theme_colourTabs.setStyleSheet(
            f"QTabWidget::pane {{"
            f"  background: qlineargradient(x1:0, y1:0, x2:1, y2:1, stop:0.2 {self.theme.core_neutral_bg.hex1}, stop:0.8 {self.theme.core_neutral_bg.hex2});"
            f"  border: none;"
            f"  border-top-right-radius: 10px;"
            f"  border-bottom-left-radius: 10px;"
            f"  border-bottom-right-radius: 10px;"
            f"}}"
            f"QTabBar::tab:left {{"
            f"  color: {self.theme.core_widgets_gentext};"
            f"  background: {self.theme.core_neutral_bg.hex1};"
            f"  border: 2px solid transparent;"
            f"  border-radius: 10px;"
            f"  padding: 10px;"
            f"  margin-bottom: 4px;"
            f"}}"
            f"QTabBar::tab:left:hover {{"
            f"  border: 2px solid {self.theme.core_widgets_border};"
            f"}}"
            f"QTabBar::tab:left:selected {{"
            f"  color: {self.theme.core_widgets_btntext};"
            f"  background: qlineargradient(x1:0, y1:0, x2:1, y2:1, stop:0.2 {self.theme.core_pos_bg.hex1}, stop:0.8 {self.theme.core_pos_bg.hex2});"
            f"  border: 2px solid {self.theme.core_pos_border};"
            f"}}"
        )

        theme_tab_main = QScrollArea()
        theme_tab_mainScrollable = QWidget(theme_tab_main)
        theme_tab_mainScrollable.setStyleSheet("background: transparent; border: none")
        theme_tab_mainLayout = QVBoxLayout(theme_tab_mainScrollable)

        theme_tab_states = QScrollArea()
        theme_tab_statesScrollable = QWidget(theme_tab_states)
        theme_tab_statesScrollable.setStyleSheet("background: transparent; border: none")
        theme_tab_statesLayout = QVBoxLayout(theme_tab_statesScrollable)
        # theme_tab_statesLayout.addLayout()

        theme_tab_projects = QScrollArea()
        theme_tab_projectsScrollable = QWidget(theme_tab_projects)
        theme_tab_projectsScrollable.setStyleSheet("background: transparent; border: none")
        theme_tab_projectsLayout = QVBoxLayout(theme_tab_projectsScrollable)
        # theme_tab_projectsLayout.addLayout()

        for tab in (theme_tab_main, theme_tab_states, theme_tab_projects):
            tab.setWidgetResizable(True)
            tab.setFrameShape(QFrame.Shape.NoFrame)
            tab.setStyleSheet("background: transparent; border: none")
            tab.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOn)
            tab.setVerticalScrollBar(RoundedScrollBar(Qt.Orientation.Vertical, parent=tab, controller=self.controller))

        theme_tab_main_rowmain = QHBoxLayout()
        theme_tab_mainLayout.addLayout(theme_tab_main_rowmain)
        for bubble in build_colour_bubbles("core_bg_side", theme_tab_mainScrollable):
            theme_tab_main_rowmain.addWidget(bubble)

        theme_tab_main_rowcard = QHBoxLayout()
        theme_tab_mainLayout.addLayout(theme_tab_main_rowcard)
        for bubble in build_colour_bubbles("core_bg_side", theme_tab_mainScrollable):
            theme_tab_main_rowcard.addWidget(bubble)

        theme_tab_main.setWidget(theme_tab_mainScrollable)
        theme_tab_states.setWidget(theme_tab_statesScrollable)
        theme_tab_projects.setWidget(theme_tab_projectsScrollable)

        theme_colourTabs.addTab(theme_tab_main, "MAIN")
        theme_colourTabs.addTab(theme_tab_states, "STATES")
        theme_colourTabs.addTab(theme_tab_projects, "PROJECTS")

        themeSectionLayout.addWidget(theme_titleLbl, 0)
        themeSectionLayout.addWidget(theme_selectContainer, 0, Qt.AlignmentFlag.AlignHCenter)
        themeSectionLayout.addWidget(theme_colourTabs)

        # Accessibility
        righthandSections = QVBoxLayout()
        accessSection = QWidget(self)
        accessSection.setStyleSheet(sectionSS)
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
        fileSection.setStyleSheet(sectionSS)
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



# SETTINGS
#   Hints (On / Off)
#      def checkHint(widget):
#          if "HINT_" in widget.objectName():
#              # Do not add to content stack
#   Animations (On / Off)]
#   Animation Speed (Slider from 0.25s to 2s) (only available if Animations are on)
#   JSON Save path
#   Theme (Choose from Stock / Custom)