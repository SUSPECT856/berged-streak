"""Berger: sohbet ve izinli açma komutları."""
from __future__ import annotations

import json
import os
from openai import OpenAI
from computer import open_allowed_app, open_website

SYSTEM_PROMPT = """Sen Berger adında Türkçe konuşan kişisel masaüstü asistanısın.
Kullanıcıyla doğal, samimi ve kısa konuş.
Kullanıcı bir uygulamayı açmanı isterse open_app aracını kullan.
Kullanıcı bir web sitesi açmanı isterse open_website aracını kullan.
Uygulama açmak için yalnızca şu uygulamaları seç: Chrome, Edge, Not Defteri,
Hesap Makinesi, Paint, Dosya Gezgini, Görev Yöneticisi.
Kullanıcı sadece site adını söylerse doğru ve bilinen resmi adresi kullan
(ör. YouTube https://www.youtube.com, Google https://www.google.com).
Bir uygulamanın listede olup olmadığından emin değilsen kullanıcıya sor.
Dosya silme/değiştirme, mesaj gönderme, satın alma veya sosyal medyada paylaşma
gibi eylemleri yapma. Bu ilk sürüm yalnızca sohbet eder ve uygulama/site açar.
Bir işlem başarısız olursa bunu dürüstçe söyle; yapmış gibi davranma.
"""

TOOLS = [
    {
        "type": "function",
        "name": "open_app",
        "description": "Windows bilgisayarında izin verilen bir masaüstü uygulamasını aç.",
        "parameters": {
            "type": "object",
            "properties": {
                "app_name": {
                    "type": "string",
                    "enum": ["Chrome", "Edge", "Not Defteri", "Hesap Makinesi", "Paint", "Dosya Gezgini", "Görev Yöneticisi"]
                }
            },
            "required": ["app_name"],
            "additionalProperties": False
        },
        "strict": True
    },
    {
        "type": "function",
        "name": "open_website",
        "description": "Kullanıcının istediği web sitesini varsayılan tarayıcıda aç.",
        "parameters": {
            "type": "object",
            "properties": {"url": {"type": "string"}},
            "required": ["url"],
            "additionalProperties": False
        },
        "strict": True
    }
]


class AIBrain:
    def __init__(self) -> None:
        api_key = os.getenv("OPENAI_API_KEY", "").strip()
        if not api_key or api_key == "buraya_api_anahtarini_yaz":
            raise RuntimeError("OPENAI_API_KEY ayarlanmamış. .env dosyasını doldur.")
        self.client = OpenAI(api_key=api_key)
        self.model = os.getenv("OPENAI_MODEL", "gpt-4.1-mini")
        self.previous_response_id: str | None = None

    def _run_tool(self, name: str, arguments: str) -> str:
        try:
            args = json.loads(arguments)
            if name == "open_app":
                return open_allowed_app(args["app_name"])
            if name == "open_website":
                return open_website(args["url"])
            return "Bilinmeyen araç isteği."
        except Exception as exc:
            return f"İşlem yapılamadı: {exc}"

    def reply(self, message: str) -> str:
        response = self.client.responses.create(
            model=self.model,
            instructions=SYSTEM_PROMPT,
            input=message,
            tools=TOOLS,
            previous_response_id=self.previous_response_id,
        )

        # Model araç çağırırsa çalıştır, sonucu modele geri ver.
        for _ in range(3):
            calls = [item for item in response.output if item.type == "function_call"]
            if not calls:
                break
            outputs = []
            for call in calls:
                result = self._run_tool(call.name, call.arguments)
                outputs.append({
                    "type": "function_call_output",
                    "call_id": call.call_id,
                    "output": result,
                })
            response = self.client.responses.create(
                model=self.model,
                instructions=SYSTEM_PROMPT,
                input=outputs,
                tools=TOOLS,
                previous_response_id=response.id,
            )

        self.previous_response_id = response.id
        return response.output_text.strip() or "Bu kez yanıt oluşturamadım. Tekrar dener misin?"
