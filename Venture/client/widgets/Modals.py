from PyQt6.QtCore import * 
from PyQt6.QtWidgets import (
    QFrame, QWidget, QLabel, QStyle, 
    QSizePolicy, QVBoxLayout, QHBoxLayout, QGridLayout,
    QTextEdit, QLineEdit, QComboBox, QMessageBox,
    QGraphicsOpacityEffect
)
from PyQt6.QtCore import Qt, QEvent, QTimer
from PyQt6.QtGui import QFont
from DataModels import Weight
from typing import Optional
from CustomWidgets import HoverButton, IconPickerPopup
import Themes
import os, calendar, datetime

# Modal Overlays
class CreateProjectOverlay(QWidget):
    """Modal overlay for creating projects"""
    def __init__(self, parent=None, animator=None, activeFont=None, title="CREATE NEW PROJECT", on_create_callback=None, controller=None):
        super().__init__(parent)
        self.animator = animator
        self.activeFont = activeFont if activeFont else "Arial"
        self.on_create_callback = on_create_callback
        self.controller = controller
        self.theme = controller.current_theme

        self.selected_icon = "icon_settings_anim.png"
        self.icon_popup: Optional[IconPickerPopup] = None

        self.is_submitting = False
        self.effect = QGraphicsOpacityEffect(self)
        self.setGraphicsEffect(self.effect)
        self.effect.setOpacity(0.0)

        if self.parent():
            self.setGeometry(self.parent().rect())
            self.parent().installEventFilter(self)

        self.backdrop = QWidget(self)
        self.backdrop.setGeometry(self.rect())
        self.backdrop.setStyleSheet("background-color: rgba(0, 0, 0, 128);")

        self.dialogBox = QWidget(self)
        self.dialogBox.setFixedSize(560, 420)
        self.updateDialogPosition()
        self.dialogBox.setStyleSheet(
            "QWidget {"
            f"    background: qlineargradient(x1:0, y1:0, x2:1, y2:1, stop:0 {self.theme.project_bg.hex1}, stop:1 {self.theme.project_bg.hex2});"
            f"    border: 4px solid {self.theme.project_border};"
            f"    border-radius: 20px;"
            "}"
        )

        dialogLayout = QVBoxLayout(self.dialogBox)
        dialogLayout.setContentsMargins(25, 25, 25, 25)
        dialogLayout.setSpacing(15)

        label_font = QFont(self.activeFont, 11, QFont.Weight.Bold)

        # Name Field
        nameLayout = QHBoxLayout()
        nameLabel = QLabel("PROJECT NAME")
        nameLabel.setFont(label_font)
        nameLabel.setFixedWidth(130)
        nameLabel.setStyleSheet(f"color: {self.theme.core_widgets_gentext}; border: none; background: transparent;")
        self.nameInput = QLineEdit()
        self.nameInput.setFont(label_font)
        self.nameInput.setStyleSheet(
            f"background-color: qlineargradient(x1:0, y1:0, x2:1, y2:1, stop:0.2 {self.theme.core_bg_widgets.hex1}, stop:0.8 {self.theme.core_bg_widgets.hex2});"
            f"border: 3px solid {self.theme.core_widgets_border};"
            f"border-radius: 10px; padding: 5px; font-size: 12px; color: {self.theme.core_widgets_gentext};"
        )
        nameLayout.addWidget(nameLabel)
        nameLayout.addWidget(self.nameInput)
        dialogLayout.addLayout(nameLayout)

        # Deadline Field
        deadlineLayout = QHBoxLayout()
        deadlineLabel = QLabel("DEADLINE")
        deadlineLabel.setFont(label_font)
        deadlineLabel.setFixedWidth(130)
        deadlineLabel.setStyleSheet(f"color: {self.theme.core_widgets_gentext}; border: none; background: transparent;")

        deadlineWidget = QWidget()
        deadlineWidget.setStyleSheet("background: transparent; border: none;")
        deadlineComboLayout = QHBoxLayout(deadlineWidget)
        deadlineComboLayout.setContentsMargins(0, 0, 0, 0)
        deadlineComboLayout.setSpacing(10)

        dropdownStyle = (
            f"QComboBox {{"
            f"    background: qlineargradient(x1:0, y1:0, x2:1, y2:1, stop:0.2 {self.theme.core_bg_widgets.hex1}, stop:0.8 {self.theme.core_bg_widgets.hex2});"
            f"    color: {self.theme.core_widgets_gentext}; outline: none;"
            f"    border: 3px solid {self.theme.core_widgets_border}; border-radius: 10px; padding: 5px 10px;"
            f"}}"
            f"QComboBox::drop-down {{"
            f"    subcontrol-origin: padding;"
            f"    subcontrol-position: top right;"
            f"    width: 28px;"
            f"    border-left: 2px solid {self.theme.core_widgets_border};"
            f"    border-top-right-radius: 7px;"
            f"    border-bottom-right-radius: 7px;"
            f"    background: transparent;"
            f"}}"
            f"QComboBox::down-arrow {{"
            f"    image: none;"
            f"    border-left: 5px solid transparent;"
            f"    border-right: 5px solid transparent;"
            f"    border-top: 6px solid {self.theme.core_widgets_gentext};"
            f"    margin-right: 2px;"
            f"}}"
            f"QComboBox QAbstractItemView {{"
            f"    background: qlineargradient(x1:0, y1:0, x2:1, y2:1, stop:0.2 {self.theme.core_bg_widgets.hex1}, stop:0.8 {self.theme.core_bg_widgets.hex2});"
            f"    color: {self.theme.core_widgets_gentext};"
            f"    border: 3px solid {self.theme.core_widgets_border};"
            f"    border-radius: 10px;"
            f"    selection-background-color: {self.theme.core_pos_bg.hex1};"
            f"    selection-color: {self.theme.core_widgets_btntext};"
            f"    outline: none;"
            f"    padding: 4px;"
            f"}}"
            f"QComboBox QAbstractItemView QScrollBar:vertical {{"
            f"    background: {getattr(self.theme, 'scroll_track', '#1a1a1a')};"
            f"    width: 10px;"
            f"    margin: 4px 2px 4px 2px;"
            f"    border-radius: 5px;"
            f"    border: 1px solid {getattr(self.theme, 'scroll_border', '#333333')};"
            f"}}"
            f"QComboBox QAbstractItemView QScrollBar::handle:vertical {{"
            f"    background: {getattr(self.theme, 'scroll_handle', '#4a4a4a')};"
            f"    border-radius: 4px;"
            f"    min-height: 20px;"
            f"}}"
            f"QComboBox QAbstractItemView QScrollBar::handle:vertical:hover {{"
            f"    background: {getattr(self.theme, 'scroll_handle_hover', '#6a6a6a')};"
            f"}}"
            f"QComboBox QAbstractItemView QScrollBar::add-line:vertical, "
            f"QComboBox QAbstractItemView QScrollBar::sub-line:vertical {{"
            f"    height: 0px;"
            f"    background: none;"
            f"}}"
        )

        self.monthDropdown = QComboBox()
        self.monthDropdown.addItems(["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"])
        self.monthDropdown.setFont(label_font)
        self.monthDropdown.setStyleSheet(dropdownStyle)

        self.dayDropdown = QComboBox()
        self.dayDropdown.setFont(label_font)
        self.dayDropdown.setStyleSheet(dropdownStyle)

        self.yearDropdown = QComboBox()
        current_year = datetime.date.today().year
        years = [str(y) for y in range(current_year, current_year + 11)]
        self.yearDropdown.addItems(years)
        self.yearDropdown.setFont(label_font)
        self.yearDropdown.setStyleSheet(dropdownStyle)

        deadlineComboLayout.addWidget(self.monthDropdown, 2)
        deadlineComboLayout.addWidget(self.dayDropdown, 1)
        deadlineComboLayout.addWidget(self.yearDropdown, 2)

        deadlineLayout.addWidget(deadlineLabel, alignment=Qt.AlignmentFlag.AlignTop)
        deadlineLayout.addWidget(deadlineWidget, 1)
        dialogLayout.addLayout(deadlineLayout)

        self.monthDropdown.currentIndexChanged.connect(self.updateDaysInMonth)
        self.yearDropdown.currentIndexChanged.connect(self.updateDaysInMonth)
        self.updateDaysInMonth()

        defaultDeadline = (datetime.date.today() + datetime.timedelta(days=3)).isoformat()
        self.set_initial_date(defaultDeadline)

        # Description Field
        descLayout = QHBoxLayout()
        descLabel = QLabel("DESCRIPTION")
        descLabel.setFont(label_font)
        descLabel.setFixedWidth(130)
        descLabel.setStyleSheet(f"color: {self.theme.core_widgets_gentext}; border: none; background: transparent;")
        self.descInput = QTextEdit()
        self.descInput.setFont(label_font)
        self.descInput.setFixedHeight(75)
        self.descInput.setStyleSheet(
            f"background-color: qlineargradient(x1:0, y1:0, x2:1, y2:1, stop:0.2 {self.theme.core_bg_widgets.hex1}, stop:0.8 {self.theme.core_bg_widgets.hex2});"
            f"border: 3px solid {self.theme.core_widgets_border}; border-radius: 10px; padding: 5px; font-size: 12px; color: {self.theme.core_widgets_gentext};"
        )
        descLayout.addWidget(descLabel, alignment=Qt.AlignmentFlag.AlignTop)
        descLayout.addWidget(self.descInput)
        dialogLayout.addLayout(descLayout)

        iconLayout = QHBoxLayout()
        iconLabel = QLabel("ICON")
        iconLabel.setFont(label_font)
        iconLabel.setFixedWidth(130)
        iconLabel.setStyleSheet(f"color: {self.theme.core_widgets_gentext}; border: none; background: transparent;")

        self.iconPickerBtn = HoverButton("CHOOSE ICON", parent=self.dialogBox, animator=self.animator)
        self.iconPickerBtn.setFont(label_font)
        self.iconPickerBtn.setFixedHeight(36)
        self.iconPickerBtn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.iconPickerBtn.setStyleSheet(
            f"background: qlineargradient(x1:0, y1:0, x2:1, y2:1, stop:0.2 {self.theme.core_bg_widgets.hex1}, stop:0.8 {self.theme.core_bg_widgets.hex2});"
            f"color: {self.theme.core_widgets_gentext};"
            f"border: 3px solid {self.theme.core_widgets_border}; border-radius: 10px; padding: 4px 12px;"
        )
        self.iconPickerBtn.setHoverData(["border"], [self.theme.core_widgets_border], [self.theme.core_pos_border_hover])
        self.iconPickerBtn.clicked.connect(self.toggleIconPopup)

        iconLayout.addWidget(iconLabel)
        iconLayout.addWidget(self.iconPickerBtn)
        dialogLayout.addLayout(iconLayout)
        dialogLayout.addStretch()

        # Action Buttons
        bottomBtnLayout = QHBoxLayout()
        bottomBtnLayout.setSpacing(20)

        self.btnCreate = HoverButton("CREATE", parent=self.dialogBox, animator=self.animator)
        self.btnCreate.setFont(QFont(self.activeFont, 12, QFont.Weight.Bold))
        self.btnCreate.setFixedHeight(40)
        self.btnCreate.setStyleSheet(
            f"background: qlineargradient(x1:0, y1:0, x2:1, y2:1, stop:0.2 {self.theme.core_pos_bg.hex1}, stop:0.8 {self.theme.core_pos_bg.hex2});"
            f"color: {self.theme.core_widgets_btntext}; border: 3px solid {self.theme.core_pos_border}; border-radius: 18px;"
        )
        self.btnCreate.setHoverData(["border"], [self.theme.core_pos_border], [self.theme.core_pos_border_hover])
        self.btnCreate.clicked.connect(self.acceptOverlay)

        self.btnCancel = HoverButton("CANCEL", parent=self.dialogBox, animator=self.animator)
        self.btnCancel.setFont(QFont(self.activeFont, 12, QFont.Weight.Bold))
        self.btnCancel.setFixedHeight(40)
        self.btnCancel.setStyleSheet(
            f"background: qlineargradient(x1:0, y1:0, x2:1, y2:1, stop:0.2 {self.theme.core_neg_bg.hex1}, stop:0.8 {self.theme.core_neg_bg.hex2});"
            f"color: {self.theme.core_widgets_btntext}; border: 3px solid {self.theme.core_neg_border}; border-radius: 18px;"
        )
        self.btnCancel.setHoverData(["border"], [self.theme.core_neg_border], [self.theme.core_neg_border_hover])
        self.btnCancel.clicked.connect(self.rejectOverlay)

        bottomBtnLayout.addWidget(self.btnCreate)
        bottomBtnLayout.addWidget(self.btnCancel)
        dialogLayout.addLayout(bottomBtnLayout)

        self.show()
        self.fadeInAnim = self.animator.createAnimation(self, "opacity", 0.0, 1.0, duration=300)
        if self.fadeInAnim:
            self.fadeInAnim.start()

    def toggleIconPopup(self):
        if self.icon_popup is not None:
            try:
                self.icon_popup.close()
                self.icon_popup.deleteLater()
            except RuntimeError:
                pass
            self.icon_popup = None
            return

        icon_keys = IconPickerPopup.load_icons()
        self.icon_popup = IconPickerPopup(
            icon_keys=icon_keys,
            current_icon=self.selected_icon,
            on_select=self.onIconSelected,
            theme=self.theme,
            active_font=self.activeFont,
            animator=self.animator,
            controller=self.controller,
            parent=self,
            cols=3,
        )

        # Position beside the button, clamped inside the overlay
        margin = 12
        gap = 8
        btn_rect = QRect(self.iconPickerBtn.mapTo(self, QPoint(0, 0)), self.iconPickerBtn.size())
        popup_w = self.icon_popup.width()
        popup_h = self.icon_popup.height()

        right_x = btn_rect.right() + gap
        left_x = btn_rect.left() - gap - popup_w

        if right_x + popup_w <= self.width() - margin:
            px = right_x
        elif left_x >= margin:
            px = left_x
        else:
            px = max(margin, min(right_x, self.width() - popup_w - margin))

        py = max(margin, min(btn_rect.center().y() - popup_h // 2, self.height() - popup_h - margin))
        self.icon_popup.move(px, py)
        self.icon_popup.raise_()
        self.icon_popup.show()

    def onIconSelected(self, icon_key: str):
        self.selected_icon = icon_key
        stem = os.path.splitext(os.path.basename(icon_key))[0]
        parts = stem.split("_")
        label = parts[-1] if parts else stem
        self.iconPickerBtn.setText(label.upper())
        self.icon_popup = None

    def updateDaysInMonth(self):
        """Sanitizes day options based on selected month and year (including leap years)."""
        try:
            month_idx = self.monthDropdown.currentIndex() + 1
            year = int(self.yearDropdown.currentText())
            _, num_days = calendar.monthrange(year, month_idx)
            
            current_day = self.dayDropdown.currentText()
            self.dayDropdown.blockSignals(True)
            self.dayDropdown.clear()
            day_items = [str(d) for d in range(1, num_days + 1)]
            self.dayDropdown.addItems(day_items)
            
            if current_day in day_items:
                self.dayDropdown.setCurrentText(current_day)
            else:
                self.dayDropdown.setCurrentIndex(min(len(day_items) - 1, int(current_day) - 1 if current_day.isdigit() else 0))
            self.dayDropdown.blockSignals(False)
        except Exception:
            pass

    def set_initial_date(self, deadline_str):
        """Sets combo boxes based on an existing deadline string."""
        if not deadline_str:
            return
        dt = None
        try:
            dt = datetime.date.fromisoformat(deadline_str)
        except ValueError:
            pass
        if not dt:
            try:
                dt = datetime.datetime.strptime(deadline_str, "%b %d %Y").date()
            except ValueError:
                pass
        if not dt:
            try:
                parts = deadline_str.split('/')
                if len(parts) == 3:
                    dt = datetime.date(int(parts[2]), int(parts[1]), int(parts[0]))
            except Exception:
                pass

        if dt:
            month_abbr = dt.strftime("%b")
            day_str = str(dt.day)
            year_str = str(dt.year)

            idx = self.monthDropdown.findText(month_abbr)
            if idx >= 0:
                self.monthDropdown.setCurrentIndex(idx)
            idx = self.yearDropdown.findText(year_str)
            if idx >= 0:
                self.yearDropdown.setCurrentIndex(idx)
            
            self.updateDaysInMonth()
            
            idx = self.dayDropdown.findText(day_str)
            if idx >= 0:
                self.dayDropdown.setCurrentIndex(idx)

    def get_deadline_values(self):
        """Converts dropdown values into readable string, ISO format, and date object."""
        month_str = self.monthDropdown.currentText()
        day_str = self.dayDropdown.currentText()
        year_str = self.yearDropdown.currentText()
        
        month_map = {"Jan": 1, "Feb": 2, "Mar": 3, "Apr": 4, "May": 5, "Jun": 6, 
                     "Jul": 7, "Aug": 8, "Sep": 9, "Oct": 10, "Nov": 11, "Dec": 12}
        month_num = month_map.get(month_str, 1)
        day_num = int(day_str) if day_str.isdigit() else 1
        year_num = int(year_str) if year_str.isdigit() else datetime.date.today().year

        try:
            dt_obj = datetime.date(year_num, month_num, day_num)
            readable_deadline = dt_obj.strftime("%b %d %Y")
            iso_deadline = dt_obj.isoformat()
        except ValueError:
            dt_obj = datetime.date.today()
            readable_deadline = dt_obj.strftime("%b %d %Y")
            iso_deadline = dt_obj.isoformat()

        return readable_deadline, iso_deadline, dt_obj

    def updateDialogPosition(self):
        parent_rect = self.parent().rect() if self.parent() else self.rect()
        box_x = (parent_rect.width() - self.dialogBox.width()) // 2
        box_y = (parent_rect.height() - self.dialogBox.height()) // 2
        self.dialogBox.move(box_x, box_y)

    def eventFilter(self, obj, event):
        if obj == self.parent() and event.type() == QEvent.Type.Resize:
            self.setGeometry(self.parent().rect())
            self.backdrop.setGeometry(self.rect())
            self.updateDialogPosition()
        return super().eventFilter(obj, event)

    def resizeEvent(self, event):
        super().resizeEvent(event)
        if self.parent():
            self.setGeometry(self.parent().rect())
        self.backdrop.setGeometry(self.rect())
        self.updateDialogPosition()

    def acceptOverlay(self):
        if self.is_submitting:
            return
        name = self.nameInput.text().strip()
        readable_deadline, iso_deadline, dt_obj = self.get_deadline_values()

        if dt_obj < datetime.date.today():
            QMessageBox.warning(self, "Invalid Deadline", "The deadline cannot be set to a date before the current date.")
            return

        deadline = iso_deadline
        desc = self.descInput.toPlainText().strip()
        if name and self.on_create_callback:
            self.is_submitting = True
            self.on_create_callback(name, deadline, desc, self.selected_icon)
            if self.controller and hasattr(self.controller, "showToast"):
                self.controller.showToast(f"Created project '{name}'", toast_type="success")
            QTimer.singleShot(250, lambda: setattr(self, 'is_submitting', False))
        self.closeOverlay()

    def rejectOverlay(self):
        self.closeOverlay()

    def closeOverlay(self):
        if self.parent():
            self.parent().removeEventFilter(self)
        self.fadeOutAnim = self.animator.createAnimation(self, "opacity", 1.0, 0.0, duration=300)
        if self.fadeOutAnim:
            self.fadeOutAnim.finished.connect(self.deleteLater)
            self.fadeOutAnim.start()
        else:
            self.deleteLater()
        if self.controller:
            self.controller.is_modal_active = False

class EditProjectOverlay(CreateProjectOverlay):
    """Modal for editing project name, deadline, and description"""
    def __init__(self, parent=None, animator=None, activeFont=None, project_instance=None, on_save_callback=None, controller=None):
        self.project_instance = project_instance
        self.on_save_callback = on_save_callback
        super().__init__(parent=parent, animator=animator, activeFont=activeFont, on_create_callback=None, controller=controller)
        
        if self.project_instance:
            self.nameInput.setText(self.project_instance.name)
            self.descInput.setPlainText(self.project_instance.desc)
            if hasattr(self.project_instance, 'deadline') and self.project_instance.deadline:
                self.set_initial_date(self.project_instance.deadline)
            if getattr(self.project_instance, 'icon', None):
                self.selected_icon = self.project_instance.icon
                if isinstance(self.selected_icon, str):
                    stem = os.path.splitext(os.path.basename(self.selected_icon))[0]
                    parts = stem.split("_")
                    label = parts[-1] if parts else stem
                    self.iconPickerBtn.setText(label.upper())
        self.btnCreate.setText("SAVE")

    def acceptOverlay(self):
        if self.is_submitting:
            return
        name = self.nameInput.text().strip()
        readable_deadline, iso_deadline, dt_obj = self.get_deadline_values()

        if dt_obj < datetime.date.today():
            QMessageBox.warning(self, "Invalid Deadline", "The deadline cannot be set to a date before the current date.")
            return

        deadline = iso_deadline
        desc = self.descInput.toPlainText().strip()
        if name and self.on_save_callback:
            self.is_submitting = True
            self.on_save_callback(name, deadline, desc, self.selected_icon)
            if self.controller and hasattr(self.controller, "showToast"):
                self.controller.showToast(f"Saved changes to '{name}'", toast_type="success")
            QTimer.singleShot(250, lambda: setattr(self, 'is_submitting', False))
        self.closeOverlay()

class AddTagsOverlay(CreateProjectOverlay):
    """Modal for editing the selected card's tags"""
    def __init__(self, parent=None, animator=None, activeFont=None, selected_card=None, on_save_callback=None, controller=None):
        self.selected_card = selected_card
        self.on_save_callback = on_save_callback
        super().__init__(parent=parent, animator=animator, activeFont=activeFont, on_create_callback=None, controller=controller)
        
        if not self.selected_card:
            return
        
        self.nameInput.setText(self.project_instance.name)
        self.descInput.setPlainText(self.project_instance.desc)
        if hasattr(self.project_instance, 'deadline') and self.project_instance.deadline:
            self.set_initial_date(self.project_instance.deadline)
        if getattr(self.project_instance, 'icon', None):
            self.selected_icon = self.project_instance.icon
            if isinstance(self.selected_icon, str):
                stem = os.path.splitext(os.path.basename(self.selected_icon))[0]
                parts = stem.split("_")
                label = parts[-1] if parts else stem
                self.iconPickerBtn.setText(label.upper())
        self.btnCreate.setText("SAVE")

    def acceptOverlay(self):
        if self.is_submitting:
            return
        name = self.nameInput.text().strip()
        readable_deadline, iso_deadline, dt_obj = self.get_deadline_values()

        if dt_obj < datetime.date.today():
            QMessageBox.warning(self, "Invalid Deadline", "The deadline cannot be set to a date before the current date.")
            return

        deadline = iso_deadline
        desc = self.descInput.toPlainText().strip()
        if name and self.on_save_callback:
            self.is_submitting = True
            self.on_save_callback(name, deadline, desc, self.selected_icon)
            if self.controller and hasattr(self.controller, "showToast"):
                self.controller.showToast(f"Saved changes to '{name}'", toast_type="success")
            QTimer.singleShot(250, lambda: setattr(self, 'is_submitting', False))
        self.closeOverlay()

class CreateTaskOverlay(QWidget):
    """Modal overlay for creating a new task with name, priority, and dropdown deadline fields"""
    def __init__(self, parent=None, animator=None, activeFont=None, title="CREATE TASK", is_subtask=False, on_create_callback=None, controller=None):
        super().__init__(parent)
        self.animator = animator
        self.activeFont = activeFont if activeFont else "Arial"
        self.is_subtask = is_subtask
        self.on_create_callback = on_create_callback
        self.controller = controller
        self.theme = controller.current_theme if controller and hasattr(controller, 'current_theme') else Themes.THEME_DEFAULT

        self.is_submitting = False
        self.effect = QGraphicsOpacityEffect(self)
        self.setGraphicsEffect(self.effect)
        self.effect.setOpacity(0.0)

        if self.parent():
            self.setGeometry(self.parent().rect())
            self.parent().installEventFilter(self)

        self.backdrop = QWidget(self)
        self.backdrop.setGeometry(self.rect())
        self.backdrop.setStyleSheet("background-color: rgba(0, 0, 0, 128);")

        self.dialogBox = QWidget(self)
        box_height = 290 if self.is_subtask else 400
        self.dialogBox.setFixedSize(560, box_height)
        self.updateDialogPosition()
        self.dialogBox.setStyleSheet(
            "QWidget {"
            f"    background: qlineargradient(x1:0, y1:0, x2:1, y2:1, stop:0 {self.theme.project_bg.hex1}, stop:1 {self.theme.project_bg.hex2});"
            f"    border: 4px solid {self.theme.project_border};"
            f"    border-radius: 20px;"
            "}"
        )

        dialogLayout = QVBoxLayout(self.dialogBox)
        dialogLayout.setContentsMargins(25, 25, 25, 25)
        dialogLayout.setSpacing(15)

        label_font = QFont(self.activeFont, 11, QFont.Weight.Bold)

        dropdownStyle = (
            f"QComboBox {{"
            f"    background: qlineargradient(x1:0, y1:0, x2:1, y2:1, stop:0.2 {self.theme.core_bg_widgets.hex1}, stop:0.8 {self.theme.core_bg_widgets.hex2});"
            f"    color: {self.theme.core_widgets_gentext}; outline: none;"
            f"    border: 3px solid {self.theme.core_widgets_border}; border-radius: 10px; padding: 5px 10px;"
            f"}}"
            f"QComboBox::drop-down {{"
            f"    subcontrol-origin: padding;"
            f"    subcontrol-position: top right;"
            f"    width: 28px;"
            f"    border-left: 2px solid {self.theme.core_widgets_border};"
            f"    border-top-right-radius: 7px;"
            f"    border-bottom-right-radius: 7px;"
            f"    background: transparent;"
            f"}}"
            f"QComboBox::down-arrow {{"
            f"    image: none;"
            f"    border-left: 5px solid transparent;"
            f"    border-right: 5px solid transparent;"
            f"    border-top: 6px solid {self.theme.core_widgets_gentext};"
            f"    margin-right: 2px;"
            f"}}"
            f"QComboBox QAbstractItemView {{"
            f"    background: qlineargradient(x1:0, y1:0, x2:1, y2:1, stop:0.2 {self.theme.core_bg_widgets.hex1}, stop:0.8 {self.theme.core_bg_widgets.hex2});"
            f"    color: {self.theme.core_widgets_gentext};"
            f"    border: 3px solid {self.theme.core_widgets_border};"
            f"    border-radius: 10px;"
            f"    selection-background-color: {self.theme.core_pos_bg.hex1};"
            f"    selection-color: {self.theme.core_widgets_btntext};"
            f"    outline: none;"
            f"    padding: 4px;"
            f"}}"
            f"QComboBox QAbstractItemView QScrollBar:vertical {{"
            f"    background: {getattr(self.theme, 'scroll_track', '#1a1a1a')};"
            f"    width: 10px;"
            f"    margin: 4px 2px 4px 2px;"
            f"    border-radius: 5px;"
            f"    border: 1px solid {getattr(self.theme, 'scroll_border', '#333333')};"
            f"}}"
            f"QComboBox QAbstractItemView QScrollBar::handle:vertical {{"
            f"    background: {getattr(self.theme, 'scroll_handle', '#4a4a4a')};"
            f"    border-radius: 4px;"
            f"    min-height: 20px;"
            f"}}"
            f"QComboBox QAbstractItemView QScrollBar::handle:vertical:hover {{"
            f"    background: {getattr(self.theme, 'scroll_handle_hover', '#6a6a6a')};"
            f"}}"
            f"QComboBox QAbstractItemView QScrollBar::add-line:vertical, "
            f"QComboBox QAbstractItemView QScrollBar::sub-line:vertical {{"
            f"    height: 0px;"
            f"    background: none;"
            f"}}"
        )

        # Modal Title
        titleLabel = QLabel(title)
        titleLabel.setFont(QFont(self.activeFont, 16, QFont.Weight.Bold))
        titleLabel.setAlignment(Qt.AlignmentFlag.AlignCenter)
        titleLabel.setStyleSheet(f"color: {self.theme.core_pos_bg.hex2}; border: none; background: transparent;")
        dialogLayout.addWidget(titleLabel)

        # Name Field
        nameLayout = QHBoxLayout()
        nameLabel = QLabel("TASK NAME")
        nameLabel.setFont(label_font)
        nameLabel.setFixedWidth(130)
        nameLabel.setStyleSheet(f"color: {self.theme.core_widgets_gentext}; border: none; background: transparent;")
        self.nameInput = QLineEdit()
        self.nameInput.setFont(label_font)
        self.nameInput.setStyleSheet(
            f"background-color: qlineargradient(x1:0, y1:0, x2:1, y2:1, stop:0.2 {self.theme.core_bg_widgets.hex1}, stop:0.8 {self.theme.core_bg_widgets.hex2});"
            f"border: 3px solid {self.theme.core_widgets_border};"
            f"border-radius: 10px; padding: 5px; font-size: 12px; color: {self.theme.core_widgets_gentext};"
        )
        nameLayout.addWidget(nameLabel)
        nameLayout.addWidget(self.nameInput)
        dialogLayout.addLayout(nameLayout)

        # Deadline Field (Omitted for Subtasks)
        if not self.is_subtask:
            deadlineLayout = QHBoxLayout()
            deadlineLabel = QLabel("DEADLINE")
            deadlineLabel.setFont(label_font)
            deadlineLabel.setFixedWidth(130)
            deadlineLabel.setStyleSheet(f"color: {self.theme.core_widgets_gentext}; border: none; background: transparent;")

            deadlineWidget = QWidget()
            deadlineWidget.setStyleSheet("background: transparent; border: none;")
            deadlineComboLayout = QHBoxLayout(deadlineWidget)
            deadlineComboLayout.setContentsMargins(0, 0, 0, 0)
            deadlineComboLayout.setSpacing(10)

            self.monthDropdown = QComboBox()
            self.monthDropdown.addItems(["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"])
            self.monthDropdown.setFont(label_font)
            self.monthDropdown.setStyleSheet(dropdownStyle)

            self.dayDropdown = QComboBox()
            self.dayDropdown.setFont(label_font)
            self.dayDropdown.setStyleSheet(dropdownStyle)

            self.yearDropdown = QComboBox()
            current_year = datetime.date.today().year
            years = [str(y) for y in range(current_year, current_year + 11)]
            self.yearDropdown.addItems(years)
            self.yearDropdown.setFont(label_font)
            self.yearDropdown.setStyleSheet(dropdownStyle)

            deadlineComboLayout.addWidget(self.monthDropdown, 2)
            deadlineComboLayout.addWidget(self.dayDropdown, 1)
            deadlineComboLayout.addWidget(self.yearDropdown, 2)

            deadlineLayout.addWidget(deadlineLabel, alignment=Qt.AlignmentFlag.AlignTop)
            deadlineLayout.addWidget(deadlineWidget, 1)
            dialogLayout.addLayout(deadlineLayout)

            self.monthDropdown.currentIndexChanged.connect(self.updateDaysInMonth)
            self.yearDropdown.currentIndexChanged.connect(self.updateDaysInMonth)
            self.updateDaysInMonth()

            defaultDeadline = (datetime.date.today() + datetime.timedelta(days=3)).isoformat()
            self.set_initial_date(defaultDeadline)

        # Priority Field
        weightLayout = QHBoxLayout()
        weightLabel = QLabel("PRIORITY")
        weightLabel.setFont(label_font)
        weightLabel.setFixedWidth(130)
        weightLabel.setStyleSheet(f"color: {self.theme.core_widgets_gentext}; border: none; background: transparent;")
        self.weightInput = QComboBox()
        self.weightInput.addItems(["LOW_PRIORITY", "MEDIUM_PRIORITY", "HIGH_PRIORITY"])
        self.weightInput.setFont(label_font)
        self.weightInput.setStyleSheet(dropdownStyle)
        weightLayout.addWidget(weightLabel)
        weightLayout.addWidget(self.weightInput)
        dialogLayout.addLayout(weightLayout)
        dialogLayout.addStretch()

        # Action Buttons
        bottomBtnLayout = QHBoxLayout()
        bottomBtnLayout.setSpacing(20)
        
        self.btnCreate = HoverButton("CREATE", parent=self.dialogBox, animator=self.animator)
        self.btnCreate.setFont(QFont(self.activeFont, 12, QFont.Weight.Bold))
        self.btnCreate.setFixedHeight(40)
        self.btnCreate.setStyleSheet(
            f"background: qlineargradient(x1:0, y1:0, x2:1, y2:1, stop:0.2 {self.theme.core_pos_bg.hex1}, stop:0.8 {self.theme.core_pos_bg.hex2});"
            f"color: {self.theme.core_widgets_btntext}; border: 3px solid {self.theme.core_pos_border}; border-radius: 18px;"
        )
        self.btnCreate.setHoverData(["border"], [self.theme.core_pos_border], [self.theme.core_pos_border_hover])
        self.btnCreate.clicked.connect(self.acceptOverlay)

        self.btnCancel = HoverButton("CANCEL", parent=self.dialogBox, animator=self.animator)
        self.btnCancel.setFont(QFont(self.activeFont, 12, QFont.Weight.Bold))
        self.btnCancel.setFixedHeight(40)
        self.btnCancel.setStyleSheet(
            f"background: qlineargradient(x1:0, y1:0, x2:1, y2:1, stop:0.2 {self.theme.core_neg_bg.hex1}, stop:0.8 {self.theme.core_neg_bg.hex2});"
            f"color: {self.theme.core_widgets_btntext}; border: 3px solid {self.theme.core_neg_border}; border-radius: 18px;"
        )
        self.btnCancel.setHoverData(["border"], [self.theme.core_neg_border], [self.theme.core_neg_border_hover])
        self.btnCancel.clicked.connect(self.rejectOverlay)

        bottomBtnLayout.addWidget(self.btnCreate)
        bottomBtnLayout.addWidget(self.btnCancel)
        dialogLayout.addLayout(bottomBtnLayout)

        self.show()
        self.fadeInAnim = self.animator.createAnimation(self, "opacity", 0.0, 1.0, duration=300)
        if self.fadeInAnim:
            self.fadeInAnim.start()

    def updateDaysInMonth(self):
        try:
            month_idx = self.monthDropdown.currentIndex() + 1
            year = int(self.yearDropdown.currentText())
            _, num_days = calendar.monthrange(year, month_idx)
            
            current_day = self.dayDropdown.currentText()
            self.dayDropdown.blockSignals(True)
            self.dayDropdown.clear()
            day_items = [str(d) for d in range(1, num_days + 1)]
            self.dayDropdown.addItems(day_items)
            
            if current_day in day_items:
                self.dayDropdown.setCurrentText(current_day)
            else:
                self.dayDropdown.setCurrentIndex(min(len(day_items) - 1, int(current_day) - 1 if current_day.isdigit() else 0))
            self.dayDropdown.blockSignals(False)
        except Exception:
            pass

    def set_initial_date(self, deadline_str):
        if not deadline_str or deadline_str == "No Deadline":
            return
        dt = None
        try:
            dt = datetime.date.fromisoformat(deadline_str)
        except ValueError:
            pass
        if not dt:
            try:
                dt = datetime.datetime.strptime(deadline_str, "%b %d %Y").date()
            except ValueError:
                pass
        if not dt:
            try:
                parts = deadline_str.split('/')
                if len(parts) == 3:
                    dt = datetime.date(int(parts[2]), int(parts[1]), int(parts[0]))
            except Exception:
                pass

        if dt:
            month_abbr = dt.strftime("%b")
            day_str = str(dt.day)
            year_str = str(dt.year)

            idx = self.monthDropdown.findText(month_abbr)
            if idx >= 0:
                self.monthDropdown.setCurrentIndex(idx)
            idx = self.yearDropdown.findText(year_str)
            if idx >= 0:
                self.yearDropdown.setCurrentIndex(idx)
            
            self.updateDaysInMonth()
            
            idx = self.dayDropdown.findText(day_str)
            if idx >= 0:
                self.dayDropdown.setCurrentIndex(idx)

    def get_deadline_values(self):
        if getattr(self, 'is_subtask', False):
            return "No Deadline", "No Deadline", datetime.date.today()
        
        month_str = self.monthDropdown.currentText()
        day_str = self.dayDropdown.currentText()
        year_str = self.yearDropdown.currentText()
        
        month_map = {"Jan": 1, "Feb": 2, "Mar": 3, "Apr": 4, "May": 5, "Jun": 6, 
                     "Jul": 7, "Aug": 8, "Sep": 9, "Oct": 10, "Nov": 11, "Dec": 12}
        month_num = month_map.get(month_str, 1)
        day_num = int(day_str) if day_str.isdigit() else 1
        year_num = int(year_str) if year_str.isdigit() else datetime.date.today().year

        try:
            dt_obj = datetime.date(year_num, month_num, day_num)
            readable_deadline = dt_obj.strftime("%b %d %Y")
            iso_deadline = dt_obj.isoformat()
        except ValueError:
            dt_obj = datetime.date.today()
            readable_deadline = dt_obj.strftime("%b %d %Y")
            iso_deadline = dt_obj.isoformat()

        return readable_deadline, iso_deadline, dt_obj

    def updateDialogPosition(self):
        parent_rect = self.parent().rect() if self.parent() else self.rect()
        box_x = (parent_rect.width() - self.dialogBox.width()) // 2
        box_y = (parent_rect.height() - self.dialogBox.height()) // 2
        self.dialogBox.move(box_x, box_y)

    def eventFilter(self, obj, event):
        if obj == self.parent() and event.type() == QEvent.Type.Resize:
            self.setGeometry(self.parent().rect())
            self.backdrop.setGeometry(self.rect())
            self.updateDialogPosition()
        return super().eventFilter(obj, event)

    def resizeEvent(self, event):
        super().resizeEvent(event)
        if self.parent():
            self.setGeometry(self.parent().rect())
        self.backdrop.setGeometry(self.rect())
        self.updateDialogPosition()

    def acceptOverlay(self):
        if self.is_submitting:
            return
        name = self.nameInput.text().strip()
        readable_deadline, iso_deadline, dt_obj = self.get_deadline_values()

        if not self.is_subtask and dt_obj < datetime.date.today():
            QMessageBox.warning(self, "Invalid Deadline", "The deadline cannot be set to a date before the current date.")
            return

        deadline = iso_deadline
        
        # Capture selected priority weight
        weight_str = self.weightInput.currentText()
        try:
            weight = Weight[weight_str]
        except KeyError:
            weight = Weight.MEDIUM_PRIORITY

        if name and self.on_create_callback:
            self.is_submitting = True
            if self.is_subtask:
                self.on_create_callback(name, weight)  # Passes correct weight for subtasks
            else:
                self.on_create_callback(name, deadline, weight)
            QTimer.singleShot(250, lambda: setattr(self, 'is_submitting', False))
        self.closeOverlay()

    def rejectOverlay(self):
        self.closeOverlay()

    def closeOverlay(self):
        if self.parent():
            self.parent().removeEventFilter(self)
        self.fadeOutAnim = self.animator.createAnimation(self, "opacity", 1.0, 0.0, duration=300)
        if self.fadeOutAnim:
            self.fadeOutAnim.finished.connect(self.deleteLater)
            self.fadeOutAnim.start()
        else:
            self.deleteLater()
        if self.controller:
            self.controller.is_modal_active = False

class EditTaskOverlay(CreateTaskOverlay):
    """Modal for editing task name, deadline, and priority"""
    def __init__(self, parent=None, animator=None, activeFont=None, title="EDIT TASK", is_subtask=False, task_instance=None, on_save_callback=None, controller=None):
        self.task_instance = task_instance
        self.on_save_callback = on_save_callback
        super().__init__(parent=parent, animator=animator, activeFont=activeFont, title=title, is_subtask=is_subtask, on_create_callback=None, controller=controller)
        
        if self.task_instance:
            self.nameInput.setText(self.task_instance.name)
            if hasattr(self.task_instance, 'deadline') and self.task_instance.deadline:
                self.set_initial_date(self.task_instance.deadline)
            if hasattr(self.task_instance, 'weight') and isinstance(self.task_instance.weight, Weight):
                index = self.weightInput.findText(self.task_instance.weight.name)
                if index >= 0:
                    self.weightInput.setCurrentIndex(index)
        self.btnCreate.setText("SAVE")

    def acceptOverlay(self):
        if self.is_submitting:
            return
        name = self.nameInput.text().strip()
        readable_deadline, iso_deadline, dt_obj = self.get_deadline_values()

        if dt_obj < datetime.date.today():
            QMessageBox.warning(self, "Invalid Deadline", "The deadline cannot be set to a date before the current date.")
            return

        deadline = iso_deadline
        weight_str = self.weightInput.currentText()
        try:
            weight = Weight[weight_str]
        except KeyError:
            weight = Weight.MEDIUM_PRIORITY

        if name and self.on_save_callback:
            self.is_submitting = True
            self.on_save_callback(name, deadline, weight)
            QTimer.singleShot(250, lambda: setattr(self, 'is_submitting', False))
        self.closeOverlay()

class ConfirmActionOverlay(QWidget):
    """Reusable modal overlay for action confirmations"""
    def __init__(self, parent=None, animator=None, activeFont=None, title="CONFIRMATION", message="", on_confirm=None, controller=None):
        super().__init__(parent)
        self.animator = animator
        self.activeFont = activeFont if activeFont else "Arial"
        self.on_confirm = on_confirm
        self.controller = controller
        self.theme = controller.current_theme if controller and hasattr(controller, 'current_theme') else Themes.THEME_DEFAULT

        self.is_submitting = False
        self.effect = QGraphicsOpacityEffect(self)
        self.setGraphicsEffect(self.effect)
        self.effect.setOpacity(0.0)

        if self.parent():
            self.setGeometry(self.parent().rect())
            self.parent().installEventFilter(self)

        self.backdrop = QWidget(self)
        self.backdrop.setGeometry(self.rect())
        self.backdrop.setStyleSheet("background-color: rgba(0, 0, 0, 128);")

        self.dialogBox = QWidget(self)
        self.dialogBox.setFixedSize(500, 260)
        self.updateDialogPosition()
        self.dialogBox.setStyleSheet(
            "QWidget {"
            f"    background: qlineargradient(x1:0, y1:0, x2:1, y2:1, stop:0 {self.theme.project_bg.hex1}, stop:1 {self.theme.project_bg.hex2});"
            f"    border: 4px solid {self.theme.project_border};"
            f"    border-radius: 20px;"
            "}"
        )

        dialogLayout = QVBoxLayout(self.dialogBox)
        dialogLayout.setContentsMargins(25, 25, 25, 25)
        dialogLayout.setSpacing(15)

        label_font = QFont(self.activeFont, 13, QFont.Weight.Bold)

        titleLabel = QLabel(title)
        titleLabel.setFont(label_font)
        titleLabel.setAlignment(Qt.AlignmentFlag.AlignCenter)
        titleLabel.setStyleSheet(f"color: {self.theme.core_widgets_gentext}; border: none; background: transparent;")
        dialogLayout.addWidget(titleLabel)

        msgLabel = QLabel(message)
        msgLabel.setFont(QFont(self.activeFont, 11, QFont.Weight.Normal))
        msgLabel.setAlignment(Qt.AlignmentFlag.AlignCenter)
        msgLabel.setWordWrap(True)
        msgLabel.setStyleSheet(f"color: {self.theme.core_widgets_gentext}; border: none; background: transparent;")
        dialogLayout.addWidget(msgLabel, 1)

        bottomBtnLayout = QHBoxLayout()
        bottomBtnLayout.setSpacing(20)
        
        self.btnConfirm = HoverButton("CONFIRM", parent=self.dialogBox, animator=self.animator)
        self.btnConfirm.setFont(QFont(self.activeFont, 12, QFont.Weight.Bold))
        self.btnConfirm.setFixedHeight(40)
        self.btnConfirm.setStyleSheet(
            f"background: qlineargradient(x1:0, y1:0, x2:1, y2:1, stop:0.2 {self.theme.core_neg_bg.hex1}, stop:0.8 {self.theme.core_neg_bg.hex2});"
            f"color: {self.theme.core_widgets_btntext}; border: 3px solid {self.theme.core_neg_border}; border-radius: 18px;"
        )
        self.btnConfirm.setHoverData(["border"], [self.theme.core_neg_border], [self.theme.core_neg_border_hover])
        self.btnConfirm.clicked.connect(self.acceptOverlay)

        self.btnCancel = HoverButton("CANCEL", parent=self.dialogBox, animator=self.animator)
        self.btnCancel.setFont(QFont(self.activeFont, 12, QFont.Weight.Bold))
        self.btnCancel.setFixedHeight(40)
        self.btnCancel.setStyleSheet(
            f"background: qlineargradient(x1:0, y1:0, x2:1, y2:1, stop:0.2 {self.theme.core_neutral_bg.hex1}, stop:0.8 {self.theme.core_neutral_bg.hex2});"
            f"color: {self.theme.core_widgets_btntext}; border: 3px solid {self.theme.core_neutral_border}; border-radius: 18px;"
        )
        self.btnCancel.setHoverData(["border"], [self.theme.core_neutral_border], [self.theme.core_neutral_border_hover])
        self.btnCancel.clicked.connect(self.rejectOverlay)

        bottomBtnLayout.addWidget(self.btnConfirm)
        bottomBtnLayout.addWidget(self.btnCancel)
        dialogLayout.addLayout(bottomBtnLayout)

        self.show()
        self.fadeInAnim = self.animator.createAnimation(self, "opacity", 0.0, 1.0, duration=300)
        if self.fadeInAnim:
            self.fadeInAnim.start()

    def updateDialogPosition(self):
        parent_rect = self.parent().rect() if self.parent() else self.rect()
        box_x = (parent_rect.width() - self.dialogBox.width()) // 2
        box_y = (parent_rect.height() - self.dialogBox.height()) // 2
        self.dialogBox.move(box_x, box_y)

    def eventFilter(self, obj, event):
        if obj == self.parent() and event.type() == QEvent.Type.Resize:
            self.setGeometry(self.parent().rect())
            self.backdrop.setGeometry(self.rect())
            self.updateDialogPosition()
        return super().eventFilter(obj, event)

    def resizeEvent(self, event):
        super().resizeEvent(event)
        if self.parent():
            self.setGeometry(self.parent().rect())
        self.backdrop.setGeometry(self.rect())
        self.updateDialogPosition()

    def acceptOverlay(self):
        if self.is_submitting:
            return
        self.is_submitting = True
        if self.on_confirm:
            self.on_confirm()
        self.closeOverlay()

    def rejectOverlay(self):
        self.closeOverlay()

    def closeOverlay(self):
        if self.parent():
            self.parent().removeEventFilter(self)
        self.fadeOutAnim = self.animator.createAnimation(self, "opacity", 1.0, 0.0, duration=300)
        if self.fadeOutAnim:
            self.fadeOutAnim.finished.connect(self.deleteLater)
            self.fadeOutAnim.start()
        else:
            self.deleteLater()
        if self.controller:
            self.controller.is_modal_active = False