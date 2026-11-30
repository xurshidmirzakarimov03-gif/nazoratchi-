"""HTML shablonlar (Jinja2). Matnlar _('o'zbekcha matn') orqali tarjima qilinadi (i18n.py)."""

BASE = """<!doctype html><html lang="{{ lang }}"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>{{ s.company_name }}</title>
<link rel="icon" href="/static/logo_icon.png">
<script>(function(){var t;try{t=localStorage.getItem('theme')}catch(e){}
if(t!=='light'&&t!=='dark'){t=matchMedia('(prefers-color-scheme: dark)').matches?'dark':'light'}
document.documentElement.setAttribute('data-theme',t)})()</script>
<style>
:root{--bg:#eff4fc;--card:#fff;--tx:#0e1a3d;--mut:#5a6b8f;--bd:#d9e3f4;--pri:#1a45d6;--navy:#10139e;--cyan:#0fa3e6;
--grad:linear-gradient(135deg,#12149f 0%,#1767d4 55%,#0fa3e6 100%);--ok:#12945a;--bad:#d3314a;--warn:#d98a06;--soft:#e8effc}
:root[data-theme=dark]{--bg:#0a0f22;--card:#121a33;--tx:#e8edfb;--mut:#92a2c8;--bd:#24305a;--pri:#5b94ff;--navy:#8fb0ff;--soft:#1a2547}
*{box-sizing:border-box}body{margin:0;font:15px system-ui,Segoe UI,sans-serif;background:var(--bg);color:var(--tx);transition:background .2s,color .2s}
a{color:var(--pri);text-decoration:none}h2,h3{color:var(--navy);margin-top:0}
.top{position:sticky;top:0;z-index:20;background:var(--card);height:58px;padding:0 14px;display:flex;align-items:center;gap:10px;box-shadow:0 1px 0 var(--bd)}
.top::after{content:"";position:absolute;left:0;right:0;bottom:-3px;height:3px;background:var(--grad)}
.brand-link{display:flex;align-items:center;gap:10px;color:var(--tx)}.brand-link img{height:36px;width:auto}
.ttl{font-weight:700;font-size:18px;color:var(--navy);letter-spacing:.2px}.sp{flex:1}
.ib{background:transparent;color:var(--tx);border:0;border-radius:10px;width:40px;height:40px;padding:0;display:inline-flex;align-items:center;justify-content:center;cursor:pointer;font:inherit}
.ib:hover{background:var(--soft)}.ib svg{width:22px;height:22px;stroke:currentColor;fill:none;stroke-width:2;stroke-linecap:round;stroke-linejoin:round}
.seg{display:flex;gap:2px;background:var(--soft);border-radius:12px;padding:3px}
.seg .ib{width:34px;height:34px;border-radius:9px;color:var(--mut);font-size:12px;font-weight:700}
.seg .ib.act{background:var(--grad);color:#fff}.seg .ib.lng{width:38px}
.drawer{position:fixed;top:0;left:0;bottom:0;width:272px;max-width:82vw;background:var(--card);z-index:40;
transform:translateX(-100%);transition:transform .25s ease;display:flex;flex-direction:column;padding:14px 10px}
body.menu-open .drawer{transform:none;box-shadow:0 0 40px rgba(8,12,60,.4)}
.ov{position:fixed;inset:0;background:rgba(8,12,50,.5);z-index:30;opacity:0;pointer-events:none;transition:opacity .25s}
body.menu-open .ov{opacity:1;pointer-events:auto}
.drawer .brand{display:flex;align-items:center;gap:10px;padding:6px 12px 16px;font-weight:700;font-size:18px;color:var(--navy)}.drawer .brand img{height:40px}
.drawer a{display:flex;align-items:center;gap:12px;padding:11px 12px;border-radius:10px;color:var(--tx);margin-bottom:2px}
.drawer a:hover{background:var(--soft)}.drawer a.on{background:var(--grad);color:#fff}
.drawer a svg{width:20px;height:20px;stroke:currentColor;fill:none;stroke-width:2;stroke-linecap:round;stroke-linejoin:round}
.drawer hr{border:0;border-top:1px solid var(--bd);width:100%;margin:10px 0}
main{max-width:1100px;margin:0 auto;padding:18px 16px}
.card{background:var(--card);border:1px solid var(--bd);border-radius:14px;padding:16px;margin-bottom:16px;overflow-x:auto;box-shadow:0 1px 3px rgba(16,19,158,.05)}
table{border-collapse:collapse;width:100%}th,td{padding:9px 10px;border-bottom:1px solid var(--bd);text-align:left;white-space:nowrap}
th{color:var(--mut);font-weight:600;font-size:13px}
input,select,textarea{padding:9px 11px;border:1px solid var(--bd);border-radius:9px;background:var(--bg);color:var(--tx);font:inherit;max-width:100%}
input:focus,select:focus{outline:2px solid var(--cyan);outline-offset:0}
button,.btn{background:var(--grad);color:#fff;border:0;border-radius:9px;padding:9px 15px;font:inherit;font-weight:600;cursor:pointer;display:inline-block;transition:filter .15s,transform .05s}
button:hover,.btn:hover{filter:brightness(1.1)}button:active{transform:translateY(1px)}button:disabled{opacity:.5;cursor:default}
button.sec,.btn.sec{background:var(--soft);color:var(--navy)}button.bad{background:var(--bad)}button.ok{background:var(--ok)}
.tag{padding:2px 9px;border-radius:99px;font-size:12px;color:#fff;font-weight:600}.t-vaqtida{background:var(--ok)}.t-kech{background:var(--warn)}
.t-kelmagan{background:var(--bad)}.t-uzrli{background:#6a5ae0}.t-kutilmoqda{background:var(--mut)}
.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:12px}
.stat{background:var(--card);border:1px solid var(--bd);border-left:4px solid var(--cyan);border-radius:12px;padding:14px;color:var(--mut)}
.stat b{font-size:26px;display:block;color:var(--navy)}
.flash{background:var(--soft);color:var(--navy);padding:10px 14px;border-radius:10px;margin-bottom:14px;border-left:4px solid var(--pri)}
label{display:block;margin:10px 0 4px;color:var(--mut);font-size:13px}.row{display:flex;gap:10px;flex-wrap:wrap;align-items:end}
</style></head><body>
<header class="top">
{% if admin %}<button class="ib" onclick="toggleMenu()" aria-label="{{ _('Menyu') }}"><svg viewBox="0 0 24 24"><path d="M3 6h18M3 12h18M3 18h18"/></svg></button>{% endif %}
<a class="brand-link" href="/admin"><img src="/static/logo_icon.png" alt=""><span class="ttl">{{ s.company_name }}</span></a><span class="sp"></span>
<div class="seg"><button class="ib lng {{ 'act' if lang=='uz' }}" onclick="setLang('uz')">UZ</button><button class="ib lng {{ 'act' if lang=='ru' }}" onclick="setLang('ru')">RU</button></div>
<div class="seg"><button class="ib" id="th-light" onclick="setTheme('light')" aria-label="{{ _('Kunduzgi rejim') }}" title="{{ _('Kunduzgi rejim') }}"><svg viewBox="0 0 24 24"><circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M2 12h2M20 12h2M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4"/></svg></button>
<button class="ib" id="th-dark" onclick="setTheme('dark')" aria-label="{{ _('Tungi rejim') }}" title="{{ _('Tungi rejim') }}"><svg viewBox="0 0 24 24"><path d="M21 12.8A9 9 0 1 1 11.2 3a7 7 0 0 0 9.8 9.8z"/></svg></button></div>
</header>
{% if admin %}<div class="ov" onclick="toggleMenu()"></div>
<aside class="drawer"><div class="brand"><img src="/static/logo_icon.png" alt="">{{ s.company_name }}</div>
{% for u,t,ic in [('/admin','Bugun','<rect x="3" y="4" width="18" height="17" rx="2"/><path d="M8 2v4M16 2v4M3 10h18"/>'),
('/admin/report','Oylik hisobot','<path d="M4 20V10M10 20V4M16 20v-7M22 20H2"/>'),
('/admin/employees','Xodimlar','<circle cx="9" cy="8" r="4"/><path d="M2 21c0-4 3-6 7-6s7 2 7 6M17 4a4 4 0 0 1 0 8M22 21c0-3-2-5-4-5.6"/>'),
('/admin/absences','Kelolmaslik so\\'rovlari','<path d="M4 4h16v13H8l-4 4z"/>'),
('/admin/settings','Sozlamalar','<circle cx="12" cy="12" r="3"/><path d="M12 2v3M12 19v3M2 12h3M19 12h3M4.9 4.9l2.1 2.1M17 17l2.1 2.1M4.9 19.1L7 17M17 7l2.1-2.1"/>')] %}
<a href="{{u}}" class="{{ 'on' if request.path==u else '' }}"><svg viewBox="0 0 24 24">{{ ic|safe }}</svg>{{ _(t) }}</a>{% endfor %}
<hr><a href="/display" target="_blank"><svg viewBox="0 0 24 24"><path d="M3 3h7v7H3zM14 3h7v7h-7zM3 14h7v7H3zM14 14h3v3h-3zM20 14v3M14 20h3M20 20v1"/></svg>{{ _('QR ekran') }}</a>
<a href="/admin/logout"><svg viewBox="0 0 24 24"><path d="M9 21H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h4M16 17l5-5-5-5M21 12H9"/></svg>{{ _('Chiqish') }}</a></aside>{% endif %}
<script>
function setTheme(t){document.documentElement.setAttribute('data-theme',t);try{localStorage.setItem('theme',t)}catch(e){}mark()}
function mark(){var t=document.documentElement.getAttribute('data-theme');document.getElementById('th-light').classList.toggle('act',t==='light');document.getElementById('th-dark').classList.toggle('act',t==='dark')}
function setLang(l){location.href='/lang/'+l}
function toggleMenu(){document.body.classList.toggle('menu-open')}
document.addEventListener('keydown',function(e){if(e.key==='Escape')document.body.classList.remove('menu-open')});
mark();
</script>
<main>{% for m in get_flashed_messages() %}<div class="flash">{{m}}</div>{% endfor %}{% block body %}{% endblock %}</main></body></html>"""

LOGIN = """{% extends 'base' %}{% block body %}<div class="card" style="max-width:380px;margin:50px auto;text-align:center">
<img src="/static/logo_full.jpg" alt="" style="width:230px;max-width:100%;margin-bottom:10px;background:#fff;border-radius:14px;padding:8px">
<h2>{{ _('Administrator kirishi') }}</h2><form method="post" style="text-align:left"><label>{{ _('Parol') }}</label><input type="password" name="password" autofocus style="width:100%">
<br><br><button style="width:100%">{{ _('Kirish') }}</button></form></div>{% endblock %}"""

DISPLAY = """<!doctype html><html lang="{{ lang }}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>QR — {{ s.company_name }}</title><link rel="icon" href="/static/logo_icon.png"><style>
body{margin:0;min-height:100vh;display:flex;align-items:center;justify-content:center;
background:radial-gradient(circle at 20% 15%,#1767d4 0,transparent 45%),radial-gradient(circle at 85% 90%,#0fa3e6 0,transparent 40%),#10139e;
color:#fff;font-family:system-ui,Segoe UI,sans-serif;text-align:center;padding:16px}
.card{background:#fff;color:#10139e;border-radius:28px;padding:clamp(16px,3vmin,32px);box-shadow:0 30px 80px rgba(5,8,70,.5);width:min(92vw,560px)}
.card img.logo{width:auto;max-width:70%;max-height:14vh}.card img.qr{width:min(100%,52vh);display:block;margin:6px auto 0}
#clock{font-size:clamp(28px,5vw,48px);font-weight:700;font-variant-numeric:tabular-nums;margin:4px 0}
p{margin:6px 0 0;color:#4a5a86;font-size:clamp(14px,2vw,18px)}
.lang{position:fixed;top:12px;right:12px;display:flex;gap:6px}.lang a{color:#fff;background:rgba(255,255,255,.18);padding:6px 12px;border-radius:9px;text-decoration:none;font-weight:700;font-size:13px}
.lang a.on{background:#fff;color:#10139e}</style></head><body>
<div class="lang"><a href="/lang/uz" class="{{ 'on' if lang=='uz' }}">UZ</a><a href="/lang/ru" class="{{ 'on' if lang=='ru' }}">RU</a></div>
<div class="card"><img class="logo" src="/static/logo_full.jpg" alt="{{ s.company_name }}"><img id="q" class="qr" src="/qr.png?r=0" alt="QR">
<div id="clock"></div><p>{{ _('Kelganda va ketganda QR kodni telefoningiz bilan skanerlang') }}</p></div>
<script>
let n=0;setInterval(()=>{document.getElementById('q').src='/qr.png?r='+(++n)},{{ (rot*1000/2)|int }});
setInterval(()=>{document.getElementById('clock').textContent=new Date().toLocaleTimeString('uz',{hour12:false})},500);
</script></body></html>"""

SCAN = """<!doctype html><html lang="{{ lang }}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{{ s.company_name }}</title><link rel="icon" href="/static/logo_icon.png"><style>
body{margin:0;font-family:system-ui,Segoe UI,sans-serif;min-height:100vh;display:flex;align-items:center;justify-content:center;padding:14px;
background:radial-gradient(circle at 15% 10%,#1767d4 0,transparent 45%),radial-gradient(circle at 90% 95%,#0fa3e6 0,transparent 40%),#10139e;color:#10139e}
.b{width:min(430px,100%);background:#fff;border-radius:24px;padding:24px;text-align:center;box-shadow:0 30px 70px rgba(5,8,70,.5)}
.b img{width:min(60%,230px)}#clock{font-size:34px;font-weight:700;font-variant-numeric:tabular-nums}
input,button{width:100%;padding:15px;border-radius:14px;font-size:17px;margin-top:12px;font-family:inherit}
input{border:1.5px solid #c9d6ee;color:#10139e;background:#f4f7fd}
button{border:0;color:#fff;font-weight:700;cursor:pointer}button:disabled{opacity:.4}
.in{background:linear-gradient(135deg,#1767d4,#0fa3e6)}.out{background:linear-gradient(135deg,#10139e,#1767d4)}
.msg{padding:14px;border-radius:14px;margin-top:14px;font-size:16px}.good{background:#d8f5e6;color:#0b5a37}.err{background:#fde0e5;color:#8b1d31}.warn{background:#fdecc8;color:#7a4a00}
.lang{position:fixed;top:12px;right:12px;display:flex;gap:6px}.lang a{color:#fff;background:rgba(255,255,255,.18);padding:6px 12px;border-radius:9px;text-decoration:none;font-weight:700;font-size:13px}
.lang a.on{background:#fff;color:#10139e}h3{margin:14px 0 0;font-size:22px}</style></head><body>
<div class="lang"><a href="/lang/uz?next={{ request.full_path|urlencode }}" class="{{ 'on' if lang=='uz' }}">UZ</a><a href="/lang/ru?next={{ request.full_path|urlencode }}" class="{{ 'on' if lang=='ru' }}">RU</a></div>
<div class="b"><img src="/static/logo_full.jpg" alt="{{ s.company_name }}"><div id="clock"></div>
{% if not ok %}<div class="msg err">{{ _('QR kod eskirgan. Ekrandagi QR kodni qaytadan skanerlang.') }}</div>{% else %}
<div id="load" style="margin-top:16px;opacity:.7">{{ _('Yuklanmoqda…') }}</div>
<div id="bind" style="display:none"><p>{{ _("Birinchi marta kiryapsiz. Tizimda ro'yxatdan o'tgan telefon raqamingizni kiriting:") }}</p>
<input id="phone" type="tel" placeholder="+998 90 123 45 67"><button class="in" onclick="bind()">{{ _('Davom etish') }}</button></div>
<div id="main" style="display:none"><h3 id="who"></h3>
<button class="in" id="bin" onclick="go('in')">✅ {{ _('Keldim') }}</button><button class="out" id="bout" onclick="go('out')">🚪 {{ _('Ketdim') }}</button>
<p><a href="#" onclick="forget();return false" style="color:#6b7aa3;font-size:13px">{{ _('Bu men emasman') }}</a></p></div>
<div id="res"></div>{% endif %}</div>
<script>
const T={{ token|tojson }};const $=id=>document.getElementById(id);
const HELLO={{ _('Salom, {name}!')|tojson }};
const DONE={{ _('Bugun kelish va ketish belgilangan. Rahmat!')|tojson }};
const INN={{ _('Siz kelgansiz. Ketayotganda "Ketdim" ni bosing.')|tojson }};
let DEV='';try{DEV=localStorage.getItem('dev')||''}catch(e){}
setInterval(()=>{$('clock').textContent=new Date().toLocaleTimeString('uz',{hour12:false})},500);
async function post(u,b){const r=await fetch(u,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({t:T,dev:DEV,...b})});return r.json()}
function msg(text,cls){const el=$('res');el.className='msg '+cls;el.textContent=text}
function show(d){$('load').style.display='none';$('bind').style.display='none';$('main').style.display='block';
$('who').textContent=HELLO.replace('{name}',d.name);
$('bin').disabled=d.state!=='none';$('bout').disabled=d.state!=='in';
if(d.state==='done')msg(DONE,'good');else if(d.state==='in')msg(INN,'good')}
function needBind(){$('load').style.display='none';$('main').style.display='none';$('bind').style.display='block'}
async function init(){if(!$('load'))return;if(!DEV){needBind();return}
const d=await post('/scan/whoami',{});if(d.ok)show(d);else{DEV='';needBind()}}
async function bind(){const p=$('phone').value.trim();if(!p){return}
const d=await post('/scan/bind',{phone:p});if(!d.ok){msg(d.msg,'err');return}
DEV=d.dev;try{localStorage.setItem('dev',DEV)}catch(e){}$('res').textContent='';$('res').className='';show(d)}
function forget(){try{localStorage.removeItem('dev')}catch(e){}DEV='';$('res').textContent='';$('res').className='';needBind()}
async function go(kind){const d=await post('/scan/act',{kind});msg(d.msg,d.ok?(d.late?'warn':'good'):'err');
if(d.ok){$('bin').disabled=true;$('bout').disabled=true}}
init();
</script></body></html>"""

DASH = """{% extends 'base' %}{% block body %}
<div class="grid" style="margin-bottom:16px">
<div class="stat"><span>{{ _('Jami xodim') }}</span><b>{{ total }}</b></div><div class="stat"><span>{{ _('Keldi') }}</span><b>{{ came }}</b></div>
<div class="stat"><span>{{ _('Kech qoldi') }}</span><b>{{ lates }}</b></div><div class="stat"><span>{{ _('Kelmadi') }}</span><b>{{ missing }}</b></div>
<div class="stat"><span>{{ _("Kutilayotgan so'rov") }}</span><b><a href="/admin/absences">{{ pending }}</a></b></div></div>
<div class="card"><h3>{{ _('Bugun') }} — {{ today }}</h3><table><tr><th>{{ _('Xodim') }}</th><th>{{ _('Holat') }}</th><th>{{ _('Keldi') }}</th><th>{{ _('Ketdi') }}</th><th>{{ _('Kechikish') }}</th><th>{{ _('Jarima') }}</th><th></th></tr>
{% for r in rows %}<tr><td><a href="/admin/employee/{{r.e.id}}">{{r.e.name}}</a></td><td><span class="tag t-{{r.status}}">{{ _(r.status) }}</span></td>
<td>{{ r.a.check_in[:5] if r.a else '' }}</td><td>{{ (r.a.check_out or '')[:5] if r.a else '' }}</td>
<td>{{ (r.a.late_minutes ~ _(' daq')) if r.a and r.a.late_minutes else '' }}</td><td>{{ money(r.a.fine) if r.a and r.a.fine else '' }}</td>
<td>{% if r.a and r.a.fine %}<form method="post" action="/admin/waive/{{r.a.id}}" style="margin:0"><button class="sec">{{ _('Jarimani bekor qilish') }}</button></form>{% endif %}</td></tr>{% endfor %}</table></div>
{% endblock %}"""

REPORT = """{% extends 'base' %}{% block body %}
<form class="row" style="margin-bottom:12px"><div><label>{{ _('Oy') }}</label><input type="month" name="month" value="{{ ym }}"></div><button>{{ _("Ko'rsatish") }}</button>
<a class="btn sec" href="/admin/report.csv?month={{ ym }}">{{ _('CSV yuklab olish') }}</a></form>
<div class="card"><table><tr><th>{{ _('Xodim') }}</th><th>{{ _('Ish kuni') }}</th><th>{{ _('Keldi') }}</th><th>{{ _('Kech (marta)') }}</th><th>{{ _('Kech (daq)') }}</th><th>{{ _('Kelmagan') }}</th><th>{{ _('Uzrli') }}</th>
<th>{{ _('Oylik') }}</th><th>{{ _('Kech jarimasi') }}</th><th>{{ _('Erta ketish') }}</th><th>{{ _('Kelmaganlik') }}</th><th>{{ _('Jami ushlanma') }}</th><th>{{ _("Qo'lga") }}</th></tr>
{% for r in data %}<tr><td><a href="/admin/employee/{{r.emp.id}}?month={{ym}}">{{r.emp.name}}</a></td><td>{{r.work_days}}</td><td>{{r.present}}</td>
<td>{{r.late_count}}</td><td>{{r.late_minutes}}</td><td>{{r.absent}}</td><td>{{r.excused}}</td><td>{{money(r.emp.salary)}}</td><td>{{money(r.fine_sum)}}</td><td>{{money(r.early_sum)}}</td>
<td>{{money(r.absent_ded + r.excused_ded)}}</td><td>{{money(r.deduction)}}</td><td><b>{{money(r.net)}}</b></td></tr>{% endfor %}
<tr><th colspan="7">{{ _('Jami') }}</th><th>{{money(tot.salary)}}</th><th>{{money(tot.fine)}}</th><th></th><th></th><th>{{money(tot.ded)}}</th><th>{{money(tot.net)}}</th></tr></table></div>{% endblock %}"""

EMP_DETAIL = """{% extends 'base' %}{% block body %}
<h2>{{ r.emp.name }}</h2>
<form class="row"><div><label>{{ _('Oy') }}</label><input type="month" name="month" value="{{ ym }}"></div><button>{{ _("Ko'rsatish") }}</button></form><br>
<div class="grid" style="margin-bottom:16px"><div class="stat"><span>{{ _('Keldi') }}</span><b>{{r.present}}</b></div><div class="stat"><span>{{ _('Kech') }}</span><b>{{r.late_count}}</b></div>
<div class="stat"><span>{{ _('Kelmagan') }}</span><b>{{r.absent}}</b></div><div class="stat"><span>{{ _('Ushlanma') }}</span><b style="font-size:18px">{{money(r.deduction)}}</b></div>
<div class="stat"><span>{{ _("Qo'lga") }}</span><b style="font-size:18px">{{money(r.net)}}</b></div></div>
<div class="card"><table><tr><th>{{ _('Sana') }}</th><th>{{ _('Holat') }}</th><th>{{ _('Keldi') }}</th><th>{{ _('Ketdi') }}</th><th>{{ _('Kechikish') }}</th><th>{{ _('Jarima') }}</th><th>{{ _('Erta ketish') }}</th><th>{{ _('Izoh') }}</th></tr>
{% for d in r.rows %}<tr><td>{{d.day}}</td><td>{% if d.status %}<span class="tag t-{{d.status}}">{{ _(d.status) }}</span>{% endif %}</td>
<td>{{ d.att.check_in[:5] if d.att else '' }}</td><td>{{ (d.att.check_out or '')[:5] if d.att else '' }}</td>
<td>{{ (d.att.late_minutes ~ _(' daq')) if d.att and d.att.late_minutes else '' }}</td><td>{{ money(d.att.fine) if d.att and d.att.fine else '' }}</td>
<td>{{ (d.att.early_minutes ~ _(' daq') ~ ', ' ~ money(d.att.early_fine)) if d.att and d.att.early_fine else '' }}</td>
<td>{{ d.abs.reason if d.abs else '' }}</td></tr>{% endfor %}</table></div>{% endblock %}"""

EMPLOYEES = """{% extends 'base' %}{% block body %}
<div class="card"><h3>{{ _('Yangi xodim') }}</h3><form method="post" action="/admin/employees/add" class="row">
<div><label>{{ _('Ism familiya') }}</label><input name="name" required></div><div><label>{{ _('Telefon raqami') }}</label><input name="phone" type="tel" placeholder="+998901234567" required></div>
<div><label>{{ _("Oylik (so'm)") }}</label><input name="salary" type="number" min="0" required></div>
<div><label>{{ _('Ish boshlanishi (ixtiyoriy)') }}</label><input name="work_start" type="time"></div><div><label>{{ _('Ish tugashi (ixtiyoriy)') }}</label><input name="work_end" type="time"></div>
<button>{{ _("Qo'shish") }}</button></form></div>
<div class="card"><table><tr><th>{{ _('Ism') }}</th><th>{{ _('Telefon') }}</th><th>{{ _('Oylik') }}</th><th>{{ _('Ish vaqti') }}</th><th>{{ _('Telegram') }}</th><th></th></tr>
{% for e in emps %}<tr><form method="post" action="/admin/employees/{{e.id}}">
<td><input name="name" value="{{e.name}}"></td><td><input name="phone" type="tel" value="{{e.phone or ''}}" style="width:150px" required></td><td><input name="salary" type="number" value="{{e.salary}}" style="width:120px"></td>
<td><input name="work_start" type="time" value="{{e.work_start or ''}}"> <input name="work_end" type="time" value="{{e.work_end or ''}}"></td>
<td>{{ _('✅ ulangan') if e.telegram_id else '—' }}</td>
<td><button>{{ _('Saqlash') }}</button> <button class="bad" formaction="/admin/employees/{{e.id}}/delete" onclick="return confirm({{ _("O'chirilsinmi?")|tojson|forceescape }})">{{ _("O'chirish") }}</button></td></form></tr>{% endfor %}</table></div>
{% endblock %}"""

ABSENCES = """{% extends 'base' %}{% block body %}
<div class="card"><h3>{{ _("Qo'lda kelolmaslikni qo'shish") }}</h3><form method="post" action="/admin/absences/add" class="row">
<div><label>{{ _('Xodim') }}</label><select name="employee_id">{% for e in emps %}<option value="{{e.id}}">{{e.name}}</option>{% endfor %}</select></div>
<div><label>{{ _('Sana') }}</label><input type="date" name="day" required></div><div><label>{{ _('Sabab') }}</label><input name="reason"></div><button>{{ _("Tasdiqlangan holda qo'shish") }}</button></form></div>
<div class="card"><table><tr><th>{{ _('Sana') }}</th><th>{{ _('Xodim') }}</th><th>{{ _('Sabab') }}</th><th>{{ _('Holat') }}</th><th></th></tr>
{% for a in rows %}<tr><td>{{a.day}}</td><td>{{a.name}}</td><td>{{a.reason}}</td><td>{{ _(ST[a.status]) }}</td><td>
{% if a.status!='approved' %}<form method="post" action="/admin/absences/{{a.id}}/ok" style="display:inline"><button class="ok">{{ _('Tasdiqlash') }}</button></form>{% endif %}
{% if a.status!='rejected' %}<form method="post" action="/admin/absences/{{a.id}}/no" style="display:inline"><button class="bad">{{ _('Rad etish') }}</button></form>{% endif %}</td></tr>{% endfor %}</table></div>{% endblock %}"""

SETTINGS = """{% extends 'base' %}{% block body %}<form method="post">
<div class="card"><h3>{{ _('Umumiy') }}</h3><div class="row"><div><label>{{ _('Kompaniya nomi') }}</label><input name="company_name" value="{{s.company_name}}"></div>
<div><label>{{ _('Ish boshlanishi') }}</label><input type="time" name="work_start" value="{{s.work_start}}"></div>
<div><label>{{ _('Ish tugashi') }}</label><input type="time" name="work_end" value="{{s.work_end}}"></div>
<div><label>{{ _('Imtiyozli daqiqa (kechikish hisobga olinmaydi)') }}</label><input type="number" name="grace_minutes" value="{{s.grace_minutes}}"></div></div>
<label>{{ _('Ish kunlari') }}</label>{% for i,n in [(1,'Du'),(2,'Se'),(3,'Chor'),(4,'Pay'),(5,'Ju'),(6,'Sha'),(7,'Yak')] %}
<label style="display:inline-block;margin-right:12px;color:inherit"><input type="checkbox" name="wd" value="{{i}}" {{ 'checked' if i|string in s.work_days.split(',') }}> {{ _(n) }}</label>{% endfor %}</div>
<div class="card"><h3>{{ _("Kechikish jarimalari (so'm)") }}</h3><p style="color:var(--mut)">{{ _("Imtiyozli daqiqagacha (yuqorida, standart 5) jarima yo'q.") }}</p><div class="row">
<input type="hidden" name="fine_5" value="{{s.fine_5}}">
<div><label>{{ _('Imtiyozdan keyin 15 daqiqagacha') }}</label><input type="number" name="fine_15" value="{{s.fine_15}}"></div>
<div><label>{{ _('16–30 daqiqagacha') }}</label><input type="number" name="fine_30" value="{{s.fine_30}}"></div>
<div><label>{{ _("30 daqiqadan ko'p") }}</label><input type="number" name="fine_over" value="{{s.fine_over}}"></div></div></div>
<div class="card"><h3>{{ _("Erta ketish jarimalari (so'm)") }}</h3><div class="row">
<div><label>{{ _('Imtiyozli daqiqa') }}</label><input type="number" name="early_grace" value="{{s.early_grace}}"></div>
<div><label>{{ _('1 soatgacha') }}</label><input type="number" name="early_1h" value="{{s.early_1h}}"></div>
<div><label>{{ _('2 soatgacha') }}</label><input type="number" name="early_2h" value="{{s.early_2h}}"></div>
<div><label>{{ _('4 soatgacha') }}</label><input type="number" name="early_4h" value="{{s.early_4h}}"></div>
<div><label>{{ _("4 soatdan ko'p") }}</label><input type="number" name="early_over" value="{{s.early_over}}"></div></div></div>
<div class="card"><h3>{{ _('Kelmaslik') }}</h3><div class="row">
<div><label>{{ _("Uzrsiz kelmagan kun jarimasi (so'm)") }}</label><input type="number" name="absent_fine" value="{{s.absent_fine}}"></div>
<div><label>{{ _('Kelmagan kun uchun kunlik oylikning necha barobari ushlanadi') }}</label><input type="number" step="0.1" name="absent_multiplier" value="{{s.absent_multiplier}}"></div>
<div><label>{{ _('Uzrli kun uchun ham kunlik oylik ushlansinmi?') }}</label><select name="excused_deduct"><option value="0" {{ 'selected' if s.excused_deduct=='0' }}>{{ _("Yo'q (ushlanmaydi)") }}</option><option value="1" {{ 'selected' if s.excused_deduct=='1' }}>{{ _('Ha') }}</option></select></div>
<div><label>{{ _('Eslatma (ish boshlanganidan keyin, daqiqa)') }}</label><input type="number" name="reminder_minutes" value="{{s.reminder_minutes}}"></div></div></div>
<div class="card"><h3>{{ _('QR va Telegram') }}</h3><div class="row">
<div><label>{{ _('Sayt manzili (telefon ochadigan) — masalan http://192.168.1.5:5000') }}</label><input name="base_url" value="{{s.base_url}}" style="width:340px"></div>
<div><label>{{ _('QR yangilanish (soniya)') }}</label><input type="number" name="qr_rotate_seconds" value="{{s.qr_rotate_seconds}}"></div>
<div><label>{{ _('Telegram bot tokeni (@BotFather)') }}</label><input name="bot_token" value="{{s.bot_token}}" style="width:340px"></div>
<div><label>{{ _('Admin paroli (veb va botda /admin PAROL)') }}</label><input name="admin_password" value="{{s.admin_password}}"></div></div>
<p style="color:var(--mut)">{{ _('Bot: ') }}{{ '@' ~ s.bot_username if s.bot_username else _('ulanmagan') }}. {{ _("Administrator botga /admin PAROL yozsa, kelolmaslik so'rovlari unga keladi.") }}</p></div>
<button>{{ _('Saqlash') }}</button></form>{% endblock %}"""

TEMPLATES = {"base": BASE, "login.html": LOGIN, "display.html": DISPLAY, "scan.html": SCAN, "dash.html": DASH,
             "report.html": REPORT, "emp.html": EMP_DETAIL, "employees.html": EMPLOYEES, "absences.html": ABSENCES,
             "settings.html": SETTINGS}
