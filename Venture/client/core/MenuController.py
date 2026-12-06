import sys, os

current_dir = os.path.dirname(os.path.abspath(__file__))
client_dir = os.path.dirname(current_dir)
root_dir = os.path.dirname(client_dir)

sys.path.append(os.path.join(client_dir, 'ui'))
sys.path.append(os.path.join(client_dir, 'widgets'))
sys.path.append(os.path.join(client_dir, 'core'))
sys.path.append(os.path.join(client_dir, 'data'))

import AnimationHandler, SettingsHandler, JSONHandler, Menu_ProjectList, Menu_About, Menu_Archive, Menu_Calendar, Menu_Tags, Menu_Settings, Themes
from CustomWidgets import CustomStackedWidget, ToastNotification, TooltipInterceptor, _NoFocusRectStyle
from PyQt6.QtCore import Qt, QCoreApplication, QSize, QTimer, QObject, QEvent
from PyQt6.QtWidgets import QApplication, QMainWindow, QLabel, QWidget, QVBoxLayout, QHBoxLayout, QPushButton
from PyQt6.QtGui import QIcon, QColor, QFont, QFontDatabase, QBrush, QPalette, QLinearGradient
import ctypes

class MainController(QMainWindow):
    def __init__(self):
        super().__init__()

        # Window Info & Handler Setups
        self.setWindowTitle("Venture")
        self.resize(1200, 800)
        self.screen = QApplication.primaryScreen()
        self.windowHalfwidth = (self.screen.size().width() // 2)
        self.setMinimumWidth(self.windowHalfwidth + (self.windowHalfwidth // 8))
        QCoreApplication.setOrganizationName("LunarStudios")
        QCoreApplication.setApplicationName("VentureApp")

        app_icon = os.path.join(root_dir, 'assets', 'icons', 'core', 'icon_core_appicon.png')
        self.setWindowIcon(QIcon(app_icon))

        self.settingsFunctions = SettingsHandler.Settings(self)
        self.animator = AnimationHandler.Animator()
        self.json_handler = JSONHandler.JSONHandler()

        self.is_modal_active = False
        self._popup_style = _NoFocusRectStyle(QApplication.style())

        # Theme Loading
        if not self.settingsFunctions.value("theme"):
            self.settingsFunctions.setValue("theme", "Venture")
        theme_name = self.settingsFunctions.value("theme", "Venture")
        self.current_theme = Themes.get_theme(theme_name)

        # Asset Loading
        self.font_Mag = None
        self.font_JetFam = None
        self.font_FAILSAFE = "Arial"

        folder_fonts = os.path.join(root_dir, "assets", "fonts")
        folder_icons = os.path.join(root_dir, "assets", "icons", "core")

        filename_Mag = "Magnolia Script.otf"
        path_font_Mag = os.path.join(folder_fonts, filename_Mag)

        self.icon_app = os.path.join(folder_icons, "icon_app.png")
        self.icon_sidebar_main = os.path.join(folder_icons, "icon_sidebar_main.png")
        self.icon_sidebar_settings = os.path.join(folder_icons, "icon_sidebar_settings.png")
        self.icon_sidebar_calendar = os.path.join(folder_icons, "icon_sidebar_calendar.png")
        self.icon_sidebar_about = os.path.join(folder_icons, "icon_sidebar_about.png")

        self.iconList = [self.icon_sidebar_main, self.icon_sidebar_calendar, self.icon_sidebar_settings, self.icon_sidebar_about]

        if os.path.exists(path_font_Mag):
            fontID = QFontDatabase.addApplicationFont(path_font_Mag)
            if fontID != -1:
                font_families = QFontDatabase.applicationFontFamilies(fontID)
                if font_families: self.font_Mag = font_families[0]
        
        if os.path.exists(folder_fonts):
            for filename in os.listdir(folder_fonts):
                if "JetBrainsMono-Regular" in filename and filename.endswith(".ttf"):
                    path_font_Jet = os.path.join(folder_fonts, filename)
                    fontID = QFontDatabase.addApplicationFont(path_font_Jet)
                    if fontID != -1:
                        font_families = QFontDatabase.applicationFontFamilies(fontID)
                        if font_families:
                            self.font_JetFam = font_families[0]
                            break
        
        self.activeMagFont = self.font_Mag if self.font_Mag else self.font_FAILSAFE
        self.activeJetFamFont = self.font_JetFam if self.font_JetFam else self.font_FAILSAFE

        # Event Interceptors
        app = QApplication.instance()
        if app is not None:
            self.tooltip_interceptor = TooltipInterceptor(self, parent=self)
            app.installEventFilter(self.tooltip_interceptor)

        # View Handler Construction
        self.masterWidget = QWidget(self)
        self.setCentralWidget(self.masterWidget)
        self.mainMenuLayout = QHBoxLayout(self.masterWidget)
        self.mainMenuLayout.setContentsMargins(0, 0, 0, 0)
        self.mainMenuLayout.setSpacing(0)

        self.stackedWidget = CustomStackedWidget()
        self.stackedWidget.setObjectName("mainContentStack")

        # Sidebar Construction
        self.sidebarWidget = QWidget()
        self.sidebarLayout = QVBoxLayout(self.sidebarWidget)
        self.sidebarLayout.setContentsMargins(0, 30, 0, 50)
        self.sidebarLayout.setSpacing(20)
        self.sidebarWidget.setStyleSheet(
            f"background: qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 {self.current_theme.sidebar_bg.hex1}, stop:1 {self.current_theme.sidebar_bg.hex2});"
            "padding: 0px;"
        )
        self.sidebarWidth = 280

        self.sidebarButtonLayout = QVBoxLayout()
        self.sidebarButtonLayout.setSpacing(15)

        self.label_appname = QLabel("Venture", self)
        self.label_appname.setFont(QFont(self.activeMagFont, 42))
        self.label_appname.setStyleSheet(f"color: {self.current_theme.core_text} ; border: none; background: transparent;")
        self.label_appname.setAlignment(Qt.AlignmentFlag.AlignHCenter)

        self.sidebar_button_main = QPushButton(" Projects", self)
        self.sidebar_button_calendar = QPushButton(" Calendar", self)
        self.sidebar_button_settings = QPushButton(" Settings", self)
        self.sidebar_button_about = QPushButton(" About", self)

        self.sidebarBtnList = [self.sidebar_button_main, self.sidebar_button_calendar,
                               self.sidebar_button_settings, self.sidebar_button_about]

        self.mainMenuLayout.addWidget(self.stackedWidget, 1)
        self.mainMenuLayout.addWidget(self.sidebarWidget)

        self.sidebarLayout.addWidget(self.label_appname, alignment=Qt.AlignmentFlag.AlignHCenter)
        self.sidebarLayout.addLayout(self.sidebarButtonLayout)
        self.sidebarWidget.setFixedWidth(self.sidebarWidth)

        self.activeButton = self.sidebar_button_main
        self.activeButton.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self.activeButton.removeEventFilter(self)

        for icon, button in zip(self.iconList, self.sidebarBtnList):
            if os.path.exists(icon):
                try:
                    button.setIcon(QIcon(icon))
                    button.setIconSize(QSize(24, 24))
                    button.setCursor(Qt.CursorShape.PointingHandCursor)
                    init_color = QColor(f"{self.current_theme.core_hltext}") if button == self.activeButton else QColor(f"{self.current_theme.sidebar_text}")
                    self.animator.runAnimation(button, "icon", QColor("#000000"), init_color, duration=1)  # 000000 used as baseline placeholder colour upon init
                except IndexError: pass

        for button in self.sidebarBtnList:
            button.setFont(QFont(self.activeJetFamFont, 14, QFont.Weight.Bold))
            button.setMinimumWidth(230)
            button.setMaximumWidth(260)
            button.setFocusPolicy(Qt.FocusPolicy.NoFocus)
            button.setStyleSheet(
                f"color: {self.current_theme.sidebar_text};"
                f"border: 2px solid {self.current_theme.sidebar_border};"
                f"outline: none;"
                f"text-align: left;"
                f"padding: 8px 12px;"
                f"background: {self.current_theme.sidebar_bg_btn};"
                f"border-radius: 12px;"
            )
            self.sidebarButtonLayout.addWidget(button, alignment=Qt.AlignmentFlag.AlignHCenter)
            if button != self.activeButton:
                button.installEventFilter(self)

        self.sidebar_button_main.clicked.connect(self.goToProjects)
        self.sidebar_button_calendar.clicked.connect(self.goToCalendar)
        # self.sidebar_button_tags.clicked.connect(self.goToTags)
        # self.sidebar_button_archive.clicked.connect(self.goToArchive)
        self.sidebar_button_settings.clicked.connect(self.goToSettings)
        self.sidebar_button_about.clicked.connect(self.goToAbout)

        self.sidebarButtonLayout.addStretch()

        self.init_Pages()
        self.setBGColour()

        QTimer.singleShot(50, lambda: self.updateActiveBtn(self.activeButton, animate=False))

    def showEvent(self, event):
        super().showEvent(event)
        if sys.platform == "win32":
            try:
                hwnd = int(self.winId())
                value = ctypes.c_int(1)
                ctypes.windll.dwmapi.DwmSetWindowAttribute(hwnd, 20, ctypes.byref(value), ctypes.sizeof(value))
            except Exception:
                pass

    def init_Pages(self):
        self.pages = {}
        self.page_project_list = Menu_ProjectList.ProjectListPage(self)
        self.stackedWidget.addWidget(self.page_project_list)
        self.pages["Projects"] = self.page_project_list
        
        self.page_calendar = Menu_Calendar.CalendarPage(self)
        self.stackedWidget.addWidget(self.page_calendar)
        self.pages["Calendar"] = self.page_calendar

        # self.page_tags = Menu_Tags.TagsPage(self)
        # self.stackedWidget.addWidget(self.page_tags)
        # self.pages["Tags"] = self.page_tags

        self.page_archive = Menu_Archive.ArchivePage(self)
        self.stackedWidget.addWidget(self.page_archive)
        self.pages["Archive"] = self.page_archive

        self.page_settings = Menu_Settings.SettingsPage(self)
        self.stackedWidget.addWidget(self.page_settings)
        self.pages["Settings"] = self.page_settings

        self.page_about = Menu_About.AboutPage(self)
        self.stackedWidget.addWidget(self.page_about)
        self.pages["About"] = self.page_about

        # Physical layer hierarchy rank mapping
        self.page_hierarchy = {
            self.page_about: 0,            # bottom
            self.page_settings: 1,
            self.page_archive: 2,
            # self.page_tags: 3,
            self.page_calendar: 4,
            self.page_project_list: 5,     # top
        }

        self.stackedWidget.setCurrentWidget(self.page_project_list)

    def navigateTo(self, target_widget, priority=False):
        """Switches views with sliding entrance/exit animations based on stack hierarchy ranks or the optional priority flag"""
        if self.stackedWidget.is_animating:
            return
        
        current_widget = self.stackedWidget.currentWidget()
        if current_widget == target_widget:
            return

        current_rank = self.page_hierarchy.get(current_widget, 5)
        is_project_detail = isinstance(target_widget, Menu_ProjectList.ProjectDetailPage)
        
        # Priority view is always top of stack (rank 6)
        target_rank = 6 if (priority or is_project_detail) else self.page_hierarchy.get(target_widget, 5)

        is_leaving_priority = isinstance(current_widget, Menu_ProjectList.ProjectDetailPage)

        if priority or is_project_detail:
            enter_anim = True
        elif is_leaving_priority:
            enter_anim = False
        else:
            if target_rank >= current_rank:
                enter_anim = True
            else:
                enter_anim = False
        duration = 150 if is_project_detail else 300
        self.stackedWidget.animateTransition(target_widget, enter_anim=enter_anim, duration=duration)

    def goToProjects(self):
        self.updateSidebar(self.sender())
        self.navigateTo(self.page_project_list)

    def goToCalendar(self):
        self.updateSidebar(self.sender())
        self.navigateTo(self.page_calendar)

    def goToTags(self):
        # self.updateSidebar(self.sender())
        self.navigateTo(self.page_tags)

    # def goToArchive(self):
    #     # self.updateSidebar(self.sender())
    #     self.navigateTo(self.page_archive)

    def goToSettings(self):
        self.updateSidebar(self.sender())
        self.navigateTo(self.page_settings)

    def goToAbout(self):
        self.updateSidebar(self.sender())
        self.navigateTo(self.page_about)

    def openProjectDetail(self, project):
        detail_page = Menu_ProjectList.ProjectDetailPage(self, project)
        self.stackedWidget.addWidget(detail_page)
        self.navigateTo(detail_page, priority=True)

    def returnToProjects(self):
        self.navigateTo(self.page_project_list)

    def showToast(self, message: str, toast_type: str = "info", duration: int = 2500, anchor_to_main: bool = False):
        """Displays a floating toast notification over the main content stack."""
        container = self.masterWidget if hasattr(self, "masterWidget") and self.masterWidget else self.stackedWidget
        if hasattr(self, "_active_toast") and self._active_toast is not None:
            try:
                self._active_toast.close()
            except RuntimeError:
                pass
        self._active_toast = ToastNotification(
            message=message,
            toast_type=toast_type,
            duration=duration,
            parent=container,
            controller=self,
            anchor_to_main=anchor_to_main,
        )
        self._active_toast.showToast()

    def updateSidebar(self, new_active_btn):
        if not new_active_btn or self.activeButton == new_active_btn:
            return
        
        old_btn = self.activeButton
        old_btn.clearFocus()
        self.activeButton = new_active_btn
        new_active_btn.clearFocus()
        
        for btn in self.sidebarBtnList:
            if btn != self.activeButton:
                btn.setStyleSheet(
                    f"color: {self.current_theme.sidebar_text};"
                    f"border: 2px solid {self.current_theme.sidebar_border}; "
                    f"outline: none; text-align: left; padding: 8px 12px; "
                    f"background: {self.current_theme.sidebar_bg_btn}; border-radius: 12px;"
                )
                self.animator.runAnimation(btn, "icon", QColor(f"{self.current_theme.core_hltext}"), QColor(f"{self.current_theme.sidebar_text}"), duration=1)
                btn.installEventFilter(self)

        self.animator.animateOnHover(
            old_btn,
            ["text", "icon", "background", "border"],
            [
                QColor(f"{self.current_theme.core_hltext}"), 
                QColor(f"{self.current_theme.core_hltext}"), 
                QColor(f"{self.current_theme.sidebar_hover_text}"), 
                QColor(f"{self.current_theme.sidebar_hover_bg}")
            ],
            [
                QColor(f"{self.current_theme.sidebar_text}"), 
                QColor(f"{self.current_theme.sidebar_text}"), 
                QColor(f"{self.current_theme.sidebar_bg_btn}"), 
                QColor(f"{self.current_theme.sidebar_border}")
            ],
            duration=200
        )
        old_btn.setStyleSheet(
            f"color: {self.current_theme.sidebar_text};"
            f"border: 2px solid {self.current_theme.sidebar_border};"
            "outline: none; text-align: left; padding: 8px 12px;"
            "background: transparent; border-radius: 12px;"
        )
        old_btn.installEventFilter(self)

        self.animator.animateOnHover(
            new_active_btn,
            ["text", "icon", "background", "border"],
            [
                QColor(f"{self.current_theme.sidebar_text}"), 
                QColor(f"{self.current_theme.sidebar_text}"), 
                QColor(f"{self.current_theme.sidebar_bg_btn}"), 
                QColor(f"{self.current_theme.sidebar_border}")
            ],
            [
                QColor(f"{self.current_theme.core_hltext}"), 
                QColor(f"{self.current_theme.core_hltext}"), 
                QColor(f"{self.current_theme.sidebar_hover_bg}"), 
                QColor(f"{self.current_theme.sidebar_hover_border}")
            ],
            duration=200
        )
        new_active_btn.removeEventFilter(self)

    def updateActiveBtn(self, button, animate=True):
        button.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        button.setStyleSheet(
            f"color: {self.current_theme.core_hltext};" 
            f"background: {self.current_theme.sidebar_hover_bg};"
            f"border: 2px solid {self.current_theme.sidebar_hover_border};"
            f"border-radius: 12px; outline: none; text-align: left; padding: 8px 12px;"
        )
        self.animator.runAnimation(button, "icon", QColor(f"{self.current_theme.sidebar_text}"), QColor(f"{self.current_theme.core_hltext}"), duration=1)

    def eventFilter(self, obj: QObject, event):
        if self.is_modal_active or getattr(self.stackedWidget, 'is_animating', False):
            if event.type() in (QEvent.Type.Enter, QEvent.Type.Leave, QEvent.Type.MouseButtonPress, QEvent.Type.MouseButtonRelease, QEvent.Type.MouseButtonDblClick):
                return True
            return False

        if isinstance(obj, QPushButton) and obj in self.sidebarBtnList and obj != self.activeButton:
            if event.type() == QEvent.Type.Enter:
                anim = self.animator.animateOnHover(
                    obj,
                    ["text", "icon", "background", "border"],
                    [
                        QColor(f"{self.current_theme.sidebar_text}"), 
                        QColor(f"{self.current_theme.sidebar_text}"), 
                        QColor(f"{self.current_theme.sidebar_bg_btn}"), 
                        QColor(f"{self.current_theme.sidebar_border}")
                    ],
                    [
                        QColor(f"{self.current_theme.sidebar_hover_text}"), 
                        QColor(f"{self.current_theme.sidebar_hover_text}"), 
                        QColor(f"{self.current_theme.sidebar_hover_bg}"), 
                        QColor(f"{self.current_theme.sidebar_hover_border}")
                    ],
                    duration=200
                )
                anim.finished.connect(lambda: obj.setStyleSheet(
                    f"color: {self.current_theme.sidebar_hover_text};"
                    f"border: 2px solid {self.current_theme.sidebar_hover_border};"
                    f"outline: none; text-align: left; padding: 8px 12px;"
                    f"background: {self.current_theme.sidebar_hover_bg};"
                    f"border-radius: 12px;"
                ))
                return True
            elif event.type() == QEvent.Type.Leave:
                anim = self.animator.animateOnHover(
                    obj,
                    ["text", "icon", "background", "border"],
                    [
                        QColor(f"{self.current_theme.sidebar_hover_text}"), 
                        QColor(f"{self.current_theme.sidebar_hover_text}"), 
                        QColor(f"{self.current_theme.sidebar_hover_bg}"), 
                        QColor(f"{self.current_theme.sidebar_hover_border}")
                    ],
                    [
                        QColor(f"{self.current_theme.sidebar_text}"), 
                        QColor(f"{self.current_theme.sidebar_text}"), 
                        QColor(f"{self.current_theme.sidebar_bg_btn}"), 
                        QColor(f"{self.current_theme.sidebar_border}")
                    ],
                    duration=200
                )
                anim.finished.connect(lambda: obj.setStyleSheet(
                    f"color: {self.current_theme.sidebar_text};"
                    f"border: 2px solid {self.current_theme.sidebar_border};"
                    f"outline: none; text-align: left; padding: 8px 12px;"
                    f"background: {self.current_theme.sidebar_bg_btn};"
                    f"border-radius: 12px;"
                ))
                return True
        return super().eventFilter(obj, event)

    def setBGColour(self):
        gradient = QLinearGradient(0, 0, self.width(), self.height())
        gradient.setColorAt(0.0, QColor(f"{self.current_theme.core_main_bg.hex1}"))
        gradient.setColorAt(1.0, QColor(f"{self.current_theme.core_main_bg.hex2}"))
        palette = self.palette()
        palette.setBrush(QPalette.ColorRole.Window, QBrush(gradient))
        self.setPalette(palette)
        self.setAutoFillBackground(True)

    def apply_theme(self, theme_name: str):
        theme = Themes.get_theme(theme_name)
        self.current_theme = theme
        self.settingsFunctions.setValue("theme", theme.name)
        self.tooltip_interceptor._hint.apply_theme(theme, self.activeJetFamFont)

        # Main window & sidebar surfaces
        self.setBGColour()
        self.sidebarWidget.setStyleSheet(
            f"background: qlineargradient(x1:0, y1:0, x2:0, y2:1, "
            f"stop:0 {theme.sidebar_bg.hex1}, stop:1 {theme.sidebar_bg.hex2});"
            "padding: 0px;"
        )
        self.label_appname.setStyleSheet(
            f"color: {theme.core_text}; border: none; background: transparent;"
        )

        for icon, button in zip(self.iconList, self.sidebarBtnList):
            if os.path.exists(icon):
                button.setIcon(QIcon(icon))
                icon_col = QColor(theme.core_hltext) if button == self.activeButton else QColor(theme.sidebar_text)
                self.animator.runAnimation(button, "icon", QColor("#000000"), icon_col, duration=1)

        for button in self.sidebarBtnList:
            if button != self.activeButton:
                button.setStyleSheet(
                    f"color: {theme.sidebar_text};"
                    f"border: 2px solid {theme.sidebar_border};"
                    f"outline: none; text-align: left; padding: 8px 12px;"
                    f"background: {theme.sidebar_bg_btn}; border-radius: 12px;"
                )
        self.updateActiveBtn(self.activeButton, animate=False)

        # Capture active page or open ProjectDetailPage before rebuilding
        current_widget = self.stackedWidget.currentWidget()
        active_project = (
            current_widget.project
            if isinstance(current_widget, Menu_ProjectList.ProjectDetailPage)
            else None
        )
        active_key = next(
            (k for k, v in getattr(self, "pages", {}).items() if v is current_widget),
            "Settings",
        )

        while self.stackedWidget.count() > 0:
            w = self.stackedWidget.widget(0)
            self.stackedWidget.removeWidget(w)
            w.deleteLater()

        self.init_Pages()

        # Restore active view
        if active_project is not None:
            rebuilt_detail = Menu_ProjectList.ProjectDetailPage(self, active_project)
            self.stackedWidget.addWidget(rebuilt_detail)
            self.stackedWidget.setCurrentWidget(rebuilt_detail)
        elif active_key in self.pages:
            self.stackedWidget.setCurrentWidget(self.pages[active_key])


if __name__ == "__main__":
    ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID("LunarStudios.VentureApp")
    app = QApplication(sys.argv)
    window = MainController()
    window.showMaximized()
    sys.exit(app.exec())