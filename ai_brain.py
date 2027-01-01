"""Hızlı, göreve göre model seçen ve yoğunlukta yedek modele geçen Berger AI."""
from __future__ import annotations

import os
import re
import time
from threading import Lock

from google import genai
from google.genai import types

from computer import try_handle_local_command

SYSTEM_INSTRUCTION = """
Sen Berger'sin: Türkçe konuşan, hızlı, doğal ve pratik bir masaüstü asistanı.
Kısa ve doğrudan yanıt ver. Basit sorularda gereksiz açıklama ve uzun düşünme yapma.
Bilgisayarda bir işlem yapıldığını yalnızca uygulama gerçekten başlatıldıysa söyle.
Kullanıcının bilgisayarını yönetme isteklerinde izinli araçlar yerel olarak çalıştırılır.
Dosya silme/değiştirme, mesaj gönderme, satın alma veya sosyal medyada paylaşım yapma.
Bilmediğin konuda uydurma; emin değilsen kısa bir soru sor.
""".strip()


class AIBrain:
    def __init__(self) -> None:
        api_key = os.getenv("GEMINI_API_KEY", "").strip().strip('"').strip("'")
        if not api_key or api_key == "BURAYA_API_ANAHTARINI_YAPISTIR":
            raise RuntimeError("Gemini API anahtarı bulunamadı. Berger AI klasöründeki .env dosyasını doldur.")
        self.client = genai.Client(api_key=api_key)
        self.default_model = os.getenv("GEMINI_MODEL", "gemini-3.8-flash").strip()
        self.history = []
        self._lock = Lock()
        self.last_model = self.default_model

    @staticmethod
    def _is_complex(message: str) -> bool:
        text = message.lower()
        markers = ("ayrıntılı", "detaylı", "karşılaştır", "analiz", "plan hazırla",
                   "kod yaz", "hata ayıkla", "proje tasarla", "adım adım")
        return len(message) > 450 or any(word in text for word in markers)

    @staticmethod
    def _is_simple(message: str) -> bool:
        return len(message) < 100 and len(message.split()) < 16

    def _models_for(self, message: str):
        if self._is_complex(message):
            preferred = ["gemini-4-hydrogen", "gemini-3.8-flash", "gemini-3.5-flash-lite"]
        elif self._is_simple(message):
            preferred = ["gemini-3.5-flash-lite", "gemini-3.8-flash"]
        else:
            preferred = ["gemini-3.8-flash", "gemini-3.5-flash-lite"]
        # Kullanıcının .env içindeki özel tercihini ilk sıraya al.
        if self.default_model and self.default_model not in preferred:
            preferred.insert(0, self.default_model)
        return preferred

    @staticmethod
    def _retryable(exc: Exception) -> bool:
        text = str(exc).lower()
        markers = ("429", "503", "504", "resource_exhausted", "overloaded",
                   "unavailable", "rate limit", "quota", "temporarily", "not found",
                   "unsupported", "model")
        return any(marker in text for marker in markers)

    def reply(self, message: str) -> str:
        message = message.strip()
        if not message:
            return "Buradayım. Ne yapmamı istersin?"

        # Açma komutları model beklemeden yerel Windows API/komutuyla çalışır.
        local_result = try_handle_local_command(message)
        if local_result is not None:
            return local_result

        with self._lock:
            transcript = []
            for role, text in self.history[-8:]:
                transcript.append(("Kullanıcı: " if role == "user" else "Berger: ") + text)
            transcript.append("Kullanıcı: " + message)
            prompt = "\n".join(transcript) + "\nBerger:"
            errors = []
            for model in self._models_for(message):
                try:
                    response = self.client.models.generate_content(
                        model=model,
                        contents=prompt,
                        config=types.GenerateContentConfig(
                            system_instruction=SYSTEM_INSTRUCTION,
                            max_output_tokens=500,
                        ),
                    )
                    answer = (response.text or "").strip()
                    if not answer:
                        raise RuntimeError("Model boş yanıt döndürdü.")
                    self.last_model = model
                    self.history.extend([("user", message), ("model", answer)])
                    self.history = self.history[-12:]
                    return answer
                except Exception as exc:
                    errors.append(model + ": " + str(exc)[:180])
                    if not self._retryable(exc):
                        break
                    time.sleep(0.25)
            if errors:
                detail = errors[-1]
                if any(x in detail.lower() for x in ("429", "quota", "resource_exhausted", "rate limit")):
                    return "Gemini API kullanım sınırına ulaşıldı. Diğer hızlı modelleri de denedim ama proje kotası dolu görünüyor. Biraz sonra tekrar dene."
                return "Şu anda Gemini modellerine bağlanamadım. Son hata: " + detail
            return "Şu anda yanıt oluşturamadım. Tekrar dener misin?"
