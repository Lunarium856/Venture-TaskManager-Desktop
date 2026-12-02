import Themes, Protocols
from typing import Optional
from CustomWidgets import HoverButton, CustomDropdown, SmoothGradientWidget, _NoFocusRectStyle, get_resolved_icon_path, tint_pixmap
from PyQt6.QtCore import Qt, QEvent, QPoint, QSize
from PyQt6.QtWidgets import QApplication, QWidget, QLabel, QSizePolicy, QTabWidget, QVBoxLayout, QHBoxLayout, QGridLayout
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

        self._popup_style = _NoFocusRectStyle(QApplication.style())

        # Colours & Themes section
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
        theme_dropdown.view().setStyle(self._popup_style)
        theme_dropdown.view().window().setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground, True)

        theme_info.addWidget(theme_lbl)
        theme_info.addWidget(theme_dropdown)

        theme_selectLayout.addWidget(theme_iconLbl)
        theme_selectLayout.addLayout(theme_info)

        themeSectionLayout.addWidget(theme_titleLbl, 0)
        themeSectionLayout.addWidget(theme_selectContainer, 0, Qt.AlignmentFlag.AlignHCenter)
        themeSectionLayout.addStretch(1)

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