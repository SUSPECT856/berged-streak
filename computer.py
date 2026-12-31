"""Berger AI için güvenli, sınırlı Windows açma işlemleri."""
from __future__ import annotations

import os
import platform
import shutil
import subprocess
from pathlib import Path
from urllib.parse import urlparse


def open_website(url: str) -> str:
    """Geçerli web adresini varsayılan tarayıcıda açar."""
    parsed = urlparse(url)
    if parsed.scheme not in {"http", "https"} or not parsed.netloc:
        raise ValueError("Yalnızca geçerli http/https adresleri açılabilir.")
    if platform.system() == "Windows":
        os.startfile(url)  # type: ignore[attr-defined]
    else:
        import webbrowser
        webbrowser.open(url)
    return f"Tarayıcıda açıldı: {url}"


def open_allowed_app(app_name: str) -> str:
    """Yalnızca aşağıdaki sabit uygulama listesinden program açar."""
    if platform.system() != "Windows":
        raise RuntimeError("Uygulama açma şu anda yalnızca Windows içindir.")

    key = app_name.strip().lower()
    aliases = {
        "not defteri": "notepad",
        "notepad": "notepad",
        "hesap makinesi": "calc",
        "calculator": "calc",
        "calc": "calc",
        "paint": "mspaint",
        "boya": "mspaint",
        "dosya gezgini": "explorer",
        "dosya yöneticisi": "explorer",
        "explorer": "explorer",
        "görev yöneticisi": "taskmgr",
        "task manager": "taskmgr",
        "taskmgr": "taskmgr",
        "chrome": "chrome",
        "google chrome": "chrome",
        "edge": "msedge",
        "microsoft edge": "msedge",
    }
    program = aliases.get(key)
    if not program:
        raise ValueError(
            "Bu uygulama henüz izin listesinde değil. Şunları açabilirim: "
            "Chrome, Edge, Not Defteri, Hesap Makinesi, Paint, Dosya Gezgini ve Görev Yöneticisi."
        )

    if program in {"chrome", "msedge"}:
        candidates = []
        if program == "chrome":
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
            return f"{app_name} açıldı."
        found = shutil.which(program)
        if found:
            subprocess.Popen([found], shell=False)
            return f"{app_name} açıldı."
        raise RuntimeError(f"{app_name} bilgisayarda bulunamadı.")

    subprocess.Popen([program], shell=False)
    return f"{app_name} açıldı."
