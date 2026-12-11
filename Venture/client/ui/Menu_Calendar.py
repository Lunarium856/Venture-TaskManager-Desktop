import Themes, Protocols
from typing import Optional
from CustomWidgets import HoverButton, SmoothGradientWidget, DueTasksPopup
from PyQt6.QtCore import Qt, QPoint
from PyQt6.QtWidgets import QWidget, QLabel, QVBoxLayout, QHBoxLayout, QGridLayout
from PyQt6.QtGui import QFont, QColor
import datetime

class DayCellWidget(QWidget):
    """Custom widget representing an individual day cell in the calendar grid"""
    def __init__(self, date: datetime.date, is_current_month: bool, events: list = None, task_events: list = None, project_events: list = None, parent=None, calendar_page=None, controller=None):
        super().__init__(parent)
        self.date = date
        self.is_current_month = is_current_month
        self.task_events = list(task_events) if task_events is not None else list(events or [])
        self.project_events = list(project_events) if project_events is not None else []
        self.events = self.task_events + self.project_events
        self.calendar_page = calendar_page
        self.controller = controller
        self.animator = getattr(controller, "animator", None) if controller else None
        self.theme = controller.current_theme if controller and hasattr(controller, 'current_theme') else Themes.THEME_DEFAULT
        self.activeFont = controller.activeJetFamFont if controller and hasattr(controller, 'activeJetFamFont') else "Arial"

        self.setObjectName("DayCellWidget")
        self.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setup_ui()
        self._bind_hover_animation()

    def setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(8, 8, 8, 8)
        layout.setSpacing(4)

        # Day number label
        dayNumLbl = QLabel(str(self.date.day), self)
        dayNumLbl.setFont(QFont(self.activeFont, 11, QFont.Weight.Bold))

        is_today = (self.date == datetime.date.today())
        if is_today:
            dayNumLbl.setStyleSheet(f"color: {self.theme.core_hltext}; background: transparent; border: none;")
        elif self.is_current_month:
            dayNumLbl.setStyleSheet(f"color: {self.theme.core_text}; background: transparent; border: none;")
        else:
            dayNumLbl.setStyleSheet(f"color: rgba(150, 150, 150, 0.5); background: transparent; border: none;")

        layout.addWidget(dayNumLbl)

        # Event / Deadline badges
        badge_style_base = (
            f"color: {self.theme.core_buttontext};"
            f"border-radius: 6px; padding: 2px 6px;"
        )
        badge_container = QHBoxLayout()

        # Due Projects badge
        proj_count = len(self.project_events)
        if proj_count > 0:
            projBadgeLbl = QLabel(f"{proj_count}", self)
            projBadgeLbl.setFont(QFont(self.activeFont, 9, QFont.Weight.Bold))
            projBadgeLbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
            projBadgeLbl.setFixedSize(26, 26)
            projBadgeLbl.setStyleSheet(
                badge_style_base
                + f"background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0.2 {self.theme.card_progress.hex1}, stop:0.9 {self.theme.card_progress.hex2});"
            )
            badge_container.addWidget(projBadgeLbl)


        # Due Tasks badge
        task_count = len(self.task_events)
        if task_count > 0:
            taskBadgeLbl = QLabel(f"{task_count}", self)
            taskBadgeLbl.setFont(QFont(self.activeFont, 9, QFont.Weight.Bold))
            taskBadgeLbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
            taskBadgeLbl.setFixedSize(26, 26)
            taskBadgeLbl.setStyleSheet(
                badge_style_base
                + f"background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0.2 {self.theme.state_pos_bg.hex1}, stop:0.9 {self.theme.state_pos_bg.hex2});"
            )
            badge_container.addWidget(taskBadgeLbl)

        badge_container.addStretch()
        layout.addStretch()
        layout.addLayout(badge_container)

        # Cell styling
        bg_opacity = "0.65" if is_today else ("0.35" if self.is_current_month else "0.15")
        self.resting_border = self.theme.state_pos_bg.hex2 if is_today else self.theme.sidebar_border
        self.hover_border = self.theme.state_pos_border_hover

        self.setStyleSheet(
            "QWidget#DayCellWidget {"
            f"    background-color: rgba("
            f"        {QColor(self.theme.core_section_bg.hex1).red()},"
            f"        {QColor(self.theme.core_section_bg.hex1).green()},"
            f"        {QColor(self.theme.core_section_bg.hex1).blue()},"
            f"        {bg_opacity});"
            f"    border: 2px solid {self.resting_border};"
            f"    border-radius: 10px;"
            "}"
        )

    def _on_cell_enter(self):
        if self.task_events or self.project_events:
            self._openDueTasksPopup()

    def _on_cell_leave(self):
        if self.calendar_page:
            self.calendar_page.hideDueTasksPopup()

    def _bind_hover_animation(self):
        if self.animator:
            self.animator.bindHover(
                self,
                ["border"],
                [self.resting_border],
                [self.hover_border],
                duration=160,
                on_enter=self._on_cell_enter,
                on_leave=self._on_cell_leave,
            )

    def _openDueTasksPopup(self):
        if not (self.task_events or self.project_events) or not self.calendar_page:
            return

        self.calendar_page.hideDueTasksPopup()
        host: Optional[Protocols.AppHost] = self.controller
        popup_parent = (
            host.stackedWidget
            if (host and host.stackedWidget is not None)
            else self.calendar_page.viewContainer
        )
        popup = DueTasksPopup(
            date_label=self.date.strftime("%b %d, %Y"),
            task_names=self.task_events,
            project_names=self.project_events,
            parent=popup_parent,
            controller=host,
        )
        self.calendar_page._active_popup = popup

        top_left_in_parent = self.mapTo(popup_parent, QPoint(0, 0))
        bounds = popup_parent.rect()
        popup.adjustSize()
        candidate_y = top_left_in_parent.y() - popup.height() - 6
        if candidate_y < bounds.top() + 10:
            candidate_y = top_left_in_parent.y() + self.height() + 6
        popup.popupAt(QPoint(top_left_in_parent.x(), candidate_y), bounds)

class CalendarPage(QWidget):
    """Fully custom interactive Calendar view integrating project & task deadlines"""
    def __init__(self, controller):
        super().__init__()
        self.controller = controller
        self.activeFont = self.controller.activeJetFamFont
        self.theme = self.controller.current_theme
        self.json_handler = self.controller.json_handler
        self.current_date = datetime.date.today()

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

        mainLayout = QVBoxLayout(self.viewContainer)
        mainLayout.setContentsMargins(20, 20, 20, 20)
        mainLayout.setSpacing(15)

        # Header Row: Navigation & Title
        headerRowWidget = QWidget()
        headerRowWidget.setStyleSheet(
            f"background: qlineargradient(x1:0, y1:0, x2:1, y2:1, stop:0 {self.theme.core_header_bg.hex1}, stop:1 {self.theme.core_header_bg.hex2});"
            f"border: 4px solid {self.theme.core_border}; border-radius: 18px; outline: none;"
        )
        headerRowWidget.setFixedHeight(64)
        headerRow = QHBoxLayout(headerRowWidget)
        headerRow.setSpacing(15)

        self.btnPrev = HoverButton("<", self, self.controller.animator)
        self.btnPrev.setFixedSize(46, 46)
        self.btnPrev.setFont(QFont(self.activeFont, 14, QFont.Weight.Bold))
        self.btnPrev.setStyleSheet(
            f"color: {self.theme.core_buttontext};"
            f"background: qlineargradient(x1:0, y1:0, x2:1, y2:1, stop:0 {self.theme.state_pos_bg.hex1}, stop:1 {self.theme.state_pos_bg.hex2});"
            f"border: 3px solid {self.theme.state_pos_border}; border-radius: 18px;"
        )
        self.btnPrev.setHoverData(["border"], [self.theme.state_pos_border], [self.theme.state_pos_border_hover])
        self.btnPrev.clicked.connect(self.prevMonth)

        self.monthTitleLbl = QLabel("", self)
        self.monthTitleLbl.setFont(QFont(self.activeFont, 26, QFont.Weight.Bold))
        self.monthTitleLbl.setStyleSheet(f"color: {self.theme.core_text}; background: transparent; border: none;")
        self.monthTitleLbl.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.btnNext = HoverButton(">", self, self.controller.animator)
        self.btnNext.setFixedSize(46, 46)
        self.btnNext.setFont(QFont(self.activeFont, 14, QFont.Weight.Bold))
        self.btnNext.setStyleSheet(
            f"color: {self.theme.core_buttontext};"
            f"background: qlineargradient(x1:0, y1:0, x2:1, y2:1, stop:0 {self.theme.state_pos_bg.hex1}, stop:1 {self.theme.state_pos_bg.hex2});"
            f"border: 3px solid {self.theme.state_pos_border}; border-radius: 18px;"
        )
        self.btnNext.setHoverData(["border"], [self.theme.state_pos_border], [self.theme.state_pos_border_hover])
        self.btnNext.clicked.connect(self.nextMonth)

        headerRow.addWidget(self.btnPrev)
        headerRow.addWidget(self.monthTitleLbl, 1)
        headerRow.addWidget(self.btnNext)
        mainLayout.addWidget(headerRowWidget)

        # Days of week header
        weekdaysRow = QHBoxLayout()
        weekdaysRow.setSpacing(8)
        days = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
        for d in days:
            lbl = QLabel(d, self)
            lbl.setFont(QFont(self.activeFont, 11, QFont.Weight.Bold))
            lbl.setStyleSheet(f"color: {self.theme.core_text}; background: transparent; border: none;")
            lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
            weekdaysRow.addWidget(lbl, 1)
        mainLayout.addLayout(weekdaysRow)

        # Calendar Grid container
        self.gridContainer = QWidget(self)
        self.gridContainer.setStyleSheet(
            f"background-color: {self.theme.core_panel_bg if self.theme.core_panel_bg else 'rgba(10, 10, 10, 0.5)'};"
            f"border: none; border-radius: 15px;"
        )
        self.calendarGrid = QGridLayout(self.gridContainer)
        self.calendarGrid.setSpacing(8)
        self.calendarGrid.setContentsMargins(10, 10, 10, 10)

        mainLayout.addWidget(self.gridContainer, 1)

        # Bottom control bar
        bottomBar = QHBoxLayout()
        self.btnToday = HoverButton("TODAY", self, self.controller.animator)
        self.btnToday.setFont(QFont(self.activeFont, 12, QFont.Weight.Bold))
        self.btnToday.setFixedHeight(40); self.btnToday.setFixedWidth(140)
        self.btnToday.setStyleSheet(
            f"color: {self.theme.core_buttontext};"
            f"background: qlineargradient(x1:0, y1:0, x2:1, y2:1, stop:0 {self.theme.state_pos_bg.hex1}, stop:1 {self.theme.state_pos_bg.hex2});"
            f"border: 2px solid {self.theme.state_pos_border}; border-radius: 12px;"
        )
        self.btnToday.setHoverData(["border"], [self.theme.state_pos_border], [self.theme.state_pos_border_hover])
        self.btnToday.clicked.connect(self.goToToday)

        bottomBar.addWidget(self.btnToday)
        bottomBar.addStretch()
        mainLayout.addLayout(bottomBar)

        self.populateCalendar()
        self._initialized_once = True

    def hideDueTasksPopup(self):
        popup = getattr(self, "_active_popup", None)
        self._active_popup = None
        if popup is not None:
            try:
                popup.close()
                popup.deleteLater()
            except RuntimeError: pass

    def showEvent(self, event):
        super().showEvent(event)
        if not getattr(self, "_initialized_once", False):
            self._initialized_once = True
            return
        self.populateCalendar()

    def hideEvent(self, event):
        self.hideDueTasksPopup()
        super().hideEvent(event)

    def prevMonth(self):
        first_day = datetime.date(self.current_date.year, self.current_date.month, 1)
        prev_month_last_day = first_day - datetime.timedelta(days=1)
        self.current_date = datetime.date(prev_month_last_day.year, prev_month_last_day.month, 1)
        self.populateCalendar()

    def nextMonth(self):
        if self.current_date.month == 12:
            self.current_date = datetime.date(self.current_date.year + 1, 1, 1)
        else:
            self.current_date = datetime.date(self.current_date.year, self.current_date.month + 1, 1)
        self.populateCalendar()

    def goToToday(self):
        self.current_date = datetime.date.today()
        self.populateCalendar()

    def get_deadline_events(self):
        """Collects project and task deadline names mapped by date string (YYYY-MM-DD)."""
        events_map = {}
        projects = self.json_handler.load_projects_from_json()

        if not projects:
            return {}

        for proj in projects:
            if getattr(proj, "is_archived", False):
                continue
            if hasattr(proj, "deadline") and proj.deadline and proj.deadline != "No Deadline":
                d_str = str(proj.deadline)[:10]
                entry = events_map.setdefault(d_str, {"tasks": [], "projects": []})
                entry["projects"].append(proj.name)

            for task in getattr(proj, "tasks", []):
                t_deadline = getattr(task, "deadline", "No Deadline")
                if t_deadline and t_deadline != "No Deadline":
                    t_str = str(t_deadline)[:10]
                    t_name = task.name if hasattr(task, "name") else task.get("name", "")
                    entry = events_map.setdefault(t_str, {"tasks": [], "projects": []})
                    entry["tasks"].append(f"{t_name} ({proj.name})" if proj.name else t_name)

        return events_map

    def populateCalendar(self):
        self.hideDueTasksPopup()
        while self.calendarGrid.count():
            item = self.calendarGrid.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

        year = self.current_date.year
        month = self.current_date.month
        self.monthTitleLbl.setText(self.current_date.strftime("%B %Y").upper())

        events_map = self.get_deadline_events()

        first_day_of_month = datetime.date(year, month, 1)
        start_weekday = first_day_of_month.weekday()  # 0 = Mon, 6 = Sun
        current_grid_date = first_day_of_month - datetime.timedelta(days=start_weekday)

        for col in range(7):
            self.calendarGrid.setColumnStretch(col, 1)
        for row in range(6):
            self.calendarGrid.setRowStretch(row, 1)

        for row in range(6):
            for col in range(7):
                date_str = current_grid_date.isoformat()
                day_data = events_map.get(date_str, {}) if events_map else ""
                task_events = day_data.get("tasks", []) if events_map else ""
                project_events = day_data.get("projects", []) if events_map else ""
                is_current_month = (current_grid_date.month == month)

                cell = DayCellWidget(
                    current_grid_date,
                    is_current_month,
                    task_events=task_events,
                    project_events=project_events,
                    parent=self.gridContainer,
                    calendar_page=self,
                    controller=self.controller,
                )
                self.calendarGrid.addWidget(cell, row, col)

                current_grid_date += datetime.timedelta(days=1)