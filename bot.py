"""Telegram bot (long polling, qo'shimcha kutubxonasiz — faqat requests)."""
import threading, time, requests, traceback
from datetime import timedelta
import logic as L

_state = {"running": False, "thread": None, "token": None}
_pending_absence = {}  # chat_id -> {"day": iso}


def api(token, method, **params):
    try:
        r = requests.post(f"https://api.telegram.org/bot{token}/{method}", json=params, timeout=40)
        return r.json()
    except (requests.RequestException, ValueError) as e:
        # xato matnida token bo'lgan URL bor — loglarga chiqmasligi uchun faqat turini qoldiramiz
        raise RuntimeError(f"Telegram {method}: {type(e).__name__}") from None


def send(chat_id, text, **kw):
    token = L.settings().get("bot_token")
    if not token or not chat_id:
        return
    try:
        api(token, "sendMessage", chat_id=chat_id, text=text, parse_mode="HTML", **kw)
    except Exception:
        traceback.print_exc()


def notify_admins(text, **kw):
    c = L.db(); ids = [r["chat_id"] for r in c.execute("SELECT chat_id FROM admins")]; c.close()
    for i in ids:
        send(i, text, **kw)


def get_employee_by_tg(chat_id):
    c = L.db(); e = c.execute("SELECT * FROM employees WHERE telegram_id=? AND active=1", (chat_id,)).fetchone(); c.close()
    return e


# ---- Veb tomondan chaqiriladigan xabarlar ----
def notify_checkin(res):
    if not res.get("telegram_id"):
        return
    if res["late"] > 0 and res["fine"] > 0:
        send(res["telegram_id"], f"⏰ <b>{res['name']}</b>, siz {res['time']} da keldingiz.\n"
             f"Kechikish: <b>{res['late']} daqiqa</b>\nJarima: <b>{L.money(res['fine'])}</b>\n\n/stat — oylik statistikangiz")
    else:
        send(res["telegram_id"], f"✅ <b>{res['name']}</b>, siz {res['time']} da vaqtida keldingiz. Rahmat!")


def notify_checkout(res):
    if res.get("telegram_id"):
        extra = ""
        if res["early_fine"] > 0:
            extra = f"\n⚠️ Ish vaqti tugashiga {res['early']} daqiqa qolgan edi. Jarima: <b>{L.money(res['early_fine'])}</b>"
        send(res["telegram_id"], f"🚪 <b>{res['name']}</b>, siz {res['time']} da ketdingiz.{extra}")


def notify_absence_decision(emp, day, status):
    if emp["telegram_id"]:
        t = "✅ tasdiqlandi — jarima yozilmaydi (kunlik oylik ushlanadi)" if status == "approved" else "❌ rad etildi"
        send(emp["telegram_id"], f"Sizning {day} kuni kelolmaslik so'rovingiz {t}.")


def absence_requested(emp, day, reason, abs_id):
    kb = {"inline_keyboard": [[{"text": "✅ Tasdiqlash", "callback_data": f"abs:ok:{abs_id}"},
                               {"text": "❌ Rad etish", "callback_data": f"abs:no:{abs_id}"}]]}
    notify_admins(f"📝 <b>{emp['name']}</b> {day} kuni kela olmasligini bildirdi.\nSabab: {reason}", reply_markup=kb)


# ---- Statistika matni ----
def stat_text(emp):
    n = L.now()
    r = L.employee_month(emp, n.year, n.month)
    return (f"📊 <b>{emp['name']}</b> — {n.strftime('%Y-%m')}\n\n"
            f"Kelgan kunlar: {r['present']}\n"
            f"Kech qolgan: {r['late_count']} marta ({r['late_minutes']} daqiqa)\n"
            f"Kelmagan (uzrsiz): {r['absent']} kun\n"
            f"Uzrli: {r['excused']} kun\n\n"
            f"Kechikish jarimasi: {L.money(r['fine_sum'])}\n"
            f"Erta ketish jarimasi: {L.money(r['early_sum'])}\n"
            f"Kelmaganlik ushlanmasi: {L.money(r['absent_ded'] + r['excused_ded'])}\n"
            f"Jami ushlanma: <b>{L.money(r['deduction'])}</b>\n"
            f"Taxminiy oylik: <b>{L.money(r['net'])}</b> (oylik: {L.money(emp['salary'])})")


# ---- Xabarlarni qayta ishlash ----
def handle_message(m):
    chat = m["chat"]["id"]; text = (m.get("text") or "").strip()
    st = L.settings()
    if m.get("contact"):
        return link_by_contact(chat, m)
    if text.startswith("/start"):
        e = get_employee_by_tg(chat)
        if e:
            return send(chat, f"Salom, <b>{e['name']}</b>! Buyruqlar:\n/stat — statistika\n/kelolmayman — kelolmasligimni bildirish",
                        reply_markup={"remove_keyboard": True})
        return ask_phone(chat)
    if text.startswith("/admin"):
        parts = text.split(maxsplit=1)
        if L.too_many_attempts(f"tg:{chat}"):
            return send(chat, "Juda ko'p urinish. 10 daqiqadan keyin qayta urinib ko'ring.")
        if len(parts) == 2 and parts[1].strip() != st["admin_password"]:
            L.failed_attempt(f"tg:{chat}")
        if len(parts) == 2 and parts[1].strip() == st["admin_password"]:
            c = L.db(); c.execute("INSERT INTO admins(chat_id) VALUES(?) ON CONFLICT(chat_id) DO NOTHING", (chat,)); c.commit(); c.close()
            return send(chat, "✅ Siz administrator sifatida ro'yxatdan o'tdingiz. Kelolmaslik so'rovlari shu yerga keladi.")
        return send(chat, "Format: <code>/admin PAROL</code>")
    e = get_employee_by_tg(chat)
    if text.startswith("/stat"):
        return send(chat, stat_text(e)) if e else send(chat, "Avval telefon raqamingizni tasdiqlang: /start")
    if text.startswith("/kelolmayman"):
        if not e:
            return send(chat, "Avval telefon raqamingizni tasdiqlang: /start")
        today = L.now().date()
        kb = {"inline_keyboard": [[{"text": f"Bugun ({today})", "callback_data": f"day:{today}"},
                                   {"text": f"Ertaga ({today + timedelta(days=1)})", "callback_data": f"day:{today + timedelta(days=1)}"}]]}
        return send(chat, "Qaysi kuni kela olmaysiz? (Boshqa sana uchun YYYY-MM-DD formatida yozing)", reply_markup=kb)
    if chat in _pending_absence and e:
        p = _pending_absence[chat]
        if "day" not in p:
            try:
                from datetime import date
                d = date.fromisoformat(text); p["day"] = d.isoformat()
                return send(chat, f"{p['day']} uchun sababni yozing:")
            except ValueError:
                return send(chat, "Sana noto'g'ri. Format: YYYY-MM-DD")
        return submit_absence(chat, e, p["day"], text)
    if e is None:
        return ask_phone(chat)
    send(chat, "Buyruqlar: /stat, /kelolmayman")


def ask_phone(chat):
    kb = {"keyboard": [[{"text": "📱 Telefon raqamni yuborish", "request_contact": True}]],
          "resize_keyboard": True, "one_time_keyboard": True}
    send(chat, "Salom! Tizimga kirish uchun telefon raqamingizni tasdiqlang. Pastdagi tugmani bosing.", reply_markup=kb)


def link_by_contact(chat, m):
    ct = m["contact"]
    # faqat o'z raqamini yuborganini qabul qilamiz (boshqa odamning kontakti emas)
    if ct.get("user_id") != m.get("from", {}).get("id"):
        return send(chat, "❌ Iltimos, tugma orqali o'z raqamingizni yuboring.")
    e = L.employee_by_phone(ct.get("phone_number"))
    if not e:
        return send(chat, "❌ Bu raqam xodimlar ro'yxatida topilmadi. Administratorga murojaat qiling.",
                    reply_markup={"remove_keyboard": True})
    c = L.db()
    c.execute("UPDATE employees SET telegram_id=NULL WHERE telegram_id=?", (chat,))
    c.execute("UPDATE employees SET telegram_id=? WHERE id=?", (chat, e["id"]))
    c.commit(); c.close()
    send(chat, f"✅ Tasdiqlandi: <b>{e['name']}</b>\n/stat — statistika\n/kelolmayman — kelolmasligimni bildirish",
         reply_markup={"remove_keyboard": True})


def submit_absence(chat, e, day, reason):
    _pending_absence.pop(chat, None)
    c = L.db()
    row = c.execute("SELECT * FROM absences WHERE employee_id=? AND day=?", (e["id"], day)).fetchone()
    if row and row["status"] == "approved":
        c.close(); return send(chat, "Bu kun uchun so'rov allaqachon tasdiqlangan.")
    c.execute("INSERT INTO absences(employee_id,day,reason,status,created) VALUES(?,?,?,'pending',?) "
              "ON CONFLICT(employee_id,day) DO UPDATE SET reason=excluded.reason, status='pending'",
              (e["id"], day, reason, L.now().isoformat(timespec="seconds")))
    abs_id = c.execute("SELECT id FROM absences WHERE employee_id=? AND day=?", (e["id"], day)).fetchone()["id"]
    c.commit(); c.close()
    send(chat, "📨 So'rovingiz yuborildi. Tasdiqlansa, sizga xabar beramiz.")
    absence_requested(e, day, reason, abs_id)


def decide_absence(abs_id, status):
    """Veb yoki botdan chaqiriladi. Qaytaradi: (emp, day) yoki None"""
    c = L.db()
    a = c.execute("SELECT * FROM absences WHERE id=?", (abs_id,)).fetchone()
    if not a:
        c.close(); return None
    c.execute("UPDATE absences SET status=? WHERE id=?", (status, abs_id))
    emp = c.execute("SELECT * FROM employees WHERE id=?", (a["employee_id"],)).fetchone()
    c.commit(); c.close()
    notify_absence_decision(emp, a["day"], status)
    return emp, a["day"]


def handle_callback(cb, token):
    chat = cb["message"]["chat"]["id"]; data = cb["data"]
    api(token, "answerCallbackQuery", callback_query_id=cb["id"])
    if data.startswith("day:"):
        e = get_employee_by_tg(chat)
        if e:
            _pending_absence[chat] = {"day": data[4:]}
            send(chat, f"{data[4:]} kuni kela olmaslik sababini yozing:")
    elif data.startswith("abs:"):
        c = L.db(); is_admin = c.execute("SELECT 1 FROM admins WHERE chat_id=?", (chat,)).fetchone(); c.close()
        if not is_admin:
            return
        _, act, aid = data.split(":")
        r = decide_absence(int(aid), "approved" if act == "ok" else "rejected")
        if r:
            api(token, "editMessageText", chat_id=chat, message_id=cb["message"]["message_id"], parse_mode="HTML",
                text=cb["message"]["text"] + ("\n\n✅ Tasdiqlandi" if act == "ok" else "\n\n❌ Rad etildi"))


# ---- Eslatma: kech qolgan xodimlarga ----
_reminded = set()


def reminders():
    st = L.settings(); n = L.now(); day = n.date().isoformat()
    if str(n.isoweekday()) not in st["work_days"].split(","):
        return
    c = L.db()
    for e in c.execute("SELECT * FROM employees WHERE active=1 AND telegram_id IS NOT NULL"):
        key = (e["id"], day)
        if key in _reminded:
            continue
        start = L.hm(e["work_start"] or st["work_start"]) + int(st["reminder_minutes"])
        cur = n.hour * 60 + n.minute
        if cur < start or cur > start + 120:
            continue
        has = c.execute("SELECT 1 FROM attendance WHERE employee_id=? AND day=?", (e["id"], day)).fetchone()
        ab = c.execute("SELECT 1 FROM absences WHERE employee_id=? AND day=? AND status IN ('approved','pending')", (e["id"], day)).fetchone()
        _reminded.add(key)
        if not has and not ab:
            send(e["telegram_id"], f"⏰ <b>{e['name']}</b>, ish boshlanganiga {st['reminder_minutes']} daqiqadan oshdi, "
                 "lekin siz hali kelmadingiz. Kela olmasangiz: /kelolmayman")
    c.close()


def loop():
    offset = 0; last_rem = 0
    while _state["running"]:
        token = L.settings().get("bot_token")
        if not token:
            time.sleep(5); continue
        try:
            if time.time() - last_rem > 60:
                last_rem = time.time(); reminders()
            r = api(token, "getUpdates", offset=offset, timeout=20)
            for u in r.get("result", []):
                offset = u["update_id"] + 1
                try:
                    if "message" in u:
                        handle_message(u["message"])
                    elif "callback_query" in u:
                        handle_callback(u["callback_query"], token)
                except Exception:
                    traceback.print_exc()
            if not r.get("ok"):
                print("Telegram xatosi:", r.get("description"), flush=True)
                time.sleep(5)
        except Exception as e:
            print("Bot xatosi:", type(e).__name__, e, flush=True)
            time.sleep(5)


def start():
    if _state["thread"] and _state["thread"].is_alive():
        return
    _state["running"] = True
    t = threading.Thread(target=loop, daemon=True); t.start(); _state["thread"] = t


def fetch_username(token):
    try:
        r = api(token, "getMe")
        return r["result"]["username"] if r.get("ok") else ""
    except Exception:
        return ""
