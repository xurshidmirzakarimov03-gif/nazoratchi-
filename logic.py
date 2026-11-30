"""Ma'lumotlar bazasi va biznes-logika: kelish/ketish, jarima, oylik hisoblash."""
import os, secrets, calendar, time
from datetime import datetime, timedelta, timezone, date
import db as database

DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data.db")
TZ = timezone(timedelta(hours=5))  # Toshkent (UTC+5)

DEFAULTS = {
    "company_name": "Aipply academy",
    "work_start": "09:00",
    "work_end": "18:00",
    "grace_minutes": "5",          # shuncha daqiqagacha kechikish jarimasiz
    "fine_5": "0",                 # (grace dan oshsa ham 5 daqiqagacha bo'lgan kechikish uchun)
    "absent_fine": "100000",       # uzrsiz kelmagan kun uchun jarima
    "early_grace": "5",            # shuncha daqiqagacha erta ketish jarimasiz
    "early_1h": "20000",           # 1 soatgacha erta ketish
    "early_2h": "50000",           # 2 soatgacha
    "early_4h": "100000",          # 4 soatgacha
    "early_over": "100000",        # 4 soatdan ko'p
    "fine_15": "20000",            # 6..15 daqiqa
    "fine_30": "50000",            # 16..30 daqiqa
    "fine_over": "100000",         # 30 daqiqadan ko'p
    "absent_multiplier": "1",      # uzrsiz kelmagan kun: kunlik oylik x shu son ushlanadi
    "excused_deduct": "1",         # 1 bo'lsa, uzrli kun uchun ham kunlik oylik ushlanadi
    "work_days": "1,2,3,4,5,6",    # 1=Dushanba ... 7=Yakshanba
    "qr_rotate_seconds": "30",
    "base_url": "",
    "bot_token": "",
    "bot_username": "",
    "reminder_minutes": "10",      # ish boshlanganidan keyin shuncha daqiqada kelmagan xodimga eslatma
    "secret": "",
    "admin_password": "admin123",
}


def now():
    return datetime.now(TZ)


def database_url():
    return os.environ.get("DATABASE_URL") or load_env().get("DATABASE_URL") or ""


def db():
    return database.connect(database_url(), DB_PATH)


TABLES = ("settings", "employees", "attendance", "absences", "admins", "devices")

SCHEMA = """
    CREATE TABLE IF NOT EXISTS settings(key TEXT PRIMARY KEY, value TEXT);
    CREATE TABLE IF NOT EXISTS employees(
        id {ID},
        name TEXT NOT NULL,
        salary INTEGER NOT NULL DEFAULT 0,
        work_start TEXT, work_end TEXT,
        link_code TEXT UNIQUE,
        telegram_id BIGINT,
        active INTEGER NOT NULL DEFAULT 1,
        created TEXT NOT NULL,
        phone TEXT
    );
    CREATE TABLE IF NOT EXISTS attendance(
        id {ID},
        employee_id INTEGER NOT NULL REFERENCES employees(id),
        day TEXT NOT NULL,
        check_in TEXT, check_out TEXT,
        late_minutes INTEGER NOT NULL DEFAULT 0,
        fine INTEGER NOT NULL DEFAULT 0,
        early_minutes INTEGER NOT NULL DEFAULT 0,
        early_fine INTEGER NOT NULL DEFAULT 0,
        UNIQUE(employee_id, day)
    );
    CREATE TABLE IF NOT EXISTS absences(
        id {ID},
        employee_id INTEGER NOT NULL REFERENCES employees(id),
        day TEXT NOT NULL,
        reason TEXT,
        status TEXT NOT NULL DEFAULT 'pending',  -- pending/approved/rejected
        created TEXT NOT NULL,
        UNIQUE(employee_id, day)
    );
    CREATE TABLE IF NOT EXISTS admins(chat_id BIGINT PRIMARY KEY);
    CREATE TABLE IF NOT EXISTS devices(
        token TEXT PRIMARY KEY,
        employee_id INTEGER NOT NULL REFERENCES employees(id),
        created TEXT NOT NULL
    )
"""


def init_db():
    pg = bool(database_url())
    c = db()
    schema = SCHEMA.replace("{ID}", "SERIAL PRIMARY KEY" if pg else "INTEGER PRIMARY KEY AUTOINCREMENT")
    for statement in schema.split(";"):
        c.execute(statement)
    if pg:
        # Supabase: public sxemadagi jadvallar Data API orqali ochiq bo'lib qolmasligi uchun RLS yoqiladi.
        # Siyosat (policy) yo'q — demak API orqali hech kim o'qiy olmaydi; ilova (egasi) bemalol ishlaydi.
        for table in TABLES:
            c.execute(f"ALTER TABLE {table} ENABLE ROW LEVEL SECURITY")
    else:
        # eski mahalliy bazalar uchun migratsiya
        ecols = {r["name"] for r in c.execute("PRAGMA table_info(employees)")}
        if "phone" not in ecols:
            c.execute("ALTER TABLE employees ADD COLUMN phone TEXT")
        cols = {r["name"] for r in c.execute("PRAGMA table_info(attendance)")}
        for col in ("early_minutes", "early_fine"):
            if col not in cols:
                c.execute(f"ALTER TABLE attendance ADD COLUMN {col} INTEGER NOT NULL DEFAULT 0")
    for k, v in DEFAULTS.items():
        c.execute("INSERT INTO settings(key,value) VALUES(?,?) ON CONFLICT(key) DO NOTHING", (k, v))
    c.execute("UPDATE settings SET value=? WHERE key='secret' AND value=''", (secrets.token_hex(24),))
    c.execute("UPDATE settings SET value='Aipply academy' WHERE key='company_name' AND value='Mening kompaniyam'")
    c.execute("UPDATE settings SET value='5' WHERE key='grace_minutes' AND value='0'")
    c.execute("UPDATE settings SET value='0' WHERE key='fine_5' AND value='10000'")
    c.commit(); c.close()


ENV_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".env")
ENV_MAP = {"BOT_TOKEN": "bot_token", "ADMIN_PASSWORD": "admin_password", "BASE_URL": "base_url",
           "COMPANY_NAME": "company_name"}


def load_env():
    """.env faylidan qiymatlarni o'qiydi (bo'sh bo'lmasa, bazadagi sozlamadan ustun turadi)."""
    out = {}
    if os.path.exists(ENV_PATH):
        for line in open(ENV_PATH, encoding="utf-8-sig"):
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                k, v = line.split("=", 1)
                if v.strip().strip('"\''):
                    out[k.strip()] = v.strip().strip('"\'')
    return out


_cache = {"at": 0.0, "key": None, "data": None}  # bazaga har safar murojaat qilmaslik uchun
CACHE_SECONDS = 10


def settings():
    key = (database_url(), DB_PATH)
    if _cache["data"] is None or _cache["key"] != key or time.time() - _cache["at"] > CACHE_SECONDS:
        c = db()
        data = {r["key"]: r["value"] for r in c.execute("SELECT * FROM settings")}
        c.close()
        _cache.update(at=time.time(), key=key, data=data)
    d = dict(_cache["data"])
    env = load_env()
    for ek, sk in ENV_MAP.items():
        value = os.environ.get(ek) or env.get(ek)  # serverda (Render) o'zgaruvchilar muhitdan olinadi
        if value:
            d[sk] = value.strip()
    return d


def set_setting(key, value):
    c = db()
    c.execute("INSERT INTO settings(key,value) VALUES(?,?) ON CONFLICT(key) DO UPDATE SET value=excluded.value", (key, str(value)))
    c.commit(); c.close()
    _cache["data"] = None


_attempts = {}  # parol terishga urinishlar (taxmin qilib topishdan himoya)


def too_many_attempts(key, limit=5, window=600):
    _attempts[key] = [t for t in _attempts.get(key, []) if time.time() - t < window]
    return len(_attempts[key]) >= limit


def failed_attempt(key):
    _attempts.setdefault(key, []).append(time.time())


def money(n):
    return f"{int(round(n)):,}".replace(",", " ") + " so'm"


def hm(s):
    h, m = s.split(":")
    return int(h) * 60 + int(m)


def fine_for(late_min, st):
    if late_min <= int(st["grace_minutes"]):
        return 0
    if late_min <= 5:
        return int(st["fine_5"])
    if late_min <= 15:
        return int(st["fine_15"])
    if late_min <= 30:
        return int(st["fine_30"])
    return int(st["fine_over"])


def early_fine_for(early_min, st):
    if early_min <= int(st["early_grace"]):
        return 0
    if early_min <= 60:
        return int(st["early_1h"])
    if early_min <= 120:
        return int(st["early_2h"])
    if early_min <= 240:
        return int(st["early_4h"])
    return int(st["early_over"])


def norm_phone(p):
    """Telefon raqamni solishtirish uchun: faqat raqamlar, oxirgi 9 tasi (+998 90 123 45 67 -> 901234567)."""
    d = "".join(ch for ch in (p or "") if ch.isdigit())
    return d[-9:] if len(d) >= 9 else d


def employee_by_phone(phone):
    key = norm_phone(phone)
    if len(key) < 9:
        return None
    c = db()
    for e in c.execute("SELECT * FROM employees WHERE active=1 AND phone IS NOT NULL"):
        if norm_phone(e["phone"]) == key:
            c.close(); return e
    c.close()
    return None


def employee_by_device(token):
    if not token:
        return None
    c = db()
    e = c.execute("SELECT e.* FROM devices d JOIN employees e ON e.id=d.employee_id WHERE d.token=? AND e.active=1", (token,)).fetchone()
    c.close()
    return e


def bind_device(emp_id):
    tok = secrets.token_urlsafe(24)
    c = db()
    c.execute("INSERT INTO devices(token,employee_id,created) VALUES(?,?,?)", (tok, emp_id, now().isoformat(timespec="seconds")))
    c.commit(); c.close()
    return tok


def today_state(emp_id):
    c = db()
    r = c.execute("SELECT * FROM attendance WHERE employee_id=? AND day=?", (emp_id, now().date().isoformat())).fetchone()
    c.close()
    if not r:
        return "none"
    return "done" if r["check_out"] else "in"


def new_code():
    return secrets.token_hex(3).upper()


# ---------------- Kelish / ketish ----------------
def check_in(emp_id):
    st = settings(); n = now(); day = n.date().isoformat()
    c = db()
    emp = c.execute("SELECT * FROM employees WHERE id=? AND active=1", (emp_id,)).fetchone()
    if not emp:
        c.close(); return {"ok": False, "msg": "Xodim topilmadi"}
    if c.execute("SELECT 1 FROM attendance WHERE employee_id=? AND day=?", (emp_id, day)).fetchone():
        c.close(); return {"ok": False, "msg": "Siz bugun allaqachon kelganingizni belgilagansiz"}
    start = emp["work_start"] or st["work_start"]
    late = max(0, n.hour * 60 + n.minute - hm(start))
    fine = fine_for(late, st)
    c.execute("INSERT INTO attendance(employee_id,day,check_in,late_minutes,fine) VALUES(?,?,?,?,?)",
              (emp_id, day, n.strftime("%H:%M:%S"), late, fine))
    # agar bugun uchun kutilayotgan/rad etilgan uzr bo'lsa ham, keldi — uzr bekor
    c.execute("DELETE FROM absences WHERE employee_id=? AND day=? AND status!='approved'", (emp_id, day))
    c.commit(); c.close()
    return {"ok": True, "kind": "in", "name": emp["name"], "time": n.strftime("%H:%M"), "late": late, "fine": fine,
            "telegram_id": emp["telegram_id"]}


def check_out(emp_id):
    n = now(); day = n.date().isoformat()
    c = db()
    emp = c.execute("SELECT * FROM employees WHERE id=? AND active=1", (emp_id,)).fetchone()
    if not emp:
        c.close(); return {"ok": False, "msg": "Xodim topilmadi"}
    row = c.execute("SELECT * FROM attendance WHERE employee_id=? AND day=?", (emp_id, day)).fetchone()
    if not row:
        c.close(); return {"ok": False, "msg": "Avval kelganingizni belgilang"}
    if row["check_out"]:
        c.close(); return {"ok": False, "msg": "Siz bugun ketganingizni allaqachon belgilagansiz"}
    st = settings()
    end = emp["work_end"] or st["work_end"]
    early = max(0, hm(end) - (n.hour * 60 + n.minute))
    efine = early_fine_for(early, st)
    c.execute("UPDATE attendance SET check_out=?, early_minutes=?, early_fine=? WHERE id=?",
              (n.strftime("%H:%M:%S"), early, efine, row["id"]))
    c.commit(); c.close()
    return {"ok": True, "kind": "out", "name": emp["name"], "time": n.strftime("%H:%M"), "early": early,
            "early_fine": efine, "telegram_id": emp["telegram_id"]}


# ---------------- Oylik hisobot ----------------
def work_days_in_month(year, month, st):
    wd = {int(x) for x in st["work_days"].split(",") if x.strip()}
    n = calendar.monthrange(year, month)[1]
    return [date(year, month, d) for d in range(1, n + 1) if date(year, month, d).isoweekday() in wd]


def employee_month(emp, year, month, st=None, c=None):
    """Bitta xodimning oy bo'yicha to'liq hisoboti."""
    st = st or settings()
    own = c is None
    c = c or db()
    days = work_days_in_month(year, month, st)
    ym = f"{year:04d}-{month:02d}"
    att = {r["day"]: r for r in c.execute("SELECT * FROM attendance WHERE employee_id=? AND day LIKE ?", (emp["id"], ym + "%"))}
    abs_ = {r["day"]: r for r in c.execute("SELECT * FROM absences WHERE employee_id=? AND day LIKE ?", (emp["id"], ym + "%"))}
    if own:
        c.close()
    n = now(); today = n.date()
    end = emp["work_end"] or st["work_end"]
    created = emp["created"][:10]
    rows = []; absent = excused = late_cnt = fine_sum = present = early_sum = 0; late_total = 0
    for d in days:
        iso = d.isoformat()
        a = att.get(iso); ab = abs_.get(iso)
        status = ""
        if iso < created and not a:
            continue
        if a:
            present += 1; status = "kech" if a["fine"] > 0 or a["late_minutes"] > int(st["grace_minutes"]) else "vaqtida"
            if status == "kech":
                late_cnt += 1; late_total += a["late_minutes"]
            fine_sum += a["fine"]; early_sum += a["early_fine"]
        elif ab and ab["status"] == "approved":
            excused += 1; status = "uzrli"
        elif d > today or (d == today and n.hour * 60 + n.minute <= hm(end)):
            status = "kutilmoqda" if d == today else ""
        else:
            absent += 1; status = "kelmagan"
        rows.append({"day": iso, "status": status, "att": a, "abs": ab})
    wd_count = len(days) or 1
    daily = emp["salary"] / wd_count
    absent_fine = absent * int(st["absent_fine"])
    absent_ded = absent * daily * float(st["absent_multiplier"]) + absent_fine
    excused_ded = excused * daily if st["excused_deduct"] == "1" else 0
    total_ded = fine_sum + early_sum + absent_ded + excused_ded
    return {"emp": emp, "rows": rows, "present": present, "late_count": late_cnt, "late_minutes": late_total,
            "fine_sum": fine_sum, "early_sum": early_sum, "absent_fine": absent_fine, "absent": absent, "excused": excused, "daily": daily,
            "absent_ded": absent_ded, "excused_ded": excused_ded, "deduction": total_ded,
            "net": max(0, emp["salary"] - total_ded), "work_days": wd_count}


def month_report(year, month):
    st = settings(); c = db()
    emps = c.execute("SELECT * FROM employees WHERE active=1 ORDER BY name").fetchall()
    out = [employee_month(e, year, month, st, c) for e in emps]
    c.close()
    return out
