"""Berger: ilk sürüm sohbet çekirdeği."""
from __future__ import annotations

import os
from openai import OpenAI

SYSTEM_PROMPT = """Sen Türkçe konuşan, yardımsever bir masaüstü yapay zekâ asistanısın.
Kullanıcıya açık, kısa ve adım adım yanıt ver. Bilmediğin şeyi uydurma.
Bu ilk sürümde yalnızca sohbet edersin; bilgisayarda işlem yaptığını iddia etme.
Dosya silme, paylaşım yapma, mesaj gönderme veya sosyal medyada yayınlama gibi
riskli eylemler için gelecekte de açık kullanıcı onayı gereklidir."""

class AIBrain:
    def __init__(self) -> None:
        api_key = os.getenv("OPENAI_API_KEY", "").strip()
        if not api_key or api_key == "buraya_api_anahtarini_yaz":
            raise RuntimeError("OPENAI_API_KEY ayarlanmamış. .env dosyasını doldur.")
        self.client = OpenAI(api_key=api_key)
        self.model = os.getenv("OPENAI_MODEL", "gpt-4.1-mini")
        self.previous_response_id: str | None = None

    def reply(self, message: str) -> str:
        kwargs = {
            "model": self.model,
            "instructions": SYSTEM_PROMPT,
            "input": message,
        }
        if self.previous_response_id:
            kwargs["previous_response_id"] = self.previous_response_id
        response = self.client.responses.create(**kwargs)
        self.previous_response_id = response.id
        return response.output_text.strip() or "Bu kez yanıt oluşturamadım. Tekrar dener misin?"
