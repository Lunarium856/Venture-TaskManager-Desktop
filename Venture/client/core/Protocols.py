from typing import Any, Optional, Protocol, runtime_checkable
from PyQt6.QtWidgets import QWidget
from Themes import Theme


@runtime_checkable
class UIHost(Protocol):
    current_theme: Theme
    activeJetFamFont: str
    animator: Any


@runtime_checkable
class AppHost(UIHost, Protocol):
    stackedWidget: Optional[QWidget]
    sidebarWidget: Optional[QWidget]
    is_modal_active: bool

    def showToast(
        self,
        message: str,
        toast_type: str = "info",
        duration: int = 2500,
        anchor_to_main: bool = False,
    ) -> None: ...

    def openProjectDetail(self, project: Any) -> None: ...

    def returnToProjects(self) -> None: ...