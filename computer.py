"""Windows 8.1 uyumlu, izin listeli yerel bilgisayar eylemleri."""
from __future__ import annotations

import os
import ctypes
import platform
import shutil
import subprocess
import unicodedata
from pathlib import Path
from urllib.parse import urlparse


def _norm(value: str) -> str:
    value = unicodedata.normalize("NFKD", value.lower())
    value = "".join(ch for ch in value if not unicodedata.combining(ch))
    for ch in ("ı",):
        value = value.replace(ch, "i")
    return " ".join("".join(ch if ch.isalnum() or ch in ".:/-" else " " for ch in value).split())


APP_ALIASES = {
    "not defteri": "notepad.exe", "notepad": "notepad.exe",
    "hesap makinesi": "calc.exe", "calculator": "calc.exe", "calc": "calc.exe",
    "paint": "mspaint.exe", "boya": "mspaint.exe",
    "dosya gezgini": "explorer.exe", "dosya yoneticisi": "explorer.exe", "explorer": "explorer.exe",
    "gorev yoneticisi": "taskmgr.exe", "task manager": "taskmgr.exe", "taskmgr": "taskmgr.exe",
    "chrome": "chrome.exe", "google chrome": "chrome.exe",
    "edge": "msedge.exe", "microsoft edge": "msedge.exe",
}
SITE_ALIASES = {
    "google": "https://www.google.com",
    "youtube": "https://www.youtube.com",
    "youtub": "https://www.youtube.com",
    "gmail": "https://mail.google.com",
}


def open_website(url: str) -> str:
    parsed = urlparse(url)
    if parsed.scheme not in {"http", "https"} or not parsed.netloc:
        raise ValueError("Geçerli bir http/https adresi değil.")
    if platform.system() == "Windows":
        os.startfile(url)  # type: ignore[attr-defined]
    else:
        import webbrowser
        if not webbrowser.open(url):
            raise RuntimeError("Varsayılan tarayıcı açılamadı.")
    return "Tarayıcı açıldı: " + url


def open_allowed_app(app_name: str) -> str:
    if platform.system() != "Windows":
        raise RuntimeError("Uygulama açma şu anda Windows içindir.")
    key = _norm(app_name)
    program = APP_ALIASES.get(key)
    if not program:
        raise ValueError("Bu uygulama izin listemde yok: " + app_name)

    if program in {"chrome.exe", "msedge.exe"}:
        if program == "chrome.exe":
            candidates = [
                Path(os.environ.get("PROGRAMFILES", "C:/Program Files")) / "Google/Chrome/Application/chrome.exe",
                Path(os.environ.get("PROGRAMFILES(X86)", "C:/Program Files (x86)")) / "Google/Chrome/Application/chrome.exe",
                Path(os.environ.get("LOCALAPPDATA", "")) / "Google/Chrome/Application/chrome.exe",
            ]
        else:
            candidates = [
                Path(os.environ.get("PROGRAMFILES(X86)", "C:/Program Files (x86)")) / "Microsoft/Edge/Application/msedge.exe",
                Path(os.environ.get("PROGRAMFILES", "C:/Program Files")) / "Microsoft/Edge/Application/msedge.exe",
            ]
        executable = next((p for p in candidates if p.is_file()), None)
        if executable:
            subprocess.Popen([str(executable)], shell=False)
            return app_name + " başlatıldı."
        found = shutil.which(program)
        if not found:
            raise RuntimeError(app_name + " bilgisayarda kurulu görünmüyor.")
        subprocess.Popen([found], shell=False)
        return app_name + " başlatıldı."

    subprocess.Popen([program], shell=False)
    return app_name + " başlatıldı."


def _is_recycle_bin_mentioned(text: str) -> bool:
    return "geri donusum kutusu" in text or "cop kutusu" in text


def is_empty_recycle_bin_command(message: str) -> bool:
    text = _norm(message)
    return _is_recycle_bin_mentioned(text) and any(
        x in text for x in ("bosalt", "temizle", "sil")
    )


def empty_recycle_bin() -> str:
    if platform.system() != "Windows":
        raise RuntimeError("Geri Dönüşüm Kutusu işlemi yalnızca Windows'ta destekleniyor.")
    # Berger asks for explicit confirmation before calling this irreversible operation.
    result = ctypes.windll.shell32.SHEmptyRecycleBinW(None, None, 0x00000001 | 0x00000002)
    if result != 0:
        raise OSError("Windows Geri Dönüşüm Kutusu'nu boşaltamadı (kod: %s)." % result)
    return "Windows Geri Dönüşüm Kutusu boşaltma işlemini başarıyla tamamladı."


def _desktop_directory() -> Path:
    home = Path.home()
    candidates = [
        home / "Desktop",
        Path(os.environ.get("USERPROFILE", str(home))) / "Desktop",
        Path(os.environ.get("OneDrive", "")) / "Desktop" if os.environ.get("OneDrive") else home / "Desktop",
    ]
    for candidate in candidates:
        if candidate.is_dir():
            return candidate
    raise RuntimeError("Masaüstü klasörünün konumunu bulamadım.")


def _create_desktop_folder() -> str:
    desktop = _desktop_directory()
    base = "Yeni klasör"
    target = desktop / base
    index = 2
    while target.exists():
        target = desktop / (base + " (" + str(index) + ")")
        index += 1
    target.mkdir()
    if not target.is_dir():
        raise RuntimeError("Klasör oluşturulduğu doğrulanamadı.")
    return "Masaüstünde klasör oluşturdum: " + str(target)


def _chrome_executable() -> str:
    candidates = [
        Path(os.environ.get("PROGRAMFILES", "C:/Program Files")) / "Google/Chrome/Application/chrome.exe",
        Path(os.environ.get("PROGRAMFILES(X86)", "C:/Program Files (x86)")) / "Google/Chrome/Application/chrome.exe",
        Path(os.environ.get("LOCALAPPDATA", "")) / "Google/Chrome/Application/chrome.exe",
    ]
    executable = next((p for p in candidates if p.is_file()), None)
    if executable:
        return str(executable)
    found = shutil.which("chrome.exe") or shutil.which("chrome")
    if found:
        return found
    raise RuntimeError("Google Chrome bilgisayarda kurulu görünmüyor.")


def _search_in_chrome(message: str):
    """Parse natural Turkish browser-search requests without typing into an unknown field."""
    import re
    raw = message.strip()
    normalized = _norm(raw)
    # Accept: Chrome'u aç ve X ara / Chrome'da X ara / YouTube'da X ara.
    if not any(term in normalized for term in ("chrome", "youtube")) or "ara" not in normalized:
        return None
    query = raw
    query = re.sub(r"^.*?\b(?:chrome|google chrome|youtube)\b", "", query, flags=re.IGNORECASE).strip()
    query = re.sub(r"^[’'\s]*(?:(?:u|yu|yi|ya|da|de|ta|te)\b)?[’'\s]*", "", query, flags=re.IGNORECASE)
    query = re.sub(r"^(?:yu|yi|ya)?\s*a[cç]\s+(?:ve\s+)?", "", query, flags=re.IGNORECASE)
    query = re.sub(r"^ve\s+", "", query, flags=re.IGNORECASE)
    query = re.sub(r"\s+(?:diye\s+)?ara\s*[.!?]*$", "", query, flags=re.IGNORECASE).strip(" \t'’")
    if not query:
        return "Ne aramamı istediğini belirtir misin?"
    from urllib.parse import quote_plus
    youtube_site_requested = bool(re.search(r"\byoutube[’']?(?:da|de|ta|te)\b", raw, re.IGNORECASE))
    if youtube_site_requested:
        url = "https://www.youtube.com/results?search_query=" + quote_plus(query)
        target = "YouTube"
    else:
        url = "https://www.google.com/search?q=" + quote_plus(query)
        target = "Google"
    executable = _chrome_executable()
    subprocess.Popen([executable, url], shell=False)
    return "Chrome'da " + target + " aramasını açtım: " + query


def _focus_process_window(pid: int) -> bool:
    if platform.system() != "Windows":
        return False
    user32 = ctypes.windll.user32
    found = {"hwnd": 0}
    enum_type = ctypes.WINFUNCTYPE(ctypes.c_bool, ctypes.c_void_p, ctypes.c_void_p)

    def callback(hwnd, _):
        process_id = ctypes.c_ulong()
        user32.GetWindowThreadProcessId(hwnd, ctypes.byref(process_id))
        if process_id.value == pid and user32.IsWindowVisible(hwnd):
            found["hwnd"] = hwnd
            return False
        return True

    user32.EnumWindows(enum_type(callback), 0)
    hwnd = found["hwnd"]
    if not hwnd:
        return False
    user32.ShowWindow(hwnd, 5)
    user32.SetForegroundWindow(hwnd)
    return user32.GetForegroundWindow() == hwnd


def _open_notepad_and_type(message: str):
    import re
    match = re.search(
        r"not\s+defter\w*\s+a[cç]\s+(?:ve\s+)?(.+?)\s+yaz\s*[.!?]*$",
        message, re.IGNORECASE
    )
    if not match:
        return None
    payload = match.group(1).strip()
    if not payload:
        return "Not Defteri'ne yazmamı istediğin metni belirt."
    if platform.system() != "Windows":
        raise RuntimeError("Not Defteri işlemi yalnızca Windows'ta destekleniyor.")
    import time
    process = subprocess.Popen(["notepad.exe"], shell=False)
    time.sleep(0.9)
    if not _focus_process_window(process.pid):
        raise RuntimeError("Not Defteri açıldı ancak penceresini öne getiremedim; metni yanlış yere yazmamak için durdum.")
    try:
        import pyperclip
        import pyautogui
        pyperclip.copy(payload)
        pyautogui.hotkey("ctrl", "v")
    except Exception as exc:
        raise RuntimeError("Not Defteri açıldı ancak metni yapıştıramadım: " + str(exc))
    return "Not Defteri'ni açtım ve metni yapıştırdım: " + payload


def try_handle_local_command(message: str):
    """Açma komutlarını LLM'ye göndermeden, hızlı ve deterministik çalıştır."""
    text = _norm(message)
    # Multi-step requests must be handled before the generic app opener returns.
    if "masaustu" in text and any(word in text for word in ("klasor", "dosya")) and any(word in text for word in ("olustur", "kur", "ac")):
        try:
            return _create_desktop_folder()
        except Exception as exc:
            return "Masaüstünde klasör oluşturamadım: " + str(exc)
    if "not defter" in text and "ac" in text and "yaz" in text:
        try:
            return _open_notepad_and_type(message)
        except Exception as exc:
            return "Not Defteri işlemi tamamlanamadı: " + str(exc)
    if ("chrome" in text or "youtube" in text) and "ara" in text:
        try:
            result = _search_in_chrome(message)
            if result is not None:
                return result
        except Exception as exc:
            return "Chrome araması başlatılamadı: " + str(exc)
    if _is_recycle_bin_mentioned(text) and any(x in text for x in ("ac", "goster", "goruntule")):
        if platform.system() != "Windows":
            return "Geri Dönüşüm Kutusu yalnızca Windows'ta açılabilir."
        try:
            subprocess.Popen(["explorer.exe", "shell:RecycleBinFolder"], shell=False)
            return "Geri Dönüşüm Kutusu Windows Gezgini'nde açıldı."
        except Exception as exc:
            return "Geri Dönüşüm Kutusu açılamadı: " + str(exc)
    action_words = ("ac", "baslat", "calistir", "open", "launch")
    if not any(word in text.split() for word in action_words):
        return None

    # Önce bilinen web siteleri.
    for alias, url in SITE_ALIASES.items():
        if alias in text:
            try:
                return open_website(url)
            except Exception as exc:
                return "Site açılamadı: " + str(exc)

    # İzinli uygulama isimleri; en uzun eşleşme önce.
    for alias in sorted(APP_ALIASES, key=len, reverse=True):
        if alias in text:
            try:
                return open_allowed_app(alias)
            except Exception as exc:
                return "Uygulama açılamadı: " + str(exc)

    # Kullanıcı doğrudan URL yazdıysa aç.
    for token in text.split():
        if token.startswith(("https://", "http://")):
            try:
                return open_website(token)
            except Exception as exc:
                return "Site açılamadı: " + str(exc)
    return None
