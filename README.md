# Berger AI — Windows 8.1 masaüstü asistanı

Berger, Windows 8.1 ile uyumlu olacak şekilde Python/Tkinter tabanında hazırlanmış, Gemini destekli bir masaüstü asistanıdır.

## Özellikler
- Dynamic Island esintili açılır masaüstü kapsülü ve yenilenmiş sohbet arayüzü.
- Türkçe sohbet; kısa görevlerde hızlı model, daha zor görevlerde daha güçlü model seçimi ve yoğunlukta yedek model denemesi.
- Not Defteri, Hesap Makinesi, Paint, Dosya Gezgini, Görev Yöneticisi, Chrome, Edge ve izinli web sitelerini açma.
- Fareyi koordinata taşıma, sol/sağ/çift tıklama, kaydırma ve klavyede yaygın tuş/kısayolları kullanma.
- Ekran görüntüsünde kullanıcının tarif ettiği görünür düğme veya simgeyi bulup tıklama.
- Kullanıcının açık isteğiyle masaüstü ekran görüntüsü alma ve Gemini ile görsel analiz.
- Türkçe metin yazma desteği.

## Kurulum
1. ZIP dosyasını yeni bir klasöre çıkar.
2. `BERGER_KURULUM.bat` dosyasını çalıştır.
3. Açılan `.env` dosyasına Gemini API anahtarını ekle ve kaydet.
4. `BERGER_BASLAT.bat` dosyasını çalıştır.

API anahtarı EXE'ye gömülmez; yalnızca aynı klasördeki yerel `.env` dosyasında tutulur. Bu dosyayı kimseyle paylaşma.

## Kullanım örnekleri
- `Not Defteri'ni aç`
- `Google'ı aç`
- `500,300 noktasına tıkla`
- `Ekrandaki Ayarlar simgesine tıkla`
- `Fareyi 500 300 konumuna taşı`
- `Şunu yaz: Merhaba, nasılsın?`
- `Ctrl+C`, `Ctrl+V`, `Alt+Tab`, `Enter`
- Sohbete `Ekranımı incele` yaz veya **Ekranı incele** düğmesine bas.

## Ekran ve gizlilik
Berger ekranı arka planda sürekli izlemez. Ekran görüntüsü yalnızca kullanıcı ekran analizi istediğinde alınır ve yanıt oluşturmak için Gemini API'ye gönderilir. Bilgisayar kontrolü yalnızca açık komutlarla yapılır. PyAutoGUI'nin acil durdurma koruması açıktır; fareyi ekranın sol üst köşesine götürmek otomasyon eylemini durdurur.

Dosya silme, satın alma, mesaj gönderme veya sosyal medyada paylaşım gibi hassas işlemler otomatik yapılmaz.

## Teknik not
Windows 8.1 uyumluluğu için EXE, GitHub Actions üzerinde Python 3.10 ile derlenir. Kullanılan arayüz Tkinter'dır. Kaynak kodu geliştirme için `pip install -r requirements.txt` ve `python main.py` komutlarını kullanabilirsin.
