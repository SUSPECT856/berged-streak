# Berger AI

Türkçe konuşan kişisel yapay zekâ asistanı için başlangıç projesi.

## Şu anki özellikler
- OpenAI Responses API ile sohbet
- Aynı oturumda konuşma bağlamını koruma
- Windows'ta sınırlı uygulama açma yardımcıları (Not Defteri ve Hesap Makinesi)
- Güvenli başlangıç: API anahtarı GitHub'a eklenmez; `.env` dosyası .gitignore içindedir.

## Kurulum (Windows)
1. Python 3.10 veya üzerini kur.
2. Depoyu bilgisayarına indir veya klonla.
3. Proje klasöründe terminal aç ve sanal ortam oluştur:
   ```powershell
   py -m venv .venv
   .\.venv\Scripts\Activate.ps1
   pip install -r requirements.txt
   ```
4. `.env.example` dosyasını `.env` olarak kopyala.
5. `.env` dosyasına kendi OpenAI API anahtarını yaz:
   ```env
   OPENAI_API_KEY=...
   OPENAI_MODEL=gpt-4.1-mini
   ```
6. Başlat:
   ```powershell
   python main.py
   ```

## Güvenlik
- API anahtarını, parolaları veya erişim belirteçlerini GitHub'a yükleme.
- Bilgisayar kontrolü özellikleri yalnızca açıkça izin verilen eylemlerle genişletilmelidir.
- Instagram/TikTok paylaşımı gibi dış dünyada etkisi olan eylemler, her seferinde kullanıcı onayı olmadan yapılmamalıdır.

## Yol haritası
1. Sohbet çekirdeği ve oturum yönetimi
2. Kullanıcı onaylı, kısıtlı Windows araçları
3. Dosya ve medya üretim iş akışları
4. Video düzenleme otomasyonu
5. Sosyal medya entegrasyonları (yayın öncesi zorunlu onay)

Bu depo projenin ilk çalışan iskeletidir; API anahtarı ve Python kurulumu kullanıcı bilgisayarında yapılandırılmalıdır.
