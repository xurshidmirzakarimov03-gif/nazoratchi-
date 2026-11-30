# Serverga joylash: GitHub → Supabase → Render → UptimeRobot

## 1-qadam. Supabase (baza)
1. https://supabase.com — ro'yxatdan o'ting, **New project** bosing.
2. Nom: `davomat`. **Database Password** — faqat harf va raqamlardan iborat uzun parol yozing (`@ # / :` belgilarisiz) va saqlab qo'ying.
3. Region: **Central EU (Frankfurt)**.
4. Loyiha tayyor bo'lgach, yuqoridagi **Connect** tugmasi → **Session pooler** manzilini nusxalang. Ko'rinishi:
   `postgresql://postgres.xxxxx:[YOUR-PASSWORD]@aws-...pooler.supabase.com:5432/postgres`
5. `[YOUR-PASSWORD]` o'rniga (qavslarsiz) parolingizni yozing. Bu — `DATABASE_URL`.

> "Direct connection" manzilini olmang: u Render'dan ulanmaydi.
> Jadvallarni qo'lda yaratish shart emas — dastur birinchi ishga tushganda o'zi yaratadi va ularni himoyalaydi (RLS).

## 2-qadam. GitHub (kodni yuklash)
**Tavsiya: GitHub Desktop** (u `.gitignore` ni hisobga oladi, maxfiy fayllar yuklanmaydi).
1. https://desktop.github.com dan o'rnating va akkauntingizga kiring.
2. **File → Add local repository** → `C:\platforma` → "create a repository" ni bosing → **Create repository**.
3. Chapdagi fayllar ro'yxatida `.env`, `data.db`, `.venv` **yo'qligini** tekshiring.
4. **Commit to main** → **Publish repository** → **Keep this code private** belgisi qolsin.

**Agar saytda qo'lda yuklasangiz** (Add file → Upload files), faqat shularni yuklang:
`app.py`, `bot.py`, `db.py`, `logic.py`, `i18n.py`, `templates_ui.py`, `requirements.txt`, `.python-version`, `.gitignore`, `.env.example`, `README.md`, `DEPLOY.md` va `static` papkasi.

**HECH QACHON yuklamang:** `.env` (tokenlar), `data.db` (xodimlar ma'lumoti), `.venv`.
(Saytda qo'lda yuklashda `.gitignore` ishlamaydi.)

## 3-qadam. Render (server)
1. https://render.com — **GitHub bilan** kiring.
2. **New → Web Service** → repozitoriyingizni tanlang.
3. To'ldiring:

| Maydon | Qiymat |
|---|---|
| Language | `Python 3` |
| Branch | `main` |
| Region | `Frankfurt (EU Central)` |
| Build Command | `pip install -r requirements.txt` |
| Start Command | `gunicorn app:app --workers 1 --threads 8 --timeout 120 --bind 0.0.0.0:$PORT` |
| Instance Type | `Free` |

`--workers 1` ni o'zgartirmang: aks holda bot ikki marta ishga tushib, xato beradi.

4. **Environment Variables** ga qo'shing:

| Key | Value |
|---|---|
| `DATABASE_URL` | Supabase'dan olingan manzil |
| `BOT_TOKEN` | Telegram bot tokeni |
| `ADMIN_PASSWORD` | yangi kuchli parol (kamida 8 belgi) |

5. **Advanced → Health Check Path**: `/health`
6. **Create Web Service**. 3–5 daqiqada **Live** bo'ladi. Manzil: `https://NOMI.onrender.com`

## 4-qadam. Kompyuterdagi botni to'xtatish
Bitta token bilan ikkita joyda bot ishlay olmaydi. Kompyuterdagi platformani yoping
(`run.bat` oynasini yoping yoki kompyuterni qayta yoqing).

## 5-qadam. Serverda sozlash
Serverdagi baza **bo'sh** — kompyuterdagi ma'lumotlar o'zi ko'chmaydi.
1. `https://NOMI.onrender.com/admin` → parol bilan kiring.
2. **Sozlamalar**: ish vaqti va jarimalarni tekshiring. "Sayt manzili" bo'sh qolsin.
3. **Xodimlar**: xodimlarni telefon raqami bilan qo'shing.
4. Botga `/admin PAROL` yozing.
5. Har bir xodim botda `/start` bosib, telefon raqamini yuborsin.

## 6-qadam. Ishxonadagi QR ekran
Ekranda `https://NOMI.onrender.com/display` ni oching va admin parolini bir marta kiriting.
Bu kirish faqat QR ekranni ochadi (admin panelni emas) va bir yil eslab qolinadi.
Xodimlar QR'ni skanerlab, birinchi safar telefon raqamini kiritadi. Wi-Fi bir xil bo'lishi shart emas.

## 7-qadam. UptimeRobot (server uxlamasligi uchun)
1. https://uptimerobot.com → **New monitor**.
2. Monitor type: **HTTP(s)**
3. URL: `https://NOMI.onrender.com/health`
4. Interval: **5 minutes** → saqlang.

## Keyin kodni o'zgartirsangiz
GitHub Desktop → **Commit to main** → **Push origin**. Render o'zi yangilaydi.

## Muammo bo'lsa (Render → Logs)
| Xabar | Yechim |
|---|---|
| `DATABASE_URL berilmagan` | Environment'ga qo'shing |
| `ADMIN_PASSWORD kamida 8 belgili...` | Uzunroq parol qo'ying |
| `password authentication failed` | `DATABASE_URL` dagi parol noto'g'ri |
| `Network is unreachable` / ulanish vaqti tugadi | "Session pooler" manzilini oling |
| `Telegram xatosi: Conflict` | Kompyuterda (yoki boshqa joyda) bot hali ishlayapti |

## Bepul tarif haqida
Bepul tariflarda cheklovlar bor (Render: oylik ish soati, vaqti-vaqti bilan qayta yoqilish; Supabase: uzoq faolsiz
loyiha to'xtatiladi, zaxira nusxa cheklangan). Shartlar o'zgarishi mumkin — saytlardan tekshiring.
Har oy oxirida hisobotni **CSV** qilib yuklab oling.
