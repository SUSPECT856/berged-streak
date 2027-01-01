"""Windows UI Automation helpers for finding and operating visible controls."""
from __future__ import annotations
import platform
import re
import unicodedata


def _norm(value):
    value = unicodedata.normalize("NFKD", str(value or "").casefold())
    value = "".join(c for c in value if not unicodedata.combining(c)).replace("ı", "i")
    return " ".join(re.sub(r"[^a-z0-9]+", " ", value).split())


def _target_windows():
    from pywinauto import Desktop
    desktop = Desktop(backend="uia")
    result = []
    try:
        active = desktop.get_active()
        if active is not None and "berger" not in (active.window_text() or "").casefold():
            result.append(active)
    except Exception:
        pass
    try:
        for window in desktop.windows():
            try:
                title = (window.window_text() or "").casefold()
                if "berger" in title:
                    continue
                if not any(getattr(item, "handle", None) == getattr(window, "handle", None) for item in result):
                    result.append(window)
            except Exception:
                continue
    except Exception:
        pass
    return result[:12]


def describe_accessibility_tree(limit: int = 90) -> str:
    if platform.system() != "Windows":
        return ""
    try:
        lines = []
        for window in _target_windows():
            try:
                title = str(window.window_text())[:180]
                lines.append("WINDOW: " + title)
                elements = window.descendants()[:max(1, min(int(limit), 150))]
            except Exception:
                continue
            for element in elements:
                try:
                    info = element.element_info
                    name = (info.name or "").replace("\\n", " ").strip()
                    control_type = info.control_type or "Unknown"
                    automation_id = info.automation_id or ""
                    rect = element.rectangle()
                    if rect.right <= rect.left or rect.bottom <= rect.top:
                        continue
                    if name or automation_id:
                        lines.append("%s | name=%r | automation_id=%r | rect=(%d,%d,%d,%d)" %
                            (control_type, name[:120], automation_id[:80],
                             rect.left, rect.top, rect.right, rect.bottom))
                except Exception:
                    continue
                if len(lines) >= limit + 1:
                    return "\\n".join(lines)
        return "\\n".join(lines[:limit + 1])
    except Exception:
        return ""


def find_target_rect(target: str):
    """Return the best visible UIA match as a screen rectangle, or None."""
    if platform.system() != "Windows" or not target.strip():
        return None
    wanted = _norm(target)
    try:
        candidates = []
        index = 0
        for window in _target_windows():
          try:
            elements = window.descendants()
          except Exception:
            continue
          for element in elements:
            index += 1
            try:
                info = element.element_info
                name = _norm(info.name or "")
                if not name:
                    continue
                rect = element.rectangle()
                if rect.right <= rect.left or rect.bottom <= rect.top:
                    continue
                if wanted == name:
                    score = 100
                elif wanted in name:
                    score = 80
                elif name in wanted and len(name) > 2:
                    score = 65
                else:
                    words = [w for w in wanted.split() if len(w) > 2]
                    matched = sum(1 for word in words if word in name)
                    score = int(45 * matched / max(1, len(words))) if matched else 0
                ctype = str(getattr(info, "control_type", "") or "")
                if ctype in ("Button", "Hyperlink", "ListItem", "TabItem", "TreeItem"):
                    score += 8
                if score:
                    candidates.append((score, index, rect))
            except Exception:
                continue
        if not candidates:
            return None
        candidates.sort(key=lambda item: (item[0], -item[1]), reverse=True)
        rect = candidates[0][2]
        return (int((rect.left + rect.right) / 2), int((rect.top + rect.bottom) / 2),
                int(rect.left), int(rect.top), int(rect.right), int(rect.bottom))
    except Exception:
        return None


def find_named_element(name: str):
    if platform.system() != "Windows" or not name:
        return None
    try:
        wanted = _norm(name)
        for window in _target_windows():
          for element in window.descendants():
            try:
                candidate = _norm(element.element_info.name or "")
                if candidate == wanted or (wanted and wanted in candidate):
                    return element
            except Exception:
                continue
    except Exception:
        return None
    return None
