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

class TagsPage(QWidget):
    def __init__(self, controller):
        super().__init__()
        self.controller = controller
        self.activeFont = self.controller.activeJetFamFont
        self.theme = self.controller.current_theme

        self.viewContainer = QWidget(self)
        self.viewContainer.setStyleSheet(
            f"background: qlineargradient(x1:0, y1:0, x2:1, y2:1, stop:0 {self.theme.core_bg_main.hex1}, stop:1 {self.theme.core_bg_main.hex2});"
            f"border-right: 4px solid black;"
        )

        baseLayout = QVBoxLayout(self)
        baseLayout.setContentsMargins(0, 0, 0, 0)
        baseLayout.addWidget(self.viewContainer)

        contentLayout = QVBoxLayout(self.viewContainer)
        label = QLabel("Tags Management View", self.viewContainer)
        label.setFont(QFont(self.activeFont, 20, QFont.Weight.Bold))
        label.setStyleSheet("color: white; border: none; background: transparent;")
        label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        contentLayout.addWidget(label)