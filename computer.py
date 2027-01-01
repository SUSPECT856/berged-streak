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


def try_handle_local_command(message: str):
    """Açma komutlarını LLM'ye göndermeden, hızlı ve deterministik çalıştır."""
    text = _norm(message)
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
