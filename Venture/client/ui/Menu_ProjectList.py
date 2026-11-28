import SettingsHandler, Themes, AnimationHandler, DummyList
from ProjectClasses import Project, Task, Subtask, Tag, Status, Weight
from CustomWidgets import (
    HoverButton, RoundedScrollBar, SmoothGradientWidget,
    EditIconButton, DeleteIconButton, ArchiveIconButton,
    ProjectCardWidget, TaskCardWidget,
    get_resolved_icon_path, tint_pixmap, animate_progress_bar,
)
from Modals import *
from PyQt6.QtWidgets import *
from PyQt6.QtGui import *
from PyQt6.QtCore import *
import sys, json, os, time, datetime, calendar, re, sqlite3

dir_script = os.path.dirname(os.path.abspath(__file__))       # client/core
client_dir = os.path.dirname(dir_script)                      # client
data_dir = os.path.join(client_dir, "data")

if not os.path.exists(data_dir):
    os.makedirs(data_dir)

projects_json_path = os.path.join(data_dir, "projects.json")

# JSON Handling
def load_projects_from_json():
    """Loads projects from projects.json"""
    if not os.path.exists(projects_json_path):
        initial_projects = DummyList.get_initial_dummy_projects()
        save_projects_to_json(initial_projects)
        return initial_projects
    
    try:
        with open(projects_json_path, "r", encoding="utf-8") as f:
            raw_data = json.load(f)
            projects = []
            for item in raw_data:
                tags = [
                    Tag(
                        item["projectID"], 
                        t["tagID"], 
                        t["name"], 
                        t["desc"], 
                        t.get("textcolour", "#ffffff"),
                        t.get("bgcolour", t.get("colour", "#ff0000"))
                    ) 
                    for t in item.get("tags", [])
                ]
                
                raw_status = item.get("status", "NOT_STARTED")
                try:
                    proj_status = Status[raw_status]
                except KeyError:
                    proj_status = Status.NOT_STARTED

                tasks = []
                for tk in item.get("tasks", []):
                    if isinstance(tk, dict):
                        subtasks_data = []
                        for sub in tk.get("subtasks", []):
                            if isinstance(sub, dict):
                                sub_weight = sub.get("weight", "MEDIUM_PRIORITY")
                                if isinstance(sub_weight, int):
                                    try:
                                        sub_weight = Weight(sub_weight)
                                    except ValueError:
                                        sub_weight = Weight.MEDIUM_PRIORITY
                                elif isinstance(sub_weight, str):
                                    try:
                                        sub_weight = Weight[sub_weight]
                                    except KeyError:
                                        sub_weight = Weight.MEDIUM_PRIORITY

                                subtasks_data.append(Subtask(
                                    parentID=sub.get("parentID", tk.get("taskID", item["projectID"])),
                                    subtaskID=sub.get("subtaskID", int(time.time())),
                                    name=sub.get("name", ""),
                                    desc=sub.get("desc", ""),
                                    tags=sub.get("tags", []),
                                    weight=sub_weight,
                                    status=sub.get("status", False)
                                ))
                            else:
                                subtasks_data.append(sub)

                        t_obj = Task(
                            parentID=tk.get("parentID", item["projectID"]),
                            taskID=tk.get("taskID", int(time.time())),
                            name=tk.get("name", ""),
                            desc=tk.get("desc", ""),
                            weight=tk.get("weight", Weight.MEDIUM_PRIORITY),
                            status=tk.get("status", False),
                            tags=tk.get("tags", []),
                            subtasks=subtasks_data,
                            progress=tk.get("progress", 0.0),
                            deadline=tk.get("deadline", "No Deadline")
                        )
                        tasks.append(t_obj)
                    else:
                        tasks.append(tk)

                proj = Project(
                    projectID=item["projectID"],
                    name=item["name"],
                    desc=item["desc"],
                    time_create=item["time_create"],
                    time_elapsed=item.get("time_elapsed", "0d 0h 0m"),
                    last_update=item["last_update"],
                    tasks=tasks,
                    tags=tags,
                    icon=item["icon"],
                    progress=item["progress"],
                    deadline=item["deadline"],
                    status=proj_status,
                    time_start=item.get("time_start", "")
                )
                if proj.status == Status.IN_PROGRESS and not proj.time_start:
                    proj.time_start = proj.time_create
                proj.is_archived = item.get("is_archived", False)
                projects.append(proj)
            return projects
    except (json.JSONDecodeError, IOError):
        return DummyList.get_initial_dummy_projects()

def save_projects_to_json(projects_list):
    """Saves the given project objects list to projects.json."""
    raw_data = []
    for proj in projects_list:
        tags_data = [
            {
                "tagID": t.tagID,
                "name": t.name,
                "desc": t.desc,
                "textcolour": getattr(t, "textcolour", "#ffffff"),
                "bgcolour": getattr(t, "bgcolour", "#ff0000")
            } for t in proj.tags
        ]
        
        tasks_data = []
        for tk in proj.tasks:
            if isinstance(tk, Task):
                weight_val = tk.weight.name if isinstance(tk.weight, Weight) else str(tk.weight)
                
                subtasks_data = []
                for sub in tk.subtasks:
                    if isinstance(sub, Subtask):
                        sub_weight_val = sub.weight.name if isinstance(sub.weight, Weight) else str(sub.weight)
                        subtasks_data.append({
                            "parentID": sub.parentID,
                            "subtaskID": sub.subtaskID,
                            "name": sub.name,
                            "desc": sub.desc,
                            "tags": sub.tags,
                            "weight": sub_weight_val,
                            "status": sub.status
                        })
                    elif isinstance(sub, dict):
                        subtasks_data.append(sub)

                tasks_data.append({
                    "parentID": tk.parentID,
                    "taskID": tk.taskID,
                    "name": tk.name,
                    "desc": tk.desc,
                    "weight": weight_val,
                    "status": tk.status,
                    "tags": tk.tags,
                    "subtasks": subtasks_data,
                    "progress": tk.progress,
                    "deadline": getattr(tk, "deadline", "No Deadline")
                })
            else:
                tasks_data.append(tk)

        raw_data.append({
            "projectID": proj.projectID,
            "name": proj.name,
            "desc": proj.desc,
            "time_create": proj.time_create,
            "time_elapsed": getattr(proj, "time_elapsed", "0d 0h 0m"),
            "time_start": getattr(proj, "time_start", ""),
            "last_update": proj.last_update,
            "tasks": tasks_data,
            "tags": tags_data,
            "icon": proj.icon,
            "progress": proj.progress,
            "deadline": proj.deadline,
            "status": proj.status.name if isinstance(proj.status, Status) else "NOT_STARTED",
            "is_archived": getattr(proj, "is_archived", False)
        })
    
    try:
        with open(projects_json_path, "w", encoding="utf-8") as f:
            json.dump(raw_data, f, indent=4)
    except IOError as e:
        print(f"Error saving projects: {e}")

# Helper Funcs
def parse_deadline_to_readable(deadline_str):
    """Converts ISO or legacy deadline strings into a readable format like 'Feb 15 2027'."""
    if not deadline_str or deadline_str == "No Deadline":
        return "No Deadline"
    try:
        dt = datetime.date.fromisoformat(deadline_str)
        return dt.strftime("%b %d %Y")
    except ValueError:
        pass
    try:
        dt = datetime.datetime.strptime(deadline_str, "%b %d %Y").date()
        return dt.strftime("%b %d %Y")
    except ValueError:
        pass
    try:
        parts = deadline_str.split('/')
        if len(parts) == 3:
            dt = datetime.date(int(parts[2]), int(parts[1]), int(parts[0]))
            return dt.strftime("%b %d %Y")
    except Exception:
        pass
    return deadline_str

# Project Displays
class ProjectDetailPage(QWidget):
    """Detailed view for a specific project"""
    def __init__(self, controller, project):
        super().__init__()
        self.controller = controller
        self.project = project
        self.activeFont = self.controller.activeJetFamFont
        self.theme = self.controller.current_theme

        self.viewContainer = SmoothGradientWidget(
            self.theme.core_bg_main.hex1,
            self.theme.core_bg_main.hex2,
            border_colour="black",
            border_width=4,
            parent=self
        )

        self.isCompleted = True if self.project.status.value == 3 else False

        baseLayout = QVBoxLayout(self)
        baseLayout.setContentsMargins(0, 0, 0, 0)
        baseLayout.addWidget(self.viewContainer)
        
        pageLayout = QVBoxLayout(self.viewContainer)
        pageLayout.setContentsMargins(30, 30, 30, 30)
        pageLayout.setSpacing(20)

        headerWidget = QWidget()
        headerWidget.setStyleSheet(
            f"background: qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 {self.theme.core_tertiary_bg.hex1}, stop:1 {self.theme.core_tertiary_bg.hex2});"
            f"border: 3px solid {self.theme.core_widgets_border}; border-radius: 15px;"
        )
        headerLayout = QVBoxLayout(headerWidget)
        headerLayout.setContentsMargins(20, 20, 20, 20)

        headerDetailsLayout = QHBoxLayout()
        headerDetailsLayout.setSpacing(15)

        self.headerIcon = QLabel(headerWidget)
        self.headerIcon.setStyleSheet("background: transparent; border: none;")
        self._update_header_icon(project.icon)
        icon_to_resolve = project.icon if project.icon else "icon_settings_anim.png"
        resolved_icon = get_resolved_icon_path(icon_to_resolve) if isinstance(icon_to_resolve, str) else ""
        
        if resolved_icon and os.path.exists(resolved_icon):
            pixmap = QPixmap(resolved_icon)
            if not pixmap.isNull():
                scaledPM = pixmap.scaled(QSize(64,64), Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation)
                tintedPM = tint_pixmap(scaledPM, QColor(self.theme.project_text))
                self.headerIcon.setPixmap(tintedPM)
        elif isinstance(self.project.icon, QIcon):
            pixmap = self.project.icon.pixmap(QSize(64,64))
            if not pixmap.isNull():
                tintedPM = tint_pixmap(pixmap, QColor(self.theme.project_text))
                self.headerIcon.setPixmap(tintedPM)
        self.headerIcon.setStyleSheet("background: transparent; border: none;")

        # Name, Description, & Deadline
        textColLayout = QVBoxLayout()
        textColLayout.setSpacing(8)
        
        self.titleLbl = QLabel(self.project.name)
        self.titleLbl.setFont(QFont(self.activeFont, 22, QFont.Weight.Bold))
        self.titleLbl.setStyleSheet(f"color: {self.theme.sidebar_activebtn}; border: none; background: transparent;")
        
        self.descLbl = QLabel(self.project.desc)
        self.descLbl.setFont(QFont(self.activeFont, 12, QFont.Weight.Light))
        self.descLbl.setWordWrap(True)
        self.descLbl.setStyleSheet(f"color: {self.theme.core_widgets_gentext}; border: none; background: transparent;")

        deadline_str = getattr(self.project, 'deadline', "No Deadline")
        readable_deadline = parse_deadline_to_readable(deadline_str)
        self.deadlineLabel = QLabel(f"Deadline: {readable_deadline}")
        self.deadlineLabel.setFont(QFont(self.activeFont, 10, QFont.Weight.Bold))
        self.deadlineLabel.setStyleSheet(f"color: {self.theme.core_widgets_gentext}; background: transparent; border: none;")
        
        textColLayout.addWidget(self.titleLbl)
        textColLayout.addWidget(self.descLbl)
        textColLayout.addWidget(self.deadlineLabel)
        headerDetailsLayout.addWidget(self.headerIcon)
        headerDetailsLayout.addLayout(textColLayout, 1)

        # Edit & Delete Buttons
        headerBtnLayout = QVBoxLayout()
        headerBtnLayout.setSpacing(8)

        btnEdit = EditIconButton(parent=headerWidget, animator=self.controller.animator)
        btnEdit.setFixedSize(36, 36)
        btnEdit.clicked.connect(self.editProjectPrompt)

        btnDelete = DeleteIconButton(parent=headerWidget, animator=self.controller.animator)
        btnDelete.setFixedSize(36, 36)
        btnDelete.clicked.connect(self.deleteProjectPrompt)

        btnArchive = ArchiveIconButton(parent=headerWidget, animator=self.controller.animator)
        btnArchive.setFixedSize(36, 36)
        btnArchive.clicked.connect(self.archiveProjectPrompt)

        headerBtnLayout.addWidget(btnEdit)
        headerBtnLayout.addWidget(btnArchive)
        headerBtnLayout.addWidget(btnDelete)
        headerDetailsLayout.addLayout(headerBtnLayout)
        headerLayout.addLayout(headerDetailsLayout)
        pageLayout.addWidget(headerWidget)

        # Progress Details
        progDetails = QHBoxLayout()
        progDetails.setSpacing(15)
        
        percentValue = int(getattr(self.project, 'progress', 0.0))
        self.headerPercentLabel = QLabel(f"{percentValue}%")
        self.headerPercentLabel.setFont(QFont(self.activeFont, 12, QFont.Weight.Bold))
        self.headerPercentLabel.setFixedWidth(64)
        self.headerPercentLabel.setAlignment(Qt.AlignmentFlag.AlignRight)
        self.headerPercentLabel.setStyleSheet(
            f"color: {self.theme.project_text if percentValue < 100 else self.theme.core_pos_bg.hex2};"
            "background: transparent; border: none;"
        )

        self.headerProgBar = QProgressBar()
        self.headerProgBar.setRange(0, 100)
        self.headerProgBar.setValue(0)
        animate_progress_bar(self.headerProgBar, percentValue, duration=400)
        self.headerProgBar.setTextVisible(False)
        self.headerProgBar.setFixedHeight(10)
        self.headerProgBar.setStyleSheet(
            "QProgressBar {"
            f"border: 2px solid {self.theme.core_widgets_border}; border-radius: 4px; background-color: {self.theme.core_widgets_border};"
            "}"
            "QProgressBar::chunk {"
            f"background: qlineargradient(x1:0, y:0.5, x2:1, y2:0.5, stop:0.2 {self.theme.project_progress.hex1}, stop:0.9 {self.theme.project_progress.hex2});"
            "   border-radius: 2px; }"
        )
        
        progDetails.addWidget(self.headerPercentLabel)
        progDetails.addWidget(self.headerProgBar)
        headerLayout.addLayout(progDetails)

        # Project Tasks Label & Button
        tasksHeaderRow = QHBoxLayout()
        tasksHeader = QLabel("PROJECT TASKS")
        tasksHeader.setFont(QFont(self.activeFont, 16, QFont.Weight.Bold))
        tasksHeader.setStyleSheet(f"color: {self.theme.core_widgets_gentext}; background: transparent; border: none;")
        tasksHeaderRow.addWidget(tasksHeader)

        # New Task Button
        if not self.isCompleted:
            btn_newTask = HoverButton("ADD TASK", parent=self, animator=self.controller.animator)
            btn_newTask.setObjectName("createNewTask")
            btn_newTask.setFont(QFont(self.activeFont, 14, QFont.Weight.Bold))
            btn_newTask.setStyleSheet(
                f"color: {self.theme.core_widgets_btntext};"
                f"background: qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 {self.theme.core_pos_bg.hex1}, stop:1 {self.theme.core_pos_bg.hex2});"
                f"border: 2px solid {self.theme.core_pos_border}; border-radius: 12px;"
                "padding: 6px;"
            )
            btn_newTask.setHoverData(["border"], [self.theme.core_pos_border], [self.theme.core_pos_border_hover])
            btn_newTask.clicked.connect(self.createNewTask)
            tasksHeaderRow.addWidget(btn_newTask)
        tasksHeaderRow.addStretch()
        pageLayout.addLayout(tasksHeaderRow)

        # Project Tasks Label & Button
        # TODO: if hints are off, do not create this label
        tasksHint = QLabel("Click a Task / Subtask to mark it as done")
        tasksHint.setObjectName("HINT_tasksHint")
        tasksHint.setFont(QFont(self.activeFont, 12, QFont.Weight.Bold))
        tasksHint.setStyleSheet(f"color: {self.theme.core_widgets_gentext}; background: transparent; border: none;")
        tasksHeaderRow.addStretch()
        tasksHeaderRow.addWidget(tasksHint)

        # Task List Container with custom styling & custom scrollbar inside darkened box
        tasksContainerWidget = QWidget(self)
        tasksContainerWidget.setStyleSheet(
            f"background-color: {self.theme.core_bg_lists if self.theme.core_bg_lists else 'rgba(10, 10, 10, 0.5)'};"
            f"border: none; border-radius: 20px;"
        )
        tasksContainerLayout = QHBoxLayout(tasksContainerWidget)
        tasksContainerLayout.setContentsMargins(8, 8, 8, 8)
        tasksContainerLayout.setSpacing(4)

        self.scroll = QScrollArea(tasksContainerWidget)
        self.scroll.setWidgetResizable(True)
        self.scroll.setFrameShape(QFrame.Shape.NoFrame)
        self.scroll.setStyleSheet("background: transparent; border: none;")
        
        self.scroll.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        
        self.contentWidget = QWidget()
        self.contentWidget.setStyleSheet("background: transparent; border: none;")
        self.contentLayout = QVBoxLayout(self.contentWidget)
        self.contentLayout.setSpacing(12)
        self.contentLayout.setContentsMargins(10, 10, 10, 10)

        self.populateTasksList()

        self.scroll.setWidget(self.contentWidget)
        
        v_bar = RoundedScrollBar(Qt.Orientation.Vertical, self.scroll, controller=self.controller)
        v_bar.setFixedWidth(16)
        self.scroll.setVerticalScrollBar(v_bar)

        tasksContainerLayout.addWidget(self.scroll)
        tasksContainerLayout.addWidget(v_bar)
        pageLayout.addWidget(tasksContainerWidget, 1)

        # Project Actions (Bottom Button Row)
        projectActionsContainer = QWidget(self)
        projectActionsContainer.setStyleSheet("background: transparent; border: none;")
        projectActionsLayout = QHBoxLayout(projectActionsContainer)
        pageLayout.addWidget(projectActionsContainer)

        # Project Action Buttons
        self.btnBack = HoverButton("BACK TO PROJECTS", parent=self, animator=self.controller.animator)
        self.btnBack.setObjectName("backToList")
        self.btnBack.setFont(QFont(self.activeFont, 14, QFont.Weight.Bold))
        self.btnBack.setFixedHeight(45)
        self.btnBack.setStyleSheet(
            f"background: qlineargradient(x1:0, y1:0, x2:1, y2:1, stop:0 {self.theme.core_pos_bg.hex1}, stop:1 {self.theme.core_pos_bg.hex2});"
            f"color: {self.theme.core_widgets_btntext};"
            f"border: 3px solid {self.theme.core_pos_border}; border-radius: 18px;"
            f"outline: none;"
        )
        self.btnBack.setHoverData(["border"], [self.theme.core_neutral_border], [self.theme.core_neutral_border_hover])
        self.btnBack.clicked.connect(self.controller.returnToProjects)
        projectActionsLayout.addWidget(self.btnBack)

    def populateTasksList(self):
        """Fills the Tasks list with data pulled from projects.json"""
        while self.contentLayout.count():
            item = self.contentLayout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

        tasks_list = getattr(self.project, 'tasks', [])
        if not tasks_list:
            noTasksLbl = QLabel("Project completed, somehow with no tasks..." if self.isCompleted else "Click 'ADD TASK' to add a Task. \n Doing so will mark the project as 'In Progress'.")
            noTasksLbl.setFont(QFont(self.activeFont, 16, QFont.Weight.Bold))
            noTasksLbl.setStyleSheet(f"color: {self.theme.core_widgets_gentext}; background: transparent; border: none;")
            noTasksLbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
            self.contentLayout.addStretch()
            self.contentLayout.addWidget(noTasksLbl)
            self.contentLayout.addStretch()
        else:
            for t in tasks_list:
                if isinstance(t, dict):
                    t_obj = Task(
                        parentID=t.get("parentID", self.project.projectID),
                        taskID=t.get("taskID", int(time.time())),
                        name=t.get("name", ""),
                        desc=t.get("desc", ""),
                        weight=t.get("weight", Weight.MEDIUM_PRIORITY),
                        status=t.get("status", False),
                        tags=t.get("tags", []),
                        subtasks=t.get("subtasks", []),
                        progress=t.get("progress", 0.0),
                        deadline=t.get("deadline", "No Deadline")
                    )
                else:
                    t_obj = t

                t_obj.controller_ref = self.controller
                t_obj.project_ref = self.project
                t_obj.widget_ref = None

                task_widget = TaskCardWidget(t_obj, self.contentWidget, on_update_callback=self.saveAndRefreshTasks)
                t_obj.widget_ref = task_widget
                self.contentLayout.addWidget(task_widget)

        if len(tasks_list) < 6:
            self.contentLayout.addStretch()

    def createNewTask(self):
        self.controller.is_modal_active = True
        CreateTaskOverlay(
            parent=self.controller.stackedWidget,
            animator=self.controller.animator,
            activeFont=self.activeFont,
            title="CREATE NEW TASK",
            on_create_callback=self.onNewTaskCreated,
            controller=self.controller
        )

    def onNewTaskCreated(self, task_name, task_deadline, task_weight=Weight.MEDIUM_PRIORITY):
        new_task = Task(
            parentID=self.project.projectID,
            taskID=int(time.time()),
            name=task_name,
            desc="",
            weight=task_weight,
            status=False,
            tags=[],
            subtasks=[],
            progress=0.0,
            deadline=task_deadline if task_deadline else "No Deadline"
        )
        new_task.controller_ref = self.controller
        new_task.project_ref = self.project

        if not hasattr(self.project, 'tasks') or self.project.tasks is None:
            self.project.tasks = []
        self.project.tasks.append(new_task)

        self.saveAndRefreshTasks(refresh_list=True)
        if self.controller and hasattr(self.controller, "showToast"):
            self.controller.showToast(f"Added task '{task_name}'", toast_type="success")

    def saveAndRefreshTasks(self, refresh_list=False):
        """Saves Tasks data to projects.json & refreshes UI to reflect changes"""
        # Recalculate progress
        for t in self.project.tasks:
            if hasattr(t, 'subtasks') and t.subtasks:
                t.recalculate_task_progress()
        self.project.recalculate_progress()

        # Update header progress bar and label
        new_progress_int = int(self.project.progress)
        if hasattr(self, 'headerProgBar') and self.headerProgBar:
            animate_progress_bar(self.headerProgBar, new_progress_int, duration=300)

        if hasattr(self, 'headerPercentLabel') and self.headerPercentLabel:
            self.headerPercentLabel.setText(f"{new_progress_int}%")
            target_col = self.theme.core_pos_bg.hex2 if new_progress_int >= 100 else self.theme.core_widgets_gentext
            if self.controller.animator and new_progress_int >= 100:
                txt_anim = self.controller.animator.createAnimation(
                    self.headerPercentLabel, "text", 
                    self.theme.core_widgets_gentext, 
                    self.theme.core_pos_bg.hex2, 
                    duration=300
                )
                if txt_anim:
                    txt_anim.start()
                    self._header_txt_anim = txt_anim
            self.headerPercentLabel.setStyleSheet(f"color: {target_col}; background: transparent; border: none;")

        all_projects = load_projects_from_json()
        for p in all_projects:
            if p.projectID == self.project.projectID:
                p.tasks = self.project.tasks
                p.progress = self.project.progress
                p.status = self.project.status
                break
        save_projects_to_json(all_projects)

        if refresh_list:
            self.populateTasksList()
        else:
            # Update existing task widgets in place
            for i in range(self.contentLayout.count()):
                item = self.contentLayout.itemAt(i)
                if item and item.widget():
                    w = item.widget()
                    if hasattr(w, 'update_subtask_progress_ui'):
                        w.update_subtask_progress_ui()

    def editProjectPrompt(self):
        self.controller.is_modal_active = True
        EditProjectOverlay(
            parent=self.controller.stackedWidget,
            animator=self.controller.animator,
            activeFont=self.activeFont,
            project_instance=self.project,
            on_save_callback=self.onProjectEdited,
            controller=self.controller
        )

    def _update_header_icon(self, icon_value):
        icon_to_resolve = icon_value if icon_value else "icon_settings_anim.png"
        resolved_icon = get_resolved_icon_path(icon_to_resolve) if isinstance(icon_to_resolve, str) else ""

        if resolved_icon and os.path.exists(resolved_icon):
            pixmap = QPixmap(resolved_icon)
            if not pixmap.isNull():
                scaledPM = pixmap.scaled(QSize(64, 64), Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation)
                tintedPM = tint_pixmap(scaledPM, QColor(self.theme.project_text))
                self.headerIcon.setPixmap(tintedPM)
                return
        elif isinstance(icon_value, QIcon):
            pixmap = icon_value.pixmap(QSize(64, 64))
            if not pixmap.isNull():
                tintedPM = tint_pixmap(pixmap, QColor(self.theme.project_text))
                self.headerIcon.setPixmap(tintedPM)
                return

        self.headerIcon.clear()

    def onProjectEdited(self, name, deadline, desc, icon=None):
        updated_icon = icon if icon else (self.project.icon or "icon_settings_anim.png")
        updated_at = datetime.datetime.now().isoformat()

        self.project.name = name
        self.project.deadline = deadline
        self.project.desc = desc
        self.project.icon = updated_icon
        self.project.last_update = updated_at

        all_projects = load_projects_from_json()
        for p in all_projects:
            if p.projectID == self.project.projectID:
                p.name = name
                p.deadline = deadline
                p.desc = desc
                p.icon = updated_icon
                p.last_update = updated_at
                break
        save_projects_to_json(all_projects)

        self.titleLbl.setText(name)
        self.descLbl.setText(desc)
        self._update_header_icon(updated_icon)

        readable_deadline = parse_deadline_to_readable(deadline)
        self.deadlineLabel.setText(f"Deadline: {readable_deadline}")

    def archiveProjectPrompt(self):
        self.controller.is_modal_active = True
        ConfirmActionOverlay(
            parent=self.controller.stackedWidget,
            animator=self.controller.animator,
            activeFont=self.activeFont,
            title="ARCHIVE PROJECT",
            message=f"Are you sure you want to archive '{self.project.name}'?\nIt will be hidden from your active project list.",
            on_confirm=self.performArchive,
            controller=self.controller
        )

    def performArchive(self):
        proj_id = self.project.projectID
        proj_name = self.project.name
        all_projects = load_projects_from_json()
        for p in all_projects:
            if p.projectID == proj_id:
                p.is_archived = True
                break
        save_projects_to_json(all_projects)
        if self.controller and hasattr(self.controller, "showToast"):
            self.controller.showToast(f"Archived '{proj_name}'", toast_type="info", anchor_to_main=True)
        self.controller.returnToProjects()

    def deleteProjectPrompt(self):
        self.controller.is_modal_active = True
        ConfirmActionOverlay(
            parent=self.controller.stackedWidget,
            animator=self.controller.animator,
            activeFont=self.activeFont,
            title="DELETE PROJECT",
            message=f"Are you sure you want to delete '{self.project.name}'?\nThis action cannot be undone.",
            on_confirm=self.performDelete,
            controller=self.controller
        )

    def performDelete(self):
        proj_id = self.project.projectID
        proj_name = self.project.name
        all_projects = load_projects_from_json()
        all_projects = [p for p in all_projects if p.projectID != proj_id]
        save_projects_to_json(all_projects)
        if self.controller and hasattr(self.controller, "showToast"):
            self.controller.showToast(f"Deleted '{proj_name}'", toast_type="error", anchor_to_main=True)
        self.controller.returnToProjects()

class ProjectListPage(QWidget):
    """Main Project Listing View"""
    def __init__(self, controller):
        super().__init__()
        self.controller = controller
        self.settingsFunctions = self.controller.settingsFunctions
        self.animator = self.controller.animator
        self.activeJetFamFont = self.controller.activeJetFamFont
        self.theme = self.controller.current_theme
        
        self.saved_projects = [p for p in load_projects_from_json() if not getattr(p, 'is_archived', False)]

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

        self.mainContentLayout = QVBoxLayout(self.viewContainer)
        self.mainContentLayout.setObjectName("mainContentLayout")
        self.mainContentLayout.setContentsMargins(10, 15, 10, 10)
        self.mainContentLayout.setSpacing(12)

        self.topActionBarLayout = QHBoxLayout()
        self.topActionBarLayout.setSpacing(15)

        self.main_button_newProject = HoverButton("NEW PROJECT", self, self.animator)
        self.main_button_newProject.setObjectName("actionButton")
        self.main_button_newProject.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self.main_button_newProject.setFont(QFont(self.activeJetFamFont, 16, QFont.Weight.Bold))
        self.main_button_newProject.setFixedHeight(45)
        self.main_button_newProject.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        self.main_button_newProject.setStyleSheet(
            f"color: {self.theme.core_widgets_btntext}; border: 3px solid {self.theme.core_pos_border}; outline: none; border-radius: 18px; text-align: center;"
            f"background: qlineargradient(x1:0, y1:0, x2:1, y2:1, stop:0 {self.theme.core_pos_bg.hex1}, stop:1 {self.theme.core_pos_bg.hex2});"
        )
        self.main_button_newProject.clicked.connect(self.createProject)
        self.main_button_newProject.setHoverData(["border"], [self.theme.core_pos_border], [self.theme.core_pos_border_hover])

        self.btnTags = HoverButton("TAGS", self, self.animator)
        self.btnTags.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self.btnTags.setFont(QFont(self.activeJetFamFont, 16, QFont.Weight.Bold))
        self.btnTags.setFixedHeight(45); self.btnTags.setFixedWidth(130)
        self.btnTags.setStyleSheet(
            f"color: {self.theme.core_widgets_btntext}; border: 3px solid {self.theme.core_pos_border}; outline: none; border-radius: 18px; text-align: center;"
            f"background: qlineargradient(x1:0, y1:0, x2:1, y2:1, stop:0 {self.theme.core_pos_bg.hex1}, stop:1 {self.theme.core_pos_bg.hex2});"
        )
        self.btnTags.setHoverData(["border"], [self.theme.core_pos_border], [self.theme.core_pos_border_hover])

        self.btnArchived = HoverButton("ARCHIVED", self, self.animator)
        self.btnArchived.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self.btnArchived.setFont(QFont(self.activeJetFamFont, 16, QFont.Weight.Bold))
        self.btnArchived.setFixedHeight(45); self.btnArchived.setFixedWidth(160)
        self.btnArchived.setStyleSheet(
            f"color: {self.theme.core_widgets_btntext}; border: 3px solid {self.theme.core_pos_border}; outline: none; border-radius: 18px; text-align: center;"
            f"background: qlineargradient(x1:0, y1:0, x2:1, y2:1, stop:0 {self.theme.core_pos_bg.hex1}, stop:1 {self.theme.core_pos_bg.hex2});"
        )
        self.btnArchived.setHoverData(["border"], [self.theme.core_pos_border], [self.theme.core_pos_border_hover])

        self.topActionBarLayout.addWidget(self.main_button_newProject)
        self.topActionBarLayout.addWidget(self.btnTags)
        self.topActionBarLayout.addWidget(self.btnArchived)

        self.gridContainerWidget = QWidget(self)
        self.gridContainerWidget.setStyleSheet(
            f"background-color: {self.theme.core_bg_lists if self.theme.core_bg_lists else 'rgba(10, 10, 10, 0.5)'};"
            f"border: none; border-radius: 20px;"
        )
        
        gridContainerLayout = QVBoxLayout(self.gridContainerWidget)
        gridContainerLayout.setContentsMargins(8, 8, 8, 8)

        self.scrollArea = QScrollArea(self.gridContainerWidget)
        self.scrollArea.setWidgetResizable(True)
        self.scrollArea.setFrameShape(QFrame.Shape.NoFrame)
        self.scrollArea.setStyleSheet("background: transparent; border: none;")
        
        self.scrollArea.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOn)
        self.scrollArea.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOn)

        QScroller.grabGesture(self.scrollArea.viewport(), QScroller.ScrollerGestureType.LeftMouseButtonGesture) # doesnt work as intended yet
        
        v_bar = RoundedScrollBar(Qt.Orientation.Vertical, self.scrollArea, controller=self.controller)
        v_bar.setFixedWidth(16)
        h_bar = RoundedScrollBar(Qt.Orientation.Horizontal, self.scrollArea, controller=self.controller)
        h_bar.setFixedHeight(16)
        
        self.scrollArea.setVerticalScrollBar(v_bar)
        self.scrollArea.setHorizontalScrollBar(h_bar)
        
        self.scrollContentWidget = QWidget()
        self.scrollContentWidget.setStyleSheet("background: transparent; border: none;")
        self.projectsGrid = QGridLayout(self.scrollContentWidget)
        self.projectsGrid.setSpacing(15)
        self.scrollContentWidget.setLayout(self.projectsGrid)
        self.projectsGrid.setContentsMargins(10, 10, 10, 10)

        self.scrollArea.setWidget(self.scrollContentWidget)
        gridContainerLayout.addWidget(self.scrollArea)

        bottomBarLayout = QHBoxLayout()
        bottomBarLayout.setContentsMargins(5, 0, 5, 0)

        # Searchbar
        self.searchBar = QLineEdit(self)
        self.searchBar.setPlaceholderText("SEARCH...")
        self.searchBar.setFont(QFont(self.activeJetFamFont, 10, QFont.Weight.Bold))
        self.searchBar.setFixedHeight(35); self.searchBar.setFixedWidth(280)
        self.searchBar.setStyleSheet(
            f"background: qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 {self.theme.core_bg_side.hex1}, stop:1 {self.theme.core_bg_side.hex2});"
            f"color: {self.theme.core_widgets_gentext};"
            f"border: 2px solid {self.theme.core_widgets_border};"
            f"border-radius: 12px; padding-left: 8px;"  # padding for icon space
        )

        search_icon_path = get_resolved_icon_path("icon_core_search.png")
        if search_icon_path and os.path.exists(search_icon_path):
            pm = QPixmap(search_icon_path).scaled(16, 16, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation)
            tinted_pm = tint_pixmap(pm, QColor(self.theme.core_widgets_gentext))
            search_action = QAction(QIcon(tinted_pm), "", self.searchBar)
            self.searchBar.addAction(search_action, QLineEdit.ActionPosition.LeadingPosition)

        # Sort Label
        self.sortLabel = QLabel("SORT BY:")
        self.sortLabel.setFont(QFont(self.activeJetFamFont, 10, QFont.Weight.Bold))
        self.sortLabel.setStyleSheet(
            f"color: {self.theme.core_widgets_gentext}; border: none; outline: none;"
        )

        # Sort Button
        self.btnSort = HoverButton("DEFAULT", self, self.animator)
        self.btnSort.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self.btnSort.setFont(QFont(self.activeJetFamFont, 10, QFont.Weight.Bold))
        self.btnSort.setFixedHeight(35); self.btnSort.setFixedWidth(110)
        self.btnSort.setStyleSheet(
            f"color: {self.theme.core_widgets_btntext}; border: 2px solid {self.theme.core_pos_border}; outline: none; border-radius: 12px; text-align: center;"
            f"background: qlineargradient(x1:0, y1:0, x2:1, y2:1, stop:0 {self.theme.core_pos_bg.hex1}, stop:1 {self.theme.core_pos_bg.hex2});"
        )
        self.btnSort.setHoverData(["border"], [self.theme.core_pos_border], [self.theme.core_pos_border_hover])
        self.btnSort.clicked.connect(self.showSortMenu)

        # Ascending/Descending Toggle Button
        self.is_ascending = True
        self.btnOrder = HoverButton(" ↑ ", self, self.animator)
        self.btnOrder.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self.btnOrder.setFont(QFont(self.activeJetFamFont, 10, QFont.Weight.Bold))
        self.btnOrder.setFixedHeight(35); self.btnOrder.setFixedWidth(40)
        self.btnOrder.setStyleSheet(
            f"color: {self.theme.core_widgets_btntext}; border: 2px solid {self.theme.core_pos_border}; outline: none; border-radius: 12px; text-align: center;"
            f"background: qlineargradient(x1:0, y1:0, x2:1, y2:1, stop:0 {self.theme.core_pos_bg.hex1}, stop:1 {self.theme.core_pos_bg.hex2});"
        )
        self.btnOrder.setHoverData(["border"], [self.theme.core_pos_border], [self.theme.core_pos_border_hover])
        self.btnOrder.clicked.connect(self.toggleSortOrder)

        # Assemble Bottom Bar
        bottomBarLayout.addWidget(self.searchBar)
        bottomBarLayout.addStretch()
        bottomBarLayout.addWidget(self.sortLabel)
        bottomBarLayout.addWidget(self.btnSort)
        bottomBarLayout.addWidget(self.btnOrder)

        self.mainContentLayout.addLayout(self.topActionBarLayout)
        self.mainContentLayout.addWidget(self.gridContainerWidget, 1)
        self.mainContentLayout.addLayout(bottomBarLayout)

        self.populateGrid()

    def showEvent(self, event):
        super().showEvent(event)
        self.populateGrid()

    def populateGrid(self):
        while self.projectsGrid.count():
            item = self.projectsGrid.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

        all_projects = load_projects_from_json()
        for p in all_projects:
            p.update_elapsed_time()
        save_projects_to_json(all_projects)
        self.saved_projects = [p for p in all_projects if not getattr(p, 'is_archived', False)]

        max_cols = 4
        for i in range(max_cols):
            self.projectsGrid.setColumnStretch(i, 1)

        if self.saved_projects:
            row, col = 0, 0
            for project in self.saved_projects:
                project.controller_ref = self.controller
                projectWidget = ProjectCardWidget(project, self.scrollContentWidget)
                
                projectWidget.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
                projectWidget.setMinimumWidth(260)
                projectWidget.setMaximumWidth(16777215)
                
                if hasattr(projectWidget, 'contentWidget'):
                    projectWidget.contentWidget.installEventFilter(self)

                self.projectsGrid.addWidget(projectWidget, row, col)
                col += 1
                if col >= max_cols:
                    col = 0
                    row += 1

            if col > 0:
                for c in range(col, max_cols):
                    dummy = QWidget()
                    dummy.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
                    dummy.setStyleSheet("background: transparent; border: none;")
                    self.projectsGrid.addWidget(dummy, row, c)
        else:
            self.emptyProjectsList()

    def eventFilter(self, obj: QObject, event):
        if self.controller.is_modal_active:
            return True

        if isinstance(obj, QWidget) and obj.objectName() == "projectContentWidget":
            proj_inst = getattr(obj, 'project_instance', None)
            if proj_inst:
                theme = self.controller.current_theme if (self.controller and hasattr(self.controller, 'current_theme')) else Themes.THEME_DEFAULT
                b_col = getattr(proj_inst, 'bordercol', QColor(f"{theme.project_border}")).name()
                hl_col = getattr(proj_inst, 'borderHLcol', QColor(f"{theme.project_border_hover}")).name()
                if event.type() == QEvent.Type.Enter:
                    self.animator.animateOnHover(obj, ["border"], [b_col], [hl_col])
                    return True
                elif event.type() == QEvent.Type.Leave:
                    self.animator.animateOnHover(obj, ["border"], [hl_col], [b_col])
                    return True
        return super().eventFilter(obj, event)

    def emptyProjectsList(self):
        self.emptyProjectsAlert = QLabel("You currently have no projects.\nClick 'NEW PROJECT' above to start one", self)
        self.emptyProjectsAlert.setFont(QFont(self.activeJetFamFont, 16, QFont.Weight.Bold))
        self.emptyProjectsAlert.setStyleSheet(
            f"color: {self.theme.core_widgets_gentext}; text-align: center; border: none; background: transparent;"
        )
        self.emptyProjectsAlert.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.projectsGrid.addWidget(self.emptyProjectsAlert, 0, 0)

    def createProject(self):
        self.controller.is_modal_active = True
        CreateProjectOverlay(
            parent=self.controller.stackedWidget,
            animator=self.animator,
            activeFont=self.activeJetFamFont,
            on_create_callback=self.onNewProjectCreated,
            controller=self.controller
        )

    def onNewProjectCreated(self, name, deadline, desc, icon="icon_settings_anim.png"):
        create_dt = datetime.datetime.now()

        new_proj = Project(
            projectID=int(time.time()),
            name=name,
            desc=desc if desc else "No description provided.",
            time_create=create_dt.isoformat(),
            time_elapsed="0d 0h 0m",
            time_start="",
            last_update=datetime.datetime.now().isoformat(),
            tasks=[],
            tags=[],
            icon=icon if icon else "icon_settings_anim.png",
            progress=0.0,
            deadline=deadline if deadline else "No Deadline",
            status=Status.NOT_STARTED
        )
        new_proj.controller_ref = self.controller
        
        all_projects = load_projects_from_json()
        all_projects.append(new_proj)
        save_projects_to_json(all_projects)
        self.populateGrid()

    def showSortMenu(self):
        """Displays a popup menu with sorting criteria options."""
        menu = QMenu(self)
        menu.setFont(QFont(self.activeJetFamFont, 8))
        menu.setWindowFlags(
            menu.windowFlags()
            | Qt.WindowType.Popup
            | Qt.WindowType.FramelessWindowHint
            | Qt.WindowType.NoDropShadowWindowHint
        )
        menu.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground, True)
        menu.setStyleSheet(
            f"QMenu {{"
            f"    background: qlineargradient(x1:0, y1:0, x2:1, y2:1, stop:0.2 {self.theme.core_bg_widgets.hex1}, stop:0.8 {self.theme.core_bg_widgets.hex2});"
            f"    color: {self.theme.core_widgets_gentext};"
            f"    border: 2px solid {self.theme.core_widgets_border};"
            f"    border-radius: 10px;"
            f"    padding: 5px;"
            f"}}"
            f"QMenu::item {{"
            f"    padding: 6px 20px;"
            f"    border-radius: 6px;"
            f"}}"
            f"QMenu::item:selected {{"
            f"    background: qlineargradient(x1:0, y1:0, x2:1, y2:1, stop:0.2 {self.theme.core_pos_bg.hex1}, stop:0.8 {self.theme.core_pos_bg.hex2});"
            f"    color: {self.theme.core_widgets_btntext};"
            f"}}"
        )

        action_name = menu.addAction("Alphabetical (A-Z)")
        action_deadline = menu.addAction("Deadline")
        action_progress = menu.addAction("Progress")
        action_status = menu.addAction("Status")
        action_total_tasks = menu.addAction("Total Tasks")

        btn_pos = self.btnSort.mapToGlobal(QPoint(0, -135))
        selected_action = menu.exec(btn_pos)

        sort_map = {
            action_name: ("name", "A-Z"),
            action_deadline: ("deadline", "DEADLINE"),
            action_progress: ("progress", "PROGRESS"),
            action_status: ("status", "STATUS"),
            action_total_tasks: ("total_tasks", "TASKS"),
        }

        if selected_action in sort_map:
            criteria, label = sort_map[selected_action]
            self.btnSort.setText(label)
            self.sortProjects(criteria)

        if selected_action == action_name:
            self.sortProjects("name")
        elif selected_action == action_deadline:
            self.sortProjects("deadline")
        elif selected_action == action_progress:
            self.sortProjects("progress")
        elif selected_action == action_status:
            self.sortProjects("status")

    def toggleSortOrder(self):
        """Toggles between ascending and descending sort order using the exact same gradient animation pattern as subtask cards."""
        self.is_ascending = not self.is_ascending
        self.btnOrder.setText(" ↑ " if self.is_ascending else " ↓ ")

        # Define color states (Positive when ascending, Neutral when descending)
        if self.is_ascending:
            start_bg1 = self.theme.core_neg_bg.hex1
            end_bg1 = self.theme.core_pos_bg.hex1
            start_bg2 = self.theme.core_neg_bg.hex2
            end_bg2 = self.theme.core_pos_bg.hex2
            border_col = self.theme.core_pos_border
        else:
            start_bg1 = self.theme.core_pos_bg.hex1
            end_bg1 = self.theme.core_neg_bg.hex1
            start_bg2 = self.theme.core_pos_bg.hex2
            end_bg2 = self.theme.core_neg_bg.hex2
            border_col = self.theme.core_widgets_border

        # Initialize color tracking attributes on the button (exact subtask pattern)
        self.btnOrder._anim_col1 = QColor(start_bg1)
        self.btnOrder._anim_col2 = QColor(start_bg2)

        def update_button_gradient():
            try:
                c1 = self.btnOrder._anim_col1.name() if isinstance(self.btnOrder._anim_col1, QColor) else str(self.btnOrder._anim_col1)
                c2 = self.btnOrder._anim_col2.name() if isinstance(self.btnOrder._anim_col2, QColor) else str(self.btnOrder._anim_col2)
                grad_str = f"qlineargradient(x1:0, y1:0, x2:1, y2:1, stop:0 {c1}, stop:1 {c2})"
                
                self.btnOrder.setStyleSheet(
                    f"color: {self.theme.core_widgets_btntext};"
                    f"border: 2px solid {border_col};"
                    f"outline: none; border-radius: 12px; text-align: center;"
                    f"background: {grad_str};"
                )
            except RuntimeError:
                return

        # Dual QVariantAnimations for the two gradient stops
        self.btnOrder._bg_anim1 = QVariantAnimation(self.btnOrder)
        self.btnOrder._bg_anim1.setDuration(200)
        self.btnOrder._bg_anim1.setStartValue(QColor(start_bg1))
        self.btnOrder._bg_anim1.setEndValue(QColor(end_bg1))
        self.btnOrder._bg_anim1.valueChanged.connect(lambda val: setattr(self.btnOrder, '_anim_col1', val) or update_button_gradient())

        self.btnOrder._bg_anim2 = QVariantAnimation(self.btnOrder)
        self.btnOrder._bg_anim2.setDuration(200)
        self.btnOrder._bg_anim2.setStartValue(QColor(start_bg2))
        self.btnOrder._bg_anim2.setEndValue(QColor(end_bg2))
        self.btnOrder._bg_anim2.valueChanged.connect(lambda val: setattr(self.btnOrder, '_anim_col2', val) or update_button_gradient())

        self.btnOrder._bg_anim1.start()
        self.btnOrder._bg_anim2.start()

        # Trigger project sorting update
        self.sortProjects(getattr(self, '_last_sort_criteria', 'name'))

    def sortProjects(self, criteria):
        """Sorts the saved projects list based on chosen criteria and direction."""
        self._last_sort_criteria = criteria
        all_projects = load_projects_from_json()
        active_projects = [p for p in all_projects if not getattr(p, 'is_archived', False)]

        if criteria == "name":
            active_projects.sort(key=lambda p: p.name.lower(), reverse=not self.is_ascending)
        elif criteria == "deadline":
            active_projects.sort(key=lambda p: p.deadline if p.deadline and p.deadline != "No Deadline" else "9999-12-31", reverse=not self.is_ascending)
        elif criteria == "progress":
            active_projects.sort(key=lambda p: p.progress, reverse=not self.is_ascending)
        elif criteria == "status":
            active_projects.sort(key=lambda p: p.status.value, reverse=not self.is_ascending)
        elif criteria == "total_tasks":
            active_projects.sort(key=lambda p: sum(1 + len(getattr(t, "subtasks", []) or []) for t in (getattr(p, "tasks", []) or [])), reverse=not self.is_ascending)

        # TODO: Persistent sorting settings. Choose whether this is enabled within Settings.
        self.saved_projects = active_projects
        self.refreshGridWithSortedProjects(active_projects)

    def refreshGridWithSortedProjects(self, sorted_list):
        """Helper to render the grid using a specific sorted list order."""
        while self.projectsGrid.count():
            item = self.projectsGrid.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

        max_cols = 4
        for i in range(max_cols):
            self.projectsGrid.setColumnStretch(i, 1)

        if sorted_list:
            row, col = 0, 0
            for project in sorted_list:
                project.controller_ref = self.controller
                projectWidget = ProjectCardWidget(project, self.scrollContentWidget)
                projectWidget.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
                projectWidget.setMinimumWidth(260)
                projectWidget.setMaximumWidth(16777215)
                
                if hasattr(projectWidget, 'contentWidget'):
                    projectWidget.contentWidget.installEventFilter(self)

                self.projectsGrid.addWidget(projectWidget, row, col)
                col += 1
                if col >= max_cols:
                    col = 0
                    row += 1

            if col > 0:
                for c in range(col, max_cols):
                    dummy = QWidget()
                    dummy.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
                    dummy.setStyleSheet("background: transparent; border: none;")
                    self.projectsGrid.addWidget(dummy, row, c)
        else:
            self.emptyProjectsList()