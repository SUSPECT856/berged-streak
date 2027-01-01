"""Windows 8.1 uyumlu gerçek fare/klavye kontrolü ve ekran yakalama araçları."""
from __future__ import annotations

import io
import re
import platform
import unicodedata
import time
import webbrowser
from urllib.parse import quote_plus, urlparse

try:
    import pyautogui
    pyautogui.FAILSAFE = True
    pyautogui.PAUSE = 0.08
except Exception:
    pyautogui = None


def _norm(value: str) -> str:
    value = unicodedata.normalize("NFKD", value.lower())
    value = "".join(ch for ch in value if not unicodedata.combining(ch))
    value = value.replace("ı", "i")
    return " ".join("".join(ch if ch.isalnum() or ch in ".,:+-_" else " " for ch in value).split())


def available() -> bool:
    return pyautogui is not None and platform.system() == "Windows"


def capture_screen():
    """Capture the desktop on Windows 8.1 using GDI first, then PyAutoGUI fallback.

    This deliberately avoids the Windows 10-only Windows.Graphics.Capture API.
    Called only after an explicit user request.
    """
    if platform.system() != "Windows":
        raise RuntimeError("Ekran yakalama şu anda Windows içindir.")
    try:
        from win_compat import capture_gdi_png
        return capture_gdi_png()
    except Exception as gdi_error:
        if pyautogui is None:
            raise RuntimeError("Windows GDI ekran yakalama başarısız: " + str(gdi_error))
        try:
            image = pyautogui.screenshot()
            output = io.BytesIO()
            image.save(output, format="PNG")
            return output.getvalue()
        except Exception as fallback_error:
            raise RuntimeError("Ekran yakalanamadı (GDI: %s; yedek: %s)" % (gdi_error, fallback_error))


def screen_size():
    if not available():
        raise RuntimeError("Fare/klavye kontrolü bu sistemde kullanılamıyor.")
    return pyautogui.size()


def click_at(x: int, y: int):
    if not available():
        raise RuntimeError("Fare kontrolü bu sistemde kullanılamıyor.")
    width, height = pyautogui.size()
    if not (0 <= int(x) < width and 0 <= int(y) < height):
        raise ValueError("Hedef koordinat ekranın dışında.")
    pyautogui.click(int(x), int(y))
    return "Ekranda seçtiğin noktaya tıkladım."



def is_desktop_task(message: str) -> bool:
    text = _norm(message)
    markers = (
        "testi coz", "test coz", "soruyu coz", "sorulari coz",
        "soruyu cevapla", "sorulari cevapla", "formu doldur",
        "sayfada", "ekrandaki", "ekranda", "butona tikla",
        "secenegi sec", "sec ve", "siteye gir", "web sitesinde",
        "bilgisayarda yap", "bu islemi yap", "ilk video", "ilk site", "ilk sonuca",
        "ilk sonucu", "ilkine tikla", "birinciye tikla", "videoyu ac", "siteyi ac",
        "kapat", "sekme", "sayfayi yenile", "yenile", "geri don",
        "uzerine gel", "ustune gel", "fareyi gotur", "imleci gotur",
        "klasorun ustune", "klasorun uzerine", "simgenin ustune", "dosyanin ustune"
    )
    return any(marker in text for marker in markers)


def execute_visual_action(action: dict) -> str:
    """Execute one bounded action selected from a user-authorized screenshot task."""
    if not available():
        raise RuntimeError("Fare/klavye kontrolü için Windows ve PyAutoGUI gerekiyor.")
    kind = str(action.get("type", "")).lower()
    width, height = pyautogui.size()
    if kind == "click":
        x, y = int(action["x"]), int(action["y"])
        if not (0 <= x < width and 0 <= y < height):
            raise ValueError("Model ekran dışı koordinat verdi; tıklama iptal edildi.")
        pyautogui.click(x, y)
        return "Tıklama komutu gönderildi (%d,%d)." % (x, y)
    if kind == "double_click":
        x, y = int(action["x"]), int(action["y"])
        if not (0 <= x < width and 0 <= y < height):
            raise ValueError("Model ekran dışı koordinat verdi; çift tıklama iptal edildi.")
        pyautogui.doubleClick(x, y, interval=0.12)
        return "Çift tıklama komutu gönderildi (%d,%d)." % (x, y)
    if kind == "right_click":
        x, y = int(action["x"]), int(action["y"])
        if not (0 <= x < width and 0 <= y < height):
            raise ValueError("Model ekran dışı koordinat verdi; sağ tıklama iptal edildi.")
        pyautogui.rightClick(x, y)
        return "Sağ tıklama komutu gönderildi (%d,%d)." % (x, y)
    if kind == "move":
        x, y = int(action["x"]), int(action["y"])
        if not (0 <= x < width and 0 <= y < height):
            raise ValueError("Model ekran dışı koordinat verdi; fare hareketi iptal edildi.")
        pyautogui.moveTo(x, y, duration=0.12)
        actual = pyautogui.position()
        if abs(actual.x - x) > 2 or abs(actual.y - y) > 2:
            raise RuntimeError("Fare hedef konuma ulaşmadı.")
        return "Fare hedefe taşındı ve konum doğrulandı: %d,%d." % (actual.x, actual.y)
    if kind == "type":
        value = str(action.get("text", ""))[:1200]
        if not value:
            raise ValueError("Yazılacak metin boş.")
        try:
            import pyperclip
            pyperclip.copy(value)
            pyautogui.hotkey("ctrl", "v")
        except Exception:
            pyautogui.write(value, interval=0.01)
        return "Metin klavyeyle yazıldı."
    if kind == "press":
        key = str(action.get("key", "")).lower()
        allowed = {"enter","tab","esc","escape","backspace","delete","space","up","down","left","right","home","end","pageup","pagedown","volumeup","volumedown"}
        if key not in allowed:
            raise ValueError("Bu tuş güvenlik nedeniyle izinli değil: " + key)
        pyautogui.press(key)
        return "Tuş gönderildi: " + key
    if kind == "hotkey":
        keys = action.get("keys", [])
        allowed = {"ctrl","alt","shift","tab","enter","a","c","v","x","z","s","w","t","f","4","left"}
        if not isinstance(keys, list) or not 1 < len(keys) <= 3 or any(str(k).lower() not in allowed for k in keys):
            raise ValueError("Kısayol izin verilen tuşlardan oluşmuyor.")
        pyautogui.hotkey(*[str(k).lower() for k in keys])
        return "Klavye kısayolu gönderildi."
    if kind == "scroll":
        amount = max(-8, min(8, int(action.get("amount", 0))))
        pyautogui.scroll(amount)
        return "Kaydırma komutu gönderildi."
    if kind == "close_window":
        pyautogui.hotkey("alt", "f4")
        return "Etkin pencereye kapatma kısayolu gönderildi."
    if kind == "browser_back":
        pyautogui.hotkey("alt", "left")
        return "Tarayıcıda geri gitme komutu gönderildi."
    raise ValueError("Bilinmeyen görsel işlem türü: " + kind)


def execute_intent_action(action: dict) -> str:
    """Execute one normalized desktop action and report only what the OS call confirms."""
    if not isinstance(action, dict):
        raise ValueError("Eylem planı geçersiz.")
    kind = str(action.get("type", "")).lower()
    if kind in ("open_url", "search_web"):
        if kind == "search_web":
            query = str(action.get("query", "")).strip()
            if not query:
                raise ValueError("Arama metni boş.")
            url = "https://www.google.com/search?q=" + quote_plus(query)
        else:
            url = str(action.get("url", "")).strip()
            parsed = urlparse(url)
            if parsed.scheme not in ("http", "https") or not parsed.netloc:
                raise ValueError("Güvenli bir web adresi değil.")
        if not webbrowser.open(url, new=2):
            raise RuntimeError("Varsayılan tarayıcı adresi açmayı kabul etmedi.")
        time.sleep(0.8)
        return "Tarayıcıya açma isteği gönderildi: " + url
    if not available():
        raise RuntimeError("Fare/klavye kontrolü için Windows ve PyAutoGUI gerekiyor.")
    width, height = pyautogui.size()
    if kind == "move":
        if "dx" in action or "dy" in action:
            old_x, old_y = pyautogui.position()
            x = max(0, min(width - 1, old_x + int(action.get("dx", 0))))
            y = max(0, min(height - 1, old_y + int(action.get("dy", 0))))
        else:
            x, y = int(action["x"]), int(action["y"])
        if not (0 <= x < width and 0 <= y < height):
            raise ValueError("Fare hedefi ekranın dışında.")
        pyautogui.moveTo(x, y, duration=0.2)
        actual = pyautogui.position()
        if abs(actual.x - x) > 2 or abs(actual.y - y) > 2:
            raise RuntimeError("Fare hedef konuma ulaşmadı; gerçek konum farklı.")
        return "Fare hareketi doğrulandı: %d, %d." % (actual.x, actual.y)
    if kind == "click":
        x, y = int(action["x"]), int(action["y"])
        if not (0 <= x < width and 0 <= y < height):
            raise ValueError("Tıklama hedefi ekranın dışında.")
        pyautogui.click(x, y, clicks=1)
        return "İşletim sistemine %d, %d noktasında tıklama gönderildi." % (x, y)
    if kind == "type":
        value = str(action.get("text", ""))[:1500]
        if not value:
            raise ValueError("Yazılacak metin boş.")
        import pyperclip
        pyperclip.copy(value)
        pyautogui.hotkey("ctrl", "v")
        return "Metin yapıştırma komutu gönderildi."
    if kind == "press":
        key = str(action.get("key", "")).lower()
        allowed = {"enter","tab","esc","backspace","delete","space","up","down","left","right","home","end","pageup","pagedown","volumeup","volumedown","volumemute"}
        if key not in allowed:
            raise ValueError("İzin verilmeyen tuş: " + key)
        pyautogui.press(key)
        return "Tuş komutu gönderildi: " + key
    if kind == "volume":
        direction = str(action.get("direction", "")).lower()
        if direction not in ("up", "down", "mute"):
            raise ValueError("Ses yönü anlaşılamadı.")
        key = {"up": "volumeup", "down": "volumedown", "mute": "volumemute"}[direction]
        presses = 1 if direction == "mute" else max(1, min(15, int(action.get("steps", 5))))
        pyautogui.press(key, presses=presses, interval=0.06)
        return "Windows'a ses %s komutu gönderildi; ses düzeyini doğrudan okuyup doğrulayamıyorum." % ({"up":"yükseltme","down":"alçaltma","mute":"sessize alma"}[direction])
    if kind == "scroll":
        amount = max(-10, min(10, int(action.get("amount", 0))))
        pyautogui.scroll(amount)
        return "Kaydırma komutu gönderildi."
    if kind == "open_app":
        name = str(action.get("name", "")).strip()
        if not name or len(name) > 80:
            raise ValueError("Uygulama adı geçersiz.")
        pyautogui.press("win")
        time.sleep(0.25)
        pyautogui.write(name, interval=0.04)
        pyautogui.press("enter")
        time.sleep(0.6)
        return "Windows Başlat aramasına uygulama adı yazıldı ve Enter gönderildi: " + name
    raise ValueError("Desteklenmeyen bilgisayar işlemi: " + kind)


def is_natural_desktop_request(message: str) -> bool:
    text = _norm(message)
    cues = (
        "ses", "fare", "mouse", "imle", "klavye", "yaz", "google",
        "youtube", "internet", "tarayici", "site", "ara ", "arama",
        "tikla", "tıkla", "ac ", "aç ", "uygulama", "kaydir",
        "hareket ettir", "gotur", "tas i", "baslat", "ekran"
    )
    return any(cue in text for cue in cues)

def is_control_command(message: str) -> bool:
    text = _norm(message)
    if any(word in text.split() for word in ("ac", "baslat", "calistir", "open", "launch")):
        return True
    if "ekrandaki" in text and "tikla" in text:
        return True
    return bool(
        re.search(r"\d{1,4}\s*[, ]\s*\d{1,4}.*tikla", text)
        or re.search(r"(?:fareyi|mouse|imleci).*\d{1,4}.*(?:gotur|tasi)", text)
        or any(term in text for term in (
            "sunu yaz", "klavyeden yaz", "metni yaz", "yaz:",
            "enter", "tab", "escape", "esc", "alt tab", "alt+tab",
            "ctrl+", "ctrl ", "kopyala", "yapistir", "tumunu sec",
            "geri al", "kaydet", "asagi kaydir", "yukari kaydir",
            "bosluk", "tikla", "sag tikla", "sol tikla", "cift tikla",
            "geri donusum kutusu", "cop kutusu", "ses", "fare", "mouse", "imle", "google", "youtube", "arama", "hareket ettir", "yaz", "sesini yuk", "sesi yuk", "sesini kis",
            "kapat", "ilk video", "ilk site", "ilk sonuca", "ilk sonucu", "videoyu ac", "siteyi ac", "geri don",
            "sesi kis", "sesi kapat", "sessize al", "testi coz",
            "soruyu coz", "sorulari coz", "sayfada", "ekranda"
        ))
    )


def execute_command(message: str):
    """Recognize a small, explicit set of mouse and keyboard instructions."""
    if not available():
        return None
    text = _norm(message)


    # Contextual window/browser controls act on the currently active window.
    if text in ("kapat", "bu pencereyi kapat", "aktif pencereyi kapat", "uygulamayi kapat", "pencereyi kapat"):
        pyautogui.hotkey("alt", "f4")
        return "Etkin pencereye kapatma komutu gönderildi."
    if text in ("sekmeden cik", "bu sekmeyi kapat", "sekme kapat"):
        pyautogui.hotkey("ctrl", "w")
        return "Etkin sekmeye kapatma komutu gönderildi."
    if text in ("geri", "geri don", "onceki sayfa", "onceki sayfaya don"):
        pyautogui.hotkey("alt", "left")
        return "Geri gitme komutu gönderildi."
    if text in ("sayfayi yenile", "yenile", "sayfayi tekrar yukle"):
        pyautogui.press("f5")
        return "Yenileme komutu gönderildi."

    # Windows multimedia keys: send the command to the operating system.
    if any(term in text for term in ("sesini yukselt", "sesi yukselt", "sesi ac", "volume up")):
        pyautogui.press("volumeup", presses=5, interval=0.06)
        return "Windows'a ses yükseltme komutunu gönderdim."
    if any(term in text for term in ("sesini kis", "sesi kis", "volume down")):
        pyautogui.press("volumedown", presses=5, interval=0.06)
        return "Windows'a ses kısma komutunu gönderdim."
    if any(term in text for term in ("sesi kapat", "sessize al", "mute")):
        pyautogui.press("volumemute")
        return "Windows'a sessize alma komutunu gönderdim."

    # Type text only when the user explicitly says "yaz".
    match = re.search(r"(?:şunu yaz|klavyeden yaz|metni yaz|yaz)\s*[:：]?\s+(.+)$", message, re.IGNORECASE)
    if match:
        payload = match.group(1).strip()
        try:
            import pyperclip
            pyperclip.copy(payload)
            pyautogui.hotkey("ctrl", "v")
        except Exception:
            pyautogui.write(payload, interval=0.015)
        return "İstediğin metni klavyeden yazdım."

    # Coordinate click: "500 300 noktasına tıkla" / "500,300 tıkla".
    match = re.search(r"(\d{1,4})\s*[, ]\s*(\d{1,4})\s*(?:noktasina\s*)?(cift\s*)?tikla", text)
    if match:
        x, y = int(match.group(1)), int(match.group(2))
        width, height = pyautogui.size()
        if not (0 <= x < width and 0 <= y < height):
            return "Bu koordinat ekranın dışında."
        pyautogui.click(x, y, clicks=2 if match.group(3) else 1, interval=0.12)
        return "%d, %d noktasına tıkladım." % (x, y)

    # Move pointer.
    match = re.search(r"(?:fareyi|mouse(?:u)?|imleci)\s*(\d{1,4})\s*[, ]\s*(\d{1,4})\s*(?:konumuna|noktasina)?\s*(?:gotur|tas[iı])", text)
    if match:
        x, y = int(match.group(1)), int(match.group(2))
        width, height = pyautogui.size()
        if not (0 <= x < width and 0 <= y < height):
            return "Bu koordinat ekranın dışında."
        pyautogui.moveTo(x, y, duration=0.18)
        return "Fareyi %d, %d konumuna taşıdım." % (x, y)

    # Click at the current pointer position.
    if text in ("tikla", "sol tikla", "sol tusla"):
        pyautogui.click(button="left")
        return "Sol tıklama yaptım."
    if text in ("sag tikla", "sag tusla"):
        pyautogui.click(button="right")
        return "Sağ tıklama yaptım."
    if text in ("cift tikla", "cift tiklama"):
        pyautogui.click(clicks=2, interval=0.12)
        return "Çift tıklama yaptım."

    # Scroll.
    if any(term in text for term in ("asagi kaydir", "asagiya kaydir", "biraz asagi", "asagi in", "sayfayi asagi")):
        pyautogui.scroll(-5)
        return "Aşağı kaydırma komutu gönderildi."
    if any(term in text for term in ("yukari kaydir", "biraz yukari", "yukari cik", "sayfayi yukari")):
        pyautogui.scroll(5)
        return "Yukarı kaydırma komutu gönderildi."

    # Safe, common keys and combinations. No shell/system command shortcuts.
    key_phrases = {
        "enter": "enter", "enter tusu": "enter", "tab": "tab",
        "esc": "esc", "escape": "esc", "sil": "backspace",
        "geri sil": "backspace", "bosluk": "space", "space": "space",
        "yukari ok": "up", "asagi ok": "down", "sol ok": "left", "sag ok": "right",
        "ctrl c": "ctrl", "ctrl+c": "ctrl", "kopyala": "ctrl_c",
        "ctrl v": "ctrl_v", "ctrl+v": "ctrl_v", "yapistir": "ctrl_v",
        "ctrl a": "ctrl_a", "ctrl+a": "ctrl_a", "tumunu sec": "ctrl_a",
        "ctrl z": "ctrl_z", "ctrl+z": "ctrl_z", "geri al": "ctrl_z",
        "ctrl s": "ctrl_s", "ctrl+s": "ctrl_s", "kaydet": "ctrl_s",
        "alt tab": "alt_tab", "alt+tab": "alt_tab",
    }
    for phrase, action in sorted(key_phrases.items(), key=lambda item: len(item[0]), reverse=True):
        if text == phrase or text.endswith(" " + phrase) or text.startswith(phrase + " "):
            if action.startswith("ctrl_"):
                pyautogui.hotkey("ctrl", action[-1])
            elif action == "alt_tab":
                pyautogui.hotkey("alt", "tab")
            elif action == "ctrl":
                pyautogui.hotkey("ctrl", "c")
            else:
                pyautogui.press(action)
            return "Klavyede %s tuşunu kullandım." % phrase

    return None
