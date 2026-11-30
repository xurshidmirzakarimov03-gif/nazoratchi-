"""Xodimlar davomati platformasi — Flask ilovasi."""
import io, hmac, hashlib, socket, csv, time, os, threading
try:  # Windows sertifikat ombori (antivirus/tarmoq sertifikatlari bilan ishlashi uchun)
    import truststore; truststore.inject_into_ssl()
except ImportError:
    pass
from datetime import timedelta
from functools import wraps
from werkzeug.middleware.proxy_fix import ProxyFix
from flask import Flask, request, redirect, session, render_template, flash, send_file, jsonify, Response
from jinja2 import DictLoader
import qrcode
import logic as L
import bot
from templates_ui import TEMPLATES
from i18n import RU

IS_PROD = bool(os.environ.get("RENDER"))  # Render serverida avtomatik o'rnatiladi

if IS_PROD and not L.database_url():
    raise SystemExit("DATABASE_URL berilmagan. Render -> Environment bo'limiga Supabase manzilini qo'shing.")
L.init_db()
if IS_PROD and (L.settings()["admin_password"] == "admin123" or len(L.settings()["admin_password"]) < 8):
    raise SystemExit("ADMIN_PASSWORD kamida 8 belgili bo'lsin va admin123 bo'lmasin (Render -> Environment).")

app = Flask(__name__)
app.jinja_loader = DictLoader(TEMPLATES)
app.secret_key = L.settings()["secret"]
app.config.update(SESSION_COOKIE_SAMESITE="Lax", SESSION_COOKIE_SECURE=IS_PROD,
                  PERMANENT_SESSION_LIFETIME=timedelta(days=365))
if IS_PROD:
    app.wsgi_app = ProxyFix(app.wsgi_app, x_for=1, x_proto=1, x_host=1)
ST_LABEL = {"pending": "kutilmoqda", "approved": "tasdiqlangan", "rejected": "rad etilgan"}
SOM = {"uz": "so'm", "ru": "сум"}
LOGO_ICON = os.path.join(os.path.dirname(os.path.abspath(__file__)), "static", "logo_icon.png")


def cur_lang():
    l = request.cookies.get("lang", "uz")
    return l if l in ("uz", "ru") else "uz"


def tr(key, **kw):
    """Matnni joriy tilga tarjima qiladi; {name} kabi o'rinlarni to'ldiradi."""
    t = RU.get(key, key) if cur_lang() == "ru" else key
    return t.format(**kw) if kw else t


def money_ui(n):
    return f"{int(round(n)):,}".replace(",", " ") + " " + SOM[cur_lang()]


@app.context_processor
def inject():
    return {"_": tr, "lang": cur_lang(), "money": money_ui, "ST": ST_LABEL}


@app.route("/lang/<code>")
def set_lang(code):
    nxt = request.args.get("next") or request.referrer or "/"
    if not nxt.startswith("/") and "://" in nxt:   # faqat shu saytga qaytaramiz
        from urllib.parse import urlparse
        u = urlparse(nxt); nxt = u.path + ("?" + u.query if u.query else "")
    safe = nxt.startswith("/") and not nxt.startswith("//") and "\\" not in nxt
    r = redirect(nxt if safe else "/")
    if code in ("uz", "ru"):
        r.set_cookie("lang", code, max_age=365 * 24 * 3600, samesite="Lax")
    return r


_flask_flash = flash


def flash(message):  # flash xabarlarini ham tarjima qilamiz
    _flask_flash(tr(message))


def lan_ip():
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        s.connect(("10.255.255.255", 1)); return s.getsockname()[0]
    except Exception:
        return "127.0.0.1"
    finally:
        s.close()


def render(tpl, **kw):
    return render_template(tpl, s=L.settings(), admin=session.get("admin", False), **kw)


def admin_required(f):
    @wraps(f)
    def w(*a, **k):
        if not session.get("admin"):
            return redirect("/admin/login")
        return f(*a, **k)
    return w


# ---------- QR token (har N soniyada o'zgaradi — rasmga olib, uyidan turib belgilashning oldini oladi) ----------
def make_token(offset=0):
    rot = int(L.settings()["qr_rotate_seconds"])
    w = int(time.time() // rot) - offset
    return hmac.new(L.settings()["secret"].encode(), str(w).encode(), hashlib.sha256).hexdigest()[:16]


def token_ok(t):
    return hmac.compare_digest(t or "", make_token(0)) or hmac.compare_digest(t or "", make_token(1)) \
        or hmac.compare_digest(t or "", make_token(2))


def base_url():
    b = L.settings()["base_url"].strip().rstrip("/") or os.environ.get("RENDER_EXTERNAL_URL", "").rstrip("/")
    return b or f"http://{lan_ip()}:{request.host.split(':')[-1] if ':' in request.host else 5000}"


@app.route("/")
def index():
    return redirect("/admin")


def display_required(f):
    """Internetda QR ekranni faqat admin ochishi mumkin — aks holda uydan turib QR olib, belgilab qo'yish mumkin bo'lardi."""
    @wraps(f)
    def w(*a, **k):
        if IS_PROD and not (session.get("admin") or session.get("display")):
            return redirect("/admin/login?next=display")
        return f(*a, **k)
    return w


@app.route("/health")
def health():
    """UptimeRobot uchun: server va baza ishlayotganini tekshiradi."""
    try:
        c = L.db(); c.execute("SELECT 1").fetchone(); c.close()
    except Exception as e:
        print("health xatosi:", type(e).__name__, flush=True)
        return "db error", 503
    return "ok", 200


@app.route("/display")
@display_required
def display():
    return render("display.html", rot=int(L.settings()["qr_rotate_seconds"]))


@app.route("/qr.png")
@display_required
def qr_png():
    qr = qrcode.QRCode(error_correction=qrcode.constants.ERROR_CORRECT_H, box_size=12, border=2)  # H: markazga logotip qo'yish uchun
    qr.add_data(f"{base_url()}/scan?t={make_token()}"); qr.make(fit=True)
    img = qr.make_image(fill_color="#10139e", back_color="white").convert("RGB")
    try:
        from PIL import Image, ImageDraw
        logo = Image.open(LOGO_ICON).convert("RGBA")
        h = int(img.height * 0.22); logo = logo.resize((int(logo.width * h / logo.height), h), Image.LANCZOS)
        pad = int(h * 0.16); bw, bh = logo.width + 2 * pad, logo.height + 2 * pad
        badge = Image.new("RGBA", (bw, bh), (0, 0, 0, 0))
        ImageDraw.Draw(badge).rounded_rectangle((0, 0, bw - 1, bh - 1), radius=pad * 2, fill="white")
        badge.alpha_composite(logo, (pad, pad))
        img.paste(badge, ((img.width - bw) // 2, (img.height - bh) // 2), badge)
    except Exception:
        pass
    buf = io.BytesIO(); img.save(buf, "PNG"); buf.seek(0)
    r = send_file(buf, mimetype="image/png"); r.headers["Cache-Control"] = "no-store"
    return r


@app.route("/scan")
def scan():
    t = request.args.get("t", "")
    return render_template("scan.html", s=L.settings(), ok=token_ok(t), token=t)


def who_payload(emp):
    return {"ok": True, "name": emp["name"], "state": L.today_state(emp["id"])}


@app.route("/scan/whoami", methods=["POST"])
def scan_whoami():
    d = request.get_json(force=True)
    emp = L.employee_by_device(d.get("dev"))
    if not emp:
        return jsonify(ok=False)
    return jsonify(who_payload(emp))


@app.route("/scan/bind", methods=["POST"])
def scan_bind():
    """Birinchi marta: xodim telefon raqamini yozadi, tizim uni taniydi va qurilmani eslab qoladi."""
    d = request.get_json(force=True)
    if not token_ok(d.get("t")):
        return jsonify(ok=False, msg=tr("QR kod eskirgan. Ekrandagi QR kodni qayta skanerlang."))
    emp = L.employee_by_phone(d.get("phone"))
    if not emp:
        return jsonify(ok=False, msg=tr("Bu raqam xodimlar ro'yxatida topilmadi. Administratorga murojaat qiling."))
    r = who_payload(emp); r["dev"] = L.bind_device(emp["id"])
    return jsonify(r)


@app.route("/scan/act", methods=["POST"])
def scan_act():
    d = request.get_json(force=True)
    if not token_ok(d.get("t")):
        return jsonify(ok=False, msg=tr("QR kod eskirgan. Ekrandagi QR kodni qayta skanerlang."))
    emp = L.employee_by_device(d.get("dev"))
    if not emp:
        return jsonify(ok=False, msg=tr("Qurilma tanilmadi. Sahifani yangilang va telefon raqamingizni kiriting."))
    res = L.check_in(emp["id"]) if d.get("kind") == "in" else L.check_out(emp["id"])
    if not res["ok"]:
        return jsonify(ok=False, msg=tr(res["msg"]))
    if res["kind"] == "in":
        bot.notify_checkin(res)
        if res["late"] > 0 and res["fine"] > 0:
            msg = tr("{name}, {time} da keldingiz. {late} daqiqa kechikdingiz, jarima: {fine}",
                     name=res["name"], time=res["time"], late=res["late"], fine=money_ui(res["fine"]))
        else:
            msg = tr("{name}, {time} da vaqtida keldingiz. Rahmat!", name=res["name"], time=res["time"])
        return jsonify(ok=True, late=res["fine"] > 0, msg=msg)
    bot.notify_checkout(res)
    msg = tr("{name}, {time} da ketdingiz.", name=res["name"], time=res["time"])
    if res["early_fine"] > 0:
        msg += tr(" Ish vaqti tugashiga {early} daqiqa bor edi, jarima: {fine}", early=res["early"], fine=money_ui(res["early_fine"]))
    return jsonify(ok=True, late=res["early_fine"] > 0, msg=msg)


# ---------- Admin ----------
@app.route("/admin/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        key = f"web:{request.remote_addr}"
        if L.too_many_attempts(key):
            flash("Juda ko'p urinish. 10 daqiqadan keyin qayta urinib ko'ring.")
        elif request.form.get("password") == L.settings()["admin_password"]:
            if request.args.get("next") == "display":
                # ishxonadagi ekran: faqat QR ko'rish huquqi (admin paneli ochilmaydi), 1 yil eslab qolinadi
                session.clear(); session["display"] = True; session.permanent = True
                return redirect("/display")
            session.clear(); session["admin"] = True; return redirect("/admin")
        else:
            L.failed_attempt(key)
            flash("Parol noto'g'ri")
    return render("login.html")


@app.route("/admin/logout")
def logout():
    session.clear(); return redirect("/admin/login")


@app.route("/admin")
@admin_required
def dash():
    st = L.settings(); n = L.now(); today = n.date().isoformat()
    c = L.db()
    emps = c.execute("SELECT * FROM employees WHERE active=1 ORDER BY name").fetchall()
    att = {r["employee_id"]: r for r in c.execute("SELECT * FROM attendance WHERE day=?", (today,))}
    ab = {r["employee_id"]: r for r in c.execute("SELECT * FROM absences WHERE day=? AND status='approved'", (today,))}
    pending = c.execute("SELECT COUNT(*) FROM absences WHERE status='pending'").fetchone()[0]
    c.close()
    rows = []; came = lates = missing = 0
    for e in emps:
        a = att.get(e["id"])
        end = e["work_end"] or st["work_end"]
        if a:
            came += 1; status = "kech" if a["fine"] > 0 else "vaqtida"; lates += status == "kech"
        elif e["id"] in ab:
            status = "uzrli"
        elif n.hour * 60 + n.minute > L.hm(e["work_start"] or st["work_start"]) and str(n.isoweekday()) in st["work_days"].split(","):
            status = "kelmagan"; missing += 1
        else:
            status = "kutilmoqda"
        rows.append({"e": e, "a": a, "status": status})
    return render("dash.html", rows=rows, total=len(emps), came=came, lates=lates, missing=missing, pending=pending, today=today)


def parse_month():
    m = request.args.get("month") or L.now().strftime("%Y-%m")
    y, mo = map(int, m.split("-"))
    return y, mo, m


@app.route("/admin/report")
@admin_required
def report():
    y, mo, ym = parse_month()
    data = L.month_report(y, mo)
    tot = {"salary": sum(r["emp"]["salary"] for r in data), "fine": sum(r["fine_sum"] for r in data),
           "ded": sum(r["deduction"] for r in data), "net": sum(r["net"] for r in data)}
    return render("report.html", data=data, ym=ym, tot=tot)


@app.route("/admin/report.csv")
@admin_required
def report_csv():
    y, mo, ym = parse_month()
    out = io.StringIO(); w = csv.writer(out)
    w.writerow(["Xodim", "Ish kuni", "Keldi", "Kech (marta)", "Kech (daqiqa)", "Kelmagan", "Uzrli", "Oylik", "Kech jarimasi", "Erta ketish jarimasi", "Kelmaganlik ushlanmasi", "Jami ushlanma", "Qo'lga"])
    for r in L.month_report(y, mo):
        w.writerow([r["emp"]["name"], r["work_days"], r["present"], r["late_count"], r["late_minutes"], r["absent"], r["excused"],
                    r["emp"]["salary"], r["fine_sum"], r["early_sum"], round(r["absent_ded"] + r["excused_ded"]), round(r["deduction"]), round(r["net"])])
    return Response("﻿" + out.getvalue(), mimetype="text/csv",
                    headers={"Content-Disposition": f"attachment; filename=hisobot-{ym}.csv"})


@app.route("/admin/employee/<int:eid>")
@admin_required
def emp_detail(eid):
    y, mo, ym = parse_month()
    c = L.db(); e = c.execute("SELECT * FROM employees WHERE id=?", (eid,)).fetchone(); c.close()
    if not e:
        return redirect("/admin/employees")
    return render("emp.html", r=L.employee_month(e, y, mo), ym=ym)


@app.route("/admin/waive/<int:aid>", methods=["POST"])
@admin_required
def waive(aid):
    c = L.db(); c.execute("UPDATE attendance SET fine=0 WHERE id=?", (aid,)); c.commit(); c.close()
    flash("Jarima bekor qilindi"); return redirect("/admin")


@app.route("/admin/employees")
@admin_required
def employees():
    c = L.db(); emps = c.execute("SELECT * FROM employees WHERE active=1 ORDER BY name").fetchall(); c.close()
    return render("employees.html", emps=emps, bot=L.settings()["bot_username"])


@app.route("/admin/employees/add", methods=["POST"])
@admin_required
def emp_add():
    f = request.form; c = L.db()
    c.execute("INSERT INTO employees(name,phone,salary,work_start,work_end,link_code,created) VALUES(?,?,?,?,?,?,?)",
              (f["name"].strip(), f["phone"].strip(), int(f["salary"] or 0), f.get("work_start") or None, f.get("work_end") or None,
               L.new_code(), L.now().isoformat(timespec="seconds")))
    c.commit(); c.close(); flash("Xodim qo'shildi"); return redirect("/admin/employees")


@app.route("/admin/employees/<int:eid>", methods=["POST"])
@admin_required
def emp_edit(eid):
    f = request.form; c = L.db()
    c.execute("UPDATE employees SET name=?, phone=?, salary=?, work_start=?, work_end=? WHERE id=?",
              (f["name"].strip(), f["phone"].strip(), int(f["salary"] or 0), f.get("work_start") or None, f.get("work_end") or None, eid))
    c.commit(); c.close(); flash("Saqlandi"); return redirect("/admin/employees")


@app.route("/admin/employees/<int:eid>/delete", methods=["POST"])
@admin_required
def emp_del(eid):
    c = L.db(); c.execute("UPDATE employees SET active=0 WHERE id=?", (eid,)); c.commit(); c.close()
    flash("Xodim o'chirildi (tarixi saqlanadi)"); return redirect("/admin/employees")


@app.route("/admin/absences")
@admin_required
def absences():
    c = L.db()
    rows = c.execute("SELECT a.*, e.name FROM absences a JOIN employees e ON e.id=a.employee_id ORDER BY (a.status='pending') DESC, a.day DESC LIMIT 200").fetchall()
    emps = c.execute("SELECT id,name FROM employees WHERE active=1 ORDER BY name").fetchall(); c.close()
    return render("absences.html", rows=rows, emps=emps)


@app.route("/admin/absences/<int:aid>/<act>", methods=["POST"])
@admin_required
def absence_decide(aid, act):
    bot.decide_absence(aid, "approved" if act == "ok" else "rejected")
    flash("Bajarildi"); return redirect("/admin/absences")


@app.route("/admin/absences/add", methods=["POST"])
@admin_required
def absence_add():
    f = request.form; c = L.db()
    c.execute("INSERT INTO absences(employee_id,day,reason,status,created) VALUES(?,?,?,'approved',?) "
              "ON CONFLICT(employee_id,day) DO UPDATE SET status='approved', reason=excluded.reason",
              (int(f["employee_id"]), f["day"], f.get("reason", ""), L.now().isoformat(timespec="seconds")))
    c.commit(); c.close(); flash("Qo'shildi"); return redirect("/admin/absences")


@app.route("/admin/settings", methods=["GET", "POST"])
@admin_required
def settings_page():
    if request.method == "POST":
        f = request.form
        for k in ["company_name", "work_start", "work_end", "grace_minutes", "fine_5", "fine_15", "fine_30", "fine_over",
                  "absent_multiplier", "absent_fine", "excused_deduct", "early_grace", "early_1h", "early_2h", "early_4h", "early_over", "reminder_minutes", "base_url", "qr_rotate_seconds", "admin_password"]:
            if k in f:
                L.set_setting(k, f[k].strip())
        L.set_setting("work_days", ",".join(f.getlist("wd")))
        token = f.get("bot_token", "").strip()
        L.set_setting("bot_token", token)
        L.set_setting("bot_username", bot.fetch_username(token) if token else "")
        if token:
            bot.start()
        flash("Sozlamalar saqlandi"); return redirect("/admin/settings")
    return render("settings.html")


def start_bot():
    token = L.settings()["bot_token"]
    if token:
        L.set_setting("bot_username", bot.fetch_username(token))
        bot.start()


_bot_pid = None
_bot_lock = threading.Lock()


@app.before_request
def ensure_bot():
    """Serverda botni so'rovlarga javob beradigan jarayonning o'zida ishga tushiradi.
    Import paytida ishga tushirilmaydi: gunicorn --preload bilan oqim worker jarayoniga o'tmaydi.
    Render /health ni darhol chaqiradi, shuning uchun bot server yoqilishi bilan ishlaydi."""
    global _bot_pid
    if IS_PROD and _bot_pid != os.getpid():
        with _bot_lock:
            if _bot_pid != os.getpid():
                _bot_pid = os.getpid()
                threading.Thread(target=start_bot, daemon=True).start()


if __name__ == "__main__":
    st = L.settings()
    start_bot()
    port = int(L.load_env().get("PORT", os.environ.get("PORT", 5000)))
    print(f"\n  Admin panel:  http://localhost:{port}/admin   (parol: {st['admin_password']})")
    print(f"  QR ekran:     http://localhost:{port}/display")
    print(f"  Telefon uchun: http://{lan_ip()}:{port}  (sozlamalarda 'Sayt manzili'ga yozing)\n")
    app.run(host="0.0.0.0", port=port, threaded=True)
