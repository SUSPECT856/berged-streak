"""Windows UI Automation bridge (UIA), compatible with legacy Windows desktop APIs."""
from __future__ import annotations

import platform


def describe_accessibility_tree(limit: int = 90) -> str:
    """Return names/types/rectangles from the foreground window via Microsoft UIA.

    The tree is treated as untrusted screen content. If UIA is unavailable for a
    particular app, callers can continue with screenshot-only vision.
    """
    if platform.system() != "Windows":
        return ""
    try:
        from pywinauto import Desktop
        window = Desktop(backend="uia").get_active()
        if window is None:
            return ""
        lines = []
        try:
            title = window.window_text()
        except Exception:
            title = ""
        lines.append("FOREGROUND WINDOW: " + str(title)[:180])
        try:
            elements = window.descendants()
        except Exception:
            elements = []
        for element in elements[:max(1, min(int(limit), 150))]:
            try:
                info = element.element_info
                name = (info.name or "").replace("\\n", " ").strip()
                control_type = info.control_type or "Unknown"
                automation_id = info.automation_id or ""
                rect = element.rectangle()
                if not name and not automation_id:
                    continue
                lines.append(
                    "%s | name=%r | automation_id=%r | rect=(%d,%d,%d,%d)" %
                    (control_type, name[:120], automation_id[:80],
                     rect.left, rect.top, rect.right, rect.bottom)
                )
            except Exception:
                continue
        return "\\n".join(lines[:limit + 1])
    except Exception:
        return ""


def find_named_element(name: str):
    """Find an exact or partial accessible element in the active window."""
    if platform.system() != "Windows" or not name:
        return None
    try:
        from pywinauto import Desktop
        window = Desktop(backend="uia").get_active()
        if window is None:
            return None
        wanted = name.casefold().strip()
        for element in window.descendants():
            try:
                candidate = (element.element_info.name or "").casefold().strip()
                if candidate == wanted or (wanted and wanted in candidate):
                    return element
            except Exception:
                continue
    except Exception:
        return None
    return None
