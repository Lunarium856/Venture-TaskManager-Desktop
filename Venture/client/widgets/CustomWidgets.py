from PyQt6.QtCore import Qt, QObject, QEvent, QPoint, QVariantAnimation, QParallelAnimationGroup, QRect, QEasingCurve, QSize, QTimer
from PyQt6.QtWidgets import (
    QApplication, QFrame, QWidget, QLabel, QStyleOptionButton, QScrollBar, QStyleOptionSlider, QStyle,
    QStackedWidget, QSizePolicy, QVBoxLayout, QHBoxLayout, QGridLayout, QTabWidget, 
    QProgressBar, QPushButton, QCheckBox, QScrollArea, QComboBox, QTabBar,
    QProxyStyle, QStyleOptionTab
)
from PyQt6.QtGui import QColor, QPainter, QPen, QPixmap, QFont, QIcon, QLinearGradient, QPainterPath
from typing import Optional
from DataModels import Subtask, Weight
from pathlib import Path
import Protocols, Themes
import os, time, datetime

# Helper Funcs
def get_resolved_icon_path(icon_str: str) -> str:
    """Resolves an icon path dynamically across core, selectable, custom, and legacy icon folders."""
    if not icon_str:
        return ""

    if os.path.exists(icon_str):
        return icon_str

    dir_script = os.path.dirname(os.path.abspath(__file__))  # client/widgets
    client_dir = os.path.dirname(dir_script)                 # client
    root_dir = os.path.dirname(client_dir)                   # Venture root
    icons_dir = os.path.join(root_dir, "assets", "icons")

    # Support paths like "selectable/icon_selectable_animals_cat.png"
    rel_candidate = os.path.join(icons_dir, icon_str)
    if os.path.exists(rel_candidate):
        return rel_candidate

    base_name = os.path.basename(icon_str)

    # Check core folder
    core_path = os.path.join(icons_dir, "core", base_name)
    if os.path.exists(core_path):
        return core_path

    # Check other icon folders
    if os.path.isdir(icons_dir):
        for entry in sorted(os.listdir(icons_dir)):
            if entry.lower() == "core":
                continue
            sub_path = os.path.join(icons_dir, entry, base_name)
            if os.path.isfile(sub_path):
                return sub_path

    # Legacy path for fallbackss
    legacy_path = os.path.join(icons_dir, base_name)
    if os.path.exists(legacy_path):
        return legacy_path

    return ""

def tint_pixmap(pixmap: QPixmap, colour: QColor) -> QPixmap:
    """Tints a QPixmap with a given QColor using SourceIn composition mode"""
    if pixmap.isNull():
        return pixmap
    result = QPixmap(pixmap.size())
    result.fill(Qt.GlobalColor.transparent)
    painter = QPainter(result)
    painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
    painter.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform, True)
    painter.drawPixmap(0, 0, pixmap)
    painter.setCompositionMode(QPainter.CompositionMode.CompositionMode_SourceIn)
    painter.fillRect(result.rect(), colour)
    painter.end()
    return result

def get_checkmark_icon(size=16, color=QColor("#ffffff")):
    """Generates a clean checkmark icon dynamically for checkbox states."""
    pm = QPixmap(size, size)
    pm.fill(Qt.GlobalColor.transparent)
    painter = QPainter(pm)
    painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
    pen = QPen(color, 2.5, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap, Qt.PenJoinStyle.RoundJoin)
    painter.setPen(pen)
    path = QPainterPath()
    path.moveTo(size * 0.25, size * 0.55)
    path.lineTo(size * 0.45, size * 0.75)
    path.lineTo(size * 0.75, size * 0.3)
    painter.drawPath(path)
    painter.end()
    return QIcon(pm)

# Data Cards
class ProjectCardWidget(QWidget):
    """Custom widget for Project Cards"""
    def __init__(self, project, parent=None):
        super().__init__(parent)
        self.project = project
        self.controller: Optional[Protocols.AppHost] = getattr(project, "controller_ref", None)
        self.animator = getattr(self.controller, "animator", None) if self.controller else None
        self.base_max_len_name = getattr(project, 'maxLenName', 25)
        self.base_max_len_desc = getattr(project, 'maxLenDesc', 218)
        self.max_observed_width_name = None
        self.max_observed_width_desc = None
        self.nameLabel = None
        self.descLabel = None
        
        self.setObjectName("projectWidget")
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        self.setMinimumWidth(300)
        self.setMaximumWidth(16777215)
        self.setToolTip("Open Project Details")
        
        self.setup_ui()

    def setup_ui(self):
        """Creates the Project Card's UI elements"""
        activeFont = self.controller.activeJetFamFont if self.controller else "Arial"
        theme = self.controller.current_theme if self.controller else Themes.THEME_DEFAULT
        json_handler = self.controller.json_handler

        widgetLayout = QVBoxLayout(self)
        widgetLayout.setContentsMargins(0, 0, 0, 0)

        projectContentWidget = QWidget(self)
        projectContentWidget.setObjectName("projectContentWidget")
        projectContentWidget.project = self.project
        projectContentWidget.setMinimumHeight(250)
        projectContentWidget.setCursor(Qt.CursorShape.PointingHandCursor)
        projectContentWidget.mousePressEvent = lambda event: self.project.projectClicked()

        widgetLayout.addWidget(projectContentWidget)

        projectContentLayout = QVBoxLayout(projectContentWidget) 
        projectContentLayout.setContentsMargins(12, 12, 12, 12)
        projectContentLayout.setSpacing(6)
        projectContentWidget.setStyleSheet(
            "QWidget#projectContentWidget {"
              f"background: qlineargradient(x1:0, y1:0, x2:1, y2:1, stop:0.2 {theme.card_project_bg.hex1}, stop:0.8 {theme.card_project_bg.hex2});"
              f"border: 3px solid {theme.card_project_border};"
              "border-radius: 15px;"
            "}"
        )

        b_col = getattr(self.project, "bordercol", QColor(f"{theme.card_project_border}")).name()
        hl_col = getattr(self.project, "borderHLcol", QColor(f"{theme.card_project_border_hover}")).name()
        if self.animator:
            self.animator.bindHover(projectContentWidget, ["border"], [b_col], [hl_col])

        topHeaderLayout = QHBoxLayout()
        topHeaderLayout.setSpacing(8)

        iconLabel = QLabel("", projectContentWidget)
        resolved_icon = get_resolved_icon_path(self.project.icon if self.project.icon else get_resolved_icon_path("icon_settings_anim.png"))
        if resolved_icon:
            pixmap = QPixmap(resolved_icon)
            scaledPM = pixmap.scaled(QSize(32, 32), Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation)
            tintedPM = tint_pixmap(scaledPM, QColor(theme.card_project_text))
            iconLabel.setPixmap(tintedPM)
        elif isinstance(self.project.icon, QIcon):
            pixmap = self.project.icon.pixmap(QSize(32, 32))
            tintedPM = tint_pixmap(pixmap, QColor(theme.card_project_text))
            iconLabel.setPixmap(tintedPM)
        iconLabel.setStyleSheet("background: transparent; border: none;")

        self.nameLabel = QLabel(self.project.display_name, projectContentWidget)
        self.nameLabel.setFont(QFont(activeFont, 14, QFont.Weight.Bold))
        self.nameLabel.setStyleSheet(f"color: {theme.card_project_text}; background: transparent; border: none;")

        self.descLabel = QLabel(self.project.display_desc, projectContentWidget)
        self.descLabel.setFont(QFont(activeFont, 10))
        self.descLabel.setWordWrap(True)
        self.descLabel.setStyleSheet(f"color: {theme.card_project_text}; background: transparent; border: none;")

        self.deadlineLabel = QLabel(f"Deadline: {json_handler.parse_deadline_to_readable(self.project.deadline)}", projectContentWidget)
        self.deadlineLabel.setFont(QFont(activeFont, 10, QFont.Weight.Bold))
        deadline = json_handler.parse_project_deadline(self.project.deadline)
        today = datetime.date.today()
        self.setStyleSheet(
            f"color: {theme.core_text if deadline > today else theme.state_neg_bg.hex1};"
            "background: transparent; border: none; outline: none;"
        )

        topHeaderLayout.addWidget(iconLabel)
        topHeaderLayout.addWidget(self.nameLabel, 1)

        # Status row, contains status badge & elapsed time
        statusRowWidget = QWidget(self)
        if self.project.status.value == 1:
            statusRowColour = [QColor(theme.state_neg_bg.hex1), QColor(theme.state_neg_bg.hex2)]
        elif self.project.status.value == 2:
            statusRowColour = [QColor(theme.state_pos_bg.hex1), QColor(theme.state_pos_bg.hex2)]
        else:
            statusRowColour = [QColor(theme.card_task_bg.hex1), QColor(theme.card_task_bg.hex2)]
        statusRowWidget.setStyleSheet(
            f"background-color: rgba({statusRowColour[0].red()},{statusRowColour[0].green()},{statusRowColour[0].blue()},0.25);"
            f"border: none; border-radius: 8px; padding: 0px;"
        )
        
        statusBadge = QLabel(self.project.status.name.replace("_", " "), statusRowWidget)
        statusBadge.setFont(QFont(activeFont, 10, QFont.Weight.Bold))
        statusBadge.setStyleSheet(
            f"color: {theme.core_text};"
            f"background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0.2 {statusRowColour[0].name()}, stop:0.9 {statusRowColour[1].name()});"
            f"border: 2px solid {theme.core_border};"
            f"border-radius: 8px; padding: 2px;"
        )
        
        elapsed_time_label = QLabel(self.project.time_elapsed, statusRowWidget)
        elapsed_time_label.setFont(QFont(activeFont, 10, QFont.Weight.Bold))
        elapsed_time_label.setStyleSheet(f"color: {theme.card_project_text}; background: transparent; border: none; padding: 2px;")

        statusRowLayout = QHBoxLayout(statusRowWidget)
        statusRowLayout.setContentsMargins(0, 0, 0, 0)
        statusRowLayout.setSpacing(6)
        statusRowLayout.addWidget(statusBadge)
        statusRowLayout.addStretch()
        statusRowLayout.addWidget(elapsed_time_label)

        progBarLayout = QHBoxLayout()
        progBar = QProgressBar(projectContentWidget)
        progBar.setRange(0, 100)
        try:
            safe_progress = int(self.project.progress)
        except (ValueError, TypeError):
            safe_progress = 0
        progBar.setValue(0)
        if self.animator:
            self.animator.animateProgress(progBar, safe_progress, duration=400)
        else:
            progBar.setValue(safe_progress)
        progBar.setTextVisible(False)
        progBar.setFixedHeight(10)
        progBar.setStyleSheet(
            "QProgressBar {"
                f"border: 2px solid {theme.core_border}; border-radius: 5px; background-color: {theme.core_border};"
                "}"
            "QProgressBar::chunk { "
                f"background: qlineargradient(x1:0, y:0.5, x2:1, y2:0.5, stop:0.2 {theme.card_progress.hex1}, stop:0.9 {theme.card_progress.hex2});"
            "   border-radius: 3px; }"
        )

        progValue = QLabel(f"{safe_progress}%", projectContentWidget)
        progValue.setFont(QFont(activeFont, 12, QFont.Weight.Bold))
        progValue.setStyleSheet(f"color: {theme.card_project_text if safe_progress < 100 else theme.state_pos_bg.hex2}; background: transparent; border: none;")

        progBarLayout.addWidget(progBar, 1)
        progBarLayout.addWidget(progValue)

        projectContentLayout.addLayout(topHeaderLayout)
        projectContentLayout.addWidget(self.descLabel)
        projectContentLayout.addStretch()
        projectContentLayout.addWidget(self.deadlineLabel)
        projectContentLayout.addWidget(statusRowWidget)
        projectContentLayout.addLayout(progBarLayout)

        self.contentWidget = projectContentWidget

    def resizeEvent(self, event):
        super().resizeEvent(event)
        current_width = self.width()
        if current_width <= 0:
            return

        baseline_width = 500  # base card width
        diff = max(0, baseline_width - current_width)
        
        steps = diff // 20
        new_len_name = max(4, self.base_max_len_name - steps)       
        new_len_desc = max(4, self.base_max_len_desc - steps*10)    
        
        name = self.project.name
        desc = self.project.desc
        new_displayname = name if len(name) <= new_len_name else name[:new_len_name] + "..."
        new_displaydesc = desc if len(desc) <= new_len_desc else desc[:new_len_desc] + "..."
        
        if self.project.display_name != new_displayname or self.project.maxLenName != new_len_name:
            self.project.display_name = new_displayname
            self.project.maxLenName = new_len_name
            if self.nameLabel:
                self.nameLabel.setText(new_displayname)

        if self.project.display_desc != new_displaydesc or self.project.maxLenDesc != new_len_desc:
            self.project.display_desc = new_displaydesc
            self.project.maxLenDesc = new_len_desc
            if self.descLabel:
                self.descLabel.setText(new_displaydesc)

class TaskCardWidget(QFrame):
    """Custom widget for Task Cards"""
    def __init__(self, task, parent=None, on_update_callback=None):
        super().__init__(parent)
        self.task = task
        self.on_update_callback = on_update_callback
        self.task._last_animated_status = bool(self.task.status)
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        self.setup_ui()
        if not bool(self.task.subtasks):
            self.setCursor(Qt.CursorShape.PointingHandCursor)

    def _get_host(self) -> Optional[Protocols.AppHost]:
        return getattr(self.task, "controller_ref", None)

    def update_status_visuals(self, new_status):
        """Triggers the background and text transition animation for task checkboxes."""
        current_status = getattr(self.task, '_last_animated_status', None)
        if current_status == new_status:
            return
        self.task._last_animated_status = new_status

        state_val = Qt.CheckState.Checked.value if new_status else Qt.CheckState.Unchecked.value
        self.onCheckboxChanged(state_val)

    def update_subtask_progress_ui(self):
        """Updates subtask progress bar and percentage label in place."""
        val = int(getattr(self.task, 'progress', 0.0))
        if hasattr(self, 'sub_progBar') and self.sub_progBar:
            if self.animator:
                self.animator.animateProgress(self.sub_progBar, val, duration=300)
            else:
                self.sub_progBar.setValue(val)
        if hasattr(self, 'sub_percentLabel') and self.sub_percentLabel:
            self.sub_percentLabel.setText(f"{val}%")

    def setup_ui(self):
        controller = self._get_host()
        activeFont = controller.activeJetFamFont if controller else "Arial"
        theme = controller.current_theme if controller else Themes.THEME_DEFAULT
        self.animator = controller.animator if controller else None
        json_handler = controller.json_handler

        completed = bool(self.task.status)

        bg1 = theme.state_pos_bg.hex1 if completed else theme.card_task_bg.hex1
        bg2 = theme.state_pos_bg.hex2 if completed else theme.card_task_bg.hex2
        border_col = theme.state_pos_border if completed else theme.state_neutral_border

        self.setMinimumWidth(0)
        self.setObjectName("TaskCard")
        self.setStyleSheet(
            f"    background: qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 {bg1}, stop:1 {bg2});"
            f"    border: 3px solid {border_col};"
            f"    border-radius: 15px;"
        )
        self.installEventFilter(self)

        # Main layout of the TaskCard frame
        contentContainer = QVBoxLayout(self)
        contentContainer.setContentsMargins(12, 10, 12, 10)
        contentContainer.setSpacing(8)

        self.taskContentWidget = QWidget(self)
        self.taskContentWidget.setObjectName("taskContentWidget")
        self.taskContentWidget.setStyleSheet("background: transparent; border: none;")
        
        layout = QHBoxLayout(self.taskContentWidget)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(6)

        # Section with Name, Priority, & Deadline
        taskDetails = QVBoxLayout()
        taskDetails.setSpacing(6)

        self.nameLabel = QLabel(f"{self.task.name}", self.taskContentWidget)
        self.nameLabel.setFont(QFont(activeFont, 16, QFont.Weight.Bold))
        self.nameLabel.setWordWrap(True)
        self.nameLabel.setStyleSheet(f"color: {theme.core_hltext if not completed else theme.core_text}; border: none; background: transparent;")

        weight = getattr(self.task, "weight", None)
        weight_str = weight.name.replace("_", " ").title() if hasattr(weight, "name") else str(weight)
        self.weightLabel = QLabel(weight_str)
        self.weightLabel.setFont(QFont(activeFont, 9, QFont.Weight.Light))
        self.weightLabel.setStyleSheet(f"color: {theme.core_text}; border: none; background: transparent;")

        deadline_str = getattr(self.task, 'deadline', "No Deadline")
        readable_deadline = json_handler.parse_deadline_to_readable(deadline_str)
        self.deadlineLabel = QLabel(f"Deadline: {readable_deadline}", self.taskContentWidget)
        self.deadlineLabel.setFont(QFont(activeFont, 10, QFont.Weight.Bold))
        self.deadlineLabel.setStyleSheet(f"color: {theme.core_text}; background: transparent; border: none;")

        taskDetails.addWidget(self.nameLabel)
        taskDetails.addWidget(self.weightLabel)
        taskDetails.addWidget(self.deadlineLabel)

        has_subtasks = bool(self.task.subtasks)
        if not has_subtasks:
            self.setToolTip("Mark as Done")  # TODO: tool tips toggleable via settings
            self.checkbox = CustomCheckBox("", self.taskContentWidget, checkmark_color=theme.card_project_text)
            self.checkbox.setChecked(bool(self.task.status))
            self.checkbox.setFont(QFont(activeFont, 14, QFont.Weight.Bold))
            self.checkbox.stateChanged.connect(self.onCheckboxChanged)
            
            chk_border = theme.state_pos_border if completed else theme.state_neutral_border
            
            self.checkbox.setStyleSheet(
                f"QCheckBox {{"
                f"    color: {theme.card_project_text};"
                f"    background: transparent;"
                f"    border: none; outline: none;"
                f"}}"
                f"QCheckBox::indicator {{"
                f"    width: 32px; height: 32px;"
                f"    background: {theme.state_neutral_bg.hex1};"
                f"    border: 2px solid {chk_border}; border-radius: 12px;"
                f"    outline: none;"
                f"}}"
                f"QCheckBox::indicator:checked {{"
                f"    background: {theme.state_pos_border};"
                f"    border: 2px solid {theme.state_pos_border};"
                f"    outline: none;"
                f"}}"
            )
            self.checkbox.installEventFilter(self)
            layout.addWidget(self.checkbox)
        else:
            progDetails = QHBoxLayout()
            progBar = QProgressBar()
            progBar.setRange(0, 100)
            initial_prog = int(getattr(self.task, 'progress', 0.0))
            progBar.setValue(0)
            if self.animator:
                self.animator.animateProgress(progBar, initial_prog, duration=300)
            else:
                progBar.setValue(initial_prog)
            progBar.setTextVisible(False)
            progBar.setFixedHeight(10)
            progBar.setStyleSheet(
                "QProgressBar {"
                f"border: 2px solid {theme.core_border}; border-radius: 4px; background-color: {theme.core_border};"
                "}"
                "QProgressBar::chunk { "
                f"background: qlineargradient(x1:0, y:0.5, x2:1, y2:0.5, stop:0.2 {theme.card_progress.hex1}, stop:0.9 {theme.card_progress.hex2});"
                "   border-radius: 2px; }"
            )
            
            percentVal = int(getattr(self.task, 'progress', 0.0))
            percentLabel = QLabel(f"{percentVal}%", self.taskContentWidget)
            percentLabel.setFont(QFont(activeFont, 12, QFont.Weight.Bold))
            percentLabel.setStyleSheet(f"color: {theme.card_project_text}; background: transparent; border: none;")

            progDetails.addWidget(percentLabel)
            progDetails.addWidget(progBar)
            taskDetails.addLayout(progDetails)

            # Store references for in-place UI updates
            self.sub_progBar = progBar
            self.sub_percentLabel = percentLabel
        layout.addLayout(taskDetails, 3)

        actionBtns = QGridLayout()
        actionBtns.setContentsMargins(0, 8, 0, 8)
        
        btnPlus = HoverButton("+", parent=self.taskContentWidget, animator=self.animator)
        btnPlus.setFixedSize(32, 32)
        btnPlus.setFont(QFont(activeFont, 12, QFont.Weight.Bold))
        btnPlus.setStyleSheet(
            f"background: qlineargradient(x1:0, y1:0, x2:1, y2:1, stop:0.2 {theme.state_pos_bg.hex1}, stop:0.8 {theme.state_pos_bg.hex2});"
            f"color: {theme.core_buttontext};"
            f"border: 2px solid {theme.state_pos_border}; border-radius: 8px;"
            f"outline: none;"
        )
        btnPlus.setHoverData(["border"], [theme.state_pos_border], [theme.state_pos_border_hover])
        btnPlus.setToolTip("Add Subtask")
        btnPlus.clicked.connect(self.createSubtaskPrompt)

        btnEdit = EditIconButton(parent=self.taskContentWidget, animator=self.animator)
        btnEdit.clicked.connect(self.editTaskPrompt)

        btnDelete = DeleteIconButton(parent=self.taskContentWidget, animator=self.animator, fixed_width=70)
        btnDelete.clicked.connect(self.deleteTaskPrompt)

        actionBtns.addWidget(btnPlus, 0, 0)
        actionBtns.addWidget(btnEdit, 0, 1)
        actionBtns.addWidget(btnDelete, 1, 0, 1, 2)
        layout.addLayout(actionBtns)

        contentContainer.addWidget(self.taskContentWidget)

        if has_subtasks:
            for sub in self.task.subtasks:
                sub.controller_ref = controller
                subtaskCard = SubtaskCardWidget(sub, self, on_update_callback=self.on_update_callback)
                contentContainer.addWidget(subtaskCard)

    def eventFilter(self, obj, event):
        if obj is self and not bool(self.task.subtasks):
            controller = self._get_host()
            theme = (
                controller.current_theme
                if controller and hasattr(controller, "current_theme")
                else Themes.THEME_DEFAULT
            )
            completed = bool(self.task.status)
            b_col = theme.state_pos_border if completed else theme.state_neutral_border
            hl_col = theme.state_pos_border_hover

            if event.type() == QEvent.Type.Enter:
                if self.animator:
                    self.animator.animateOnHover(obj, ["border"], [b_col], [hl_col])
                return True
            elif event.type() == QEvent.Type.Leave:
                if self.animator:
                    self.animator.animateOnHover(obj, ["border"], [hl_col], [b_col])
                return True
        return super().eventFilter(obj, event)

    def mousePressEvent(self, event):
        """Toggles the checkbox when clicking a task card that has no subtasks."""
        if (
            event.button() == Qt.MouseButton.LeftButton
            and not bool(self.task.subtasks)
            and hasattr(self, "checkbox")
            and not self.checkbox.underMouse()
        ):
            self.checkbox.setChecked(not self.checkbox.isChecked())
        super().mousePressEvent(event)

    def onCheckboxChanged(self, state):
        new_status = (state == Qt.CheckState.Checked.value or state == 2)
        self.task.status = new_status

        controller = self._get_host()
        theme = controller.current_theme if controller else Themes.THEME_DEFAULT
        
        start_bg1 = theme.card_task_bg.hex1 if new_status else theme.state_pos_bg.hex1
        end_bg1 = theme.state_pos_bg.hex1 if new_status else theme.card_task_bg.hex1

        start_bg2 = theme.card_task_bg.hex2 if new_status else theme.state_pos_bg.hex2
        end_bg2 = theme.state_pos_bg.hex2 if new_status else theme.card_task_bg.hex2
        
        start_text = theme.card_progress.hex2 if new_status else theme.core_text
        end_text = theme.core_text if new_status else theme.card_progress.hex2

        if self.animator:
            self.animator.animateGradient(self, start_bg1, end_bg1, start_bg2, end_bg2, duration=150, direction="vertical")
            if hasattr(self, 'nameLabel'):
                self.animator.runAnimation(self.nameLabel, "text", start_text, end_text, duration=150)

        if self.on_update_callback:
            QTimer.singleShot(250, self.on_update_callback)

    def createSubtaskPrompt(self):
        from Modals import CreateTaskOverlay
        controller = self._get_host()
        if not controller:
            return
        controller.is_modal_active = True
        CreateTaskOverlay(
            parent=controller.stackedWidget,
            animator=controller.animator,
            activeFont=controller.activeJetFamFont,
            title=f"CREATE SUBTASK FOR\n'{self.nameLabel.text()}'",
            is_subtask=True,
            on_create_callback=self.onSubtaskCreated,
            controller=controller,
        )
    
    def onSubtaskCreated(self, sub_name, sub_weight=None):
        new_sub = Subtask(
            parentID=self.task.taskID,
            subtaskID=int(time.time()),
            name=sub_name,
            desc="",
            tags=[],
            weight=sub_weight if sub_weight else Weight.MEDIUM_PRIORITY,
            status=False
        )
        new_sub.controller_ref = self.task.controller_ref
        if not hasattr(self.task, 'subtasks') or self.task.subtasks is None:
            self.task.subtasks = []
        self.task.subtasks.append(new_sub)
        
        # Force refresh the list to display the newly added subtask card
        if self.on_update_callback:
            self.on_update_callback(refresh_list=True)

    def editTaskPrompt(self):
        from Modals import EditTaskOverlay
        controller = self._get_host()
        if not controller:
            return
        controller.is_modal_active = True
        EditTaskOverlay(
            parent=controller.stackedWidget,
            animator=controller.animator,
            activeFont=controller.activeJetFamFont,
            task=self.task,
            on_save_callback=self.onTaskEdited,
            controller=controller
        )

    def onTaskEdited(self, new_name, new_deadline, new_weight=None):
        self.task.name = new_name
        self.task.deadline = new_deadline
        if new_weight is not None:
            self.task.weight = new_weight
        if self.on_update_callback:
            self.on_update_callback(refresh_list=True)

    def deleteTaskPrompt(self):
        from Modals import ConfirmActionOverlay
        controller = self._get_host()
        if not controller:
            return
        controller.is_modal_active = True
        ConfirmActionOverlay(
            parent=controller.stackedWidget,
            animator=controller.animator,
            activeFont=controller.activeJetFamFont,
            title="DELETE TASK",
            message=f"Are you sure you want to delete task '{self.task.name}'?\nThis action cannot be undone.",
            on_confirm=self.performDelete,
            controller=controller
        )

    def performDelete(self):
        project_ref = getattr(self.task, 'project_ref', None)
        if project_ref and hasattr(project_ref, 'tasks'):
            project_ref.tasks = [t for t in project_ref.tasks if (t.taskID if hasattr(t, 'taskID') else t.get("taskID")) != self.task.taskID]
        if self.on_update_callback:
            self.on_update_callback(refresh_list=True)

class SubtaskCardWidget(QFrame):
    """Custom widget for Subtask Cards"""
    def __init__(self, subtask, parent=None, on_update_callback=None):
        super().__init__(parent)
        self.subtask = subtask
        self.on_update_callback = on_update_callback
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setup_ui()

    def _get_host(self) -> Optional[Protocols.AppHost]:
        return getattr(self.subtask, "controller_ref", None)

    def setup_ui(self):
        controller = self._get_host()
        activeFont = controller.activeJetFamFont if controller else "Arial"
        theme = controller.current_theme if controller else Themes.THEME_DEFAULT
        self.animator = controller.animator if controller else None
        self.json_handler = controller.json_handler

        completed = bool(getattr(self.subtask, 'status', False))

        bg1 = theme.state_pos_bg.hex1 if completed else theme.state_neutral_border
        bg2 = theme.state_pos_bg.hex2 if completed else theme.state_neutral_border
        border_col = theme.state_pos_border if completed else theme.state_neutral_border_hover

        self.setMinimumWidth(0)
        self.setObjectName("SubtaskCard")
        self.setStyleSheet(
            f"    background: qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 {bg1}, stop:1 {bg2});"
            f"    border: 3px solid {border_col};"
            f"    border-radius: 15px;"
        )
        self.installEventFilter(self)
        self.setToolTip("Mark as Done")

        contentContainer = QHBoxLayout(self)
        contentContainer.setContentsMargins(10, 8, 10, 8)

        self.checkbox = CustomCheckBox("", checkmark_color=theme.card_project_text)
        self.checkbox.setChecked(completed)
        self.checkbox.setFont(QFont(activeFont, 14, QFont.Weight.Bold))
        self.checkbox.stateChanged.connect(self.onCheckboxChanged)

        chk_border = theme.state_pos_border if completed else theme.state_neutral_border
        
        self.checkbox.setStyleSheet(
            f"QCheckBox {{"
            f"    color: {theme.card_project_text};"
            f"    background: transparent;"
            f"    border: none; outline: none;"
            f"}}"
            f"QCheckBox::indicator {{"
            f"    width: 18px; height: 18px;"
            f"    background: {theme.state_neutral_bg.hex1};"
            f"    border: 2px solid {chk_border}; border-radius: 4px;"
            f"    outline: none;"
            f"}}"
            f"QCheckBox::indicator:checked {{"
            f"    background: {theme.state_pos_border};"
            f"    border: 2px solid {theme.state_pos_border};"
            f"    outline: none;"
            f"}}"
        )
        contentContainer.addWidget(self.checkbox)

        self.subtaskDetailsContainer = QVBoxLayout()
        self.subtaskDetailsContainer.setContentsMargins(0, 0, 0, 0)

        sub_name = getattr(self.subtask, "name", "")
        self.nameLabel = QLabel(sub_name)
        self.nameLabel.setFont(QFont(activeFont, 12, QFont.Weight.Bold))
        self.nameLabel.setWordWrap(True)
        self.nameLabel.setStyleSheet(f"color: {theme.core_text}; border: none; background: transparent;")

        sub_weight = getattr(self.subtask, "weight", None)
        weight_str = sub_weight.name.replace("_", " ").title() if hasattr(sub_weight, "name") else str(sub_weight)
        self.weightLabel = QLabel(weight_str)
        self.weightLabel.setFont(QFont(activeFont, 9, QFont.Weight.Light))
        self.weightLabel.setStyleSheet(f"color: {theme.core_text}; border: none; background: transparent;")

        self.subtaskDetailsContainer.addWidget(self.nameLabel)
        self.subtaskDetailsContainer.addWidget(self.weightLabel)
        contentContainer.addLayout(self.subtaskDetailsContainer, 1)

        btnEdit = EditIconButton(parent=self, animator=self.animator)
        btnEdit.clicked.connect(self.editTaskPrompt)

        btnDelete = DeleteIconButton(parent=self, animator=self.animator)
        btnDelete.clicked.connect(self.deleteTaskPrompt)

        contentContainer.addWidget(btnEdit)
        contentContainer.addWidget(btnDelete)

    def eventFilter(self, obj, event):
        controller = self._get_host()
        theme = controller.current_theme if controller and hasattr(controller, 'current_theme') else Themes.THEME_DEFAULT
        completed = bool(getattr(self.subtask, 'status', False))
        
        b_col = theme.state_pos_border if completed else theme.state_neutral_border_hover
        hl_col = theme.state_pos_border_hover

        if obj.objectName() == "SubtaskCard":
            if event.type() == QEvent.Type.Enter:
                if self.animator:
                    self.animator.animateOnHover(obj, ["border"], [b_col], [hl_col])
                return True
            elif event.type() == QEvent.Type.Leave:
                if self.animator:
                    self.animator.animateOnHover(obj, ["border"], [hl_col], [b_col])
                return True
        return super().eventFilter(obj, event)

    def mousePressEvent(self, event):
        """Toggles the checkbox when clicking anywhere on the subtask card widget."""
        if event.button() == Qt.MouseButton.LeftButton:
            self.checkbox.setChecked(not self.checkbox.isChecked())
        super().mousePressEvent(event)

    def onCheckboxChanged(self, state):
        new_status = (state == Qt.CheckState.Checked.value or state == 2)
        self.subtask.status = new_status

        controller = self._get_host()
        theme = controller.current_theme if controller and hasattr(controller, 'current_theme') else Themes.THEME_DEFAULT

        start_bg1 = theme.state_neutral_border if new_status else theme.state_pos_bg.hex1
        end_bg1 = theme.state_pos_bg.hex1 if new_status else theme.state_neutral_border

        start_bg2 = theme.state_neutral_border if new_status else theme.state_pos_bg.hex2
        end_bg2 = theme.state_pos_bg.hex2 if new_status else theme.state_neutral_border

        if self.animator:
            self.animator.animateGradient(self, start_bg1, end_bg1, start_bg2, end_bg2, duration=150, direction="vertical")

        if self.on_update_callback:
            QTimer.singleShot(250, self.on_update_callback)

    def editTaskPrompt(self):
        from Modals import EditTaskOverlay
        controller = self._get_host()
        if not controller:
            return
        controller.is_modal_active = True
        EditTaskOverlay(
            parent=controller.stackedWidget,
            animator=controller.animator,
            activeFont=controller.activeJetFamFont,
            title="EDIT SUBTASK",
            is_subtask=True,
            task=self.subtask,
            on_save_callback=self.onSubtaskEdited,
            controller=controller
        )

    def onSubtaskEdited(self, new_name, new_deadline, new_weight=None):
        self.subtask.name = new_name
        if new_weight is not None:
            self.subtask.weight = new_weight
        if self.on_update_callback:
            self.on_update_callback(refresh_list=True)

    def deleteTaskPrompt(self):
        from Modals import ConfirmActionOverlay
        controller = self._get_host()
        if not controller:
            return
        controller.is_modal_active = True
        ConfirmActionOverlay(
            parent=controller.stackedWidget,
            animator=controller.animator,
            activeFont=controller.activeJetFamFont,
            title="DELETE SUBTASK",
            message=f"Are you sure you want to delete subtask '{self.subtask.name}'?\nThis action cannot be undone.",
            on_confirm=self.performDelete,
            controller=controller
        )

    def performDelete(self):
        parent_task = self.parent().task if self.parent() and hasattr(self.parent(), 'task') else None
        if parent_task and hasattr(parent_task, 'subtasks'):
            parent_task.subtasks = [s for s in parent_task.subtasks if (s.subtaskID if hasattr(s, 'subtaskID') else s.get("subtaskID")) != self.subtask.subtaskID]
        if self.on_update_callback:
            self.on_update_callback(refresh_list=True)

class IconCard(QFrame):
    """Selectable card widget holding a tinted icon and clean label inside a QVBoxLayout."""
    def __init__(self, icon_name: str, parent=None, on_select=None, controller=None, theme=None, active_font: str = None):
        super().__init__(parent)
        self.icon_name = icon_name
        self.on_select = on_select
        self.controller = controller
        self.theme = theme or (controller.current_theme if controller and hasattr(controller, "current_theme") else Themes.THEME_DEFAULT)
        self.activeFont = active_font or (controller.activeJetFamFont if controller and hasattr(controller, "activeJetFamFont") else "Arial")
        self.animator = getattr(controller, "animator", None) if controller else None

        self.setObjectName("icon_card")
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)

        self.normal_color = QColor(self.theme.core_text)
        self.hover_color = QColor(self.theme.state_pos_bg.hex2)

        self.normal_pixmap: Optional[QPixmap] = None
        self.hover_pixmap: Optional[QPixmap] = None
        self._hover_progress: float = 0.0
        self._pixmap_anim: Optional[QVariantAnimation] = None

        self.setup_ui()

    @staticmethod
    def _format_display_name(filename: str) -> str:
        stem = os.path.splitext(os.path.basename(filename))[0]
        parts = stem.split("_")
        return parts[-1] if parts else stem

    def _load_and_cache_pixmaps(self):
        resolved = get_resolved_icon_path(self.icon_name)
        if not resolved:
            return
        base_pm = QPixmap(resolved)
        if base_pm.isNull():
            return
        scaled_pm = base_pm.scaled(
            QSize(32, 32),
            Qt.AspectRatioMode.KeepAspectRatio,
            Qt.TransformationMode.SmoothTransformation,
        )
        self.normal_pixmap = tint_pixmap(scaled_pm, self.normal_color)
        self.hover_pixmap = tint_pixmap(scaled_pm, self.hover_color)

    def _render_blended_pixmap(self, t: float) -> Optional[QPixmap]:
        if not self.normal_pixmap or self.normal_pixmap.isNull():
            return self.hover_pixmap
        if not self.hover_pixmap or self.hover_pixmap.isNull():
            return self.normal_pixmap

        t = max(0.0, min(1.0, float(t)))
        if t <= 0.0:
            return self.normal_pixmap
        if t >= 1.0:
            return self.hover_pixmap

        blended = QPixmap(self.normal_pixmap.size())
        blended.fill(Qt.GlobalColor.transparent)

        painter = QPainter(blended)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform, True)

        painter.setOpacity(1.0 - t)
        painter.drawPixmap(0, 0, self.normal_pixmap)

        painter.setOpacity(t)
        painter.drawPixmap(0, 0, self.hover_pixmap)
        painter.end()
        return blended

    def _on_pixmap_anim_value(self, value: float):
        try:
            self._hover_progress = float(value)
            pm = self._render_blended_pixmap(self._hover_progress)
            if pm and not pm.isNull():
                self.iconLabel.setPixmap(pm)
                self.iconLabel.update()
        except RuntimeError:
            return

    def _apply_visual_state(self, hovered: bool, animate: bool = True):
        target_t = 1.0 if hovered else 0.0
        start_col = self.hover_color.name() if not hovered else self.normal_color.name()
        end_col = self.hover_color.name() if hovered else self.normal_color.name()

        if not animate:
            if self._pixmap_anim is not None:
                self._pixmap_anim.stop()
            self._hover_progress = target_t
            pm = self._render_blended_pixmap(target_t)
            if pm and not pm.isNull():
                self.iconLabel.setPixmap(pm)
            self.nameLabel.setStyleSheet(f"color: {end_col}; background: transparent; border: none;")
            self.iconLabel.update()
            self.nameLabel.update()
            self.update()
            return

        if self._pixmap_anim is not None:
            self._pixmap_anim.stop()

        self._pixmap_anim = QVariantAnimation(self)
        self._pixmap_anim.setDuration(250)
        self._pixmap_anim.setStartValue(self._hover_progress)
        self._pixmap_anim.setEndValue(target_t)
        self._pixmap_anim.setEasingCurve(QEasingCurve.Type.OutCubic)
        self._pixmap_anim.valueChanged.connect(self._on_pixmap_anim_value)
        self._pixmap_anim.start()

        if self.animator:
            self.animator.runAnimation(self.nameLabel, "text", start_col, end_col, duration=160)
        else:
            self.nameLabel.setStyleSheet(f"color: {end_col}; background: transparent; border: none;")

        self.nameLabel.update()
        self.update()

    def setup_ui(self):
        self.setFont(QFont(self.activeFont, 9, QFont.Weight.Bold))
        self.setStyleSheet("QFrame#icon_card { background: transparent; border: none; }")

        cardLayout = QVBoxLayout(self)
        cardLayout.setContentsMargins(6, 6, 6, 6)
        cardLayout.setSpacing(4)
        cardLayout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.iconLabel = QLabel("", self)
        self.iconLabel.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.iconLabel.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents, True)
        self.iconLabel.setStyleSheet("background: transparent; border: none;")

        self.nameLabel = QLabel(self._format_display_name(self.icon_name), self)
        self.nameLabel.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.nameLabel.setFont(QFont(self.activeFont, 9, QFont.Weight.Bold))
        self.nameLabel.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents, True)
        self.nameLabel.setStyleSheet(f"color: {self.normal_color.name()}; background: transparent; border: none;")

        cardLayout.addWidget(self.iconLabel)
        cardLayout.addWidget(self.nameLabel)

        self._load_and_cache_pixmaps()
        self._apply_visual_state(hovered=False, animate=False)

    def enterEvent(self, event):
        self._apply_visual_state(hovered=True, animate=True)
        super().enterEvent(event)

    def leaveEvent(self, event):
        self._apply_visual_state(hovered=False, animate=True)
        super().leaveEvent(event)

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton and self.on_select:
            self.on_select(self.icon_name)
        super().mousePressEvent(event)

class TagCard(QFrame):
    def __init__(self, tag: str, parent=None, update_callback=None):
        super().__init__(parent)

# Reusable Interactables
class HoverButton(QPushButton):
    """Custom Button that supports AnimationHandler's functionalities"""
    def __init__(self, text, parent=None, animator=None):
        super().__init__(text, parent)
        self.animator = animator
        self.anim_type = ["border"]
        self.start_val = []
        self.end_val = []
        self.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self.setCursor(Qt.CursorShape.PointingHandCursor)

    def setHoverData(self, anim_type, start_val, end_val):
        """Stores animation details and binds hover transitions via Animator."""
        self.anim_type = anim_type
        self.start_val = start_val
        self.end_val = end_val
        if self.animator and self.start_val and self.end_val:
            self.animator.bindHover(self, self.anim_type, self.start_val, self.end_val)

class EditIconButton(HoverButton):
    """Reusable Edit button with preset styling and icon resolution"""
    def __init__(self, parent=None, animator=None, theme=None):
        super().__init__("", parent=parent, animator=animator)
        theme = theme or (parent.controller_ref.current_theme if parent and hasattr(parent, 'controller_ref') and parent.controller_ref else Themes.THEME_DEFAULT)
        
        self.setFixedSize(32, 32)
        edit_icon_path = get_resolved_icon_path("icon_project_edit.png")
        if edit_icon_path and os.path.exists(edit_icon_path):
            pm = QPixmap(edit_icon_path).scaled(18, 18, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation)
            tinted_pm = tint_pixmap(pm, QColor(theme.core_buttontext))
            self.setIcon(QIcon(tinted_pm))
            self.setIconSize(QSize(18, 18))
            
        self.setStyleSheet(
            f"background: qlineargradient(x1:0, y1:0, x2:1, y2:1, stop:0.2 {theme.state_pos_bg.hex1}, stop:0.8 {theme.state_pos_bg.hex2});"
            f"color: {theme.core_buttontext};"
            f"border: 2px solid {theme.state_pos_border}; border-radius: 8px;"
            f"outline: none;"
        )
        self.setHoverData(["border"], [theme.core_border], [theme.state_pos_border_hover])
        self.setToolTip("Edit Info")

class TagsIconButton(HoverButton):
    """Reusable Delete button with preset styling and icon resolution"""
    def __init__(self, parent=None, animator=None, theme=None, fixed_width=32):
        super().__init__("", parent=parent, animator=animator)
        theme = theme or (parent.controller_ref.current_theme if parent and hasattr(parent, 'controller_ref') and parent.controller_ref else Themes.THEME_DEFAULT)
        
        self.setFixedSize(fixed_width, 32)
        tags_icon_path = get_resolved_icon_path("icon_sidebar_tags.png")
        if tags_icon_path and os.path.exists(tags_icon_path):
            pm = QPixmap(tags_icon_path).scaled(18, 18, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation)
            tinted_pm = tint_pixmap(pm, QColor(theme.core_buttontext))
            self.setIcon(QIcon(tinted_pm))
            self.setIconSize(QSize(18, 18))
            
        self.setStyleSheet(
            f"background: qlineargradient(x1:0, y1:0, x2:1, y2:1, stop:0.2 {theme.state_pos_bg.hex1}, stop:0.8 {theme.state_pos_bg.hex2});"
            f"color: {theme.core_buttontext};"
            f"border: 2px solid {theme.state_pos_border}; border-radius: 8px;"
            f"outline: none;"
        )
        self.setHoverData(["border"], [theme.state_pos_border], [theme.state_pos_border_hover])
        self.setToolTip("Edit Tags")

class DeleteIconButton(HoverButton):
    """Reusable Delete button with preset styling and icon resolution"""
    def __init__(self, parent=None, animator=None, theme=None, fixed_width=32):
        super().__init__("", parent=parent, animator=animator)
        theme = theme or (parent.controller_ref.current_theme if parent and hasattr(parent, 'controller_ref') and parent.controller_ref else Themes.THEME_DEFAULT)
        
        self.setFixedSize(fixed_width, 32)
        delete_icon_path = get_resolved_icon_path("icon_project_delete.png")
        if delete_icon_path and os.path.exists(delete_icon_path):
            pm = QPixmap(delete_icon_path).scaled(18, 18, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation)
            tinted_pm = tint_pixmap(pm, QColor(theme.core_buttontext))
            self.setIcon(QIcon(tinted_pm))
            self.setIconSize(QSize(18, 18))
            
        self.setStyleSheet(
            f"background: qlineargradient(x1:0, y1:0, x2:1, y2:1, stop:0.2 {theme.state_neg_bg.hex1}, stop:0.8 {theme.state_neg_bg.hex2});"
            f"color: {theme.core_buttontext};"
            f"border: 2px solid {theme.state_neg_border}; border-radius: 8px;"
            f"outline: none;"
        )
        self.setHoverData(["border"], [theme.core_border], [theme.state_neg_border_hover])
        self.setToolTip("Delete")

class ArchiveIconButton(HoverButton):
    """Reusable Delete button with preset styling and icon resolution"""
    def __init__(self, parent=None, animator=None, theme=None, fixed_width=32):
        super().__init__("", parent=parent, animator=animator)
        theme = theme or (parent.controller_ref.current_theme if parent and hasattr(parent, 'controller_ref') and parent.controller_ref else Themes.THEME_DEFAULT)
        
        self.setFixedSize(fixed_width, 32)
        delete_icon_path = get_resolved_icon_path("icon_sidebar_archive.png")
        if delete_icon_path and os.path.exists(delete_icon_path):
            pm = QPixmap(delete_icon_path).scaled(18, 18, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation)
            tinted_pm = tint_pixmap(pm, QColor(theme.core_buttontext))
            self.setIcon(QIcon(tinted_pm))
            self.setIconSize(QSize(18, 18))
            
        self.setStyleSheet(
            f"background: qlineargradient(x1:0, y1:0, x2:1, y2:1, stop:0.2 {theme.state_neutral_bg.hex1}, stop:0.8 {theme.state_neutral_bg.hex2});"
            f"color: {theme.core_buttontext};"
            f"border: 2px solid {theme.state_neutral_border}; border-radius: 8px;"
            f"outline: none;"
        )
        self.setHoverData(["border"], [theme.state_neg_border], [theme.state_neg_border_hover])
        self.setToolTip("Archive Project")

class CustomCheckBox(QCheckBox):
    """Custom QCheckBox that paints the checkmark directly inside its indicator box."""
    def __init__(self, text="", parent=None, checkmark_color="#ffffff"):
        super().__init__(text, parent)
        self.checkmark_color = checkmark_color

    def paintEvent(self, event):
        super().paintEvent(event)
        if self.isChecked():
            painter = QPainter(self)
            painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
            
            opt = QStyleOptionButton()
            self.initStyleOption(opt)
            ind_rect = self.style().subElementRect(QStyle.SubElement.SE_CheckBoxIndicator, opt, self)
            
            if ind_rect.isValid() and not ind_rect.isEmpty():
                size = min(ind_rect.width(), ind_rect.height())
                pen = QPen(QColor(self.checkmark_color), 2.5, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap, Qt.PenJoinStyle.RoundJoin)
                painter.setPen(pen)
                
                path = QPainterPath()
                x = ind_rect.x()
                y = ind_rect.y()
                path.moveTo(x + size * 0.25, y + size * 0.55)
                path.lineTo(x + size * 0.45, y + size * 0.75)
                path.lineTo(x + size * 0.75, y + size * 0.3)
                painter.drawPath(path)
            painter.end()

class CustomDropdown(QComboBox):
    """Custom dropdown button & menu with preset general styling"""
    def __init__(self, parent=None, controller=None, stylesheet_override=None):
        super().__init__(parent)
        self.stylesheet_override = stylesheet_override
        self.controller = controller
        self.theme = self.controller.current_theme

        if stylesheet_override:
            self.setStyleSheet(self.stylesheet_override)
        else:
            self.setStyleSheet(
                f"QComboBox {{"
                f"    background: qlineargradient(x1:0, y1:0, x2:1, y2:1, stop:0.2 {self.theme.state_pos_bg.hex1}, stop:0.8 {self.theme.state_pos_bg.hex2});"
                f"    color: {self.theme.core_text}; outline: none;"
                f"    border: 3px solid {self.theme.core_border}; border-radius: 10px; padding: 5px 10px;"
                f"}}"
                f"QComboBox::drop-down {{"
                f"    subcontrol-origin: padding; subcontrol-position: top right;"
                f"    width: 28px;"
                f"    background-color: {self.theme.core_text};"
                # f"    border-left: 2px solid {self.theme.core_border};"
                f"    border-top-right-radius: 7px;"
                f"    border-bottom-right-radius: 7px;"
                f"}}"
                f"QComboBox::down-arrow {{" # TODO: Replace with custom image
                f"    image: none;"
                f"    border-left: 5px solid transparent;"
                f"    border-right: 5px solid transparent;"
                f"    border-top: 6px solid {self.theme.core_border};"
                f"    margin-right: 2px;"
                f"}}"
                f"QComboBox QAbstractItemView {{"
                f"    background: qlineargradient(x1:0, y1:0, x2:1, y2:1, stop:0.2 {self.theme.card_project_bg.hex1}, stop:0.8 {self.theme.card_project_bg.hex2});"
                f"    color: {self.theme.core_text};"
                f"    border: 3px solid {self.theme.core_border}; border-radius: 10px; padding: 4px;" 
                f"}}"
                f"QComboBox QAbstractItemView::item:selected {{"
                f"    background: qlineargradient(x1:0, y1:0, x2:1, y2:1, stop:0.2 {self.theme.state_pos_bg.hex1}, stop:0.8 {self.theme.state_pos_bg.hex2});"
                f"    color: {self.theme.core_buttontext};"
                f"    border: none; border-radius: 6px; padding: 6px;"
                f"}}"
                f"QComboBox QAbstractItemView::item:hover {{"
                f"    background: qlineargradient(x1:0, y1:0, x2:1, y2:1, stop:0.2 {self.theme.card_task_bg.hex1}, stop:0.8 {self.theme.card_task_bg.hex2});"
                f"    color: {self.theme.core_buttontext};"
                f"    border: none; border-radius: 6px; padding: 6px;"
                f"}}"
                f"QComboBox QAbstractItemView QScrollBar:vertical {{"
                f"    background: {getattr(self.theme, 'scroll_track', '#1a1a1a')};"
                f"    width: 10px;"
                f"    margin: 4px 2px 4px 2px;"
                f"    border: 1px solid {getattr(self.theme, 'scroll_border', '#333333')}; border-radius: 5px;"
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

        self.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self.view().setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self.view().viewport().setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self.view().window().setWindowFlags(
            self.view().window().windowFlags()
            | Qt.WindowType.FramelessWindowHint
            | Qt.WindowType.NoDropShadowWindowHint
        )
        self.view().window().setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground, True)

class ColourBubble(QWidget):
    """Circular colour swatch preview paired with a label."""
    def __init__(self, bg_css: str, hex_text: str = "", controller=None, circle_size: int = 80, parent: Optional[QWidget] = None,):
        super().__init__(parent)
        self.controller = controller
        self.theme = getattr(self.controller, "current_theme", Themes.THEME_DEFAULT)
        self.active_font = getattr(self.controller, "activeJetFamFont", "Arial")
        self.circle_size = circle_size

        self.setStyleSheet("background: transparent; border: none;")

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(4)

        self.circle = QWidget(self)
        self.circle.setFixedSize(self.circle_size, self.circle_size)
        self.circle.setStyleSheet(
            f"{bg_css}"
            f"border: 3px solid {self.theme.core_border};"
            f"border-radius: {self.circle_size // 2}px; outline: none;"
        )

        self.label = QLabel(hex_text if not hex_text == "transparent" else "blank", self)
        self.label.setFont(QFont(self.active_font, 8))
        self.label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.label.setStyleSheet(
            f"color: {self.theme.core_text}; "
            f"background: transparent; border: none; outline: none;"
        )

        layout.addWidget(self.circle, alignment=Qt.AlignmentFlag.AlignHCenter)
        layout.addWidget(self.label, alignment=Qt.AlignmentFlag.AlignHCenter)
        layout.addStretch()

    @staticmethod
    def make_blank_bubble_slot(circle_size: int = 80, parent: Optional[QWidget] = None,) -> QWidget:
        """Transparent placeholder widget matching ColourBubble's geometry."""
        slot = QWidget(parent)
        slot.setStyleSheet("background: transparent; border: none;")

        layout = QVBoxLayout(slot)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(4)

        spacer_circle = QWidget(slot)
        spacer_circle.setFixedSize(circle_size, circle_size)
        spacer_circle.setStyleSheet("background: transparent; border: none;")

        spacer_label = QLabel("", slot)
        spacer_label.setFont(QFont("Arial", 12))
        spacer_label.setStyleSheet("background: transparent; border: none;")

        layout.addWidget(spacer_circle, alignment=Qt.AlignmentFlag.AlignHCenter)
        layout.addWidget(spacer_label, alignment=Qt.AlignmentFlag.AlignHCenter)
        layout.addStretch()
        return slot

class _NoFocusRectStyle(QProxyStyle):
    """Prevents Qt from painting dotted focus rectangles on dropdown popup items."""
    def drawPrimitive(self, element, option, painter, widget=None):
        if element == QStyle.PrimitiveElement.PE_FrameFocusRect:
            return
        super().drawPrimitive(element, option, painter, widget)

class CustomTabWidget(QTabWidget):
    def __init__(self, parent=None, controller=None):
        super().__init__(parent)
        self.parent = parent
        self.controller = controller
        self.theme = controller.current_theme

        self.setTabBar(CustomTabBar(self, controller=self.controller))
        self.setTabPosition(QTabWidget.TabPosition.West)
        self.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self.setMovable(False)
        self.setTabsClosable(False)
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        self.setStyleSheet(
            f"QTabWidget {{"
            f"  background: transparent; border: none;"
            f"}}"
            f"QTabWidget::pane {{"
            f"  background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0.2 {self.theme.state_neutral_bg.hex1}, stop:0.8 {self.theme.state_neutral_bg.hex2});"
            f"  border-top: 3px solid {self.theme.core_border};"
            f"  border-left: none;"
            f"  border-right: 3px solid {self.theme.core_border};"
            f"  border-bottom: 3px solid {self.theme.core_border};"
            f"  border-top-right-radius: 20px;"
            f"  border-bottom-right-radius: 20px;"
            f"}}"
            f"QTabWidget::tab-bar {{"
            f"  background: transparent; border: none;"
            f"}}"
        )

    def paintEvent(self, event):
        super().paintEvent(event)

        bar = self.tabBar()
        idx = self.currentIndex()
        if not bar or idx < 0 or bar.count() == 0:
            return

        theme = getattr(self.controller, "current_theme", self.theme)
        border_w = 3
        half_w = border_w / 2.0
        desired_r = 8.0

        tab_rect_local = bar.tabRect(idx)
        if not tab_rect_local.isValid():
            return

        active_rect = QRect(bar.mapTo(self, tab_rect_local.topLeft()), tab_rect_local.size())
        widget_rect = self.rect()

        # Seam X sits right where the tab meets the pane
        seam_x = float(active_rect.right()) + half_w
        y_top = float(active_rect.top())
        y_bot = float(active_rect.bottom())
        top_bound = float(widget_rect.top()) + half_w
        bot_bound = float(widget_rect.bottom()) - half_w

        # Intelligently scale corner radius to fit available vertical space
        r_top = min(desired_r, max(0.0, (y_top - top_bound) * 0.5))
        r_bot = min(desired_r, max(0.0, (bot_bound - y_bot) * 0.5))

        pen = QPen(
            QColor(theme.core_border),
            float(border_w),
            Qt.PenStyle.SolidLine,
            Qt.PenCapStyle.RoundCap,
            Qt.PenJoinStyle.RoundJoin,
        )

        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.setPen(pen)
        painter.setBrush(Qt.BrushStyle.NoBrush)

        # Upper left-edge segment down to the active tab's top junction
        if y_top > top_bound:
            upper_path = QPainterPath()
            upper_path.moveTo(seam_x, top_bound)
            if r_top > 0.5:
                upper_path.lineTo(seam_x, y_top - r_top)
                upper_path.quadTo(seam_x, y_top, seam_x - r_top, y_top)
                upper_path.lineTo(seam_x, y_top)
            else:
                upper_path.lineTo(seam_x, y_top)
            painter.drawPath(upper_path)

        if bot_bound > y_bot:
            lower_path = QPainterPath()
            lower_path.moveTo(seam_x, y_bot)
            if r_bot > 0.5:
                lower_path.lineTo(seam_x - r_bot, y_bot)
                lower_path.quadTo(seam_x, y_bot, seam_x, y_bot + r_bot)
                lower_path.lineTo(seam_x, bot_bound)
            else:
                lower_path.lineTo(seam_x, bot_bound)
            painter.drawPath(lower_path)

        painter.end()

class CustomTabBar(QTabBar):
    """Custom tab bar for QTabWidgets"""
    def __init__(self, parent=None, controller=None, border_ratio: float = 0.6, border_thickness: int = 3):
        super().__init__(parent)
        self.parent = parent
        self.controller = controller
        self.theme = controller.current_theme
        self.border_ratio = max(0.1, min(1.0, float(border_ratio)))
        self.border_thickness = max(1, int(border_thickness))

        self.setFont(QFont(controller.activeJetFamFont, 10, QFont.Weight.Bold))
        self.setExpanding(True)
        self.setDrawBase(False)
        self.setFocusPolicy(Qt.FocusPolicy.NoFocus)

        self.setStyleSheet(
            f"QTabBar {{"
            f"  background: transparent; border: none;"
            f"}}"
            f"QTabBar::tab:left {{"
            f"  color: {self.theme.core_text};"
            f"  background: {self.theme.core_section_bg.hex1};"
            f"  border: 3px solid transparent;"
            f"  border-top-left-radius: 10px;"
            f"  border-bottom-left-radius: 10px;"
            f"  padding: 10px; outline: none;"
            f"}}"
            f"QTabBar::tab:left:hover {{"
            f"  color: {self.theme.core_hltext};"
            f"}}"
            f"QTabBar::tab:left:selected {{"
            f"  color: {self.theme.core_hltext};"
            f"  background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0.2 {self.theme.state_neutral_bg.hex2}, stop:0.8 {self.theme.state_neutral_bg.hex1});"
            f"  border-left: 3px solid {self.theme.core_border};"
            f"  border-right: none;"
            f"  border-top: 3px solid {self.theme.core_border};"
            f"  border-bottom: 3px solid {self.theme.core_border};"
            f"  outline: none;"
            f"}}"
        )

    def tabSizeHint(self, index: int) -> QSize:
        hint = super().tabSizeHint(index)
        count = self.count()
        if count <= 0:
            return hint

        if self.shape() in (
            QTabBar.Shape.RoundedWest,
            QTabBar.Shape.TriangularWest,
            QTabBar.Shape.RoundedEast,
            QTabBar.Shape.TriangularEast,
        ):
            parent_h = self.parentWidget().height() if self.parentWidget() else 0
            total_h = max(self.height(), parent_h)
            if total_h > 0:
                base_h, remainder = divmod(total_h, count)
                hint.setHeight(base_h + (1 if index < remainder else 0))
        return hint

    def resizeEvent(self, event) -> None:
        super().resizeEvent(event)
        self.updateGeometry()

    def paintEvent(self, event):
        # 1. Let QTabBar paint the styled tabs and rotated labels first
        painter = QPainter(self)
        opt = QStyleOptionTab()
        for index in range(self.count()):
            self.initStyleOption(opt, index)
            if event.rect().intersects(opt.rect):
                self.style().drawControl(QStyle.ControlElement.CE_TabBarTab, opt, painter, self)

        # 2. Draw a partial border along the right edge of the selected tab
        active_idx = self.currentIndex()
        if active_idx >= 0:
            tab_rect = self.tabRect(active_idx)
            if tab_rect.isValid() and event.rect().intersects(tab_rect):
                painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
                accent_hex = getattr(self.theme, "core_hltext", self.theme.core_border)
                pen = QPen(QColor(accent_hex), self.border_thickness, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap)
                painter.setPen(pen)

                span_h = int(tab_rect.height() * self.border_ratio)
                y_top = tab_rect.top() + (tab_rect.height() - span_h) // 2
                y_bot = y_top + span_h
                x_edge = tab_rect.right() - (self.border_thickness // 2)

                painter.drawLine(x_edge, y_top, x_edge, y_bot)
        painter.end()

# Popups
class DueTasksPopup(QWidget):
    """Floating hover card listing tasks and projects due on a hovered calendar date."""
    def __init__(self, date_label: str, task_names: list[str] = None, project_names: list[str] = None, parent: Optional[QWidget] = None, controller: Optional[Protocols.UIHost] = None):
        super().__init__(parent)
        task_names = list(task_names or [])
        project_names = list(project_names or [])

        self.controller = controller
        self.animator = getattr(controller, "animator", None) if controller else None
        self.theme = controller.current_theme if controller else Themes.THEME_DEFAULT
        active_font = controller.activeJetFamFont if controller else "Arial"

        self.setObjectName("DueTasksPopup")
        self.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
        self.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents, True)
        self.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose, True)

        self.setStyleSheet(
            "QWidget#DueTasksPopup {"
            f"    background: qlineargradient(x1:0, y1:0, x2:1, y2:1, stop:0.2 {self.theme.core_section_bg.hex1}, stop:0.8 {self.theme.core_section_bg.hex2});"
            f"    border: 2px solid {self.theme.core_border};"
            f"    border-radius: 12px;"
            "}"
        )

        layout = QVBoxLayout(self)
        layout.setContentsMargins(12, 10, 12, 10)
        layout.setSpacing(4)

        header = QLabel(f"DUE {date_label.upper()}", self)
        header.setFont(QFont(active_font, 9, QFont.Weight.Bold))
        header.setStyleSheet(f"color: {self.theme.core_hltext}; background: transparent; border: none;")
        layout.addWidget(header)

        maxStrLen = 25
        # Projects List
        if project_names:
            projs_hdr = QLabel("PROJECTS", self)
            projs_hdr.setFont(QFont(active_font, 8, QFont.Weight.Bold))
            projs_hdr.setStyleSheet(f"color: {self.theme.card_progress.hex2}; background: transparent; border: none; margin-top: 2px;")
            layout.addWidget(projs_hdr)

            for name in project_names:
                item_lbl = QLabel(f"• {name if len(name) < maxStrLen else name[:maxStrLen].rstrip() + '...'}", self)
                item_lbl.setFont(QFont(active_font, 10, QFont.Weight.Bold))
                item_lbl.setStyleSheet(f"color: {self.theme.core_text}; background: transparent; border: none;")
                layout.addWidget(item_lbl)

        # Tasks List
        if task_names:
            tasks_hdr = QLabel("TASKS", self)
            tasks_hdr.setFont(QFont(active_font, 8, QFont.Weight.Bold))
            tasks_hdr.setStyleSheet(f"color: {self.theme.state_pos_bg.hex2}; background: transparent; border: none; margin-top: 2px;")
            layout.addWidget(tasks_hdr)

            for name in task_names:
                item_lbl = QLabel(f"• {name if len(name) < maxStrLen else name[:maxStrLen].rstrip() + '...'}", self)
                item_lbl.setFont(QFont(active_font, 10, QFont.Weight.Bold))
                item_lbl.setStyleSheet(f"color: {self.theme.core_text}; background: transparent; border: none;")
                layout.addWidget(item_lbl)

    def popupAt(self, target_pos: QPoint, bounds_rect: QRect):
        self.adjustSize()
        margin = 10
        x = max(bounds_rect.left() + margin, min(target_pos.x(), bounds_rect.right() - self.width() - margin))
        y = max(bounds_rect.top() + margin, min(target_pos.y(), bounds_rect.bottom() - self.height() - margin))
        self.move(x, y)
        self.raise_()
        self.show()
        if self.animator:
            self.animator.animateOpacity(self, 0.0, 1.0, duration=140, easing=QEasingCurve.Type.OutCubic)

class IconPickerPopup(QWidget):
    """Pop-up widget that displays selectable icons. Uses IconCards."""
    def __init__(self, icon_keys: list[str], current_icon: str, on_select, theme, active_font: str, animator=None, controller=None, parent=None, cols: int = 3):
        super().__init__(parent)
        self.on_select = on_select
        self.theme = theme
        self.active_font = active_font
        self.animator = animator
        self.controller = controller

        self.max_height = 400
        self.setObjectName("IconPickerPopup")
        self.setMaximumHeight(900)
        self.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
        self.setStyleSheet(
            "QWidget#IconPickerPopup {"
            f"    background: qlineargradient(x1:0, y1:0, x2:1, y2:1, stop:0 {theme.core_section_bg.hex1}, stop:1 {theme.core_section_bg.hex2});"
            f"    border: 3px solid {theme.core_border};"
            f"    border-radius: 14px;"
            "}"
        )

        # Scroll Area
        outer_layout = QHBoxLayout(self)
        outer_layout.setContentsMargins(10, 10, 8, 10)
        outer_layout.setSpacing(6)

        self.scrollArea = QScrollArea(self)
        self.scrollArea.setWidgetResizable(True)
        self.scrollArea.setFrameShape(QFrame.Shape.NoFrame)
        self.scrollArea.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.scrollArea.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        self.scrollArea.setStyleSheet("background: transparent; border: none;")

        self.scrollContent = QWidget(self.scrollArea)
        self.scrollContent.setStyleSheet("background: transparent; border: none;")

        # Actual Content
        grid = QGridLayout(self.scrollContent)
        grid.setContentsMargins(2, 2, 4, 2)
        grid.setSpacing(10)

        for idx, icon_key in enumerate(icon_keys):
            row, col = divmod(idx, cols)
            card = IconCard(
                icon_name=icon_key,
                parent=self.scrollContent,
                on_select=self._pick,
                controller=self.controller,
                theme=self.theme,
                active_font=self.active_font,
            )
            grid.addWidget(card, row, col)

        self.scrollArea.setWidget(self.scrollContent)

        scrollbar = RoundedScrollBar(Qt.Orientation.Vertical, self.scrollArea, controller=self.controller)
        scrollbar.setFixedWidth(14)
        self.scrollArea.setVerticalScrollBar(scrollbar)

        outer_layout.addWidget(self.scrollArea, 1)
        outer_layout.addWidget(scrollbar)

        # Size to fit columns cleanly while capping height so vertical scrolling activates
        self.scrollContent.adjustSize()
        content_w = self.scrollContent.sizeHint().width()
        total_w = content_w + scrollbar.width() + 34
        desired_h = self.scrollContent.sizeHint().height() + 24
        self.resize(total_w, min(self.max_height, desired_h))

        self._icon_render_gen = getattr(self, "_icon_render_gen", 0) + 1
        gen = self._icon_render_gen
        batch_size = 6

        def render_chunk(start_idx=0):
            if gen != getattr(self, "_icon_render_gen", 0):
                return
            try:
                if not self.isVisible() or grid.parentWidget() is None:
                    return
            except RuntimeError:
                return

            end_idx = min(start_idx + batch_size, len(icon_keys))
            for idx in range(start_idx, end_idx):
                row, col = divmod(idx, cols)
                card = IconCard(
                    icon_name=icon_keys[idx],
                    parent=self.scrollContent,
                    on_select=self._pick,
                    controller=self.controller,
                    theme=self.theme,
                    active_font=self.active_font,
                )
                grid.addWidget(card, row, col)

            if end_idx < len(icon_keys):
                QTimer.singleShot(140, lambda s=end_idx: render_chunk(s))

        QTimer.singleShot(0, lambda: render_chunk(0))

    def _pick(self, icon_key: str):
        if self.on_select:
            self.on_select(icon_key)
        self.close()

    @staticmethod
    def load_icons(icons_root: str | Path | None = None) -> list[str]:
        """Loads all icons from non-'core' subfolders (e.g. 'selectable', 'custom')."""
        if icons_root is not None:
            icons_dir = Path(icons_root)
        else:
            root_dir = Path(__file__).resolve().parents[2]
            icons_dir = root_dir / "assets" / "icons"

        if not icons_dir.is_dir():
            return []

        seen = set()
        available_icons = []

        for subdir in sorted(icons_dir.iterdir(), key=lambda p: p.name.lower()):
            if not subdir.is_dir() or subdir.name.lower() == "core":
                continue
            for entry in sorted(subdir.iterdir(), key=lambda p: p.name.lower()):
                if entry.is_file() and entry.suffix.lower() == ".png" and entry.name not in seen:
                    seen.add(entry.name)
                    available_icons.append(entry.name)
        return available_icons

class HoverHint(QFrame):
    """Custom widget for items that use setToolTip()."""
    def __init__(self, controller=None):
        super().__init__(None, Qt.WindowType.ToolTip | Qt.WindowType.FramelessWindowHint)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.setAttribute(Qt.WidgetAttribute.WA_ShowWithoutActivating)
        self.controller = controller
        self.active_font = controller.activeJetFamFont if controller else "Arial"
        self.theme = controller.current_theme if controller else Themes.THEME_DEFAULT

        self.setup_ui()

    def setup_ui(self):
        self.tipWidget = QFrame(self)
        self.tipWidget.setObjectName("HoverHint")

        self.textLabel = QLabel(self)
        self.textLabel.setWordWrap(True)
        self.textLabel.setMaximumWidth(400)

        inner_layout = QHBoxLayout(self.tipWidget)
        inner_layout.setContentsMargins(8, 6, 8, 6)
        inner_layout.addWidget(self.textLabel)

        outer_layout = QVBoxLayout(self)
        outer_layout.setContentsMargins(0, 0, 0, 0)
        outer_layout.addWidget(self.tipWidget)

        self.apply_theme(self.theme, self.active_font)

    def apply_theme(self, theme, active_font: str | None = None):
        self.theme = theme
        if active_font:
            self.active_font = active_font

        self.tipWidget.setStyleSheet(
            "QFrame#HoverHint {"
            f"    background: qlineargradient(x1:0, y1:0, x2:1, y2:1, stop:0.2 {self.theme.state_neutral_bg.hex1}, stop:0.8 {self.theme.state_neutral_bg.hex2});"
            f"    border: 2px solid {self.theme.core_border}; border-radius: 6px; outline: none;"
            "}"
        )
        self.textLabel.setFont(QFont(self.active_font, 9, QFont.Weight.Bold))
        self.textLabel.setStyleSheet(
            f"color: {self.theme.core_text}; background: transparent; border: none;"
        )

    def show_tooltip(self, global_pos: QPoint, text: str):
        if not text:
            self.hide()
            return

        self.textLabel.setText(text)
        self.adjustSize()

        target_pos = global_pos + QPoint(12, 16)
        screen = QApplication.screenAt(global_pos) or QApplication.primaryScreen()
        if screen:
            avail = screen.availableGeometry()
            x = max(avail.left() + 6, min(target_pos.x(), avail.right() - self.width() - 6))
            y = max(avail.top() + 6, min(target_pos.y(), avail.bottom() - self.height() - 6))
            target_pos = QPoint(x, y)

        self.move(target_pos)
        self.raise_()
        self.show()

class TooltipInterceptor(QObject):
    """Replaces native QToolTip popups with HoverHint for any widget using setToolTip()."""
    def __init__(self, controller, parent=None):
        super().__init__(parent)
        self.controller = controller
        self._hint = HoverHint(controller=controller)
        self._watched_widget: QWidget | None = None

    def _resolve_tooltip(self, widget: QWidget | None) -> tuple[QWidget | None, str]:
        curr = widget
        while curr is not None:
            tip = curr.toolTip()
            if tip:
                return curr, tip
            curr = curr.parentWidget()
        return None, ""

    def hide_hint(self):
        self._watched_widget = None
        if self._hint.isVisible():
            self._hint.hide()

    def eventFilter(self, watched: QObject, event: QEvent) -> bool:
        if watched is self._hint:
            return False

        if self.controller and (
            getattr(self.controller, "is_modal_active", False)
            or getattr(getattr(self.controller, "stackedWidget", None), "is_animating", False)
        ):
            self.hide_hint()
            return False

        ev_type = event.type()

        if ev_type == QEvent.Type.ToolTip and isinstance(watched, QWidget):
            source_widget, tip_text = self._resolve_tooltip(watched)
            if tip_text:
                self._watched_widget = source_widget or watched
                self._hint.show_tooltip(event.globalPos(), tip_text)
                return True
            self.hide_hint()
            return False

        if ev_type in (
            QEvent.Type.MouseButtonPress,
            QEvent.Type.Wheel,
            QEvent.Type.FocusOut,
            QEvent.Type.WindowDeactivate,
            QEvent.Type.Hide,
        ):
            self.hide_hint()
        elif ev_type == QEvent.Type.Leave and watched is self._watched_widget:
            self.hide_hint()

        return False

# Misc
class SmoothGradientWidget(QWidget):
    """Custom widget rendering smooth diagonal gradients to eliminate colour banding.
    (P.S. effectiveness dictated by input colours.)"""
    def __init__(self, hex1, hex2, border_colour="black", border_width=4, parent=None):
        super().__init__(parent)
        self.c1 = QColor(hex1)
        self.c2 = QColor(hex2)
        self.border_colour = QColor(border_colour)
        self.border_width = border_width
        self.setAutoFillBackground(False)

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        
        gradient = QLinearGradient(0, 0, self.width(), self.height())
        steps = 15
        for i in range(steps + 1):
            t = i / steps
            r = int(self.c1.red() + (self.c2.red() - self.c1.red()) * t)
            g = int(self.c1.green() + (self.c2.green() - self.c1.green()) * t)
            b = int(self.c1.blue() + (self.c2.blue() - self.c1.blue()) * t)
            gradient.setColorAt(t, QColor(r, g, b))
        
        painter.fillRect(self.rect(), gradient)
        
        if self.border_width > 0:
            painter.setPen(QPen(self.border_colour, self.border_width))
            right_x = self.width() - (self.border_width // 2)
            painter.drawLine(right_x, 0, right_x, self.height())

class RoundedScrollBar(QScrollBar):
    """Custom painted scrollbar because QSS is annoying"""
    def __init__(self, orientation=Qt.Orientation.Vertical, parent=None, controller: Optional[Protocols.UIHost] = None):
        super().__init__(orientation, parent)
        self.controller: Optional[Protocols.UIHost] = controller
        theme = self.controller.current_theme if self.controller else Themes.THEME_DEFAULT

        self.handle_colour = QColor(f"{theme.scroll_handle}")
        self.setMouseTracking(True)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground, True)
        self.setAttribute(Qt.WidgetAttribute.WA_NoSystemBackground, True)
        self.setAutoFillBackground(False)
        
        self.color_anim = QVariantAnimation(self)
        self.color_anim.setDuration(200)
        self.color_anim.valueChanged.connect(self._on_colour_anim_value)

    def _theme(self):
        return self.controller.current_theme if self.controller else Themes.THEME_DEFAULT

    def _on_colour_anim_value(self, colour):
        self.handle_colour = colour
        self.update()

    def enterEvent(self, event):
        self.is_hovered = True
        theme = self._theme()
        self.color_anim.stop()
        self.color_anim.setStartValue(self.handle_colour)
        self.color_anim.setEndValue(QColor(f"{theme.scroll_handle_hover}"))
        self.color_anim.start()
        super().enterEvent(event)

    def leaveEvent(self, event):
        self.is_hovered = False
        theme = self._theme()
        self.color_anim.stop()
        self.color_anim.setStartValue(self.handle_colour)
        self.color_anim.setEndValue(QColor(f"{theme.scroll_handle}"))
        self.color_anim.start()
        super().leaveEvent(event)

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        
        opt = QStyleOptionSlider()
        self.initStyleOption(opt)
        
        theme = self._theme()
        
        track_rect = self.rect()
        painter.setPen(QPen(QColor(f"{theme.scroll_border}"), 2))
        painter.setBrush(QColor(f"{theme.scroll_track}"))
        
        if self.orientation() == Qt.Orientation.Vertical:
            draw_rect = track_rect.adjusted(1, 10, -1, -10)
            painter.drawRoundedRect(draw_rect, 7, 7)
        else:
            draw_rect = track_rect.adjusted(10, 1, -10, -1)
            painter.drawRoundedRect(draw_rect, 7, 7)
        
        handle_rect = self.style().subControlRect(
            QStyle.ComplexControl.CC_ScrollBar, opt, QStyle.SubControl.SC_ScrollBarSlider, self
        )
        if handle_rect.isValid() and not handle_rect.isEmpty():
            painter.setPen(QPen(QColor(f"{theme.scroll_border}"), 2))
            painter.setBrush(self.handle_colour)
            
            if self.orientation() == Qt.Orientation.Vertical:
                h_rect = handle_rect.adjusted(2, 2, -2, -2)
                painter.drawRoundedRect(h_rect, 5, 5)
            else:
                h_rect = handle_rect.adjusted(2, 2, -2, -2)
                painter.drawRoundedRect(h_rect, 5, 5)

class CustomStackedWidget(QStackedWidget):
    """Customized QStackedWidget to support card-deck animations"""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.move_anim = QParallelAnimationGroup(self)
        self.is_animating = False

    def animateTransition(self, target_widget, enter_anim=True, duration=300):
        """Creates & runs the animation for card-deck view switching"""
        if self.is_animating:
            return
        
        current_widget = self.currentWidget()
        if current_widget == target_widget:
            return

        if self.indexOf(target_widget) == -1:
            self.addWidget(target_widget)

        self.is_animating = True
        w = self.width()
        h = self.height()

        target_widget.resize(w, h)
        if current_widget:
            current_widget.resize(w, h)

        anim_group = QParallelAnimationGroup(self)

        if enter_anim:
            target_widget.raise_()
            target_widget.show()
            target_widget.setGeometry(-w, 0, w, h)

            anim_in = QVariantAnimation(self)
            anim_in.setDuration(duration + 150)  # +150 ms makes the entrance animation smoother
            anim_in.setStartValue(QRect(-w, 0, w, h))
            anim_in.setEndValue(QRect(0, 0, w, h))
            anim_in.setEasingCurve(QEasingCurve.Type.OutQuint)
            anim_in.valueChanged.connect(target_widget.setGeometry)
            anim_group.addAnimation(anim_in)
        else:
            if current_widget:
                current_widget.raise_()
                current_widget.show()
                target_widget.show()
                target_widget.setGeometry(0, 0, w, h)

                anim_out = QVariantAnimation(self)
                anim_out.setDuration(duration)
                anim_out.setStartValue(QRect(0, 0, w, h))
                anim_out.setEndValue(QRect(-w, 0, w, h))
                anim_out.setEasingCurve(QEasingCurve.Type.InQuart)
                anim_out.valueChanged.connect(current_widget.setGeometry)
                anim_group.addAnimation(anim_out)

        def on_finished():
            self.setCurrentWidget(target_widget)
            if current_widget:
                current_widget.setGeometry(0, 0, w, h)
            target_widget.setGeometry(0, 0, w, h)
            self.is_animating = False

        anim_group.finished.connect(on_finished)
        self.move_anim = anim_group
        anim_group.start()

class ToastNotification(QWidget):
    """Quick notification that shows to confirm notable actions."""
    def __init__(self, message: str, toast_type: str = "info", duration: int = 2500, parent=None, controller=None, anchor_to_main: bool = False):
        super().__init__(parent)
        self.controller: Optional[Protocols.AppHost] = controller
        self.animator = getattr(controller, "animator", None) if controller else None
        self.anchor_to_main = anchor_to_main
        self.theme = controller.current_theme if controller else Themes.THEME_DEFAULT
        self.activeFont = controller.activeJetFamFont if controller else "Arial"
        self.toast_type = toast_type.lower() if toast_type else "info"
        self.duration = duration

        self.setObjectName("ToastNotification")
        self.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
        self.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents, True)
        self.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose, True)

        if self.toast_type == "error":
            bg1, bg2, border_col = self.theme.state_neg_bg.hex1, self.theme.state_neg_bg.hex2, self.theme.state_neg_border
        elif self.toast_type == "success":
            bg1, bg2, border_col = self.theme.state_pos_bg.hex1, self.theme.state_pos_bg.hex2, self.theme.state_pos_border
        else:
            bg1, bg2, border_col = self.theme.core_section_bg.hex1, self.theme.core_section_bg.hex2, self.theme.core_border

        self.setStyleSheet(
            "QWidget#ToastNotification {"
            f"    background: qlineargradient(x1:0, y1:0, x2:1, y2:1, stop:0.2 {bg1}, stop:0.8 {bg2});"
            f"    border: 2px solid {border_col};"
            f"    border-radius: 12px;"
            "}"
        )

        layout = QHBoxLayout(self)
        layout.setContentsMargins(16, 10, 16, 10)
        layout.setSpacing(8)

        self.label = QLabel(message, self)
        self.label.setFont(QFont(self.activeFont, 10, QFont.Weight.Bold))
        self.label.setStyleSheet(
            f"color: {self.theme.core_buttontext if self.toast_type in ('error', 'success') else self.theme.core_text};"
            "background: transparent; border: none;"
        )
        layout.addWidget(self.label)

        self.adjustSize()
        self.reposition()

        if self.parent():
            self.parent().installEventFilter(self)

        self._dismiss_timer = QTimer(self)
        self._dismiss_timer.setSingleShot(True)
        self._dismiss_timer.timeout.connect(self.fadeOut)

        self._is_fading_out = False

    def reposition(self):
        if not self.parent():
            return
        parent_rect = self.parent().rect()
        sidebar_w = 0
        if self.controller and self.controller.sidebarWidget and self.controller.sidebarWidget.isVisible():
            sidebar_w = self.controller.sidebarWidget.width()

        main_area_width = max(0, parent_rect.width() - sidebar_w)
        margin_x = 24

        if self.anchor_to_main:
            margin_y = 14
        else:
            current_page = (
                self.controller.stackedWidget.currentWidget()
                if (self.controller and isinstance(self.controller.stackedWidget, QStackedWidget))
                else None
            )
            margin_y = 95 if (current_page and current_page.__class__.__name__ == "ProjectDetailPage") else 14

        x = max(margin_x, (main_area_width - self.width()) // 2)
        y = max(margin_y, parent_rect.height() - self.height() - margin_y)
        self.move(x, y)
        self.raise_()

    def eventFilter(self, obj, event):
        if obj is self.parent() and event.type() == QEvent.Type.Resize:
            self.reposition()
        return super().eventFilter(obj, event)

    def showToast(self):
        self.adjustSize()
        self.reposition()
        self.show()
        if self.animator:
            self.animator.animateOpacity(self, 0.0, 1.0, duration=180, easing=QEasingCurve.Type.OutCubic)
        self._dismiss_timer.start(self.duration)

    def fadeOut(self):
        if self._is_fading_out:
            return
        self._is_fading_out = True
        if self.animator:
            effect = self.graphicsEffect()
            current_opacity = effect.opacity() if hasattr(effect, "opacity") else 1.0
            self.animator.animateOpacity(
                self,
                current_opacity,
                0.0,
                duration=220,
                easing=QEasingCurve.Type.InCubic,
                on_finished=self.close,
            )
        else:
            self.close()