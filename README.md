# Berger AI

Türkçe konuşan kişisel yapay zekâ asistanı. İlk sürüm sohbet eder ve izin verilen masaüstü uygulamalarını / web sitelerini açar.

## İlk sürümde yapabildikleri
- Türkçe sohbet eder ve konuşma bağlamını korur.
- "Chrome'u aç", "Not Defteri'ni aç", "Hesap makinesini aç" gibi komutlarla uygulama açar.
- "YouTube'u aç", "Google'ı aç" gibi komutlarla web sitelerini varsayılan tarayıcıda açar.
- Yalnızca izin listesindeki masaüstü uygulamalarını başlatır; rastgele terminal komutu çalıştırmaz.

İzinli uygulamalar: Chrome, Edge, Not Defteri, Hesap Makinesi, Paint, Dosya Gezgini ve Görev Yöneticisi.

## Kurulum (Windows)
1. Python 3.10 veya üzerini kur.
2. Depoyu bilgisayarına indir veya klonla.
3. Proje klasöründe PowerShell aç:
   ```powershell
   py -m venv .venv
   .\.venv\Scripts\Activate.ps1
   pip install -r requirements.txt
   ```
4. `.env.example` dosyasını `.env` olarak kopyala.
5. `.env` dosyasına kendi OpenAI API anahtarını yaz:
   ```env
   OPENAI_API_KEY=buraya_kendi_anahtarin
   OPENAI_MODEL=gpt-4.1-mini
   ```
6. Başlat:
   ```powershell
   python main.py
   ```

## Güvenlik
- API anahtarını veya parolalarını GitHub'a yükleme. `.env` dosyası .gitignore içindedir.
- İlk sürüm dosya silmez/değiştirmez, mesaj göndermez ve sosyal medyada paylaşım yapmaz.
- Yalnızca uygulama/site açma araçları modele sunulmuştur.

## Sonraki aşamalar
Önce bu temel sürümü çalıştırıp test edeceğiz. Daha sonra kullanıcı onaylı dosya işlemleri, video düzenleme ve içerik üretme özelliklerini ekleyeceğiz.
