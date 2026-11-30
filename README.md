# Xodimlar davomati platformasi

Ishga tushirish: `run.bat` (yoki `.venv\Scripts\python app.py`).

- Admin panel: http://localhost:5000/admin  (boshlang'ich parol: admin123 — Sozlamalarda o'zgartiring)
- QR ekran (ishxonadagi monitorda oching): http://localhost:5000/display
- Telefonlar ulanishi uchun kompyuter va telefon bir Wi-Fi'da bo'lishi kerak; Sozlamalarda "Sayt manzili"ga
  konsolda chiqqan manzilni yozing (masalan http://192.168.1.149:5000).

## Telegram bot
1. @BotFather orqali bot yarating, tokenni Sozlamalar -> "Telegram bot tokeni"ga qo'ying.
2. Administrator botga `/admin PAROL` yozadi — kelolmaslik so'rovlari unga keladi.
3. Xodimlar sahifasidagi havola yoki kod orqali xodim botga ulanadi: `/start KOD`.
4. Xodim buyruqlari: /stat, /kelolmayman.

## Fayllar
app.py (veb), logic.py (jarima/oylik hisobi), bot.py (Telegram), templates_ui.py (sahifalar), data.db (baza, avtomatik yaratiladi)
