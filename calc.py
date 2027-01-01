"""Hisaab ke niyam: amount, GST, number, words, tareekh, stock."""
import calendar, datetime as dt, re
from decimal import Decimal, ROUND_HALF_UP

ETYPES = ["ABC", "DCP", "BC", "CO2", "Water", "Mechanical Foam", "Clean Agent", "Wet Chemical (K)", "Class D"]
CATS = ["Refilling", "New Extinguisher", "Spare Part", "Service", "Other"]
UNITS = ["EACH", "NOS", "PCS", "SET", "KG", "MTR", "LTR", "JOB"]
MODES = ["UPI", "Cash", "Bank transfer (NEFT/RTGS/IMPS)", "Cheque", "Card", "Other"]
EXPENSE = ["Vehicle / Fuel", "Salary", "Labour", "Shop rent", "Electricity", "Transport", "Hydro test charges", "Office expenses", "Repairs", "Other"]
JOB_STATUS = ["Received", "In process", "Ready", "Delivered"]
WORKS = ["Supplied Refilling & Services", "Refilling & Services", "Supplied", "Inspected & Serviced", "Hydraulic Pressure Tested & Serviced"]
WORK_HEAD = {WORKS[0]: "Supplied Refilled & Serviced", WORKS[1]: "Refilled & Serviced", WORKS[2]: "Supplied", WORKS[3]: "Inspected & Serviced",
             WORKS[4]: "Hydro Tested & Serviced"}
# kaam -> agli due tareekh ka niyam (mahine Settings me badalte hain)
TRACK = {WORKS[0]: "refill", WORKS[1]: "refill", WORKS[2]: "new", WORKS[3]: "service", WORKS[4]: "hpt"}
DUE_NAME = {"service": "Servicing", "refill": "Refilling", "hpt": "HP testing", "new": "Refilling (new supply)"}
DUE_TAG = {"service": ("Serviced on", "SERVICING DUE"), "refill": ("Refilled on", "REFILLING DUE"), "hpt": ("HP tested on", "HP TEST DUE"), "new": ("Supplied on", "REFILLING DUE")}

# firm ki jaankari customer ke apne bill se
DEFAULTS = dict(
    name="Rapid Fire Prevention", address="G-20, Swastik Chembers, Near Makarpura Bus Depot, Makarpura Road, Vadodara, Gujarat, 390010",
    branch='D-1303, "VEENA", Jesalpark, Near Poornima Hindi School, Ambicanagar, Odhav, Ahmedabad-382415', branches=["Vadodara", "Ahmedabad"],
    cert_address="G-20, Swastik Chembers, Besides Depot, Makarpura Road, Vadodara 390 010, GUJARAT",
    cert_branch="D-1303, Jesalpark, Near Poornima Hindi School, Ambica Nagar, Odhav, Ahmedabad-382 415",
    mobile="8866396939", email="rapidgroupbaroda@gmail.com", pan="ADUPP6009R", gstin="", owner="Shravan Pillai",
    bank_name="Rapid Fire Prevention", ifsc="BARB0RVDESA", acno="01990200000743", bank="Bank of Baroda, R V DESAI RD BRANCH", upi="8866396939-7@ybl",
    qr_amount=False, cert_sign=False, terms="1. Goods once sold will not be taken back or exchanged\n2. All disputes are subject to Vadodara jurisdiction only",
    start_invoice=863, start_challan=10, start_quote=1, start_job=1, start_cert=863, start_payment=1, fy_reset=False,
    remind_days=30, credit_days=0, start_proforma=1, start_training=1,
    tr_phones="0265-3932598, 09276207147, 08866396939\n0265-2637848, 09376217845, 09274919848", tr_email="rapid848@yahoo.com / pillai_shravan@yahoo.com",
    tr_tag="SUPPLIER OF FIRE FIGHTING, SAFETY & SECURITY EQUIPMENTS", tr_address="G/12, Swastik Chambers, Nr. Makarpura Bus Depot, Makarpura Road, Vadodara-390 010.",
    tr_footer='1303, "VEENA", Ambica Nagar, Odhav, Ahmedabad-382 415', tr_sign="Proprietor",
    tr_body="Training followed by Live Demonstration & Mock Drill for Fire Awareness which includes Fire Extinguisher Operation at the time of emergency", due_service=3, due_refill=12, due_hpt=36, due_new=12,
    due_msg=("Dear {customer},\nReminder from {company}:\n{work}\nDue date: {date}\nPlease confirm a suitable day for our visit.\nMobile: {mobile}"))


def r2(x):
    return float(Decimal(str(x or 0)).quantize(Decimal("0.01"), ROUND_HALF_UP))


def r0(x):
    return float(Decimal(str(x or 0)).quantize(Decimal("1"), ROUND_HALF_UP))


def inr(v, dec=None):
    """12,34,567 / 12,34,567.50 (paise tabhi jab ho)"""
    v = r2(v)
    if dec is None:
        dec = 0 if float(v).is_integer() else 2
    s = f"{abs(v):.{dec}f}"
    a, _, b = s.partition(".")
    if len(a) > 3:
        a = re.sub(r"(?<=\d)(?=(\d\d)+$)", ",", a[:-3]) + "," + a[-3:]
    return ("-" if v < 0 else "") + a + ("." + b if b else "")


def qty(v):
    return f"{float(v or 0):g}"


ONES = ("Zero One Two Three Four Five Six Seven Eight Nine Ten Eleven Twelve Thirteen Fourteen Fifteen Sixteen Seventeen Eighteen Nineteen").split()
TENS = "x x Twenty Thirty Forty Fifty Sixty Seventy Eighty Ninety".split()


def num_words(n):
    n = int(n)
    if n < 20:
        return ONES[n]
    if n < 100:
        return TENS[n // 10] + (" " + ONES[n % 10] if n % 10 else "")
    for d, w in ((10 ** 7, "Crore"), (10 ** 5, "Lakh"), (1000, "Thousand"), (100, "Hundred")):
        if n >= d:
            return num_words(n // d) + " " + w + (" " + num_words(n % d) if n % d else "")


def words(v):
    v = abs(r2(v))
    p = int(round(v * 100)) % 100
    return num_words(int(v)) + " Rupees" + (f" and {num_words(p)} Paise" if p else "")


def d_(s):
    return dt.date.fromisoformat(s)


def ddmm(s):
    return d_(s).strftime("%d/%m/%Y") if s else ""


def add_months(d, m):
    y, k = divmod(d.year * 12 + d.month - 1 + m, 12)
    return dt.date(y, k + 1, min(d.day, calendar.monthrange(y, k + 1)[1]))


def next_due(s, months=12):
    """10/03/2026 -> 09/03/2027 (customer ke certificate jaisa)"""
    return (add_months(d_(s), months) - dt.timedelta(1)).isoformat()


def due_on(s, track, f):
    """Kaam ki tareekh + us kaam ke mahine (Settings se)"""
    return next_due(s, int(f["due_" + track]))


def fy(s):
    d = d_(s)
    y = d.year - (d.month < 4)
    return f"{y}-{(y + 1) % 100:02d}"


def next_no(rs, start, date, reset):
    """Aakhri number + 1. reset=True ho to har 1 April se naya."""
    if reset:
        rs = [r for r in rs if fy(r["date"]) == fy(date)]
    ns = [int(r["no"]) for r in rs if str(r.get("no", "")).isdigit()]
    return str(max(ns) + 1 if ns else (1 if reset and fy(date) != fy(dt.date.today().isoformat()) else int(start)))


def dup(rs, no, date, me=None):
    return any(str(r["no"]).strip().lower() == str(no).strip().lower() and fy(r["date"]) == fy(date) and r["id"] != me for r in rs)


def totals(d):
    """Bill ka jod. d: lines, discount, freight, tax(bool), inter(bool)"""
    ln = d.get("lines", [])
    for x in ln:
        x["amount"] = r2(float(x["qty"]) * float(x["rate"]))
    sub = r2(sum(x["amount"] for x in ln))
    disc, fr = r2(d.get("discount")), r2(d.get("freight"))
    out = dict(sub=sub, discount=disc, freight=fr, taxable=r2(sub - disc + fr), cgst=0.0, sgst=0.0, igst=0.0, round=0.0)
    if d.get("tax"):
        k = (sub - disc) / sub if sub else 0
        t = sum(x["amount"] * k * float(x.get("gst") or 0) / 100 for x in ln)
        t += fr * max([float(x.get("gst") or 0) for x in ln] or [0]) / 100
        if d.get("inter"):
            out["igst"] = r2(t)
        else:
            out["cgst"] = out["sgst"] = r2(t / 2)
    g = out["taxable"] + out["cgst"] + out["sgst"] + out["igst"]
    out["total"] = r0(g)
    out["round"] = r2(out["total"] - g)
    out["qty"] = sum(float(x["qty"]) for x in ln)
    return out


def merge_lines(docs):
    """Kai challan ki lines ek bill me: same item + unit + rate jud jaye."""
    out = {}
    for d in docs:
        for x in d.get("lines", []):
            k = (x["item"].strip().lower(), x["unit"], float(x["rate"]))
            if k in out:
                out[k]["qty"] += float(x["qty"])
            else:
                out[k] = {**x, "qty": float(x["qty"])}
    return list(out.values())


def cap_kg(s):
    m = re.search(r"\d+(\.\d+)?", s or "")
    return float(m.group()) if m else 0


def cert_rows(lines, items):
    """Bill ki lines se certificate ka table: sirf refilling / naye extinguisher."""
    M = {i["name"].strip().lower(): i for i in items}
    out = {}
    for x in lines:
        i = M.get(x["item"].strip().lower())
        if i and i.get("etype") and i.get("cap") and i["cat"] in ("Refilling", "New Extinguisher", "Service"):
            k = (i["etype"], i["cap"])
            out[k] = out.get(k, 0) + float(x["qty"])
    rs = [dict(type=t, cap=c, qty=int(q)) for (t, c), q in out.items() if q >= 1]
    return sorted(rs, key=lambda r: (r["type"], -cap_kg(r["cap"])))


def stock(items, challans, invoices, purchases, adj):
    """Challan par maal nikalta hai. Challan wale bill me dobara nahi ghatta, sirf bill me jo zyada ho wahi."""
    K = lambda n: n.strip().lower()
    q = {K(i["name"]): float(i.get("opening") or 0) for i in items if i.get("track")}

    def move(n, v):
        if K(n) in q:
            q[K(n)] += v

    C = {c["id"]: c for c in challans}
    for c in challans:
        for x in c["lines"]:
            move(x["item"], -float(x["qty"]))
    for b in invoices:
        left = {}
        for cid in b.get("challans", []):
            for x in C.get(cid, {}).get("lines", []):
                left[K(x["item"])] = left.get(K(x["item"]), 0) + float(x["qty"])
        for x in b["lines"]:
            n = K(x["item"])
            use = min(left.get(n, 0), float(x["qty"]))
            left[n] = left.get(n, 0) - use
            move(n, -(float(x["qty"]) - use))
    for p in purchases:
        for x in p["lines"]:
            move(x["item"], float(x["qty"]))
    for a in adj:
        move(a["item"], float(a["qty"]))
    return q


def paid_map(payments):
    m = {}
    for p in payments:
        if p.get("inv"):
            m[p["inv"]] = r2(m.get(p["inv"], 0) + p["amount"])
    return m


def guess_work(lines, items):
    """Bill ki lines se andaza: refilling / nayi supply / servicing / HP testing"""
    M = {i["name"].strip().lower(): i for i in items}
    z = [M[x["item"].strip().lower()] for x in lines if x["item"].strip().lower() in M]
    z = [i for i in z if i.get("etype") and i.get("cap")]
    cats = {i["cat"] for i in z}
    if cats == {"New Extinguisher"}:
        return WORKS[2]
    if cats == {"Service"}:
        return WORKS[4] if any(re.search(r"hydro|hydraulic|\bhpt?\b|pressure test", i["name"], re.I) for i in z) else WORKS[3]
    return WORKS[0]


def serials(t):
    """'314 to 318, RF-7' -> ['314', ..., '318', 'RF-7']"""
    out = []
    for p in re.split(r"[,;\n]+", t or ""):
        p = p.strip()
        m = re.fullmatch(r"(.*?)(\d+)\s*(?:to|-)\s*(.*?)(\d+)", p, re.I)
        if m and m[3].strip() in ("", m[1].strip()) and 0 <= int(m[4]) - int(m[2]) < 500:
            out += [f"{m[1]}{n:0{len(m[2])}d}" for n in range(int(m[2]), int(m[4]) + 1)]
        elif p:
            out.append(p)
    return out


def spare_text(d):
    s = [f"{x['type']} {x['cap']} x {int(x['qty'])}" + (f" (Sr. {x['sr']})" if x.get("sr") else "") for x in d.get("spares", [])]
    return "; ".join(s) or (f"{int(d['loaner'])} NOS" if d.get("loaner") else "")


def spare_qty(d):
    return int(sum(x["qty"] for x in d.get("spares", [])) or d.get("loaner") or 0)


def names_of(t):
    """Ek line me ek naam ya comma se alag; number (1. / 2)) hata do"""
    return [x for x in (re.sub(r"^\s*\d+\s*[.)-]\s*", "", p).strip(" .;") for p in re.split(r"[,\n;]+", t or "")) if x]
