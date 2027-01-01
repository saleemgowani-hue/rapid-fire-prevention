"""Rapid Fire Prevention - fire extinguisher business management (SSG Softech Solution)."""
import base64, datetime as dt, importlib, io, os, re, sys, threading, time, urllib.parse
import altair as alt, pandas as pd, pypdfium2 as pdfium
import streamlit as st
from PIL import Image, ImageOps


@st.cache_resource
def _lock():
    return threading.Lock()


def load():
    """GitHub par update aane ke baad Streamlit kabhi purani file memory me rakhta hai. Koi bhi file badli ho to sab dobara padho."""
    names = ("calc", "db", "demo", "docs", "reports")      # jo doosre par tika hai wo baad me
    stamp = tuple(os.stat(os.path.join(os.path.dirname(os.path.abspath(__file__)), n + ".py")).st_mtime_ns for n in names)
    if any(getattr(sys.modules.get(n), "_stamp", None) != stamp for n in names):
        importlib.invalidate_caches()
        for n in names:
            importlib.reload(sys.modules[n]) if n in sys.modules else importlib.import_module(n)
        for n in names:
            sys.modules[n]._stamp = stamp
    return [sys.modules[n] for n in names]


with _lock():
    calc, db, demo, docs, R = load()
d_, ddmm, inr, qty, r2 = calc.d_, calc.ddmm, calc.inr, calc.qty, calc.r2

st.set_page_config("Rapid Fire Prevention", "logo.png", layout="wide")
MENU = {"dashboard": "#7F1D1D", "due": "#B91C1C", "invoice": "#C2410C", "challan": "#9A3412", "certificate": "#15803D", "quotation": "#4D7C0F", "job": "#0F766E", "payment": "#0E7490", "tags": "#B45309", "training": "#4F46E5", "signature": "#0369A1",
        "customer": "#1D4ED8", "register": "#4338CA", "amc": "#6D28D9", "stock": "#7E22CE", "purchase": "#A21CAF", "expense": "#BE185D", "backup": "#047857", "report": "#334155", "settings": "#475569"}
NAV = "[data-testid=stSidebarNavLink]"
COLORS = ["#B91C1C", "#1D4ED8", "#7E22CE", "#C2410C", "#0F766E", "#4338CA", "#15803D", "#0E7490", "#BE185D", "#92400E", "#A21CAF", "#9F1239", "#166534", "#334155", "#B45309", "#4F46E5"]
KPIS = [("#C2410C", "#F0672A"), ("#166534", "#22A05A"), ("#9F1239", "#E0365F"), ("#6D28D9", "#9A5BF5"), ("#1E40AF", "#3B82F6"), ("#0F766E", "#14A396"), ("#A21CAF", "#D946CF"), ("#92400E", "#C98212")]
PILLS = ["#1D4ED8", "#0F766E", "#15803D", "#C2410C", "#7E22CE", "#BE185D"]
st.html("<style>" + f"""
.block-container{{padding-top:2.6rem;max-width:1200px}}
{NAV}{{background:#7F1D1D!important;border-radius:8px;margin:2px 0;padding:.4rem .7rem}} {NAV} *{{color:#fff!important;font-weight:600}}
{NAV}[aria-current=page]{{box-shadow:0 0 0 2px #fff,0 0 0 4px #F59E0B}}
[data-testid=stMetric]{{background:#fff;border:1px solid #E7E0DA;border-left:4px solid #C62828;border-radius:8px;padding:.6rem .8rem}}
[data-testid=stMetricValue]{{font-size:1.4rem}}
[class*=st-key-row_]{{border-bottom:1px solid #E7E0DA;padding:.35rem 0 .5rem}}
@media(max-width:640px){{.st-key-kpi [data-testid=stHorizontalBlock]{{flex-wrap:wrap;gap:.6rem}} .st-key-kpi [data-testid=stColumn]{{min-width:calc(50% - .4rem)!important;flex:1 1 calc(50% - .4rem)!important}}}}
[class*=st-key-tot]{{background:#FFF6EE;border-radius:8px;padding:.6rem 1rem}}
""" + "".join(f"{NAV}[href$='/{k}']{{background:{c}!important}}" for k, c in MENU.items())
        + "".join(f"[class*=st-key-rep{i}_] button{{background:{c}!important}}" for i, c in enumerate(COLORS))
        + "".join(f".st-key-dash_{k} button{{background:{MENU[p]}!important}}" for k, p in (("invoice", "invoice"), ("challan", "challan"), ("cert", "certificate"), ("payment", "payment"), ("backup", "backup"), ("quote", "quotation"), ("job", "job"), ("tags", "tags"), ("training", "training")))
        + "".join(f"[class*=st-key-pick_] button[role=radio]:nth-of-type({i}){{background:{c}!important}}" for i, c in enumerate(PILLS, 1))
        + "".join(f".st-key-kpi{i} button{{background:linear-gradient(135deg,{a} 35%,{b})!important}}" for i, (a, b) in enumerate(KPIS)) + """
[class*=st-key-kpi] [data-testid=stButton] button{color:#fff!important;border:0!important;border-radius:16px;min-height:112px;justify-content:flex-start;padding:.8rem .75rem;box-shadow:0 4px 12px #0003;position:relative;overflow:hidden;transition:transform .15s,box-shadow .15s}
[class*=st-key-kpi] [data-testid=stButton] button::after{content:"";position:absolute;right:-28px;top:-28px;width:96px;height:96px;border-radius:50%;background:#ffffff24}
[class*=st-key-kpi] [data-testid=stButton] button:hover{transform:translateY(-3px);box-shadow:0 8px 18px #0004}
[class*=st-key-kpi] [data-testid=stButton] button:focus-visible{outline:3px solid #F59E0B;outline-offset:2px}
[class*=st-key-kpi] button *{color:#fff!important;text-align:left}
[class*=st-key-kpi] button>div,[class*=st-key-kpi] button>div>span{justify-content:flex-start;width:100%;gap:.55rem}
[class*=st-key-kpi] button [data-testid=stIconMaterial]{font-size:1.4rem!important;background:#ffffff2e;border-radius:10px;padding:.4rem;width:auto!important;height:auto!important;line-height:1;overflow:visible;flex:none}
[class*=st-key-kpi] button span:has(>[data-testid=stIconMaterial]){width:auto!important;height:auto!important;flex:none!important;margin:0!important}
[class*=st-key-kpi] button p{font-size:.86rem;line-height:1.5;font-weight:600;white-space:normal;overflow:visible}
[class*=st-key-kpi] button strong{font-size:1.28rem;font-weight:700;white-space:nowrap}
@media(max-width:640px){[class*=st-key-kpi] [data-testid=stButton] button{min-height:104px;padding:.7rem}
[class*=st-key-kpi] button p{font-size:.8rem} [class*=st-key-kpi] button strong{font-size:1.08rem}
[class*=st-key-kpi] button [data-testid=stIconMaterial]{font-size:1.15rem!important;padding:.35rem}
[class*=st-key-kpi] button>div,[class*=st-key-kpi] button>div>span{gap:.5rem}}
[class*=st-key-rep] [data-testid=stButton] button,[class*=st-key-dash_] button,[class*=st-key-pick_] button[role=radio]{color:#fff!important;border:0!important;font-weight:600;box-shadow:0 1px 4px #0003}
[class*=st-key-rep] [data-testid=stButton] button *,[class*=st-key-dash_] button *,[class*=st-key-pick_] button[role=radio] *{color:#fff!important}
[class*=st-key-rep] [data-testid=stButton] button:hover,[class*=st-key-dash_] button:hover,[class*=st-key-pick_] button[role=radio]:hover{filter:brightness(1.15)}
[class*=st-key-rep][class*=_on] button,[class*=st-key-pick_] button[role=radio][aria-checked=true]{box-shadow:0 0 0 2px #fff,0 0 0 5px #F59E0B!important}
[class*=st-key-xl_] button{background:#15803D!important} [class*=st-key-pf_] button{background:#B91C1C!important}
[class*=st-key-xl_] button,[class*=st-key-pf_] button{border:0!important;font-weight:600} [class*=st-key-xl_] button *,[class*=st-key-pf_] button *{color:#fff!important}
[class*=st-key-pick_] [role=radiogroup]{gap:.6rem;padding:5px}
</style>""")
IST = dt.timezone(dt.timedelta(hours=5, minutes=30))
STATES = ["24 Gujarat", "01 Jammu & Kashmir", "02 Himachal Pradesh", "03 Punjab", "04 Chandigarh", "05 Uttarakhand", "06 Haryana", "07 Delhi", "08 Rajasthan", "09 Uttar Pradesh",
          "10 Bihar", "11 Sikkim", "12 Arunachal Pradesh", "13 Nagaland", "14 Manipur", "15 Mizoram", "16 Tripura", "17 Meghalaya", "18 Assam", "19 West Bengal", "20 Jharkhand", "21 Odisha",
          "22 Chhattisgarh", "23 Madhya Pradesh", "26 Dadra & Nagar Haveli and Daman & Diu", "27 Maharashtra", "29 Karnataka", "30 Goa", "31 Lakshadweep", "32 Kerala", "33 Tamil Nadu",
          "34 Puducherry", "35 Andaman & Nicobar", "36 Telangana", "37 Andhra Pradesh", "38 Ladakh"]
SS = st.session_state
PAGES = {}
PRE = dict(customer="CU", item="IT", quote="QT", job="JB", challan="DC", invoice="IN", cert="CT", payment="RC", purchase="PU", expense="EX", cylinder="CY", amc="AM", stockadj="SA", training="TR")


# ================================================================= helpers
def today():
    return dt.datetime.now(IST).date()


def firm():
    return {**calc.DEFAULTS, **(db.get("settings", "firm") or {})}


def me():
    return SS["user"]


def admin():
    return me()["role"] == "Admin"


def done(msg):
    SS["_flash"] = msg
    st.rerun()


def by(rs):
    return {r["id"]: r for r in rs}


def newest(rs):
    return sorted(rs, key=lambda r: (r["date"], r["id"]), reverse=True)


def add(kind, d):
    d = {**d, "by": me()["name"], "by_id": SS["uid"]}
    return db.add(kind, d, PRE[kind])


def signer(r=None):
    """Jis ID se document bana uska signature aur naam (r None = abhi login wala)"""
    U = by(db.rows("user"))
    u = U.get(SS["uid"] if r is None else r.get("by_id")) or (next((x for x in U.values() if r and x["name"] == r.get("by")), None))
    if u and u.get("sign"):
        return dict(img=base64.b64decode(u["sign"]), name=u["name"])
    if u and u["role"] != "Admin":
        return dict(img=None, name=u["name"])
    return docs.COMPANY


def clean_sign(raw):
    """Kaagaz par kiye signature ki photo: safed hissa hatao, kinare kaato, chhota karo"""
    im = ImageOps.exif_transpose(Image.open(io.BytesIO(raw)))
    if im.mode in ("RGBA", "LA", "P"):
        im = im.convert("RGBA")
        bg = Image.new("RGBA", im.size, "white")
        bg.alpha_composite(im)
        im = bg
    im = im.convert("RGB")
    im.thumbnail((1400, 1400))
    g = im.convert("L")
    h, n, top = g.histogram(), 0, 255
    for v in range(255, -1, -1):      # kaagaz ka rang = sabse halke aadhe pixel
        n += h[v]
        if n > g.width * g.height * .5:
            top = v
            break
    dark = next(v for v in range(256) if sum(h[:v + 1]) >= max(20, g.width * g.height * .002))
    hi, lo = top - max(18, (top - dark) * .35), dark + (top - dark) * .2
    if top - dark < 40:
        return None
    al = g.point(lambda v: 255 if v <= lo else 0 if v >= hi else int(255 * (hi - v) / max(1, hi - lo)))
    box = al.point(lambda v: 255 if v > 90 else 0).getbbox()
    if not box or box[2] - box[0] < 15:
        return None
    im.putalpha(al)
    im = im.crop(box)
    im.thumbnail((420, 210))
    b = io.BytesIO()
    im.save(b, "PNG", optimize=True)
    return base64.b64encode(b.getvalue()).decode()


def sign_ui(u, k):
    if u.get("sign"):
        st.image(base64.b64decode(u["sign"]), width=200, caption=f"{u['name']}'s signature")
    else:
        st.caption("No signature yet. " + ("The company signature prints until then." if u["role"] == "Admin" else "The signature space stays blank until then."))
    up = st.file_uploader("Signature photo (dark pen on plain white paper)", type=["png", "jpg", "jpeg"], key=k + "up" + str(SS.get(k + "n", 0)))
    if up:
        try:
            s = clean_sign(up.getvalue())
        except (OSError, ValueError, StopIteration):
            s = None
        if not s:
            st.error("Signature could not be read. Take a clear photo with a dark pen on plain white paper.")
        else:
            st.image(base64.b64decode(s), width=200, caption="How it will print")
            if st.button("Save signature", type="primary", key=k + "sv"):
                db.put("user", u["id"], {**u, "sign": s})
                SS[k + "n"] = SS.get(k + "n", 0) + 1
                done("Signature saved.")
    if u.get("sign") and st.button("Remove signature", key=k + "rm"):
        db.put("user", u["id"], {x: y for x, y in u.items() if x != "sign"})
        done("Signature removed.")


def pg_sign():
    st.title("My Signature")
    st.caption("This signature prints on every quotation, challan, invoice, certificate, tag and receipt made from your login.")
    sign_ui(me(), "ms")


def due_msg(f, c, what, date):
    t = f["due_msg"]
    for a, b in (("{customer}", c.get("name", "")), ("{company}", f["name"]), ("{work}", what), ("{date}", ddmm(date)), ("{mobile}", f["mobile"])):
        t = t.replace(a, b)
    return t


def remove(kind, r):
    """Turant delete; galti ho to Undo."""
    db.delete(kind, r["id"])
    SS["_undo"] = (kind, r)
    done(f"Deleted: {r.get('no') or r.get('name') or r.get('sr') or r.get('cat') or r.get('item')}")


def date_in(label, v, k, **kw):
    x = st.date_input(label, d_(v) if v else None, dt.date(1990, 1, 1), dt.date(2100, 12, 31), format="DD/MM/YYYY", key=k, **kw)
    return x.isoformat() if x else ""


def wa(mobile, text, label="WhatsApp", k=None):
    m = re.sub(r"\D", "", str(mobile or ""))[-10:]
    st.link_button(label, f"https://wa.me/{'91' + m if len(m) == 10 else ''}?text=" + urllib.parse.quote(text), icon=":material/chat:")


def fname(*a):
    return re.sub(r"[^\w.-]+", "_", "_".join(str(x) for x in a)).strip("_")[:90] + ".pdf"


def preview(pdf):
    d = pdfium.PdfDocument(pdf)
    for i in range(min(len(d), 5)):
        st.image(d[i].render(scale=1.7).to_pil(), width="stretch")


def pager(rs, k, n=20):
    if len(rs) <= n:
        return rs
    p = st.number_input(f"Page (of {-(-len(rs) // n)})", 1, -(-len(rs) // n), 1, key=k + "_pg", width=140)
    return rs[(p - 1) * n:p * n]


def row(kind, r, text, view=False, extra=None):
    """Ek line: jaankari, aur aakhir me Open / Edit / Delete"""
    with st.container(key=f"row_{kind}_{r['id']}"):
        a, b = st.columns([3, 2], vertical_alignment="center")
        a.markdown(text)
        with b.container(horizontal=True, horizontal_alignment="right"):
            if extra:
                extra(r)
            if view and st.button("Open", key=f"v{kind}{r['id']}", icon=":material/visibility:"):
                SS[kind + "_view"] = r["id"]
                st.rerun()
            if st.button("", key=f"e{kind}{r['id']}", icon=":material/edit:", help="Edit"):
                edit(kind, r["id"], r)
            if st.button("", key=f"x{kind}{r['id']}", icon=":material/delete:", help="Delete"):
                remove(kind, r)


def edit(kind, id_=None, data=None, page=None):
    """Form kholo. id_ None = naya; data = pehle se bhara hua."""
    SS[kind + "_form"] = dict(id=id_, data=data or {}, n=time.time_ns())
    SS.pop(kind + "_view", None)
    if page:
        st.switch_page(PAGES[page])
    st.rerun()


def close(kind, msg, view=None):
    SS.pop(kind + "_form", None)
    if view:
        SS[kind + "_view"] = view
    done(msg)


def back(kind):
    if st.button("Back to list", icon=":material/arrow_back:", key="bk" + kind):
        SS.pop(kind + "_form", None)
        SS.pop(kind + "_view", None)
        st.rerun()


def find(rs, k, keys, ph="Search name or number"):
    q = st.text_input("Search", key=k + "_q", placeholder=ph, label_visibility="collapsed").strip().lower()
    return [r for r in rs if not q or any(q in str(r.get(x, "")).lower() for x in keys)]


def choice(label, o, k):
    """Button wali pasand; report badalne par bhi yaad rahe"""
    k = "pick_" + k
    if k not in SS:
        SS[k] = SS["_last" + k] if SS.get("_last" + k) in o else o[0]
    SS["_last" + k] = st.pills(label, o, key=k, required=True)
    return SS["_last" + k]


def period(k):
    t = today()
    fy0 = dt.date(t.year - (t.month < 4), 4, 1)
    o = {"This month": (t.replace(day=1), t), "Last month": ((t.replace(day=1) - dt.timedelta(1)).replace(day=1), t.replace(day=1) - dt.timedelta(1)),
         "This financial year": (fy0, t), "Last financial year": (fy0.replace(year=fy0.year - 1), fy0 - dt.timedelta(1)), "All": (dt.date(2000, 1, 1), dt.date(2100, 1, 1))}
    p = choice("Period", [*o, "Custom dates"], k + "p")
    if p == "Custom dates":
        b, c, _ = st.columns(3)
        with b:
            x = date_in("From", t.replace(day=1).isoformat(), k + "a")
        with c:
            y = date_in("To", t.isoformat(), k + "b")
        return x or "2000-01-01", y or "2100-01-01", f"{ddmm(x)} to {ddmm(y)}"
    x, y = o[p]
    return x.isoformat(), y.isoformat(), "All dates" if p == "All" else f"{x:%d/%m/%Y} to {y:%d/%m/%Y}"


def table(title, df, sub="", k="t"):
    if not len(df):
        st.info("No data yet for this selection.")
        return
    cfg = {c: st.column_config.NumberColumn(format="localized") for c in df.columns if pd.api.types.is_numeric_dtype(df[c])}
    st.dataframe(df, hide_index=True, width="stretch", column_config=cfg, placeholder="")
    f = firm()
    with st.container(horizontal=True):
        st.download_button("Excel", docs.xlsx(title, df, f, sub), fname(title)[:-4] + ".xlsx", key="xl_" + k, icon=":material/table:", on_click="ignore")
        st.download_button("PDF", docs.table_pdf(title, df, f, sub), fname(title), key="pf_" + k, icon=":material/picture_as_pdf:", on_click="ignore")


# ================================================================= customer
def cust_fields(d, k):
    a, b = st.columns(2)
    with a:
        o = dict(name=st.text_input("Customer / company name *", d.get("name", ""), key=k + "n").strip(), mobile=st.text_input("Mobile", d.get("mobile", ""), key=k + "m").strip(),
                 contact=st.text_input("Contact person", d.get("contact", ""), key=k + "c").strip(), email=st.text_input("Email", d.get("email", ""), key=k + "e").strip())
    with b:
        o.update(address=st.text_area("Address", d.get("address", ""), key=k + "a", height=108).strip(), gstin=st.text_input("GSTIN", d.get("gstin", ""), key=k + "g").strip().upper(),
                 state=st.selectbox("State", STATES, STATES.index(d["state"]) if d.get("state") in STATES else 0, key=k + "s"))
    return o


def cust_check(o, me_=None):
    e = []
    if not o["name"]:
        e.append("Customer name is required.")
    if o["mobile"] and len(re.sub(r"\D", "", o["mobile"])) not in (10, 11, 12):
        e.append("Mobile number should have 10 digits.")
    if o["gstin"] and not re.fullmatch(r"\d{2}[A-Z]{5}\d{4}[A-Z][A-Z\d]Z[A-Z\d]", o["gstin"]):
        e.append("GSTIN is not valid (15 characters).")
    if any(c["name"].lower() == o["name"].lower() and c.get("address", "").lower() == o["address"].lower() and c["id"] != me_ for c in db.rows("customer")):
        e.append("This customer is already saved.")
    if o["gstin"]:
        o["state"] = next((s for s in STATES if s[:2] == o["gstin"][:2]), o["state"])
    return e


def cust_pick(k, cur=None, on_change=None, args=()):
    """Customer dropdown + wahin naya customer"""
    C = by(sorted(db.rows("customer"), key=lambda c: c["name"].lower()))
    if SS.get(k + "_newc"):
        SS[k + "_cust"] = SS.pop(k + "_newc")
        if on_change:
            on_change(*args)
    kw = {} if k + "_cust" in SS else dict(index=list(C).index(cur) if cur in C else None)
    a, b = st.columns([4, 1], vertical_alignment="bottom")
    x = a.selectbox("Customer *", list(C), format_func=lambda i: C[i]["name"] + (f" - {C[i]['mobile']}" if C[i].get("mobile") else ""), key=k + "_cust", placeholder="Choose customer",
                    on_change=on_change, args=args, **kw)
    with b.popover("New customer", icon=":material/person_add:", width="stretch"):
        o = cust_fields({}, k + "_nc")
        if st.button("Save customer", type="primary", key=k + "_ncsave"):
            e = cust_check(o)
            for z in e:
                st.error(z)
            if not e:
                SS[k + "_newc"] = add("customer", {**o, "opening": 0.0, "note": ""})
                st.rerun()
    return C.get(x)


def snap(c):
    return dict(cust=c["id"], cname=c["name"], caddr=c.get("address", ""), cmob=c.get("mobile", ""), cgst=c.get("gstin", ""), cattn=c.get("contact", ""))


def pg_customer():
    st.title("Customers")
    F = SS.get("customer_form")
    if F:
        back("customer")
        d, k = F["data"], f"cu{F['n']}"
        o = cust_fields(d, k)
        o["opening"] = st.number_input("Opening balance (old dues; minus if advance)", value=float(d.get("opening") or 0), key=k + "o", format="%.2f")
        o["note"] = st.text_input("Note", d.get("note", ""), key=k + "nt")
        if st.button("Save", type="primary"):
            e = cust_check(o, F["id"])
            for z in e:
                st.error(z)
            if not e:
                db.put("customer", F["id"], {**d, **o}) if F["id"] else add("customer", o)
                close("customer", "Customer saved.")
        return
    v = db.get("customer", SS.get("customer_view"))
    if v:
        back("customer")
        st.subheader(v["name"])
        st.caption(" | ".join(x for x in (v.get("address"), v.get("contact"), v.get("mobile"), v.get("email"), v.get("gstin")) if x))
        inv = [i for i in db.rows("invoice") if i["cust"] == v["id"]]
        c = st.columns(3)
        c[0].metric("Total billed", "₹ " + inr(sum(i["total"] for i in inv)))
        c[1].metric("Balance", "₹ " + inr(R.balances().get(v["id"], 0)))
        c[2].metric("Registered extinguishers", sum(q["cust"] == v["id"] for q in db.rows("cylinder")))
        a, b, sub = period("cl")
        df, bal = R.ledger(v["id"], a, b)
        table(f"Ledger - {v['name']}", df, sub, "cl")
        wa(v.get("mobile"), f"Dear {v['name']},\nYour account balance with {firm()['name']} is Rs. {inr(bal)} ({sub}).\nUPI: {firm()['upi']}\nThank you.")
        return
    if st.button("New customer", type="primary", icon=":material/add:"):
        edit("customer")
    rs = find(sorted(db.rows("customer"), key=lambda c: c["name"].lower()), "cu", ("name", "mobile", "address", "contact", "gstin"))
    B = R.balances()
    if not rs:
        st.info("No customers here yet. Use New customer to add the first one.")
    for r in pager(rs, "cu"):
        row("customer", r, f"**{r['name']}**  \n{r.get('mobile') or 'No mobile'} | Balance ₹ {inr(B.get(r['id'], 0))}", True)


# ================================================================= item lines
def last_rate(cust, item):
    """Isi customer ko pichhli baar kis rate par diya tha"""
    for i in newest([i for i in db.rows("invoice") if i["cust"] == cust]):
        for x in i["lines"]:
            if x["item"].lower() == item.lower():
                return x["rate"]


def on_item(k, u, cost):
    n = SS.get(f"{k}_i{u}")
    it = next((i for i in db.rows("item") if n and i["name"].lower() == n.strip().lower()), None)
    if it:
        lr = None if cost else last_rate(SS.get(k + "_cust"), it["name"])
        SS[f"{k}_r{u}"] = float(it.get("cost" if cost else "rate") or 0) if lr is None else float(lr)
        SS[f"{k}_u{u}"] = it["unit"]


def lines_ui(k, init, priced=True, cost=False, only=None):
    """Item wali lines. Item chunte hi rate aur unit apne aap."""
    key = k + "_ln"
    if key not in SS:
        SS[key] = [{**x, "u": i} for i, x in enumerate(init or [])] or [dict(u=0)]
        SS[k + "_un"] = len(SS[key]) + 1
    items = db.rows("item")
    M = {i["name"].lower(): i for i in items}
    names = [i["name"] for i in sorted(items, key=lambda i: (calc.CATS.index(i["cat"]) if i["cat"] in calc.CATS else 9, i["name"].lower())) if not only or only(i)]
    out = []
    for n, x in enumerate(SS[key]):
        u = x["u"]
        o = names + ([x["item"]] if x.get("item") and x["item"] not in names else [])
        c = st.columns([5, 1.3, 1.3, 1.5, 1.2, .7] if priced else [6, 1.4, 1.4, .7], vertical_alignment="bottom")
        nm = c[0].selectbox(f"Item {n + 1}", o, o.index(x["item"]) if x.get("item") else None, key=f"{k}_i{u}", placeholder="Type to search, then choose",
                            on_change=on_item, args=(k, u, cost))
        kw = lambda f, v: {} if f"{k}_{f}{u}" in SS else dict(value=v)
        q = c[1].number_input("Qty", 0.0, step=1.0, key=f"{k}_q{u}", format="%g", **kw("q", float(x.get("qty") or 1)))
        un = calc.UNITS + ([x["unit"]] if x.get("unit") and x["unit"] not in calc.UNITS else [])
        if f"{k}_u{u}" not in SS:
            SS[f"{k}_u{u}"] = x.get("unit") or "EACH"
        w = c[2].selectbox("Unit", un, key=f"{k}_u{u}")
        r = c[3].number_input("Rate", 0.0, key=f"{k}_r{u}", format="%.2f", **kw("r", float(x.get("rate") or 0))) if priced else 0.0
        if priced:
            c[4].markdown(f"₹ **{inr(q * r)}**")
        if c[-1].button("", key=f"{k}_d{u}", icon=":material/close:", help="Remove line"):
            SS[key] = [y for y in SS[key] if y["u"] != u] or [dict(u=SS[k + "_un"])]
            SS[k + "_un"] += 1
            st.rerun()
        nm = (nm or "").strip()
        x.update(item=nm, qty=q, unit=w, rate=r)
        if nm and q > 0:
            z = M.get(nm.lower(), {})
            out.append(dict(item=nm, qty=q, unit=w, rate=r, gst=float(z.get("gst", 18)), hsn=z.get("hsn", "")))
    if priced and any(not x["rate"] for x in out):
        st.warning("Rate is 0 for: " + ", ".join(x["item"] for x in out if not x["rate"]))
    with st.container(horizontal=True):
        if st.button("Add line", icon=":material/add:", key=k + "_add"):
            SS[key].append(dict(u=SS[k + "_un"]))
            SS[k + "_un"] += 1
            st.rerun()
        with st.popover("Item not in the list", icon=":material/new_label:"):
            n = SS.get(k + "_nn", 0)
            o = item_quick(f"{k}_ni{n}", cost)
            if st.button("Save item and add it here", type="primary", key=k + "_nib"):
                if not o["name"]:
                    st.error("Item name is required.")
                elif o["name"].lower() in M:
                    st.error("This item is already in the list.")
                elif o["cat"] in ("Refilling", "New Extinguisher") and not (o["etype"] and o["cap"]):
                    st.error("Fill extinguisher type and capacity; the certificate needs both.")
                else:
                    add("item", o)
                    SS[key] = [x for x in SS[key] if x.get("item")] + [dict(u=SS[k + "_un"], item=o["name"], unit=o["unit"], rate=o["cost" if cost else "rate"], qty=1)]
                    SS[k + "_un"] += 1
                    SS[k + "_nn"] = n + 1
                    st.rerun()
    return out


def item_quick(k, cost):
    nm = st.text_input("Item name", key=k + "n", placeholder="Refilling of CO2 Type Fire Extinguisher 4.5 kgs").strip()
    c = st.columns(2)
    cats = [x for x in calc.CATS if x != "Refilling"] if cost else calc.CATS
    cat = c[0].selectbox("Category", cats, cats.index("Spare Part") if cost else 0, key=k + "c")
    unit = c[1].selectbox("Unit", calc.UNITS, 2 if cost else 0, key=k + "u")
    et = cap = ""
    if cat in ("Refilling", "New Extinguisher", "Service"):
        et = c[0].selectbox("Extinguisher type", calc.ETYPES, None, key=k + "e") or ""
        cap = c[1].text_input("Capacity", key=k + "p", placeholder="06 Kgs").strip()
    r = c[0].number_input("Purchase rate (₹)" if cost else "Sale rate (₹)", 0.0, key=k + "r", format="%.2f")
    return demo.item(nm, cat, et, cap, unit, 0 if cost else r, cat in ("Spare Part", "New Extinguisher"), cost=r if cost else 0.0)


def ext_rows(k, init=None, sr=False, add_label="Add extinguisher type", qlabel="Quantity"):
    """Extinguisher ki lines: type, capacity, qty (aur Sr. No.)"""
    L = SS.setdefault(k + "_L", [{**x, "u": i} for i, x in enumerate(init or [])])
    out = []
    for x in L:
        u = x["u"]
        c = st.columns([2, 2, 1.3, 3, .6] if sr else [3, 3, 1.5, .6], vertical_alignment="bottom")
        T = calc.ETYPES + ([x["type"]] if x.get("type") and x["type"] not in calc.ETYPES else [])
        x["type"] = c[0].selectbox("Type", T, T.index(x["type"]) if x.get("type") else 0, key=f"{k}t{u}")
        x["cap"] = c[1].text_input("Capacity", x.get("cap", ""), key=f"{k}c{u}", placeholder="06 Kgs").strip()
        x["qty"] = int(c[2].number_input(qlabel, 1, 500, int(x.get("qty") or 1), key=f"{k}q{u}"))
        if sr:
            x["sr"] = c[3].text_input("Spare Sr. No.", x.get("sr", ""), key=f"{k}s{u}").strip()
        if c[-1].button("", key=f"{k}x{u}", icon=":material/close:", help="Remove line"):
            SS[k + "_L"] = [y for y in L if y["u"] != u]
            st.rerun()
        if x["cap"]:
            out.append({z: y for z, y in x.items() if z != "u"})
        else:
            st.warning("Fill the capacity, otherwise this line is not saved.")
    if st.button(add_label, key=k + "a", icon=":material/add:"):
        L.append(dict(u=max([y["u"] for y in L] + [-1]) + 1))
        st.rerun()
    return out


# ================================================================= quotation / job / challan / invoice
DOC = dict(quote=("Quotations & Proforma Invoices", "Quotation", "start_quote"), job=("Received Challans", "Received challan", "start_job"),
           challan=("Delivery Challans", "Delivery challan", "start_challan"),
           invoice=("Invoices", "Invoice", "start_invoice"))


def one_(kind, d):
    return "Proforma invoice" if kind == "quote" and d.get("ptype") == "Proforma Invoice" else DOC[kind][1]


def load_challans(k):
    """Chune hue challan ki lines bill me; haath se jodi lines bani rahein"""
    C = by(db.rows("challan"))
    keep = [x for x in SS.get(k + "_ln", []) if x.get("item") and not x.get("ch")]
    n = SS.get(k + "_un", 0) + 1
    sel = [C[i] for i in SS.get(k + "_chs", []) if i in C]
    new = calc.merge_lines(sel)
    p = next((c for c in sel if c.get("po")), None)
    if p and not SS.get(k + "po"):
        SS[k + "po"] = p["po"]
        SS[k + "pd"] = d_(p["po_date"]) if p.get("po_date") else None
    SS[k + "_ln"] = [{**x, "u": n + i, "ch": True} for i, x in enumerate(new)] + keep
    SS[k + "_un"] = n + len(new) + 1
    if not SS[k + "_ln"]:
        SS[k + "_ln"] = [dict(u=SS[k + "_un"])]
        SS[k + "_un"] += 1


def clear_challans(k):
    if SS.get(k + "_chs"):
        SS[k + "_chs"] = []
        load_challans(k)


def next_cert(no, date, f, fresh=False):
    """Certificate number = invoice number; wo le liya gaya ho to agla khaali"""
    c = db.rows("cert", fresh=fresh)
    return calc.next_no(c, f["start_cert"], date, f["fy_reset"]) if calc.dup(c, no, date) else no


def doc_form(kind):
    F, f = SS[kind + "_form"], firm()
    d, k, me_ = F["data"], f"{kind}{F['n']}", F["id"]
    title, one, start = DOC[kind]
    back(kind)
    o = {}
    if kind == "quote":
        P = ["Quotation", "Proforma Invoice"]
        o["ptype"] = d.get("ptype", P[0]) if me_ else st.segmented_control("Make", P, default=d.get("ptype", P[0]), key=k + "pt", required=True)
        one = one_(kind, o)
        start = "start_proforma" if o["ptype"] == P[1] else start
    series = lambda z: [r for r in z if kind != "quote" or r.get("ptype", "Quotation") == o["ptype"]]
    st.subheader(("Edit " if me_ else "New ") + one.lower() + (f" {d['no']}" if me_ else ""))
    rs = series(db.rows(kind))
    cust = cust_pick(k, d.get("cust"), clear_challans if kind == "invoice" else None, (k,) if kind == "invoice" else ())
    c = st.columns(3)
    with c[1]:
        date = date_in("Date *", d.get("date") or today().isoformat(), k + "dt") or today().isoformat()
    auto = calc.next_no(rs, f[start], date, f["fy_reset"])
    no = c[0].text_input(one + " No. *", d.get("no") if me_ else auto, key=k + "no" + o.get("ptype", "")).strip()
    br = f["branches"] or [""]
    o["branch"] = c[2].selectbox("Branch", br, br.index(d["branch"]) if d.get("branch") in br else 0, key=k + "br")
    chs, tax = [], False
    if kind == "invoice":
        used = {x for i in rs if i["id"] != me_ for x in i.get("challans", [])}
        C = by(newest([x for x in db.rows("challan") if cust and x["cust"] == cust["id"] and x["id"] not in used]))
        if C:
            if k + "_chs" not in SS:
                SS[k + "_chs"] = [x for x in d.get("challans", []) if x in C]
            chs = st.multiselect("Bill these challans", list(C), format_func=lambda i: f"Challan {C[i]['no']} - {ddmm(C[i]['date'])} - ₹ {inr(C[i]['total'])}", key=k + "_chs",
                                 on_change=load_challans, args=(k,), help="Items of the selected challans come in below on their own. Change qty or rate if needed.")
    if kind in ("invoice", "quote") and f["gstin"]:
        tax = st.toggle("Tax invoice (charge GST)" if kind == "invoice" else "Add GST", d.get("tax", True), key=k + "tx")
    lines = lines_ui(k, d.get("lines"), kind != "job")
    if kind == "job":
        st.markdown("**Spare extinguishers kept with the customer** (temporary, till theirs come back)")
        o["spares"] = ext_rows(k + "sp", d.get("spares"), sr=True, add_label="Add spare extinguisher")
        if not o["spares"]:
            st.caption("No spare given? Leave it empty.")
    with st.expander("PO No., vehicle and more details (optional)", expanded=kind == "job"):
        c = st.columns(3)
        if kind == "quote":
            o["po"] = c[1].text_input("Enquiry reference", d.get("po", ""), key=k + "po").strip()
        else:
            z = {} if k + "po" in SS else dict(value=d.get("po", ""))
            o["po"] = c[0].text_input("Customer PO No.", key=k + "po", **z).strip()
            with c[1]:
                if k + "pd" in SS:
                    x = st.date_input("PO Date", min_value=dt.date(1990, 1, 1), max_value=dt.date(2100, 12, 31), format="DD/MM/YYYY", key=k + "pd")
                    o["po_date"] = x.isoformat() if x else ""
                else:
                    o["po_date"] = date_in("PO Date", d.get("po_date", ""), k + "pd")
            o["vehicle"] = c[2].text_input("Vehicle No.", d.get("vehicle", ""), key=k + "vh").strip().upper()
        if kind == "quote":
            with c[2]:
                o["valid"] = date_in("Valid till", d.get("valid") or (d_(date) + dt.timedelta(30)).isoformat(), k + "vl")
        if kind == "invoice":
            with c[2]:
                o["due"] = date_in("Payment due date", d.get("due") or ((d_(date) + dt.timedelta(int(f["credit_days"]))).isoformat() if f["credit_days"] and not me_ else ""), k + "du")
        if kind == "job":
            with c[1]:
                o["expected"] = date_in("Ready by", d.get("expected", ""), k + "ex")
            o["status"] = c[2].selectbox("Status", calc.JOB_STATUS, calc.JOB_STATUS.index(d.get("status", "Received")), key=k + "ss")
            o["tech"] = c[0].text_input("Technician", d.get("tech", ""), key=k + "tc").strip()
            o["srnos"] = st.text_area("Extinguisher serial numbers / condition", d.get("srnos", ""), key=k + "sr", height=80).strip()
        else:
            o["discount"] = c[0].number_input("Discount (₹)", 0.0, value=float(d.get("discount") or 0), key=k + "di", format="%.2f")
            o["freight"] = c[1].number_input("Transport / freight (₹)", 0.0, value=float(d.get("freight") or 0), key=k + "fr", format="%.2f")
        o["note"] = st.text_input("Note (prints on the document)", d.get("note", ""), key=k + "nt").strip()
    pos = (cust or {}).get("state") or STATES[0]
    o.update(tax=tax, pos=pos if tax else "", inter=bool(tax and pos[:2] != f["gstin"][:2]))
    T = calc.totals({**o, "lines": lines})
    oldc, rec, mode, mk, sback = None, 0.0, "", False, False
    src = db.get(*d["from"]) if d.get("from") and not me_ else None
    if src and d["from"][0] == "job" and calc.spare_qty(src) and not src.get("spare_back"):
        sback = st.checkbox(f"Spare extinguishers taken back from the customer: {calc.spare_text(src)}", True, key=k + "sb")
    cr = calc.cert_rows(lines, db.rows("item")) if kind in ("invoice", "challan") else []
    if kind in ("invoice", "challan"):
        o.update(work="", done_on="", next_due="")
    if kind == "invoice":
        oldc = next((x for x in db.rows("cert") if me_ and x.get("inv") == me_), None)
        c = st.columns(3)
        if not me_:
            rec = c[0].number_input("Amount received now (₹)", 0.0, key=k + "rc", format="%.2f")
            mode = c[1].selectbox("Received by", calc.MODES, key=k + "md")
    if cr:
        g = calc.guess_work(lines, db.rows("item"))
        was = oldc or dict(work=d.get("work"), date=d.get("done_on"), next=d.get("next_due"))
        st.markdown("**Next due date** (for the tag, the certificate and the reminder)")
        c = st.columns(3)
        w0 = was["work"] if was.get("work") in calc.WORKS else g
        wk = c[0].selectbox("Work done", calc.WORKS, calc.WORKS.index(w0), key=k + "wk" + g)
        with c[1]:
            cdt = date_in("Work done on", was.get("date") or date, k + "cd" + ("" if was.get("date") else date)) or date
        with c[2]:
            nx = date_in("Next due on", was.get("next", "") if was.get("work") == wk and was.get("date") == cdt else calc.due_on(cdt, calc.TRACK[wk], f), k + "nx" + cdt + wk,
                         help="Set from the months in Settings. Change it here if this customer's date is different. Empty = no reminder.")
        o.update(work=wk, done_on=cdt, next_due=nx)
        st.caption("Extinguishers: " + ", ".join(f"{r['type']} {r['cap']} x {r['qty']}" for r in cr))
        if kind == "invoice":
            mk = st.checkbox("Update its certificate too" if oldc else "Make the certificate too", True, key=k + "mk",
                             help="Type, capacity and quantity are taken from the refilling, new extinguisher and service items.")
            if mk:
                c = st.columns(2)
                nc = next_cert(no, date, f)
                cno = c[0].text_input("Certificate No.", oldc["no"] if oldc else nc, key=k + "cn" + ("" if oldc else no)).strip()
                srn = c[1].text_input("Extinguisher Sr. No.", oldc.get("srno", "") if oldc else "", key=k + "cs").strip()
    if kind != "job":
        with st.container(key="tot"):
            t = f"Sub total ₹ {inr(T['sub'])}" + (f" | Discount ₹ {inr(T['discount'])}" if T["discount"] else "") + (f" | Transport ₹ {inr(T['freight'])}" if T["freight"] else "")
            t += (f" | IGST ₹ {inr(T['igst'], 2)}" if o["inter"] else f" | CGST ₹ {inr(T['cgst'], 2)} | SGST ₹ {inr(T['sgst'], 2)}") if tax else ""
            st.markdown(f"#### Total ₹ {inr(T['total'])}\n{t}")
    if not st.button("Save " + one.lower(), type="primary", icon=":material/save:", key=k + "save"):
        return
    fresh = series(db.rows(kind, fresh=True))
    if not me_ and no == auto:
        no = calc.next_no(fresh, f[start], date, f["fy_reset"])
    e = []
    if not cust:
        e.append("Choose the customer.")
    if not lines:
        e.append("Add at least one item with quantity.")
    if not no:
        e.append(one + " number is required.")
    elif calc.dup(fresh, no, date, me_):
        e.append(f"{one} number {no} is already used in {calc.fy(date)}. Next free number: {calc.next_no(fresh, f[start], date, f['fy_reset'])}")
    if T["total"] < 0:
        e.append("Discount is more than the bill amount.")
    if rec > T["total"]:
        e.append(f"Received amount is more than the bill total ₹ {inr(T['total'])}.")
    if cr and nx and nx <= cdt:
        e.append("Next due date must be after the work date.")
    if mk and not nx:
        e.append("The certificate needs a next due date.")
    if mk:
        cno = next_cert(no, date, f, True) if not oldc and cno == nc else cno
        if not cno:
            e.append("Certificate number is required.")
        elif calc.dup(db.rows("cert", fresh=True), cno, cdt, oldc and oldc["id"]):
            e.append(f"Certificate number {cno} is already used.")
    for z in e:
        st.error(z)
    if e:
        return
    out = {**d, **o, **snap(cust), "no": no, "date": date, "lines": lines, "total": T["total"], "tot": T}
    if kind == "invoice":
        z = sorted((C[i] for i in chs), key=lambda x: x["date"])
        out.update(challans=chs, chno=" & ".join(str(x["no"]) for x in z), chdate=" & ".join(dict.fromkeys(ddmm(x["date"]) for x in z)), certno=cno if mk else d.get("certno", "") if oldc else "")
    if out.get("next_due") != d.get("next_due"):
        out.pop("done", None)
    if me_:
        db.put(kind, me_, out)
        id_ = me_
    else:
        out.pop("from", None)
        id_ = add(kind, out)
    if rec:
        add("payment", dict(no=calc.next_no(db.rows("payment", fresh=True), f["start_payment"], date, f["fy_reset"]), date=date, cust=cust["id"], cname=cust["name"], inv=id_, amount=r2(rec),
                            mode=mode, ref="", note=""))
    if mk:
        x = {**(oldc or {"cyl": []}), "work": wk, "no": cno, "date": cdt, "next": nx, "cust": cust["id"], "cname": cust["name"], "caddr": cust.get("address", ""),
             "rows": cr, "inv": id_, "invno": no, "srno": srn}
        if oldc and oldc["next"] != nx:
            x.pop("done", None)
        db.put("cert", oldc["id"], x) if oldc else add("cert", x)
    if src:      # received challan / quotation se bana
        s = d["from"][0]
        db.put(s, src["id"], {**src, "status": "Delivered" if s == "job" else "Accepted", **(dict(spare_back=date) if sback else {})})
    close(kind, f"{one} {no} saved." + (f" Certificate {cno} is ready too." if mk else ""), id_)


def convert(r, src, to):
    """Quotation / job se agla document, pehle se bhara hua"""
    L = []
    M = {i["name"].lower(): i for i in db.rows("item")}
    for x in r["lines"]:
        rate = x["rate"]
        if src == "job":
            lr = last_rate(r["cust"], x["item"])
            rate = float(M.get(x["item"].lower(), {}).get("rate", 0)) if lr is None else lr
        L.append({**x, "rate": rate})
    ks = ("cust", "branch", "discount", "freight", "vehicle") + (("po", "po_date") if src == "job" else ())
    edit(to, None, {**{k: r.get(k) for k in ks if r.get(k)}, "lines": L, "from": [src, r["id"]]}, to)


def doc_view(kind, r):
    f, one = firm(), one_(kind, r)
    back(kind)
    rec = calc.paid_map(db.rows("payment")).get(r["id"], 0.0) if kind == "invoice" else 0.0
    copy = st.segmented_control("Copy", ["ORIGINAL FOR RECIPIENT", "DUPLICATE COPY", "OFFICE COPY"], default="ORIGINAL FOR RECIPIENT") if kind == "invoice" else ""
    pdf = docs.bill_pdf(kind, r, f, rec, kind != "job", copy or "", signer(r))
    st.subheader(f"{one} {r['no']} - {r['cname']}")
    bal = r2(r["total"] - rec)
    if kind == "invoice":
        st.markdown(f"Total ₹ {inr(r['total'])} | Received ₹ {inr(rec)} | **Balance ₹ {inr(bal)}**")
    ct = next((c for c in db.rows("cert") if c.get("inv") == r["id"]), None) if kind == "invoice" else None
    with st.container(horizontal=True):
        st.download_button("Download PDF", pdf, fname(one, r["no"], r["cname"]), type="primary", icon=":material/download:", on_click="ignore")
        msg = f"Dear {r['cname']},\n{one} No. {r['no']} dated {ddmm(r['date'])}" + ("" if kind == "job" else f"\nAmount: Rs. {inr(r['total'])}")
        if kind == "invoice" and bal > 0:
            msg += f"\nBalance: Rs. {inr(bal)}\nUPI: {f['upi']}"
        wa(r.get("cmob"), msg + f"\nThank you,\n{f['name']}\n{f['mobile']}")
        if st.button("Edit", icon=":material/edit:"):
            edit(kind, r["id"], r)
        if kind == "invoice":
            if ct and st.button(f"Certificate {ct['no']}", icon=":material/verified:"):
                SS["cert_view"] = ct["id"]
                SS["_keep"] = True
                SS.pop("cert_form", None)
                st.switch_page(PAGES["certificate"])
            if not ct and st.button("Make certificate", icon=":material/verified:"):
                edit("cert", None, dict(cust=r["cust"], inv=r["id"], invno=r["no"], date=r.get("done_on") or r["date"], no=next_cert(r["no"], r["date"], f), work=r.get("work"),
                                              next=r.get("next_due"), rows=calc.cert_rows(r["lines"], db.rows("item"))), "certificate")
            if bal > 0 and st.button("Receive payment", icon=":material/payments:"):
                edit("payment", None, dict(cust=r["cust"], inv=r["id"], amount=bal), "payment")
        if kind == "invoice" and st.button("Training certificate", icon=":material/school:"):
            new_training(r, inv=r["id"], invno=r["no"], branch=r.get("branch", ""))
        if kind in ("invoice", "challan") and r.get("next_due") and st.button("Due date tags", icon=":material/sell:"):
            make_tags(r["cust"], r["work"], r["done_on"], r["next_due"], calc.cert_rows(r["lines"], db.rows("item")), (ct or {}).get("srno", ""))
        if kind == "job" and calc.spare_qty(r) and st.button("Spares still with customer" if r.get("spare_back") else "Spares received back", icon=":material/undo:"):
            db.put("job", r["id"], {**r, "spare_back": "" if r.get("spare_back") else today().isoformat()})
            done("Spare extinguishers updated.")
        if kind == "quote" and st.button("Make received challan", icon=":material/build:"):
            convert(r, kind, "job")
        if kind == "challan" and not any(r["id"] in i.get("challans", []) for i in db.rows("invoice")) and st.button("Make invoice", icon=":material/receipt_long:"):
            edit("invoice", None, dict(cust=r["cust"], branch=r.get("branch"), challans=[r["id"]], lines=[{**x, "ch": True} for x in r["lines"]], po=r.get("po", ""), po_date=r.get("po_date", ""),
                                       work=r.get("work"), done_on=r.get("done_on"), next_due=r.get("next_due"),
                                       discount=r.get("discount"), freight=r.get("freight")), "invoice")
        if kind in ("quote", "job"):
            if st.button("Make delivery challan", icon=":material/local_shipping:"):
                convert(r, kind, "challan")
            if st.button("Make invoice", icon=":material/receipt_long:"):
                convert(r, kind, "invoice")
    st.caption("To send on WhatsApp: download the PDF, press WhatsApp, then attach the PDF in the chat.")
    preview(pdf)


def make_tags(cust, work, last, nx, rows, srs="", cyl=()):
    SS["tag_pre"] = dict(cust=cust, work=work, last=last, next=nx, rows=rows, srs=srs, cyl=list(cyl), n=time.time_ns())
    st.switch_page(PAGES["tags"])


def doc_page(kind):
    if SS.get(kind + "_form"):
        return doc_form(kind)
    v = db.get(kind, SS.get(kind + "_view"))
    if v:
        return doc_view(kind, v)
    title, one, _ = DOC[kind]
    st.title(title)
    with st.container(horizontal=True):
        if st.button("New " + one.lower(), type="primary", icon=":material/add:"):
            edit(kind)
        if kind == "quote" and st.button("New proforma invoice", type="primary", icon=":material/add:"):
            edit(kind, None, dict(ptype="Proforma Invoice"))
    rs = newest(db.rows(kind))
    pm = calc.paid_map(db.rows("payment"))
    billed = {x for i in db.rows("invoice") for x in i.get("challans", [])}
    O = dict(invoice=["All", "Unpaid", "Paid"], challan=["All", "Not billed", "Billed"], job=["All", *calc.JOB_STATUS, "Spare not returned"], quote=["All", "Open", "Accepted", "Proforma"])[kind]
    SS.setdefault(kind + "flt", "All")
    w = st.segmented_control("Show", O, key=kind + "flt", label_visibility="collapsed") or "All"

    def tag(r):
        if kind == "invoice":
            return "Paid" if r2(r["total"] - pm.get(r["id"], 0)) < 1 else "Unpaid"
        return ("Billed" if r["id"] in billed else "Not billed") if kind == "challan" else r.get("status") or "Open"

    out_ = lambda r: kind == "job" and calc.spare_qty(r) and not r.get("spare_back")
    rs = find([r for r in rs if w in ("All", tag(r)) or (w == "Spare not returned" and out_(r)) or (w == "Proforma" and r.get("ptype") == "Proforma Invoice")], kind, ("no", "cname", "cmob", "vehicle", "srnos"))
    if not rs:
        st.info(f"Nothing here yet. Use New {one.lower()} to make one.")
    COL = {"Paid": "green", "Billed": "green", "Accepted": "green", "Delivered": "green", "Unpaid": "red", "Not billed": "orange", "Ready": "blue"}
    for r in pager(rs, kind):
        t = tag(r)
        x = f"**{r['no']}** | {ddmm(r['date'])} | :{COL.get(t, 'gray')}-badge[{t}]" + (" :blue-badge[Proforma]" if r.get("ptype") == "Proforma Invoice" else "")
        x += (f" :orange-badge[{calc.spare_qty(r)} spare with customer]" if out_(r) else "") + f"  \n{r['cname']}"
        if kind == "invoice":
            x += f" | ₹ {inr(r['total'])}" + (f" | Balance ₹ {inr(r['total'] - pm.get(r['id'], 0))}" if t == "Unpaid" else "")
        elif kind != "job":
            x += f" | ₹ {inr(r['total'])}"
        else:
            x += f" | {qty(sum(l['qty'] for l in r['lines']))} nos" + (f" | {r['tech']}" if r.get("tech") else "")
        row(kind, r, x, True)


def pg_quote():
    doc_page("quote")


def pg_job():
    doc_page("job")


def pg_challan():
    doc_page("challan")


def pg_invoice():
    doc_page("invoice")


# ================================================================= certificate
def pg_cert():
    f = firm()
    F = SS.get("cert_form")
    if F:
        back("cert")
        d, k, me_ = F["data"], f"cert{F['n']}", F["id"]
        st.subheader("Edit certificate" if me_ else "New certificate")
        cust = cust_pick(k, d.get("cust"))
        wk = st.selectbox("Work done", calc.WORKS, calc.WORKS.index(d["work"]) if d.get("work") in calc.WORKS else 0, key=k + "w")
        c = st.columns(4)
        with c[1]:
            date = date_in("Serviced on *", d.get("date") or today().isoformat(), k + "d") or today().isoformat()
        no = c[0].text_input("Certificate No. *", d.get("no") or calc.next_no(db.rows("cert"), f["start_cert"], date, f["fy_reset"]), key=k + "n").strip()
        with c[2]:
            nx = date_in("Next due on *", d["next"] if d.get("next") and date == d.get("date") and wk == d.get("work") else calc.due_on(date, calc.TRACK[wk], f), k + "x" + date + wk)
        invno = c[3].text_input("Invoice No.", d.get("invno", ""), key=k + "i").strip()
        Q = by([q for q in db.rows("cylinder") if cust and q["cust"] == cust["id"]])
        cyl = []
        if Q:
            cyl = st.multiselect("Extinguishers from the register (optional)", list(Q), [x for x in d.get("cyl", []) if x in Q], key=k + "q",
                                 format_func=lambda i: f"{Q[i]['sr']} - {Q[i]['etype']} {Q[i]['cap']} {Q[i].get('loc', '')}",
                                 help="Their refill dates are updated on saving and a serial number list is added as page 2.")
        st.markdown("**Extinguishers on the certificate**")
        base = d.get("rows") or [dict(type="ABC", cap="06 Kgs", qty=1)]
        if cyl and not d.get("rows"):
            m = {}
            for i in cyl:
                m[(Q[i]["etype"], Q[i]["cap"])] = m.get((Q[i]["etype"], Q[i]["cap"]), 0) + 1
            base = [dict(type=a, cap=b, qty=n) for (a, b), n in m.items()]
        rows = ext_rows(k + "g" + ("" if d.get("rows") else str(len(cyl))), base)
        sr = st.text_input("Extinguisher Sr. No.", d.get("srno") or ", ".join(Q[i]["sr"] for i in cyl), key=k + "s" + ("" if d.get("srno") else str(len(cyl)))).strip()
        if st.button("Save certificate", type="primary", icon=":material/save:"):
            e = []
            if not cust:
                e.append("Choose the customer.")
            if not rows:
                e.append("Add at least one extinguisher type with quantity.")
            if not no:
                e.append("Certificate number is required.")
            elif calc.dup(db.rows("cert", fresh=True), no, date, me_):
                e.append(f"Certificate number {no} is already used.")
            if not nx or nx <= date:
                e.append("Next due date must be after the service date.")
            for z in e:
                st.error(z)
            if not e:
                o = {**d, "no": no, "date": date, "next": nx, "invno": invno, "work": wk, "cyl": cyl, "rows": rows, "srno": sr, "cust": cust["id"], "cname": cust["name"],
                     "caddr": cust.get("address", "")}
                if nx != d.get("next"):
                    o.pop("done", None)
                if me_:
                    db.put("cert", me_, o)
                    id_ = me_
                else:
                    id_ = add("cert", o)
                iv = db.get("invoice", d.get("inv"))
                if iv and iv.get("certno") != no:
                    db.put("invoice", iv["id"], {**iv, "certno": no})
                db.put_many([("cylinder", i, "", worked(Q[i], calc.TRACK[wk], date, f, nx)) for i in cyl])
                close("cert", f"Certificate {no} saved.", id_)
        return
    v = db.get("cert", SS.get("cert_view"))
    if v:
        back("cert")
        Q = by(db.rows("cylinder"))
        pdf = docs.cert_pdf(v, f, [Q[i] for i in v.get("cyl", []) if i in Q], signer(v))
        st.subheader(f"Certificate {v['no']} - {v['cname']}")
        cu = db.get("customer", v["cust"]) or {}
        with st.container(horizontal=True):
            st.download_button("Download PDF", pdf, fname("Certificate", v["no"], v["cname"]), type="primary", icon=":material/download:", on_click="ignore")
            wa(cu.get("mobile"), f"Dear {v['cname']},\nYour fire extinguisher certificate No. {v['no']} dated {ddmm(v['date'])} is ready.\nNext due: {ddmm(v['next'])}\nThank you,\n{f['name']}\n{f['mobile']}")
            if st.button("Edit", icon=":material/edit:"):
                edit("cert", v["id"], v)
            if st.button("Due date tags", icon=":material/sell:"):
                make_tags(v["cust"], v.get("work") or calc.WORKS[0], v["date"], v["next"], v["rows"], v.get("srno", ""), v.get("cyl", []))
            if st.button("Training certificate", icon=":material/school:"):
                new_training(v, inv=v.get("inv", ""), invno=v.get("invno", ""))
        preview(pdf)
        return
    st.title("Certificates")
    if st.button("New certificate", type="primary", icon=":material/add:"):
        edit("cert")
    st.caption("Certificates are also made on their own while saving an invoice.")
    rs = find(newest(db.rows("cert")), "cert", ("no", "cname", "srno", "invno"))
    if not rs:
        st.info("No certificates here yet.")
    for r in pager(rs, "cert"):
        row("cert", r, f"**{r['no']}** | {ddmm(r['date'])} | Next due {ddmm(r['next'])}  \n{r['cname']} | {sum(x['qty'] for x in r['rows'])} nos", True)


# ================================================================= training certificate
def new_training(r, **k):
    edit("training", None, dict(cust=r["cust"], **k), "training")


def time_in(label, v, k):
    x = st.time_input(label, dt.time(*map(int, v.split("."))) if v else None, key=k, step=900)
    return x.strftime("%H.%M") if x else ""


def pg_training():
    f = firm()
    F = SS.get("training_form")
    if F:
        back("training")
        d, k, me_ = F["data"], f"trn{F['n']}", F["id"]
        st.subheader("Edit training certificate" if me_ else "New training certificate")
        cust = cust_pick(k, d.get("cust"))
        last = None if me_ or not cust else next(iter(newest([t for t in db.rows("training") if t["cust"] == cust["id"]])), None)
        u = k + (cust or {}).get("id", "")
        c = st.columns(4)
        with c[1]:
            date = date_in("Training date *", d.get("date") or today().isoformat(), k + "d") or today().isoformat()
        auto = calc.next_no(db.rows("training"), f["start_training"], date, f["fy_reset"])
        no = c[0].text_input("Certificate No. *", d["no"] if me_ else auto, key=k + "n").strip()
        with c[2]:
            t1 = time_in("From time", d.get("t1", "") if me_ else "", k + "t1")
        with c[3]:
            t2 = time_in("To time", d.get("t2", "") if me_ else "", k + "t2")
        site = st.text_input("Place of training (prints after the company name)", d.get("site") if me_ else (last or {}).get("site") or (cust or {}).get("address", ""), key=u + "s",
                             placeholder="Taluka Chota Udaipur, District Panchmahal").strip()
        people = st.text_area("Staff present * (one name per line, or separated by commas)", d.get("people", ""), key=k + "p", height=190)
        n = calc.names_of(people)
        st.caption(f"{len(n)} names" + (". A long list prints on a separate page." if len(n) > 40 else ""))
        if last and not people.strip():
            with st.expander(f"Names from the last training ({ddmm(last['date'])})"):
                st.code(", ".join(calc.names_of(last["people"])), language=None, wrap_lines=True)
        body = st.text_area("Training details", d.get("body") or f["tr_body"], key=k + "b", height=95, help="Prints after: This is to certify that we have conducted ...").strip()
        c = st.columns(3)
        place = c[0].text_input("Place (near the date)", d.get("place") if me_ else (last or {}).get("place", ""), key=u + "pl").strip()
        with c[1]:
            issued = date_in("Certificate date", d.get("issued") or date, k + "i" + date) or date
        trainer = c[2].text_input("Trainer name (optional)", d.get("trainer", ""), key=k + "tr").strip()
        br = f["branches"] or [""]
        branch = c[0].selectbox("Branch", br, br.index(d["branch"]) if d.get("branch") in br else 0, key=k + "br")
        seal = st.checkbox("Print the round company seal with the branch name", d.get("seal", True), key=k + "se")
        if st.button("Save training certificate", type="primary", icon=":material/save:"):
            old = db.rows("training", fresh=True)
            if not me_ and no == auto:
                no = calc.next_no(old, f["start_training"], date, f["fy_reset"])
            e = []
            if not cust:
                e.append("Choose the customer.")
            if not n:
                e.append("Write the names of the staff present.")
            if not body:
                e.append("Write the training details.")
            if bool(t1) != bool(t2) or (t1 and t2 <= t1):
                e.append("Give both times, with the To time after the From time, or leave both empty.")
            if issued < date:
                e.append("Certificate date cannot be before the training date.")
            if not no:
                e.append("Certificate number is required.")
            elif calc.dup(old, no, date, me_):
                e.append(f"Training certificate number {no} is already used.")
            for z in e:
                st.error(z)
            if not e:
                o = {**d, "no": no, "date": date, "t1": t1, "t2": t2, "site": site, "people": people.strip(), "body": body, "place": place, "issued": issued, "trainer": trainer, "branch": branch,
                     "seal": seal, "cust": cust["id"], "cname": cust["name"]}
                if me_:
                    db.put("training", me_, o)
                    id_ = me_
                else:
                    id_ = add("training", o)
                close("training", f"Training certificate {no} saved.", id_)
        return
    v = db.get("training", SS.get("training_view"))
    if v:
        back("training")
        pdf = docs.training_pdf(v, f, signer(v))
        st.subheader(f"Training certificate {v['no']} - {v['cname']}")
        st.caption(f"Training on {ddmm(v['date'])} | {len(calc.names_of(v['people']))} staff" + (f" | Invoice {v['invno']}" if v.get("invno") else ""))
        with st.container(horizontal=True):
            st.download_button("Download PDF", pdf, fname("Training_certificate", v["no"], v["cname"]), type="primary", icon=":material/download:", on_click="ignore")
            wa((db.get("customer", v["cust"]) or {}).get("mobile"), f"Dear {v['cname']},\nYour fire safety training certificate for the training held on {ddmm(v['date'])} is ready.\nThank you,\n{f['name']}\n{f['mobile']}")
            if st.button("Edit", icon=":material/edit:"):
                edit("training", v["id"], v)
        preview(pdf)
        return
    st.title("Training Certificates")
    if st.button("New training certificate", type="primary", icon=":material/add:"):
        edit("training")
    st.caption("Can also be made from an open invoice or certificate.")
    rs = find(newest(db.rows("training")), "training", ("no", "cname", "site", "people", "trainer", "invno"), "Search customer, number or staff name")
    if not rs:
        st.info("No training certificates here yet.")
    for r in pager(rs, "training"):
        row("training", r, f"**{r['no']}** | {ddmm(r['date'])} | {len(calc.names_of(r['people']))} staff  \n{r['cname']}", True)


# ================================================================= payment
def pg_payment():
    f = firm()
    F = SS.get("payment_form")
    I = by(db.rows("invoice"))
    if F:
        back("payment")
        d, k, me_ = F["data"], f"pay{F['n']}", F["id"]
        st.subheader("Edit payment" if me_ else "Receive payment")
        cust = cust_pick(k, d.get("cust"))
        pm = calc.paid_map([p for p in db.rows("payment") if p["id"] != me_])
        op = {i: r2(x["total"] - pm.get(i, 0)) for i, x in I.items() if cust and x["cust"] == cust["id"]}
        op = {i: b for i, b in op.items() if b > 0 or i == d.get("inv")}
        L = ["", *sorted(op, key=lambda i: I[i]["date"])]
        inv = st.selectbox("Against invoice", L, L.index(d["inv"]) if d.get("inv") in L else (1 if len(L) == 2 and not me_ else 0), key=k + "i" + (cust or {}).get("id", ""),
                           format_func=lambda i: f"Invoice {I[i]['no']} - {ddmm(I[i]['date'])} - balance ₹ {inr(op[i])}" if i else "On account (advance / old balance)")
        c = st.columns(2)
        amt = c[0].number_input("Amount (₹) *", 0.0, value=float(d.get("amount") or op.get(inv, 0)), key=k + "a" + inv, format="%.2f")
        with c[1]:
            date = date_in("Date *", d.get("date") or today().isoformat(), k + "d") or today().isoformat()
        c = st.columns(2)
        mode = c[0].selectbox("Mode", calc.MODES, calc.MODES.index(d["mode"]) if d.get("mode") in calc.MODES else 0, key=k + "m")
        ref = c[1].text_input("Cheque / UTR / reference No.", d.get("ref", ""), key=k + "r").strip()
        note = st.text_input("Note", d.get("note", ""), key=k + "n").strip()
        if st.button("Save payment", type="primary", icon=":material/save:"):
            if not cust:
                st.error("Choose the customer.")
            elif amt <= 0:
                st.error("Enter the amount.")
            elif inv and amt > op[inv] + .009:
                st.error(f"This invoice has only ₹ {inr(op[inv])} left. Save the extra amount separately as On account.")
            else:
                o = {**d, "date": date, "cust": cust["id"], "cname": cust["name"], "inv": inv, "amount": r2(amt), "mode": mode, "ref": ref, "note": note}
                if me_:
                    db.put("payment", me_, o)
                    id_ = me_
                else:
                    id_ = add("payment", {**o, "no": calc.next_no(db.rows("payment", fresh=True), f["start_payment"], date, f["fy_reset"])})
                close("payment", "Payment saved.", id_)
        return
    v = db.get("payment", SS.get("payment_view"))
    if v:
        back("payment")
        i = I.get(v.get("inv"))
        bal = r2(i["total"] - calc.paid_map(db.rows("payment")).get(i["id"], 0)) if i else None
        pdf = docs.receipt_pdf(v, f, i["no"] if i else "", bal, signer(v))
        with st.container(horizontal=True):
            st.download_button("Download receipt", pdf, fname("Receipt", v["no"], v["cname"]), type="primary", icon=":material/download:", on_click="ignore")
            wa((db.get("customer", v["cust"]) or {}).get("mobile"), f"Dear {v['cname']},\nWe have received Rs. {inr(v['amount'])} by {v['mode']} on {ddmm(v['date'])}." +
               (f"\nInvoice No. {i['no']}, balance Rs. {inr(bal)}" if i else "") + f"\nThank you,\n{f['name']}")
        preview(pdf)
        return
    st.title("Payments")
    if st.button("Receive payment", type="primary", icon=":material/add:"):
        edit("payment")
    rs = find(newest(db.rows("payment")), "payment", ("no", "cname", "ref", "mode"))
    if not rs:
        st.info("No payments here yet.")
    for r in pager(rs, "payment"):
        i = I.get(r.get("inv"))
        row("payment", r, f"**₹ {inr(r['amount'])}** | {ddmm(r['date'])} | {r['mode']}  \n{r['cname']} | {'Invoice ' + str(i['no']) if i else 'On account'}", True)


# ================================================================= due reminders
def pg_due():
    f = firm()
    st.title("Due Reminders")
    O = sorted({7, 15, 30, 60, 90, int(f["remind_days"])})
    n = st.segmented_control("Show work due in", O, default=int(f["remind_days"]), format_func=lambda x: f"{x} days") or int(f["remind_days"])
    st.caption(f"Servicing {f['due_service']} months | Refilling {f['due_refill']} months | HP testing {f['due_hpt']} months | New supply {f['due_new']} months. "
               "Admin can change these and the message in Settings > Due dates.")
    C, x = by(db.rows("customer")), R.due(today(), n)
    if not x:
        st.success(f"Nothing is due in the next {n} days.")
    for i, (kind, id_, cu, what, date, left) in enumerate(x[:100]):
        c = C.get(cu, {})
        with st.container(key=f"row_due{i}"):
            a, b = st.columns([3, 2], vertical_alignment="center")
            z = f":red-badge[{-left} days late]" if left < 0 else ":red-badge[Today]" if not left else f":orange-badge[{left} days left]"
            a.markdown(f"**{c.get('name', 'Customer deleted')}** {z}  \n{what} | {ddmm(date)}")
            with b.container(horizontal=True, horizontal_alignment="right"):
                wa(c.get("mobile"), due_msg(f, c, what, date), "Send message", k=i)
                if kind != "cylinder" and st.button("Done", key=f"dn{kind}{id_}", icon=":material/check:"):
                    if kind == "visit":
                        m = db.get("amc", id_.split("|")[0])
                        db.put("amc", m["id"], {**m, "visits": [{**v, "done": today().isoformat()} if v["date"] == date else v for v in m["visits"]]})
                    else:
                        r = db.get(kind, id_)
                        db.put(kind, id_, {**r, "done": True})
                    done("Marked as done.")
    if x:
        table("Due reminders", R.due_report(today(), n), f"Next {n} days", "due")


# ================================================================= extinguisher register
def worked(q, track, date, f, nx=""):
    """Cylinder par kaam hua: uski tareekh aur agli due. Purani tareekh naye kaam ko nahi badalti."""
    a, b = {"service": ("svc", "svc_next"), "hpt": ("hpt", "hpt_next")}.get(track, ("last", "next"))
    q = dict(q)
    if date >= (q.get(a) or ""):
        q.update({a: date, b: nx or calc.due_on(date, track, f)})
    if track != "service" and q.get("svc_next") and date >= q.get("svc", ""):
        q.update(svc=date, svc_next=calc.due_on(date, "service", f))
    return q


def cyl_tag(q, track, names):
    a, b = {"service": ("svc", "svc_next"), "hpt": ("hpt", "hpt_next")}.get(track, ("last", "next"))
    ex = [(t, q.get(z, "")) for t, z, tr in (("Refill due", "next", "refill"), ("Service due", "svc_next", "service"), ("HP test due", "hpt_next", "hpt")) if tr != track and q.get(z)]
    return dict(sr=q["sr"], cname=names.get(q["cust"], ""), loc=q.get("loc", ""), etype=q["etype"], cap=q["cap"], track=track, last=q.get(a, ""), next=q.get(b, ""), extra=ex)


def pg_tags():
    f = firm()
    st.title("Due Date Tags")
    d = SS.get("tag_pre", {})
    k = f"tag{d.get('n', 0)}"
    cust = cust_pick(k, d.get("cust"))
    c = st.columns(3)
    wk = c[0].selectbox("Work done", calc.WORKS, calc.WORKS.index(d["work"]) if d.get("work") in calc.WORKS else 0, key=k + "w")
    tr = calc.TRACK[wk]
    with c[1]:
        last = date_in("Work done on", d.get("last") or today().isoformat(), k + "l") or today().isoformat()
    with c[2]:
        nx = date_in("Due date", d["next"] if d.get("next") and last == d.get("last") and wk == d.get("work") else calc.due_on(last, tr, f), k + "x" + last + wk, help="Filled from Settings; change it if needed.")
    Q = by([q for q in db.rows("cylinder") if cust and q["cust"] == cust["id"] and q.get("status", "Active") == "Active"])
    pick = []
    if Q:
        pick = st.multiselect("From the extinguisher register (optional)", list(Q), [x for x in d.get("cyl", []) if x in Q], key=k + "q" + cust["id"],
                              format_func=lambda i: f"{Q[i]['sr']} - {Q[i]['etype']} {Q[i]['cap']} {Q[i].get('loc', '')}")
    nm = (cust or {}).get("name", "")
    if pick:
        tags = [{**cyl_tag(Q[i], tr, {cust["id"]: nm}), "last": last, "next": nx} for i in pick]
    else:
        rows = ext_rows(k + "g", d.get("rows") or [dict(type="ABC", cap="06 Kgs", qty=1)], qlabel="Tags")
        s = calc.serials(st.text_input("Extinguisher Sr. Nos. (e.g. 314 to 324, RF-7)", d.get("srs", ""), key=k + "s", help="Given to the tags in order. Without a number, a blank line prints to fill by hand."))
        L = [(r["type"], r["cap"]) for r in rows for _ in range(r["qty"])]
        if len(s) > 1 and len(s) != len(L):
            st.warning(f"{len(s)} serial numbers for {len(L)} tags. Please check.")
        tags = [dict(sr=s[i] if i < len(s) else "", cname=nm, loc="", etype=t, cap=z, track=tr, last=last, next=nx) for i, (t, z) in enumerate(L)]
    s0 = st.number_input("Start from tag position (if the sheet is partly used)", 1, 10, 1, width=260)
    if not cust or not tags or not nx:
        st.info("Choose the customer, due date and quantity to get the tags.")
        return
    pdf = docs.tags_pdf(tags, f, s0, signer())
    st.download_button(f"Download {len(tags)} tags", pdf, fname("Due_date_tags", nm), type="primary", icon=":material/download:", on_click="ignore")
    st.caption("10 tags on one A4 sheet. Print at 100% size on sticker paper or thick paper.")
    preview(pdf)


def pg_register():
    f = firm()
    st.title("Extinguisher Register")
    F = SS.get("cylinder_form")
    C = by(db.rows("customer"))
    if F:
        back("cylinder")
        d, k, me_ = F["data"], f"cyl{F['n']}", F["id"]
        cust = cust_pick(k, d.get("cust"))
        c = st.columns(3)
        sr = c[0].text_input("Serial number *" if me_ else "First serial number *", d.get("sr", ""), key=k + "s").strip()
        cnt = 1 if me_ else c[1].number_input("How many (serials continue on their own)", 1, 300, 1, key=k + "c")
        ty = c[2].selectbox("Type", calc.ETYPES, calc.ETYPES.index(d["etype"]) if d.get("etype") in calc.ETYPES else 0, key=k + "t")
        cap = c[0].text_input("Capacity *", d.get("cap", "06 Kgs"), key=k + "p").strip()
        loc = c[1].text_input("Location in premises", d.get("loc", ""), key=k + "l").strip()
        mk = c[2].text_input("Make / year of manufacture", d.get("make", ""), key=k + "m").strip()
        with c[0]:
            last = date_in("Last refilled", d.get("last") or today().isoformat(), k + "d")
        with c[1]:
            nx = date_in("Next refill due", d.get("next") if me_ and last == d.get("last") else calc.due_on(last, "refill", f) if last else "", k + "n" + last)
        with c[2]:
            h = date_in("Last hydro test (HPT)", d.get("hpt", ""), k + "h")
        with c[0]:
            hn = date_in("Next hydro test due", d.get("hpt_next") if me_ and h == d.get("hpt") else calc.due_on(h, "hpt", f) if h else "", k + "hn" + h)
        with c[1]:
            sv = date_in("Last serviced", d.get("svc", ""), k + "sv")
        with c[2]:
            sn = date_in("Next servicing due", d.get("svc_next") if me_ and sv == d.get("svc") else calc.due_on(sv, "service", f) if sv else "", k + "sn" + sv)
        stt = c[1].selectbox("Status", ["Active", "Condemned", "Removed"], ["Active", "Condemned", "Removed"].index(d.get("status", "Active")), key=k + "st")
        if st.button("Save", type="primary", icon=":material/save:"):
            m = re.fullmatch(r"(.*?)(\d+)", sr)
            srs = [sr] if cnt == 1 else [f"{m[1]}{int(m[2]) + i:0{len(m[2])}d}" for i in range(cnt)] if m else []
            have = {q["sr"].lower() for q in db.rows("cylinder", fresh=True) if cust and q["cust"] == cust["id"] and q["id"] != me_}
            if not cust or not sr or not cap:
                st.error("Customer, serial number and capacity are required.")
            elif not srs:
                st.error("To add many together, the first serial number must end in a number (e.g. 314 or RF-314).")
            elif any(s.lower() in have for s in srs):
                st.error("Already in this customer's register: " + ", ".join(s for s in srs if s.lower() in have)[:120])
            else:
                o = dict(cust=cust["id"], etype=ty, cap=cap, loc=loc, make=mk, last=last, next=nx, hpt=h, hpt_next=hn, svc=sv, svc_next=sn, status=stt)
                if me_:
                    db.put("cylinder", me_, {**d, **o, "sr": sr})
                else:
                    n0 = max([int(q["id"][2:]) for q in db.rows("cylinder") if q["id"][2:].isdigit()] + [0])
                    db.put_many([("cylinder", f"CY{n0 + i:04d}", "", {**o, "sr": s}) for i, s in enumerate(srs, 1)])
                close("cylinder", f"{len(srs)} extinguisher(s) saved.")
        return
    if st.button("Add extinguishers", type="primary", icon=":material/add:"):
        edit("cylinder")
    al = db.rows("cylinder")
    ids = sorted({q["cust"] for q in al}, key=lambda i: C.get(i, {}).get("name", ""))
    cu = st.selectbox("Customer", ["", *ids], format_func=lambda i: C.get(i, {}).get("name", "Customer deleted") if i else "All customers")
    rs = find(sorted([q for q in al if not cu or q["cust"] == cu], key=lambda q: (q["cust"], q["sr"].zfill(12))), "cyl", ("sr", "loc", "etype", "cap", "make"), "Search serial, location or type")
    if not rs:
        st.info("No extinguishers here yet. Keep each extinguisher's serial, location and dates here to print stickers and get HPT reminders.")
        return
    with st.expander("Update many together / print due date tags"):
        pick = st.multiselect("Extinguishers", [q["id"] for q in rs], format_func=lambda i: next(f"{q['sr']} - {q['etype']} {q['cap']}" for q in rs if q["id"] == i), placeholder="Blank = all in the list below")
        sel = [q for q in rs if not pick or q["id"] in pick]
        x, y = st.columns(2)
        with x:
            wd = st.pills("Work done", ["service", "refill", "hpt"], selection_mode="multi", default=["refill"], format_func=calc.DUE_NAME.get)
            rd = date_in("Done on", today().isoformat(), "cyrd")
            if st.button(f"Update {len(sel)} extinguishers", disabled=not (rd and wd)):
                out = []
                for q in sel:
                    for t in wd:
                        q = worked(q, t, rd, f)
                    out.append(("cylinder", q["id"], "", q))
                db.put_many(out)
                done(f"{len(sel)} extinguishers updated.")
        with y:
            tt = st.pills("Tag for", ["refill", "service", "hpt"], default="refill", required=True, format_func=calc.DUE_NAME.get)
            s0 = st.number_input("Start from tag position (used sheet)", 1, 10, 1)
            sg, N = signer(), {i: c["name"] for i, c in C.items()}
            st.download_button(f"Download {len(sel)} tags", lambda: docs.tags_pdf([cyl_tag(q, tt, N) for q in sel], f, s0, sg), "Due_date_tags.pdf", icon=":material/sell:", on_click="ignore")
    for r in pager(rs, "cyl"):
        x = "" if r.get("status", "Active") == "Active" else f" :gray-badge[{r['status']}]"
        x += " :red-badge[Refill overdue]" if not x and r.get("next") and r["next"] < today().isoformat() else ""
        row("cylinder", r, f"**Sr. {r['sr']}** | {r['etype']} {r['cap']}{x}  \n{C.get(r['cust'], {}).get('name', '')} {'| ' + r['loc'] if r.get('loc') else ''} | Due {ddmm(r.get('next', '')) or '-'}"
            + (f" | Service {ddmm(r['svc_next'])}" if r.get("svc_next") else "") + (f" | HPT {ddmm(r['hpt_next'])}" if r.get("hpt_next") else ""))


# ================================================================= AMC
def pg_amc():
    st.title("AMC Contracts")
    F = SS.get("amc_form")
    if F:
        back("amc")
        d, k, me_ = F["data"], f"amc{F['n']}", F["id"]
        cust = cust_pick(k, d.get("cust"))
        c = st.columns(3)
        with c[1]:
            a = date_in("Start date *", d.get("date") or today().isoformat(), k + "a") or today().isoformat()
        no = c[0].text_input("Contract No. *", d.get("no") or calc.next_no(db.rows("amc"), 1, a, False), key=k + "n").strip()
        with c[2]:
            b = date_in("End date *", d.get("end") if me_ and a == d.get("date") else calc.next_due(a), k + "b" + a)
        val = c[0].number_input("Contract value (₹)", 0.0, value=float(d.get("value") or 0), key=k + "v", format="%.2f")
        num = c[1].number_input("Extinguishers covered", 0, value=int(d.get("nos") or 0), key=k + "q")
        vis = c[2].number_input("Visits in the contract", 0, 24, int(d["n"]) if "n" in d else 4, key=k + "z")
        note = st.text_input("Work covered / note", d.get("note", ""), key=k + "nt").strip()
        if st.button("Save contract", type="primary", icon=":material/save:"):
            if not cust or not no or not b or b <= a:
                st.error("Choose the customer and give a contract number and an end date after the start date.")
            elif any(m["no"] == no and m["id"] != me_ for m in db.rows("amc")):
                st.error("This contract number is already used.")
            else:
                same = me_ and (a, b, vis) == (d["date"], d["end"], d["n"])
                gap = (d_(b) - d_(a)).days / vis if vis else 0
                V = d["visits"] if same else [dict(date=(d_(a) + dt.timedelta(int(gap * (i + 1)) - (7 if i == vis - 1 else 0))).isoformat()) for i in range(vis)]
                if not same:      # jo visit ho chuki wo bani rahe
                    old = [v for v in d.get("visits", []) if v.get("done")]
                    V = old + V[len(old):]
                o = {**d, "no": no, "date": a, "end": b, "value": val, "nos": num, "n": vis, "note": note, "cust": cust["id"], "cname": cust["name"], "visits": V}
                db.put("amc", me_, o) if me_ else add("amc", o)
                close("amc", "Contract saved.")
        return
    v = db.get("amc", SS.get("amc_view"))
    if v:
        back("amc")
        st.subheader(f"Contract {v['no']} - {v['cname']}")
        st.markdown(f"{ddmm(v['date'])} to {ddmm(v['end'])} | ₹ {inr(v['value'])} | {v['nos']} extinguishers  \n{v.get('note', '')}")
        for i, x in enumerate(v["visits"]):
            with st.container(horizontal=True, key=f"row_vis{i}", vertical_alignment="center"):
                st.markdown(f"Visit {i + 1} | {ddmm(x['date'])} | " + (f":green-badge[Done {ddmm(x['done'])}]" if x.get("done") else ":orange-badge[Pending]"))
                if st.button("Undo" if x.get("done") else "Mark done", key=f"vd{i}"):
                    x["done"] = "" if x.get("done") else today().isoformat()
                    db.put("amc", v["id"], v)
                    done("Visit updated.")
        return
    if st.button("New contract", type="primary", icon=":material/add:"):
        edit("amc")
    rs = find(newest(db.rows("amc")), "amc", ("no", "cname"))
    if not rs:
        st.info("No AMC contracts here yet.")
    for r in pager(rs, "amc"):
        t = ":red-badge[Expired]" if r["end"] < today().isoformat() else ":green-badge[Running]"
        row("amc", r, f"**{r['no']}** | {r['cname']} {t}  \n{ddmm(r['date'])} to {ddmm(r['end'])} | ₹ {inr(r['value'])} | Visits {sum(bool(x.get('done')) for x in r['visits'])} / {len(r['visits'])}", True)


# ================================================================= items & stock
def pg_stock():
    st.title("Items & Stock")
    F = SS.get("item_form")
    if F:
        back("item")
        d, k, me_ = F["data"], f"it{F['n']}", F["id"]
        d = {**demo.item(""), **d}
        used = me_ and any(x["item"] == d["name"] for kd in ("invoice", "challan", "purchase", "stockadj") for r in db.rows(kd) for x in r.get("lines", [r]))
        nm = st.text_input("Item name *", d["name"], key=k + "n", disabled=bool(used), help="Already used in bills, so the name stays fixed." if used else None).strip()
        c = st.columns(3)
        o = dict(name=nm, cat=c[0].selectbox("Category", calc.CATS, calc.CATS.index(d["cat"]), key=k + "c"))
        et = ["", *calc.ETYPES]
        o["etype"] = c[1].selectbox("Extinguisher type", et, et.index(d["etype"]) if d["etype"] in et else 0, key=k + "e", help="Fill type and capacity so that this item comes on the certificate.")
        o["cap"] = c[2].text_input("Capacity (e.g. 06 Kgs)", d["cap"], key=k + "p").strip()
        o["unit"] = c[0].selectbox("Unit", calc.UNITS, calc.UNITS.index(d["unit"]) if d["unit"] in calc.UNITS else 0, key=k + "u")
        o["rate"] = c[1].number_input("Sale rate (₹)", 0.0, value=float(d["rate"]), key=k + "r", format="%.2f")
        o["cost"] = c[2].number_input("Purchase rate (₹)", 0.0, value=float(d["cost"]), key=k + "o", format="%.2f")
        o["hsn"] = c[0].text_input("HSN / SAC", d["hsn"], key=k + "h").strip()
        o["gst"] = c[1].number_input("GST % (tax invoice only)", 0.0, 40.0, float(d["gst"]), key=k + "g", format="%.2f")
        o["track"] = st.toggle("Keep stock of this item", d["track"], key=k + "t")
        if o["track"]:
            c = st.columns(2)
            o["opening"] = c[0].number_input("Opening stock", value=float(d["opening"]), key=k + "op", format="%g")
            o["min"] = c[1].number_input("Alert when stock reaches", 0.0, value=float(d["min"]), key=k + "mn", format="%g")
        if st.button("Save item", type="primary", icon=":material/save:"):
            if not nm:
                st.error("Item name is required.")
            elif any(i["name"].lower() == nm.lower() and i["id"] != me_ for i in db.rows("item", fresh=True)):
                st.error("This item is already in the list.")
            elif o["cat"] in ("Refilling", "New Extinguisher") and bool(o["etype"]) != bool(o["cap"]):
                st.error("Fill both extinguisher type and capacity; the certificate needs both.")
            else:
                db.put("item", me_, {**d, **o}) if me_ else add("item", {**d, **o})
                close("item", "Item saved.")
        return
    a, b, c = st.tabs(["Items & rates", "Stock", "Stock adjustment"])
    with a:
        if st.button("New item", type="primary", icon=":material/add:"):
            edit("item")
        rs = find(sorted(db.rows("item"), key=lambda i: (calc.CATS.index(i["cat"]), i["name"].lower())), "item", ("name", "cat", "etype"), "Search item")
        for r in pager(rs, "item"):
            row("item", r, f"**{r['name']}**  \n{r['cat']} | ₹ {inr(r['rate'])} / {r['unit']}" + (f" | {r['etype']} {r['cap']}" if r["etype"] else ""))
    with b:
        df = R.stock_report()
        low = [r["Item"] for r in df.to_dict("records") if r["Status"] == "LOW"]
        if low:
            st.warning("Low stock: " + ", ".join(low))
        table("Stock report", df, ddmm(today().isoformat()), "stk")
        st.caption("Stock goes out on challan. A bill made from a challan does not reduce it again.")
    with c:
        tr = [i["name"] for i in db.rows("item") if i.get("track")]
        with st.form("adj", clear_on_submit=True):
            x = st.columns(3)
            n = x[0].selectbox("Item", tr)
            q = x[1].number_input("Quantity (+ add, - reduce)", value=0.0, format="%g")
            w = x[2].text_input("Reason (damage, count correction...)")
            if st.form_submit_button("Save adjustment") and n and q:
                add("stockadj", dict(date=today().isoformat(), item=n, qty=q, note=w))
                done("Stock adjusted.")
        for r in newest(db.rows("stockadj"))[:30]:
            with st.container(horizontal=True, key="row_adj" + r["id"], vertical_alignment="center"):
                st.markdown(f"{ddmm(r['date'])} | {r['item']} | **{r['qty']:+g}** | {r.get('note', '')}")
                if st.button("", key="xa" + r["id"], icon=":material/delete:", help="Delete"):
                    remove("stockadj", r)


# ================================================================= purchase / expense
def pg_purchase():
    st.title("Purchases")
    F = SS.get("purchase_form")
    if F:
        back("purchase")
        d, k, me_ = F["data"], f"pur{F['n']}", F["id"]
        sup = sorted({p["supplier"] for p in db.rows("purchase")})
        c = st.columns(3)
        NEW = "+ New supplier"
        s = c[0].selectbox("Supplier *", [NEW, *sup], sup.index(d["supplier"]) + 1 if d.get("supplier") in sup else 0, key=k + "s")
        if s == NEW:
            s = c[0].text_input("New supplier name *", key=k + "sn").strip()
        no = c[1].text_input("Supplier bill No.", d.get("no", ""), key=k + "n").strip()
        with c[2]:
            date = date_in("Date *", d.get("date") or today().isoformat(), k + "d") or today().isoformat()
        L = lines_ui(k, d.get("lines"), True, True, lambda i: i["cat"] != "Refilling" and i["cat"] != "Service")
        c = st.columns(3)
        ex = c[0].number_input("GST and other charges on the bill (₹)", 0.0, value=float(d.get("extra") or 0), key=k + "e", format="%.2f")
        tot = r2(sum(x["qty"] * x["rate"] for x in L) + ex)
        paid = c[1].number_input("Paid (₹)", 0.0, value=float(d.get("paid") or 0), key=k + "p", format="%.2f")
        mode = c[2].selectbox("Paid by", calc.MODES, calc.MODES.index(d["mode"]) if d.get("mode") in calc.MODES else 0, key=k + "m")
        with st.container(key="tot"):
            st.markdown(f"#### Total ₹ {inr(tot)}\nTo pay ₹ {inr(tot - paid)}")
        if st.button("Save purchase", type="primary", icon=":material/save:"):
            if not s or not L:
                st.error("Supplier and at least one item are required.")
            elif paid > tot + .009:
                st.error("Paid amount is more than the bill total.")
            else:
                o = {**d, "supplier": s.strip(), "no": no, "date": date, "lines": L, "extra": ex, "total": tot, "paid": paid, "mode": mode}
                db.put("purchase", me_, o) if me_ else add("purchase", o)
                I = {i["name"].lower(): i for i in db.rows("item")}
                db.put_many([("item", I[x["item"].lower()]["id"], "", {**I[x["item"].lower()], "cost": x["rate"], "track": True}) for x in L if x["item"].lower() in I and x["rate"]])
                close("purchase", "Purchase saved and stock increased.")
        return
    if st.button("New purchase", type="primary", icon=":material/add:"):
        edit("purchase")
    rs = find(newest(db.rows("purchase")), "purchase", ("supplier", "no"))
    if not rs:
        st.info("No purchases here yet. Purchases add to the stock.")
    for r in pager(rs, "purchase"):
        due = r2(r["total"] - r["paid"])
        row("purchase", r, f"**{r['supplier']}** | {ddmm(r['date'])} | Bill {r['no'] or '-'}  \n₹ {inr(r['total'])}" + (f" | :red[To pay ₹ {inr(due)}]" if due > 0 else " | Paid"))


def pg_expense():
    st.title("Expenses")
    f = firm()
    F = SS.get("expense_form")
    if F:
        back("expense")
        d, k, me_ = F["data"], f"exp{F['n']}", F["id"]
        cat = sorted({*calc.EXPENSE, *(e["cat"] for e in db.rows("expense"))})
        c = st.columns(3)
        ct = c[0].selectbox("Category *", cat, cat.index(d["cat"]) if d.get("cat") in cat else None, key=k + "c", placeholder="Choose")
        am = c[1].number_input("Amount (₹) *", 0.0, value=float(d.get("amount") or 0), key=k + "a", format="%.2f")
        with c[2]:
            date = date_in("Date *", d.get("date") or today().isoformat(), k + "d") or today().isoformat()
        to = c[0].text_input("Paid to", d.get("to", ""), key=k + "t").strip()
        mode = c[1].selectbox("Mode", calc.MODES, calc.MODES.index(d["mode"]) if d.get("mode") in calc.MODES else 1, key=k + "m")
        br = f["branches"] or [""]
        b = c[2].selectbox("Branch", br, br.index(d["branch"]) if d.get("branch") in br else 0, key=k + "b")
        note = st.text_input("Note", d.get("note", ""), key=k + "n").strip()
        if st.button("Save expense", type="primary", icon=":material/save:"):
            if not ct or am <= 0:
                st.error("Category and amount are required.")
            else:
                o = dict(cat=ct.strip(), amount=r2(am), date=date, to=to, mode=mode, branch=b, note=note)
                db.put("expense", me_, {**d, **o}) if me_ else add("expense", o)
                close("expense", "Expense saved.")
        return
    if st.button("New expense", type="primary", icon=":material/add:"):
        edit("expense")
    rs = find(newest(db.rows("expense")), "expense", ("cat", "to", "note"))
    if not rs:
        st.info("No expenses here yet.")
    for r in pager(rs, "expense"):
        row("expense", r, f"**{r['cat']}** | ₹ {inr(r['amount'])}  \n{ddmm(r['date'])} | {r['mode']}" + (f" | {r['to']}" if r.get("to") else ""))


# ================================================================= reports
def pg_report():
    st.title("Reports")
    O = {"Sales register": "receipt_long", "Customer-wise sales": "groups", "Item-wise sales": "category", "Bill-wise outstanding": "pending_actions", "Party-wise outstanding": "account_balance",
         "Party ledger": "menu_book", "Payments received": "payments", "Certificates issued": "verified", "Due reminders": "notifications_active", "Spares with customers": "fire_extinguisher", "Stock": "inventory_2",
         "Purchases": "shopping_cart", "Expenses": "account_balance_wallet", "Profit & loss": "trending_up", "GST (tax invoices)": "percent", "Training certificates": "school"}
    w = SS.get("rep", "Sales register")
    with st.container(horizontal=True, key="repbtn"):
        for i, (n, ic) in enumerate(O.items()):
            if st.button(n, key=f"rep{i}_{'on' if n == w else 'off'}", icon=f":material/{ic}:"):
                SS["rep"] = n
                st.rerun()
    st.subheader(w)
    a, b, sub = ("", "", ddmm(today().isoformat())) if w in ("Bill-wise outstanding", "Party-wise outstanding", "Stock", "Due reminders", "Spares with customers") else period("rp")
    br = "All"
    if w in ("Sales register", "Customer-wise sales", "Item-wise sales", "Expenses") and len(firm()["branches"]) > 1:
        br = choice("Branch", ["All", *firm()["branches"]], "rpbr")
        sub += "" if br == "All" else f" | {br}"
    if w == "Party ledger":
        C = by(sorted(db.rows("customer"), key=lambda c: c["name"].lower()))
        c = st.selectbox("Customer", list(C), format_func=lambda i: C[i]["name"])
        if not c:
            return
        df, bal = R.ledger(c, a, b)
        table(f"Ledger - {C[c]['name']}", df, sub, "rp")
        wa(C[c].get("mobile"), f"Dear {C[c]['name']},\nYour account balance with {firm()['name']} is Rs. {inr(bal)}.\nUPI: {firm()['upi']}")
        return
    df = {"Sales register": lambda: R.sales(a, b, br), "Customer-wise sales": lambda: R.customer_sales(a, b, br), "Item-wise sales": lambda: R.item_sales(a, b, br),
          "Bill-wise outstanding": lambda: R.bill_outstanding(today()), "Party-wise outstanding": R.outstanding, "Payments received": lambda: R.payments(a, b), "Certificates issued": lambda: R.certs(a, b),
          "Due reminders": lambda: R.due_report(today(), 60), "Spares with customers": R.spares, "Training certificates": lambda: R.trainings(a, b), "Stock": R.stock_report, "Purchases": lambda: R.purchases(a, b), "Expenses": lambda: R.expenses(a, b, br), "Profit & loss": lambda: R.pnl(a, b),
          "GST (tax invoices)": lambda: R.gst(a, b)}[w]()
    table(w, df, sub, "rp")
    if w == "Profit & loss":
        st.caption("Profit = sales without GST - purchases - expenses of the month. Unsold stock is not adjusted.")


# ================================================================= settings
def pg_settings():
    st.title("Settings")
    f = firm()
    a, b, e, c = st.tabs(["Company", "Numbers & rules", "Due dates", "Users & signatures"])
    with a, st.form("firm"):
        x, y = st.columns(2)
        T = lambda col, k, l, **kw: col.text_input(l, f[k], **kw).strip()
        o = dict(name=T(x, "name", "Company name"), owner=T(y, "owner", "Name on certificate"), mobile=T(x, "mobile", "Mobile"), email=T(y, "email", "Email"), pan=T(x, "pan", "PAN").upper(),
                 gstin=T(y, "gstin", "GSTIN (fill to make GST tax invoices)").upper(), address=x.text_area("Address (bill, challan)", f["address"]).strip(), branch=y.text_area("Branch address (bill, challan)", f["branch"]).strip(),
                 cert_address=x.text_area("Address (certificate)", f["cert_address"]).strip(), cert_branch=y.text_area("Branch address (certificate)", f["cert_branch"]).strip(),
                 bank_name=T(x, "bank_name", "Bank account name"), acno=T(y, "acno", "Account No."), ifsc=T(x, "ifsc", "IFSC").upper(), bank=T(y, "bank", "Bank and branch"), upi=T(x, "upi", "UPI ID"))
        o["branches"] = [z.strip() for z in y.text_input("Branches (comma separated)", ", ".join(f["branches"])).split(",") if z.strip()]
        o["terms"] = st.text_area("Terms and conditions", f["terms"]).strip()
        o["qr_amount"] = st.checkbox("Put the balance amount inside the payment QR on invoices", f["qr_amount"])
        with st.expander("Training certificate letterhead"):
            o["tr_phones"] = st.text_area("Phone numbers (2 lines)", f["tr_phones"], height=80).strip()
            for z, l in (("tr_email", "Email"), ("tr_tag", "Line under the logo"), ("tr_address", "Address in the top band"), ("tr_footer", "Address in the bottom band"), ("tr_sign", "Word under the signature")):
                o[z] = st.text_input(l, f[z]).strip()
            o["tr_body"] = st.text_area("Usual training details", f["tr_body"]).strip()
        o["cert_sign"] = st.checkbox("Print the digital signature on certificates", f["cert_sign"])
        if st.form_submit_button("Save", type="primary"):
            if not o["name"]:
                st.error("Company name is required.")
            elif o["gstin"] and not re.fullmatch(r"\d{2}[A-Z]{5}\d{4}[A-Z][A-Z\d]Z[A-Z\d]", o["gstin"]):
                st.error("GSTIN is not valid (15 characters).")
            else:
                db.put("settings", "firm", {**f, **o})
                done("Settings saved.")
    with b, st.form("rules"):
        st.markdown("**First number of each document** (used until the first one is saved; after that the last number + 1)")
        x = st.columns(3)
        o = {}
        for i, (k, l) in enumerate((("start_invoice", "Invoice"), ("start_challan", "Challan"), ("start_cert", "Certificate"), ("start_quote", "Quotation"), ("start_proforma", "Proforma invoice"),
                                    ("start_job", "Received challan"), ("start_payment", "Receipt"), ("start_training", "Training certificate"))):
            o[k] = x[i % 3].number_input(l, 1, value=int(f[k]))
        o["fy_reset"] = st.checkbox("Start numbers again from 1 every 1 April", f["fy_reset"])
        o["credit_days"] = st.number_input("Payment due after (days, 0 = off)", 0, 365, int(f["credit_days"]), width=260)
        if st.form_submit_button("Save", type="primary"):
            db.put("settings", "firm", {**f, **o})
            done("Settings saved.")
    with e, st.form("dues"):
        st.markdown("**Next due date after each work** (months)")
        x, o = st.columns(4), {}
        for z, (k, l) in zip(x, (("due_service", "Servicing"), ("due_refill", "Refilling"), ("due_hpt", "HP testing"), ("due_new", "New supply"))):
            o[k] = z.number_input(l, 1, 120, int(f[k]))
        st.caption("Applies to new entries. Dates already saved do not change; each date can also be edited on its own document.")
        o["remind_days"] = st.number_input("Show the reminder how many days before", 1, 180, int(f["remind_days"]), width=260)
        o["due_msg"] = st.text_area("Reminder message", f["due_msg"], height=190, help="{customer} {company} {work} {date} {mobile} are filled on their own.").strip()
        if st.form_submit_button("Save", type="primary"):
            if not o["due_msg"]:
                st.error("Write the reminder message.")
            else:
                db.put("settings", "firm", {**f, **o})
                done("Settings saved.")
    with c:
        U = db.rows("user", fresh=True)
        for u in U:
            with st.container(key="row_u" + u["id"], horizontal=True, vertical_alignment="center"):
                st.markdown(f"**{u['name']}** | ID `{u['id']}` | {u['role']}" + ("" if u.get("active") else " :red-badge[Off]") + (" :green-badge[Signature]" if u.get("sign") else " :orange-badge[No signature]"))
                with st.popover("Signature", icon=":material/signature:", key="ps" + u["id"]):
                    sign_ui(u, "us" + u["id"])
                if u["id"] != SS["uid"] and st.button("Turn off" if u.get("active") else "Turn on", key="ua" + u["id"]):
                    db.put("user", u["id"], {**u, "active": not u.get("active")})
                    done("User updated.")
        with st.form("userform", clear_on_submit=True):
            st.markdown("**Add user / change password** (use the same ID to change a password)")
            x = st.columns(4)
            n, i = x[0].text_input("Name"), x[1].text_input("Login ID").strip().lower()
            p, r = x[2].text_input("Password (6+)", type="password"), x[3].selectbox("Role", ["Staff", "Admin"])
            st.caption("Staff cannot open purchases, expenses, reports, backup and settings.")
            if st.form_submit_button("Save user"):
                old = next((u for u in U if u["id"] == i), None)
                if not re.fullmatch(r"[a-z0-9._-]{3,}", i) or len(p) < 6 or not (n or old):
                    st.error("Give a name, a Login ID (3+ letters or numbers) and a password of 6+ characters.")
                else:
                    db.put("user", i, dict(old or {}, name=n or old["name"], role="Admin" if i == SS["uid"] else r, pw=db.hash_pw(p), active=True))
                    done("User saved.")


# ================================================================= backup
def backup_age():
    """Aakhri backup ko kitne din hue; kabhi nahi liya to None"""
    b = db.get("settings", "backup")
    return (today() - d_(b["date"])).days if b else None


def pg_backup():
    st.title("Backup")
    n = backup_age()
    if n is None:
        st.warning("No backup taken yet. Download one now and keep it on a pen drive, Google Drive or email.")
    elif n >= 7:
        st.warning(f"Last backup was {n} days ago. Take a new one today.")
    else:
        st.success("Last backup: " + ("today" if not n else f"{n} day(s) ago"))
    x, y = st.columns(2)
    with x:
        st.markdown("**Take backup**")
        st.download_button("Full backup (.json)", db.backup, f"RapidFire_backup_{today()}.json", icon=":material/backup:", type="primary",
                           on_click=lambda: db.put("settings", "backup", {"date": today().isoformat()}))
        st.caption("This file brings back all records (login passwords are not in it). Take it once a week.")
        A = ("2000-01-01", "2100-01-01")

        def allx():
            C = pd.DataFrame([[c["name"], c.get("contact"), c.get("mobile"), c.get("address"), c.get("gstin")] for c in db.rows("customer")], columns=["Customer", "Contact", "Mobile", "Address", "GSTIN"])
            return docs.xlsx_all({"Customers": C, "Sales": R.sales(*A), "Item sales": R.item_sales(*A), "Payments": R.payments(*A), "Outstanding": R.outstanding(), "Certificates": R.certs(*A),
                                  "Stock": R.stock_report(), "Purchases": R.purchases(*A), "Expenses": R.expenses(*A), "Profit loss": R.pnl(*A)})
        st.download_button("Everything in Excel", allx, f"RapidFire_all_data_{today()}.xlsx", icon=":material/table:", on_click="ignore")
    with y:
        st.markdown("**Restore backup**")
        up = st.file_uploader("Backup .json file", type="json")
        if up and st.button("Restore this file"):
            try:
                done(f"{db.restore(up.getvalue())} records restored.")
            except (ValueError, KeyError, TypeError):
                st.error("This is not a backup file of this software.")
    st.divider()
    if not db.rows("invoice") and not db.rows("customer"):
        if st.button("Load demo data (Grindly Gases: challan 8 and 9, invoice 862, certificate)"):
            demo.load()
            done("Demo data loaded.")
    with st.popover("Delete all data", icon=":material/delete_forever:"):
        st.warning("Deletes all customers, items, bills and every other record. Settings and users stay. This cannot be undone.")
        if st.text_input("Type DELETE to continue") == "DELETE" and st.button("Delete everything", type="primary"):
            db.wipe()
            demo.seed_items()
            done("All data deleted.")


# ================================================================= dashboard
def pg_dash():
    f, t = firm(), today()
    st.title(f["name"])
    inv, pay, mon = db.rows("invoice"), db.rows("payment"), t.isoformat()[:7]
    with st.container(horizontal=True):
        for l, k, i in (("New quotation", "quote", "request_quote"), ("Received challan", "job", "build"), ("Delivery challan", "challan", "local_shipping"), ("New invoice", "invoice", "receipt_long"),
                        ("New certificate", "cert", "verified"), ("Training certificate", "training", "school"), ("Receive payment", "payment", "payments")):
            if st.button(l, icon=f":material/{i}:", key="dash_" + k):
                edit(k, None, {}, {"cert": "certificate", "quote": "quotation"}.get(k, k))
        if st.button("Due date tags", key="dash_tags", icon=":material/sell:"):
            SS.pop("tag_pre", None)
            st.switch_page(PAGES["tags"])
        if admin() and st.button("Backup", key="dash_backup", icon=":material/backup:"):
            st.switch_page(PAGES["backup"])
    n = backup_age()
    if admin() and len(inv) > 0 and (n is None or n >= 7):
        st.warning("No backup taken yet. Press Backup above." if n is None else f"Last backup was {n} days ago. Press Backup above.")
    if not inv:
        st.info("To begin: in **Settings > Numbers & rules** enter the invoice, challan and certificate numbers to start from. Then make the first invoice.")
    B, due = R.balances(), R.due(t, int(f["remind_days"]))
    billed = {x for i in inv for x in i.get("challans", [])}
    it, q = R.stock_now()
    rs = lambda v: "₹ " + inr(v, 0)
    cards = [("Billed this month", rs(sum(i["total"] for i in inv if i["date"][:7] == mon)), "receipt_long", "invoice"),
             ("Received this month", rs(sum(p["amount"] for p in pay if p["date"][:7] == mon)), "payments", "payment"),
             ("Customer dues", rs(sum(b for b in B.values() if b > 0)), "account_balance_wallet", "customer"),
             (f"Work due in {f['remind_days']} days", len(due), "notifications_active", "due"),
             ("Challans not billed", sum(x["id"] not in billed for x in db.rows("challan")), "local_shipping", "challan"),
             ("Received, not delivered", sum(j.get("status") != "Delivered" for j in db.rows("job")), "build", "job"),
             ("Certificates this month", sum(x["date"][:7] == mon for x in db.rows("cert")), "verified", "certificate"),
             ("Low stock items", sum(R.level(i, q) == "LOW" for i in it if i.get("track")), "inventory_2", "stock")]
    with st.container(key="kpi"):
        for z in (0, 4):
            for n, (col, (l, v, ic, pg)) in enumerate(zip(st.columns(4), cards[z:z + 4]), z):
                if col.button(f"{l}  \n**{v}**", key=f"kpi{n}", icon=f":material/{ic}:", width="stretch"):
                    if pg == "challan":
                        SS["challanflt"] = "Not billed"
                    st.switch_page(PAGES[pg])
    a, b = st.columns(2)
    with a.container(border=True):
        st.markdown("##### Billed in the last 6 months")
        ms = [calc.add_months(t.replace(day=1), -i) for i in range(5, -1, -1)]
        x = pd.DataFrame([dict(Month=f"{m:%b %y}", Billed=sum(i["total"] for i in inv if i["date"][:7] == f"{m:%Y-%m}")) for m in ms])
        st.altair_chart(alt.Chart(x).mark_bar(color="#C62828", cornerRadiusEnd=4, size=30).encode(
            x=alt.X("Month", sort=None, title=None, axis=alt.Axis(labelAngle=0)), y=alt.Y("Billed", title=None, axis=alt.Axis(format=",.0f", tickCount=4)),
            tooltip=["Month", alt.Tooltip("Billed", format=",.0f")]).properties(height=230))
    with b.container(border=True):
        st.markdown("##### Next due work")
        C = by(db.rows("customer"))
        for _, _, cu, what, date, left in due[:6]:
            st.markdown(f"**{C.get(cu, {}).get('name', '')}**  \n{what} | {ddmm(date)} " + (f":red-badge[{-left} days late]" if left < 0 else f":orange-badge[{left} days left]"))
        if not due:
            st.caption("Nothing is due now. Refilling, hydro test and AMC dates appear here on their own.")
        elif st.button("See all and send reminders"):
            st.switch_page(PAGES["due"])


# ================================================================= login
def login():
    _, c, _ = st.columns([1, 1.5, 1])
    with c:
        st.image("logo.png", width=230)
        st.markdown(f"### {firm()['name']}")
        U = by(db.rows("user", fresh=True))
        ap = db.secret("APP_PASSWORD")
        if not U and not db.online():
            st.info("First time: create the Admin login.")
            with st.form("first"):
                n, u = st.text_input("Your name"), st.text_input("Login ID", "admin").strip().lower()
                p, q = st.text_input("Password (6+ characters)", type="password"), st.text_input("Password again", type="password")
                if st.form_submit_button("Create login", type="primary"):
                    if not n or len(u) < 3 or len(p) < 6 or p != q:
                        st.error("Fill the name and ID. The password needs 6+ characters and must be the same in both boxes.")
                    else:
                        db.put("user", u, dict(name=n, role="Admin", pw=db.hash_pw(p), active=True))
                        demo.seed_items()
                        done("Login created. Now sign in.")
            return
        with st.form("login"):
            u, p = st.text_input("Login ID").strip().lower(), st.text_input("Password", type="password")
            if st.form_submit_button("Login", type="primary", width="stretch"):
                x = U.get(u)
                ok = bool(x and x.get("active") and db.check_pw(p, x["pw"]))
                if not ok and db.online() and u == "admin" and "admin" not in U and len(ap) >= 6 and db.hmac.compare_digest(p.encode(), ap.encode()):
                    db.insert("user", "admin", dict(name="Admin", role="Admin", pw=db.hash_pw(p), active=True))
                    demo.seed_items()
                    ok = True
                if ok:
                    SS["uid"] = u
                    st.rerun()
                time.sleep(1.5)
                st.error("Login ID or password is wrong.")
        st.caption("Software by SSG Softech Solution | 9993199719")


def main():
    if db.secret("APP_ACTIVE", "yes").lower() in ("no", "off", "false", "0"):
        st.image("logo.png", width=200)
        st.error("Software access is paused. Please contact SSG Softech Solution, 9993199719.")
        st.stop()
    if SS.get("_flash"):
        m = SS.pop("_flash")
        st.toast(m, icon=":material/check_circle:")
    u = db.get("user", SS["uid"]) if SS.get("uid") else None
    if not u or not u.get("active"):
        return login()
    SS["user"] = u
    if SS.get("_undo"):
        kind, r = SS["_undo"]
        with st.container(horizontal=True, vertical_alignment="center", key="undo"):
            st.markdown(f"Deleted **{r.get('no') or r.get('name') or r.get('sr') or r.get('cat') or r.get('item') or ''}** {r.get('cname', '')}")
            if st.button("Undo", icon=":material/undo:"):
                SS.pop("_undo")
                db.put(kind, r["id"], r)
                done("Restored.")
            if st.button("Close", key="undox"):
                SS.pop("_undo")
                st.rerun()
    P = lambda fn, t, ic, k, **kw: PAGES.setdefault(k, st.Page(fn, title=t, icon=f":material/{ic}:", url_path=k, **kw))
    PAGES.clear()
    nav = {"Daily work": [P(pg_dash, "Dashboard", "dashboard", "dashboard", default=True), P(pg_quote, "Quotation / Proforma", "request_quote", "quotation"), P(pg_job, "Received Challans", "build", "job"),
                          P(pg_challan, "Delivery Challans", "local_shipping", "challan"), P(pg_invoice, "Invoices", "receipt_long", "invoice"), P(pg_cert, "Certificates", "verified", "certificate"),
                          P(pg_training, "Training Certificates", "school", "training"),
                          P(pg_tags, "Due Date Tags", "sell", "tags"), P(pg_payment, "Payments", "payments", "payment"), P(pg_due, "Due Reminders", "notifications_active", "due")],
           "Records": [P(pg_customer, "Customers", "groups", "customer"), P(pg_register, "Extinguisher Register", "fire_extinguisher", "register"), P(pg_amc, "AMC Contracts", "event_repeat", "amc"),
                       P(pg_stock, "Items & Stock", "inventory_2", "stock"), P(pg_sign, "My Signature", "signature", "signature")]}
    if admin():
        nav["Accounts"] = [P(pg_purchase, "Purchases", "shopping_cart", "purchase"), P(pg_expense, "Expenses", "account_balance_wallet", "expense"), P(pg_report, "Reports", "bar_chart", "report"),
                           P(pg_backup, "Backup", "backup", "backup"), P(pg_settings, "Settings", "settings", "settings")]
    st.logo("logo.png", size="large")
    pg = st.navigation(nav, expanded=True)
    with st.sidebar:
        st.caption(f"{u['name']} ({u['role']})")
        if st.button("Logout", icon=":material/logout:"):
            SS.clear()
            st.rerun()
        st.caption("Software by SSG Softech Solution | 9993199719")
    if SS.get("_pg") != pg.title:      # menu se page badla: list dikhao (adhoora form bana rahe)
        SS["_pg"] = pg.title
        if not SS.pop("_keep", False):
            for x in [x for x in SS if str(x).endswith("_view")]:
                SS.pop(x)
    pg.run()


try:
    main()
except db.DbError as e:
    st.error(str(e))
