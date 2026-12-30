"""İzin kontrollü Windows yardımcıları. Varsayılan olarak hiçbir işlem yapmaz."""
from __future__ import annotations

import platform
import subprocess
import webbrowser
from urllib.parse import urlparse


def open_website(url: str) -> str:
    """Yalnızca http/https adreslerini varsayılan tarayıcıda açar."""
    parsed = urlparse(url)
    if parsed.scheme not in {"http", "https"} or not parsed.netloc:
        raise ValueError("Yalnızca geçerli http/https adresleri açılabilir.")
    webbrowser.open(url)
    return f"Tarayıcıda açılması istendi: {url}"


def open_allowed_app(app_name: str) -> str:
    """Kısıtlı uygulama listesi; rastgele komut çalıştırmaz."""
    if platform.system() != "Windows":
        raise RuntimeError("Bu özellik şu anda yalnızca Windows içindir.")
    allowed = {"notepad": ["notepad.exe"], "hesap makinesi": ["calc.exe"], "calculator": ["calc.exe"]}
    key = app_name.strip().lower()
    if key not in allowed:
        raise ValueError("Bu uygulama izin listesinde değil. İzin verilenler: Not Defteri, Hesap Makinesi.")
    subprocess.Popen(allowed[key], shell=False)
    return f"{app_name} açıldı."
