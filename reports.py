"""Khata, outstanding, reminder aur saari reports (DataFrame)."""
import datetime as dt
import pandas as pd
import db
from calc import DUE_NAME, TRACK, WORKS, cert_rows, d_, ddmm, names_of, paid_map, spare_qty, spare_text, r2, stock


def df(rs, cols, tot=()):
    x = pd.DataFrame(rs, columns=cols)
    if len(x) and tot:
        t = {c: "" for c in cols}
        t[cols[0]] = "TOTAL"
        for c in tot:
            t[c] = r2(pd.to_numeric(x[c]).sum())
        num = [c for c in cols if pd.api.types.is_numeric_dtype(x[c]) and c not in tot]
        for c in num:
            t[c] = None
        x = pd.concat([x, pd.DataFrame([t])], ignore_index=True)
        for c in list(tot) + num:
            x[c] = pd.to_numeric(x[c])
    return x


def inr_(rs, a, b):
    return sorted((r for r in rs if a <= r["date"] <= b), key=lambda r: (r["date"], str(r.get("no", "")).zfill(8)))


def balances():
    """customer id -> kul baaki (opening + bill - payment)"""
    m = {c["id"]: r2(c.get("opening")) for c in db.rows("customer")}
    for i in db.rows("invoice"):
        m[i["cust"]] = r2(m.get(i["cust"], 0) + i["total"])
    for p in db.rows("payment"):
        m[p["cust"]] = r2(m.get(p["cust"], 0) - p["amount"])
    return m


def sales(a, b, branch="All"):
    pm = paid_map(db.rows("payment"))
    rs = []
    for i in inr_(db.rows("invoice"), a, b):
        if branch in ("All", i.get("branch")):
            t = i.get("tot", {})
            rs.append([i["no"], ddmm(i["date"]), i["cname"], i.get("cgst", ""), "Tax Invoice" if i.get("tax") else "Bill of Supply", i.get("branch", ""),
                       t.get("taxable", i["total"]), r2(t.get("cgst", 0) + t.get("sgst", 0) + t.get("igst", 0)), i["total"], pm.get(i["id"], 0.0),
                       r2(i["total"] - pm.get(i["id"], 0))])
    return df(rs, ["Invoice No", "Date", "Customer", "GSTIN", "Type", "Branch", "Taxable", "GST", "Total", "Received", "Balance"],
              ["Taxable", "GST", "Total", "Received", "Balance"])


def item_sales(a, b, branch="All"):
    m = {}
    for i in inr_(db.rows("invoice"), a, b):
        if branch in ("All", i.get("branch")):
            for x in i["lines"]:
                z = m.setdefault(x["item"], [0, 0])
                z[0] += float(x["qty"])
                z[1] += float(x["qty"]) * float(x["rate"])
    return df([[k, q, r2(v), r2(v / q) if q else 0] for k, (q, v) in sorted(m.items(), key=lambda z: -z[1][1])], ["Item", "Qty", "Amount", "Average rate"], ["Qty", "Amount"])


def customer_sales(a, b, branch="All"):
    m, bal = {}, balances()
    N = {c["id"]: c["name"] for c in db.rows("customer")}
    for i in inr_(db.rows("invoice"), a, b):
        if branch in ("All", i.get("branch")):
            z = m.setdefault(i["cust"], [N.get(i["cust"], i["cname"]), 0, 0.0])
            z[1] += 1
            z[2] += i["total"]
    return df([[*v, bal.get(k, 0.0)] for k, v in sorted(m.items(), key=lambda z: -z[1][2])], ["Customer", "Bills", "Billed amount", "Balance now"], ["Bills", "Billed amount", "Balance now"])


def outstanding():
    b = balances()
    rs = [[c["name"], c.get("mobile", ""), b[c["id"]]] for c in db.rows("customer") if abs(b.get(c["id"], 0)) >= 1]
    return df(sorted(rs, key=lambda r: -r[2]), ["Customer", "Mobile", "Balance"], ["Balance"])


def bill_outstanding(today):
    pm = paid_map(db.rows("payment"))
    rs = []
    for i in sorted(db.rows("invoice"), key=lambda r: r["date"]):
        x = r2(i["total"] - pm.get(i["id"], 0))
        if x >= 1:
            rs.append([i["no"], ddmm(i["date"]), i["cname"], i["total"], pm.get(i["id"], 0.0), x, (today - d_(i.get("due") or i["date"])).days])
    return df(rs, ["Invoice No", "Date", "Customer", "Total", "Received", "Balance", "Days overdue"], ["Total", "Received", "Balance"])


def ledger(cid, a, b):
    c = db.get("customer", cid) or {}
    ev = [(i["date"], 0, "Invoice " + str(i["no"]), i["total"], 0.0) for i in db.rows("invoice") if i["cust"] == cid]
    ev += [(p["date"], 1, f"Payment - {p['mode']}" + (f" ({p['ref']})" if p.get("ref") else ""), 0.0, p["amount"]) for p in db.rows("payment") if p["cust"] == cid]
    ev.sort()
    bal = r2(c.get("opening"))
    bal = r2(bal + sum(e[3] - e[4] for e in ev if e[0] < a))
    rs = [["", "Opening balance", None, None, bal]]
    for d, _, t, x, y in ev:
        if a <= d <= b:
            bal = r2(bal + x - y)
            rs.append([ddmm(d), t, x or None, y or None, bal])
    x = pd.DataFrame(rs, columns=["Date", "Details", "Bill (Dr)", "Received (Cr)", "Balance"])
    for k in ("Bill (Dr)", "Received (Cr)"):
        x[k] = pd.to_numeric(x[k])
    t = {"Date": "TOTAL", "Details": "Closing balance", "Bill (Dr)": x["Bill (Dr)"].sum(), "Received (Cr)": x["Received (Cr)"].sum(), "Balance": bal}
    return pd.concat([x, pd.DataFrame([t])], ignore_index=True), bal


def payments(a, b):
    N = {i["id"]: i["no"] for i in db.rows("invoice")}
    return df([[p["no"], ddmm(p["date"]), p["cname"], N.get(p.get("inv"), "On account"), p["mode"], p.get("ref", ""), p["amount"]] for p in inr_(db.rows("payment"), a, b)],
              ["Receipt No", "Date", "Customer", "Invoice", "Mode", "Ref", "Amount"], ["Amount"])


def purchases(a, b):
    return df([[p["no"], ddmm(p["date"]), p["supplier"], ", ".join(f"{x['item']} x {x['qty']:g}" for x in p["lines"]), p["total"], p["paid"], r2(p["total"] - p["paid"])]
               for p in inr_(db.rows("purchase"), a, b)], ["Bill No", "Date", "Supplier", "Items", "Total", "Paid", "To pay"], ["Total", "Paid", "To pay"])


def expenses(a, b, branch="All"):
    return df([[ddmm(e["date"]), e["cat"], e.get("to", ""), e.get("branch", ""), e["mode"], e.get("note", ""), e["amount"]] for e in inr_(db.rows("expense"), a, b)
               if branch in ("All", e.get("branch"))], ["Date", "Category", "Paid to", "Branch", "Mode", "Note", "Amount"], ["Amount"])


def pnl(a, b):
    """Mahine-wise: bikri (GST ke bina) - kharid - kharcha"""
    m = {}
    for k, kind in ((0, "invoice"), (1, "purchase"), (2, "expense")):
        for r in inr_(db.rows(kind), a, b):
            v = r.get("tot", {}).get("taxable", r.get("total")) if k == 0 else r["total"] if k == 1 else r["amount"]
            m.setdefault(r["date"][:7], [0.0, 0.0, 0.0])[k] += v
    return df([[d_(k + "-01").strftime("%b %Y"), r2(s), r2(p), r2(e), r2(s - p - e)] for k, (s, p, e) in sorted(m.items())],
              ["Month", "Sales (without GST)", "Purchases", "Expenses", "Profit"], ["Sales (without GST)", "Purchases", "Expenses", "Profit"])


def gst(a, b):
    rs = []
    for i in inr_(db.rows("invoice"), a, b):
        if i.get("tax"):
            t = i["tot"]
            rs.append([i["no"], ddmm(i["date"]), i["cname"], i.get("cgst", ""), i.get("pos", ""), t["taxable"], t["cgst"], t["sgst"], t["igst"], i["total"]])
    return df(rs, ["Invoice No", "Date", "Customer", "GSTIN", "Place of supply", "Taxable", "CGST", "SGST", "IGST", "Total"], ["Taxable", "CGST", "SGST", "IGST", "Total"])


def stock_now():
    it = db.rows("item")
    return it, stock(it, db.rows("challan"), db.rows("invoice"), db.rows("purchase"), db.rows("stockadj"))


def level(i, q):
    n, m = q[i["name"].strip().lower()], float(i.get("min") or 0)
    return "Opening stock missing" if n < 0 else "LOW" if m and n <= m else "OK"


def stock_report():
    it, q = stock_now()
    return df([[i["name"], i["unit"], q[i["name"].strip().lower()], float(i.get("min") or 0), i.get("cost") or 0.0, r2(max(0, q[i["name"].strip().lower()]) * (i.get("cost") or 0)),
                level(i, q)] for i in it if i.get("track")],
              ["Item", "Unit", "In stock", "Minimum", "Cost", "Stock value", "Status"], ["Stock value"])


def certs(a, b):
    return df([[c["no"], ddmm(c["date"]), c["cname"], ", ".join(f"{r['type']} {r['cap']} x {r['qty']}" for r in c["rows"]), sum(r["qty"] for r in c["rows"]), ddmm(c["next"])]
               for c in inr_(db.rows("cert"), a, b)], ["Certificate No", "Date", "Customer", "Extinguishers", "Qty", "Next due"], ["Qty"])


def due(today, days):
    """Kaam jo aane wala / nikal gaya hai: [kind, id, cust, naam, kya, tareekh, bache din]"""
    lim = (today + dt.timedelta(days)).isoformat()
    out, ev, certs_ = [], [], db.rows("cert")
    track = lambda w: TRACK.get(w, "refill")
    for c in certs_:
        ev.append(("cert", c, track(c.get("work") or WORKS[0]), c["date"], c["next"], f"Certificate {c['no']} ({sum(r['qty'] for r in c['rows'])} nos)"))
    # certificate na banaya ho to bhi bill / challan se yaad dilaye
    hasc, inv = {c.get("inv") for c in certs_}, db.rows("invoice")
    billed, it = {x for i in inv for x in i.get("challans", [])}, db.rows("item")
    for kind, name, rs in (("invoice", "Invoice", [i for i in inv if i["id"] not in hasc]), ("challan", "Challan", [c for c in db.rows("challan") if c["id"] not in billed])):
        for r in rs:
            if r.get("next_due"):
                ev.append((kind, r, track(r.get("work")), r.get("done_on") or r["date"], r["next_due"], f"{name} {r['no']} ({sum(x['qty'] for x in cert_rows(r['lines'], it))} nos)"))
    # naya kaam purane ko band karta hai: servicing koi bhi kaam, refilling sirf refilling / nayi supply, HP test sirf HP test
    covers = {"service": ("service", "refill", "new", "hpt"), "refill": ("refill", "new"), "new": ("refill", "new"), "hpt": ("hpt",)}
    for kind, c, t, date, nx, txt in ev:
        edge = (d_(nx) - dt.timedelta((d_(nx) - d_(date)).days // 6)).isoformat()
        if nx <= lim and not c.get("done") and not any(o[2] in covers[t] and o[1]["cust"] == c["cust"] and o[3] >= edge and o[3] > date for o in ev):
            out.append((kind, c["id"], c["cust"], f"{DUE_NAME[t]} due - {txt}", nx))
    G = {}
    for q in db.rows("cylinder"):
        if q.get("status", "Active") == "Active":
            for k, t in (("svc_next", "Servicing"), ("next", "Refilling"), ("hpt_next", "HP testing")):
                if q.get(k) and q[k] <= lim:
                    G.setdefault((q["cust"], t, q[k]), []).append(q)
    for (c, t, d), z in G.items():
        s = ", ".join(q["sr"] for q in z[:8]) + (" ..." if len(z) > 8 else "")
        out.append(("cylinder", z[0]["id"], c, f"{t} due - {len(z)} extinguishers (Sr. {s})", d))
    for m in db.rows("amc"):
        if m["end"] <= lim and not m.get("done"):
            out.append(("amc", m["id"], m["cust"], f"AMC renewal - contract {m['no']}", m["end"]))
        for v in m.get("visits", []):
            if not v.get("done") and v["date"] <= lim:
                out.append(("visit", m["id"] + "|" + v["date"], m["cust"], f"AMC visit - contract {m['no']}", v["date"]))
    return sorted(((*x, (d_(x[4]) - today).days) for x in out), key=lambda x: x[4])


def due_report(today, days):
    N = {c["id"]: c for c in db.rows("customer")}
    return df([[N.get(c, {}).get("name", ""), N.get(c, {}).get("mobile", ""), t, ddmm(d), n] for _, _, c, t, d, n in due(today, days)],
              ["Customer", "Mobile", "Work due", "Due date", "Days left"])


def spares():
    """Customer ke paas rakhe spare extinguisher jo wapas nahi aaye"""
    return df([[j["no"], ddmm(j["date"]), j["cname"], j.get("cmob", ""), spare_text(j), spare_qty(j)] for j in sorted(db.rows("job"), key=lambda r: r["date"])
               if spare_qty(j) and not j.get("spare_back")], ["Received Challan", "Date", "Customer", "Mobile", "Spare extinguishers", "Qty"], ["Qty"])


def trainings(a, b):
    return df([[t["no"], ddmm(t["date"]), t["cname"], t.get("site", ""), t.get("trainer", ""), len(names_of(t["people"]))] for t in inr_(db.rows("training"), a, b)],
              ["Certificate No", "Training date", "Customer", "Place of training", "Trainer", "Staff trained"], ["Staff trained"])
