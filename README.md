```markdown

\# Telegram PDF Tarjima Boti (Flask uptime endpoint bilan)



Bu loyiha Telegram orqali PDF fayllarni (10 MB gacha) qabul qilib, ichidagi matnni chiqaradi (skanerlangan sahifalar uchun OCR), tanlangan tilga (Oʻzbekcha) tarjima qiladi va tarjima qilingan matnni PDF va matn (.txt) fayli sifatida foydalanuvchiga yuboradi. Bundan tashqari, UptimeRobot yoki boshqa monitoring xizmatlari uchun Flask asosida "health" endpoint yaratilgan — shu orqali botning ishlashi tekshiriladi.



Asosiy imkoniyatlar:

\- PDF yuklash va saqlash (10 MB gacha).

\- PDF dan matnni chiqarish (PyMuPDF) yoki agar skanerlangan bo'lsa OCR (pytesseract).

\- Tarjima: OpenAI (ChatGPT) yoki googletrans orqali.

\- Tarjima qilingan matnni PDFga yozish (fpdf2) va .txt fayl yaratish.

\- Telegram tugmalar orqali til tanlash: ingliz (en), rus (ru), turk (tr), nemis (de) -> oʻzbek (uz).

\- Flask bilan /health va /uptime endpointlar — UptimeRobot bilan ishlash uchun.

\- Kod modulga bo'lingan, konfiguratsiya `.env` orqali.



Fayllar:

\- bot.py — asosiy bot va Flask serverni paralel ishga tushirish.

\- flask\_app.py — Flask ilovasi (health endpoint).

\- modules/pdf\_handler.py — PDFdan matn olish va PDF yaratish funksiyalari.

\- modules/translator.py — tarjimon (OpenAI yoki Google) interfeysi.

\- modules/files.py — vaqtinchalik fayllarni saqlash va tozalash util-lari.

\- requirements.txt — zarur Python kutubxonalar.

\- .env.example — kerakli o'zgaruvchilar namunasi.



Tizim talablar:

\- Python 3.8+

\- Tesseract OCR o'rnatilgan:

&nbsp; - Linux (Debian/Ubuntu): sudo apt install tesseract-ocr tesseract-ocr-rus tesseract-ocr-deu tesseract-ocr-tur

&nbsp; - Windows: Tesseract installer qoʻshing va PATH ga yoʻlini qoʻshing.

\- DejaVuSans.ttf (yoki boshqa Unicode TTF) `fonts/DejaVuSans.ttf` papkaga joylashtiring — PDF yaratishda Unicode belgilar uchun kerak.



Ishga tushirish:

1\. Virtual muhit yarating va faollashtiring.

2\. Kutubxonalarni o'rnating:

&nbsp;  pip install -r requirements.txt

3\. fonts papkasiga DejaVuSans.ttf yuklab qo'ying.

4\. `.env` faylini `.env.example` ko'rinishida to'ldiring.

5\. Botni ishga tushuring:

&nbsp;  python bot.py



UptimeRobot sozlash:

\- Monitor turi: HTTP(s)

\- URL: https://YOUR\_SERVER:PORT/health yoki /uptime

\- Metod: GET

\- UptimeRobot endpoint 200 javobini kutadi. Flask ilovamiz 200 qaytaradi.



Qisqacha jarayon (har bir qadam):

1\. PDFni yuklash va saqlash:

&nbsp;  - Foydalanuvchi Telegram orqali PDF yuboradi.

&nbsp;  - Bot fayl hajmini tekshiradi (MAX\_FILE\_SIZE — .env orqali).

&nbsp;  - Fayl `tmp/` papkaga vaqtinchalik saqlanadi.



2\. Matnni olish (oddiy PDF va OCR):

&nbsp;  - Avvalo PyMuPDF (fitz) orqali sahifalardan text olinadi.

&nbsp;  - Agar olinadigan matn juda kam yoki bo'sh bo'lsa, sahifalar rasmga aylantirilib pytesseract yordamida OCR qilinadi.

&nbsp;  - OCR uchun tesseract tillari o'rnatilishi kerak (eng, rus, tur, deu).



3\. Tarjima qilish:

&nbsp;  - Translator moduliga matn va manba/maqsad tillari yuboriladi.

&nbsp;  - `TRANSLATOR\_PROVIDER` orqali OpenAI yoki googletrans tanlanadi.

&nbsp;  - Katta matnlar kichik bo'laklarga bo'linadi va ketma-ket tarjima qilinadi.



4\. Tarjima qilingan matnni PDFga yozish:

&nbsp;  - Tarjima qilingan matn `.txt` faylga yoziladi.

&nbsp;  - fpdf2 (FPDF) yordamida Unicode font (DejaVuSans) qo'shib, matn PDF ga aylantiriladi.



5\. Foydalanuvchiga yuborish:

&nbsp;  - Tayyorlangan `translated.pdf` va `translated.txt` fayllari Telegram orqali foydalanuvchiga yuboriladi.

&nbsp;  - Vaqtinchalik fayllar tozalanadi.



Eslatma:

\- Bu loyiha ishlab chiqarish (production) uchun sodda misol — deployda Gunicorn/uvicorn va webhook/worker arxitekturasi ko'proq tavsiya etiladi.

\- Flask server shu skript bilan birga oddiy monitoring uchun yetarli — namunaviy va qulay.

```

