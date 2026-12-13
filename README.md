# NLP Studio

Streamlit tabanlı Türkçe ve İngilizce metin analizi uygulaması.

## Özellikler

- Tekli metin duygu analizi
- Anahtar kelime çıkarma
- E-posta, URL ve sayısal ifade algılama
- Kelime, cümle ve karakter istatistikleri
- CSV ile toplu analiz
- Oturum içi analiz geçmişi
- JSON ve CSV çıktısı

## Kurulum

```powershell
cd "C:\Users\Lenovo\Desktop\Proje 3- nlp ai project- 126"
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
streamlit run app.py
```

## Test

```powershell
python -m unittest -v test_nlp_core.py
```
