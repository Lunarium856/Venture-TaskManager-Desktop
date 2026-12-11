from PyQt6.QtCore import Qt, QObject, QEvent, QVariantAnimation, QPropertyAnimation, QParallelAnimationGroup, QEasingCurve
from PyQt6.QtWidgets import QLabel, QGraphicsOpacityEffect, QPushButton
from PyQt6.QtGui import QColor, QIcon, QPixmap, QPainter
import re


class Animator(QObject):
    """Centralized animation handler for creating, running, and binding UI animations."""
    @staticmethod
    def getStyleRule(target: QObject, rule: str):
        targetStyles = target.styleSheet()
        if not targetStyles:
            return None
        pattern = re.compile(rf"\b{re.escape(rule)}\s*:\s*([^;]+);")
        style_match = pattern.search(targetStyles)
        if style_match:
            return style_match.group(1).strip()
        return None

    def createAnimation(self,
        target: QObject, type: str,
        start_val, end_val,
        duration: int = 200, easing: QEasingCurve.Type = QEasingCurve.Type.InOutQuad,
    ):
        """Creates and returns an individual animation for target without starting it."""
        if type == "opacity":
            try:
                effect = target.graphicsEffect()
            except RuntimeError:
                return None
            if not isinstance(effect, QGraphicsOpacityEffect):
                effect = QGraphicsOpacityEffect(target)
                target.setGraphicsEffect(effect)
            anim = QVariantAnimation(self)
            anim.setStartValue(float(start_val))
            anim.setEndValue(float(end_val))
            anim.setDuration(duration)
            anim.setEasingCurve(easing)

            def _set_opacity(val):
                try:
                    effect.setOpacity(float(val))
                except RuntimeError:
                    anim.stop()

            anim.valueChanged.connect(_set_opacity)
            return anim

        if type == "geometry":
            anim = QPropertyAnimation(target, b"geometry", self)
            anim.setStartValue(start_val)
            anim.setEndValue(end_val)
            anim.setDuration(duration)
            anim.setEasingCurve(easing)
            return anim

        if type == "value":
            anim = QPropertyAnimation(target, b"value", self)
            anim.setStartValue(start_val)
            anim.setEndValue(end_val)
            anim.setDuration(duration)
            anim.setEasingCurve(easing)
            return anim

        anim = QVariantAnimation(self)
        if isinstance(start_val, (str, QColor)):
            anim.setStartValue(QColor(start_val))
            anim.setEndValue(QColor(end_val))
        else:
            anim.setStartValue(start_val)
            anim.setEndValue(end_val)

        anim.setDuration(duration)
        anim.setEasingCurve(easing)

        original_stylesheet = target.styleSheet() or ""

        if type == "text":
            rule_name = "color"

            def update_style(val):
                try:
                    col_str = val.name() if isinstance(val, QColor) else str(val)
                    curr_ss = target.styleSheet() or original_stylesheet
                    if re.search(rf"\b{rule_name}\s*:", curr_ss):
                        new_ss = re.sub(rf"\b{rule_name}\s*:[^;]+;", f"{rule_name}: {col_str};", curr_ss)
                    else:
                        new_ss = curr_ss.rstrip(";") + f"; {rule_name}: {col_str};"
                    target.setStyleSheet(new_ss)
                except RuntimeError:
                    return

            anim.valueChanged.connect(update_style)

        elif type == "border":
            rule_name = "border"
            existing_border = self.getStyleRule(target, "border") or "3px solid black"
            b_match = re.search(r"(\d+px\s+\w+)", existing_border)
            b_width_style = b_match.group(1) if b_match else "3px solid"

            def update_border(val):
                try:
                    col_str = val.name() if isinstance(val, QColor) else str(val)
                    new_border_val = f"{b_width_style} {col_str}"
                    curr_ss = target.styleSheet() or original_stylesheet
                    if re.search(rf"\b{rule_name}\s*:", curr_ss):
                        new_ss = re.sub(rf"\b{rule_name}\s*:[^;]+;", f"{rule_name}: {new_border_val};", curr_ss)
                    else:
                        new_ss = curr_ss.rstrip(";") + f"; {rule_name}: {new_border_val};"
                    target.setStyleSheet(new_ss)
                except RuntimeError:
                    return
            anim.valueChanged.connect(update_border)

        elif type == "background":
            rule_name = "background"

            def update_bg(val):
                try:
                    if isinstance(val, QColor):
                        bg_str = f"rgba({val.red()}, {val.green()}, {val.blue()}, {val.alpha()})"
                    else:
                        bg_str = str(val)
                    curr_ss = target.styleSheet() or original_stylesheet
                    if re.search(rf"\b{rule_name}\s*:", curr_ss):
                        new_ss = re.sub(
                            rf"\b{rule_name}\s*:[^;]+;",
                            f"{rule_name}: {bg_str};",
                            curr_ss,
                        )
                    else:
                        new_ss = curr_ss.rstrip(";") + f"; {rule_name}: {bg_str};"
                    target.setStyleSheet(new_ss)
                except RuntimeError:
                    return
            anim.valueChanged.connect(update_bg)

        elif type == "icon":
            if isinstance(target, QPushButton) and not target.icon().isNull():
                icon_size = target.iconSize()
                pixmaps = target.icon().availableSizes()
                size = pixmaps[0] if pixmaps else icon_size

                if not hasattr(target, "_original_pixmap"):
                    target._original_pixmap = target.icon().pixmap(size)
                    target._original_icon_size = size

                def update_btn_icon_color(color: QColor):
                    try:
                        if not hasattr(target, "_original_pixmap"):
                            return
                        temp_pixmap = target._original_pixmap
                        colored_pixmap = QPixmap(temp_pixmap.size())
                        colored_pixmap.fill(Qt.GlobalColor.transparent)
                        painter = QPainter(colored_pixmap)
                        painter.setCompositionMode(QPainter.CompositionMode.CompositionMode_SourceOver)
                        painter.drawPixmap(0, 0, temp_pixmap)
                        painter.setCompositionMode(QPainter.CompositionMode.CompositionMode_SourceIn)
                        painter.fillRect(colored_pixmap.rect(), color)
                        painter.end()

                        target.setIcon(QIcon(colored_pixmap))
                    except RuntimeError:
                        return
                anim.valueChanged.connect(update_btn_icon_color)

            elif isinstance(target, QLabel) and target.pixmap():
                original_pixmap = target.pixmap()

                if not hasattr(target, "_original_pixmap"):
                    target._original_pixmap = original_pixmap.copy()
                    target._original_icon_size = target.pixmap().size()

                def update_icon_color(color: QColor):
                    try:
                        if not hasattr(target, "_original_pixmap"):
                            return
                        temp_pixmap = target._original_pixmap
                        colored_pixmap = QPixmap(temp_pixmap.size())
                        colored_pixmap.fill(Qt.GlobalColor.transparent)
                        painter = QPainter(colored_pixmap)
                        painter.setCompositionMode(QPainter.CompositionMode.CompositionMode_SourceOver)
                        painter.drawPixmap(0, 0, temp_pixmap)
                        painter.setCompositionMode(QPainter.CompositionMode.CompositionMode_SourceIn)
                        painter.fillRect(colored_pixmap.rect(), color)
                        painter.end()

                        target.setPixmap(colored_pixmap)
                    except RuntimeError:
                        return
                anim.valueChanged.connect(update_icon_color)
        return anim

    def runAnimation(self,
        target: QObject, anim_type: str,
        start_val, end_val,
        duration: int = 200, easing: QEasingCurve.Type = QEasingCurve.Type.InOutQuad,
        on_finished=None,
    ):
        """Creates and immediately starts a single tracked animation on target."""
        anim = self.createAnimation(target, anim_type, start_val, end_val, duration, easing)
        if not anim:
            return None

        if hasattr(target, "destroyed"):
            def _cleanup_target_anims(*_):
                for a in list(active_map.values()):
                    try:
                        a.stop()
                    except RuntimeError:
                        pass
                active_map.clear()
            target.destroyed.connect(_cleanup_target_anims)

        group = getattr(target, "_anim_group", None)
        if group is not None:
            try:
                if group.state() == QParallelAnimationGroup.State.Running:
                    group.stop()
            except RuntimeError: pass
        
        active_map = getattr(target, "_active_single_anims", None)
        if active_map is None:
            active_map = {}
            target._active_single_anims = active_map

        prev = active_map.get(anim_type)
        if prev is not None:
            try:
                prev.stop()
            except RuntimeError:
                pass

        active_map[anim_type] = anim
        if on_finished:
            anim.finished.connect(on_finished)
        anim.start()
        return anim

    def animateOpacity(self,
        target: QObject,
        start_val: float, end_val: float,
        duration: int = 200, easing: QEasingCurve.Type = QEasingCurve.Type.OutCubic,
        on_finished=None,
    ):
        """Runs an opacity fade animation on target."""
        return self.runAnimation(
            target,
            "opacity",
            start_val,
            end_val,
            duration=duration,
            easing=easing,
            on_finished=on_finished,
        )

    def animateProgress(self,
        target: QObject, target_value: int,
        duration: int = 300, easing: QEasingCurve.Type = QEasingCurve.Type.OutCubic,
        on_finished=None,
    ):
        """Smoothly animates a widget's numeric `value` property from its current value."""
        if not target:
            return None
        current_val = target.value() if hasattr(target, "value") else 0
        return self.runAnimation(
            target,
            "value",
            current_val,
            target_value,
            duration=duration,
            easing=easing,
            on_finished=on_finished,
        )

    def animateGradient(self,
        target: QObject,
        start_bg1: str, end_bg1: str, start_bg2: str, end_bg2: str,
        duration: int = 150, direction: str = "vertical",
        base_stylesheet: str | None = None,
        border_override: str | None = None,
        extra_style_fn=None,
    ):
        """Animates a two-stop linear gradient background on target."""
        prev_group = getattr(target, "_gradient_anim_group", None)
        if prev_group is not None:
            try:
                if prev_group.state() == QParallelAnimationGroup.State.Running:
                    prev_group.stop()
            except RuntimeError:
                pass

        target._anim_col1 = QColor(start_bg1)
        target._anim_col2 = QColor(start_bg2)
        initial_ss = base_stylesheet if base_stylesheet is not None else (target.styleSheet() or "")

        if direction == "diagonal":
            coords = "x1:0, y1:0, x2:1, y2:1"
        elif direction == "horizontal":
            coords = "x1:0, y1:0.5, x2:1, y2:0.5"
        else:
            coords = "x1:0, y1:0, x2:0, y2:1"

        def apply_gradient():
            try:
                c1 = (
                    target._anim_col1.name()
                    if isinstance(target._anim_col1, QColor)
                    else str(target._anim_col1)
                )
                c2 = (
                    target._anim_col2.name()
                    if isinstance(target._anim_col2, QColor)
                    else str(target._anim_col2)
                )
                grad_str = f"qlineargradient({coords}, stop:0 {c1}, stop:1 {c2})"

                if callable(extra_style_fn):
                    target.setStyleSheet(extra_style_fn(grad_str, c1, c2))
                    return

                curr_ss = target.styleSheet() or initial_ss
                if re.search(r"\bbackground\s*:", curr_ss):
                    new_ss = re.sub(r"background\s*:[^;]+;", f"background: {grad_str};", curr_ss)
                else:
                    new_ss = curr_ss.rstrip(";") + f"; background: {grad_str};"

                if border_override:
                    if re.search(r"\bborder\s*:", new_ss):
                        new_ss = re.sub(r"border\s*:[^;]+;", f"border: {border_override};", new_ss)
                    else:
                        new_ss = new_ss.rstrip(";") + f"; border: {border_override};"

                target.setStyleSheet(new_ss)
            except RuntimeError:
                return

        anim1 = QVariantAnimation(self)
        anim1.setDuration(duration)
        anim1.setStartValue(QColor(start_bg1))
        anim1.setEndValue(QColor(end_bg1))
        anim1.valueChanged.connect(
            lambda val: setattr(target, "_anim_col1", val) or apply_gradient()
        )

        anim2 = QVariantAnimation(self)
        anim2.setDuration(duration)
        anim2.setStartValue(QColor(start_bg2))
        anim2.setEndValue(QColor(end_bg2))
        anim2.valueChanged.connect(
            lambda val: setattr(target, "_anim_col2", val) or apply_gradient()
        )

        group = QParallelAnimationGroup(self)
        group.addAnimation(anim1)
        group.addAnimation(anim2)
        target._gradient_anim_group = group
        group.start()
        return group

    def animateOnHover(self,
        target: QObject, types: list[str],
        start_values: list, end_values: list,
        duration: int = 200, easing: QEasingCurve.Type = QEasingCurve.Type.InOutQuad,
    ):
        """Runs a parallel group of animations for hover transitions."""
        if (
            hasattr(target, "_anim_group")
            and target._anim_group.state() == QParallelAnimationGroup.State.Running
        ):
            target._anim_group.stop()
        full_anim = QParallelAnimationGroup(self)
        for anim_type, start_val, end_val in zip(types, start_values, end_values):
            anim = self.createAnimation(target, anim_type, start_val, end_val, duration, easing)
            if anim:
                full_anim.addAnimation(anim)
        if full_anim.animationCount() > 0:
            target._anim_group = full_anim
            full_anim.start()
        return full_anim

    def bindHover(self,
        target: QObject, types: list[str],
        enter_start_values: list, enter_end_values: list, leave_start_values: list | None = None, leave_end_values: list | None = None,
        duration: int = 200, easing: QEasingCurve.Type = QEasingCurve.Type.InOutQuad,
        on_enter=None, on_leave=None,
    ):
        """Attaches an event filter to target so hover transitions route through Animator."""
        leave_starts = leave_start_values if leave_start_values is not None else enter_end_values
        leave_ends = leave_end_values if leave_end_values is not None else enter_start_values

        class _HoverFilter(QObject):
            def __init__(self, animator_ref):
                super().__init__(target)
                self._animator = animator_ref

            def eventFilter(self, obj, event):
                if obj is target:
                    if event.type() == QEvent.Type.Enter:
                        self._animator.animateOnHover(
                            target, types, enter_start_values, enter_end_values, duration, easing
                        )
                        if callable(on_enter):
                            on_enter()
                    elif event.type() == QEvent.Type.Leave:
                        self._animator.animateOnHover(
                            target, types, leave_starts, leave_ends, duration, easing
                        )
                        if callable(on_leave):
                            on_leave()
                return False

        old_filter = getattr(target, "_hover_binder_filter", None)
        if old_filter is not None:
            target.removeEventFilter(old_filter)

        binder = _HoverFilter(self)
        target._hover_binder_filter = binder
        target.installEventFilter(binder)
        return binder