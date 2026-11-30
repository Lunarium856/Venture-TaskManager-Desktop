import Themes, Protocols
from typing import Optional
from CustomWidgets import HoverButton, SmoothGradientWidget, DueTasksPopup
from PyQt6.QtCore import Qt, QEvent, QPoint
from PyQt6.QtWidgets import (
    QWidget, QLabel,
    QVBoxLayout, QHBoxLayout, QGridLayout
)
from PyQt6.QtGui import QFont
import datetime
from Menu_ProjectList import load_projects_from_json

class AboutPage(QWidget):
    def __init__(self, controller):
        super().__init__()
        self.controller = controller
        self.activeFont = self.controller.activeJetFamFont
        self.theme = self.controller.current_theme

        self.viewContainer = QWidget(self)
        self.viewContainer.setStyleSheet(
            f"background: qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 {self.theme.core_bg_side.hex1}, stop:1 {self.theme.core_bg_side.hex2});"
            f"border: none;"
        )

        baseLayout = QVBoxLayout(self)
        baseLayout.setContentsMargins(0, 0, 0, 0)
        baseLayout.addWidget(self.viewContainer)

        contentLayout = QVBoxLayout(self.viewContainer)
        label = QLabel("About View", self.viewContainer)
        label.setFont(QFont(self.activeFont, 20, QFont.Weight.Bold))
        label.setStyleSheet("color: white; border: none; background: transparent;")
        label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        contentLayout.addWidget(label)