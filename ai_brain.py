"""Gemini destekli Berger AI beyni."""
from __future__ import annotations

import os
from threading import Lock

from google import genai
from google.genai import types

from computer import open_allowed_app, open_website

SYSTEM_INSTRUCTION = """
Sen Berger adinda, Turkce konusan kisisel masaustu yapay zeka asistanisin.
Kullanici ile dogal, samimi, zeki ve anlasilir konus.
Masaustu uygulamasi acilmasi istenirse open_allowed_app aracini kullan.
Internet sitesi acilmasi istenirse open_website aracini kullan.
Izinli uygulamalar: Chrome, Edge, Not Defteri, Hesap Makinesi, Paint,
Dosya Gezgini ve Gorev Yoneticisi.
Google veya YouTube gibi bilinen site adlarinda resmi HTTPS adresini kullan.
Yalnizca kullanicinin acikca istedigi acma islemlerini yap.
Dosya silme/degistirme, mesaj gonderme, satin alma veya sosyal medyada
paylasim yapma. Basarisiz islemi basarili gibi gosterme.
""".strip()


class AIBrain:
    def __init__(self) -> None:
        api_key = os.getenv("GEMINI_API_KEY", "").strip().strip('"').strip("'")
        if not api_key or api_key == "BURAYA_API_ANAHTARINI_YAPISTIR":
            raise RuntimeError(
                "Gemini API anahtari bulunamadi. Berger AI klasorundeki .env dosyasini doldur."
            )

        self.model = os.getenv("GEMINI_MODEL", "gemini-3.8-flash").strip()
        self.client = genai.Client(api_key=api_key)
        self.chat = self.client.chats.create(
            model=self.model,
            config=types.GenerateContentConfig(
                system_instruction=SYSTEM_INSTRUCTION,
                tools=[open_allowed_app, open_website],
                temperature=0.45,
            ),
        )
        self._lock = Lock()

    def reply(self, message: str) -> str:
        if not message.strip():
            return "Bir mesaj yazarsan yardimci olabilirim."
        with self._lock:
            response = self.chat.send_message(message.strip())
        return (response.text or "Su anda yanit olusturamadim. Tekrar dener misin?").strip()
