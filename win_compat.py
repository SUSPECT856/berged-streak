"""Windows 8.1 compatible desktop primitives.

Uses classic Win32 GDI rather than Windows.Graphics.Capture (Windows 10+).
No background capture: callers must explicitly request a screenshot.
"""
from __future__ import annotations

import ctypes
from ctypes import wintypes
import io
import platform


class BITMAPINFOHEADER(ctypes.Structure):
    _fields_ = [
        ("biSize", wintypes.DWORD),
        ("biWidth", wintypes.LONG),
        ("biHeight", wintypes.LONG),
        ("biPlanes", wintypes.WORD),
        ("biBitCount", wintypes.WORD),
        ("biCompression", wintypes.DWORD),
        ("biSizeImage", wintypes.DWORD),
        ("biXPelsPerMeter", wintypes.LONG),
        ("biYPelsPerMeter", wintypes.LONG),
        ("biClrUsed", wintypes.DWORD),
        ("biClrImportant", wintypes.DWORD),
    ]


class RGBQUAD(ctypes.Structure):
    _fields_ = [
        ("rgbBlue", wintypes.BYTE),
        ("rgbGreen", wintypes.BYTE),
        ("rgbRed", wintypes.BYTE),
        ("rgbReserved", wintypes.BYTE),
    ]


class BITMAPINFO(ctypes.Structure):
    _fields_ = [("bmiHeader", BITMAPINFOHEADER), ("bmiColors", RGBQUAD * 1)]


def capture_gdi_png():
    """Return the primary desktop as PNG bytes using Win32 GDI."""
    if platform.system() != "Windows":
        raise OSError("GDI capture requires Windows.")

    user32 = ctypes.windll.user32
    gdi32 = ctypes.windll.gdi32
    width = int(user32.GetSystemMetrics(0))
    height = int(user32.GetSystemMetrics(1))
    if width <= 0 or height <= 0:
        raise OSError("Windows returned invalid screen dimensions.")

    screen_dc = user32.GetDC(None)
    if not screen_dc:
        raise OSError("GetDC failed.")
    memory_dc = None
    bitmap = None
    old_bitmap = None
    try:
        memory_dc = gdi32.CreateCompatibleDC(screen_dc)
        if not memory_dc:
            raise OSError("CreateCompatibleDC failed.")
        bitmap = gdi32.CreateCompatibleBitmap(screen_dc, width, height)
        if not bitmap:
            raise OSError("CreateCompatibleBitmap failed.")
        old_bitmap = gdi32.SelectObject(memory_dc, bitmap)
        if not old_bitmap:
            raise OSError("SelectObject failed.")

        # SRCCOPY | CAPTUREBLT; supports layered windows on classic Windows.
        if not gdi32.BitBlt(memory_dc, 0, 0, width, height, screen_dc, 0, 0, 0x00CC0020 | 0x40000000):
            raise OSError("BitBlt failed.")

        info = BITMAPINFO()
        info.bmiHeader.biSize = ctypes.sizeof(BITMAPINFOHEADER)
        info.bmiHeader.biWidth = width
        info.bmiHeader.biHeight = -height  # top-down DIB
        info.bmiHeader.biPlanes = 1
        info.bmiHeader.biBitCount = 32
        info.bmiHeader.biCompression = 0  # BI_RGB
        buffer_size = width * height * 4
        pixels = ctypes.create_string_buffer(buffer_size)
        rows = gdi32.GetDIBits(
            memory_dc, bitmap, 0, height, pixels,
            ctypes.byref(info), 0
        )
        if rows != height:
            raise OSError("GetDIBits returned %d of %d rows." % (rows, height))

        from PIL import Image
        image = Image.frombytes("RGB", (width, height), pixels.raw, "raw", "BGRX")
        output = io.BytesIO()
        image.save(output, format="PNG")
        return output.getvalue()
    finally:
        if old_bitmap and memory_dc:
            gdi32.SelectObject(memory_dc, old_bitmap)
        if bitmap:
            gdi32.DeleteObject(bitmap)
        if memory_dc:
            gdi32.DeleteDC(memory_dc)
        user32.ReleaseDC(None, screen_dc)


def foreground_window_title():
    """Read the active window title; returns an empty string when unavailable."""
    if platform.system() != "Windows":
        return ""
    user32 = ctypes.windll.user32
    hwnd = user32.GetForegroundWindow()
    if not hwnd:
        return ""
    length = int(user32.GetWindowTextLengthW(hwnd))
    if length <= 0:
        return ""
    buffer = ctypes.create_unicode_buffer(length + 1)
    user32.GetWindowTextW(hwnd, buffer, length + 1)
    return buffer.value
