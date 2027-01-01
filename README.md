# Berger AI — Windows masaustu uygulamasi

Berger AI, Dynamic Island esintili acilir bir masaustu kapsulu ve sohbet paneli sunar. Gemini ile Turkce sohbet eder ve ilk surumde izin verilen uygulama/site acma islemlerini yapar.

## EXE olarak indirme
GitHub deposundaki **Actions** bolumunden "Build Berger AI for Windows" calismasinin tamamlanmasini bekleyin. Basarili calisma icindeki **BergerAI-Windows** artifact ZIP dosyasini indirin ve bir klasore cikarin.

## Ilk kullanim
1. Cikardiginiz klasorde `BERGER_KURULUM.bat` dosyasini calistirin.
2. Acilan `.env` dosyasina kendi Gemini API anahtarinizi yazip kaydedin.
3. `BERGER_BASLAT.bat` dosyasina cift tiklayin.

API anahtari EXE dosyasina gomulmez. `.env` dosyasinda yerel olarak saklanir; bu dosyayi kimseyle paylasmayin.

## Gelistirme
Python 3.13, `pip install -r requirements.txt` ve `python main.py` ile calistirilabilir.

## Ilk surum sinirlari
Chrome, Edge, Not Defteri, Hesap Makinesi, Paint, Dosya Gezgini ve Gorev Yoneticisi acilabilir. Rastgele terminal komutu calistirma, dosya silme, satin alma veya sosyal medyada paylasim yapma ozelligi yoktur.
