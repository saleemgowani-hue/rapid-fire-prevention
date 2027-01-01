"""PDF (bill, challan, certificate, quotation, receipt, sticker, report) aur Excel."""
import io, urllib.parse
from pathlib import Path
from xml.sax.saxutils import escape
import pandas as pd, qrcode
from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle
from calc import DUE_TAG, WORK_HEAD, WORKS, ddmm, inr, names_of, num_words, qty, spare_text, totals, words

B = Path(__file__).parent
for n, f in (("R", "Roboto-Regular"), ("RB", "Roboto-Bold"), ("C", "ComicRelief-Regular"), ("CB", "ComicRelief-Bold")):
    pdfmetrics.registerFont(TTFont(n, str(B / "fonts" / (f + ".ttf"))))
W, H = A4
RED = "#C62828"
SW = pdfmetrics.stringWidth


def img(name):
    return ImageReader(str(B / name))


def wrap(t, font, size, w):
    """Shabd par todna; bahut lamba shabd ho to akshar par."""
    out = []
    for para in str(t or "").split("\n"):
        cur = ""
        for word in para.split():
            while SW(word, font, size) > w:
                k = len(word)
                while k > 1 and SW(word[:k], font, size) > w:
                    k -= 1
                if cur:
                    out.append(cur)
                    cur = ""
                out.append(word[:k])
                word = word[k:]
            if cur and SW(cur + " " + word, font, size) > w:
                out.append(cur)
                cur = word
            else:
                cur = (cur + " " + word).strip()
        out.append(cur)
    return out


class Pen:
    """Upar se naape gaye y (jaise PDF viewer me dikhta hai)."""

    def __init__(s, c):
        s.c = c

    def t(s, x, y, txt, font="R", size=8.2, al="l", col="#000000"):
        s.c.setFont(font, size)
        s.c.setFillColor(colors.HexColor(col))
        f = {"l": s.c.drawString, "c": s.c.drawCentredString, "r": s.c.drawRightString}[al]
        f(x, H - y, str(txt))

    def box(s, x0, y0, x1, y1, fill=None):
        s.c.setStrokeColor(colors.black)
        s.c.setLineWidth(.75)
        if fill:
            s.c.setFillColor(colors.HexColor(fill))
        s.c.rect(x0, H - y1, x1 - x0, y1 - y0, stroke=1, fill=1 if fill else 0)

    def line(s, x0, y0, x1, y1, w=.75, col="#000000"):
        s.c.setLineWidth(w)
        s.c.setStrokeColor(colors.HexColor(col))
        s.c.line(x0, H - y0, x1, H - y1)

    def im(s, name, x, y, w, h):
        s.c.drawImage(name if isinstance(name, ImageReader) else img(name), x, H - y - h, w, h, mask="auto", preserveAspectRatio=True)

    def runs(s, x, y, parts, size=8.6, al="c", gap=11):
        """[(bold label, value)] ek line me"""
        w = sum(SW(a, "RB", size) + SW(b, "R", size) + (3 if a else 0) for a, b in parts) + gap * (len(parts) - 1)
        x = x - w / 2 if al == "c" else x
        for a, b in parts:
            if a:
                s.t(x, y, a, "RB", size)
                x += SW(a, "RB", size) + 3
            s.t(x, y, b, "R", size)
            x += SW(b, "R", size) + gap


def upi_link(f, amount=0):
    q = {"pa": f["upi"], "pn": f["name"], "tn": f["name"], "cu": "INR"}
    if amount:
        q["am"] = f"{amount:.2f}"
    return "upi://pay?" + urllib.parse.urlencode(q, quote_via=urllib.parse.quote, safe="@")


def qr(text):
    q = qrcode.QRCode(border=0, box_size=8, error_correction=qrcode.constants.ERROR_CORRECT_M)
    q.add_data(text)
    b = io.BytesIO()
    q.make_image().save(b, "PNG")
    b.seek(0)
    return ImageReader(b)


X0, X1, MID = 30, 565, 298


def _head(p, title, tag, d, f, cells):
    """Upar ka hissa; table kahan se shuru ho wo y lautata hai."""
    p.t(28, 24, title, "RB", 9)
    if tag:
        a = 28 + SW(title, "RB", 9) + 8
        w = SW(tag, "RB", 8.6)
        p.c.setStrokeColor(colors.HexColor("#8A8A99"))
        p.c.roundRect(a, H - 29, w + 8, 15, 2)
        p.t(a + 4, 24.5, tag, "RB", 8.6, col="#8A8A99")
    p.t(303, 52.5, f["name"], "RB", 12, "c")
    y = 65
    for l in wrap(f["address"], "R", 8.8, 372):
        p.t(303, y, l, "R", 8.8, "c")
        y += 10.8
    parts = [("Mobile:", f["mobile"]), ("Email:", f["email"])] + ([("PAN Number:", f["pan"])] if f["pan"] else [])
    p.runs(303, y + 1.5, parts)
    y += 12
    if f["gstin"]:
        p.runs(303, y + 1, [("GSTIN:", f["gstin"])])
        y += 11
    for i, l in enumerate(wrap("Branch: " + f["branch"], "R", 8.6, 360) if f["branch"] else []):
        if i == 0:
            p.runs(303, y + 1, [("Branch:", l[8:])])
        else:
            p.t(303, y + 1, l, "R", 8.6, "c")
        y += 10.6
    bot = max(116, y + 1)
    p.box(X0, 37, X1, bot)
    p.im("logo.png", 37, 57, 66, 38)
    # BILL TO
    y = bot + 15
    p.t(36, y, {"Q": "TO", "P": "TO", "R": "RECEIVED FROM"}.get(title[0], "BILL TO"), "RB", 7.8)
    y += 13.5
    for l in wrap(d["cname"], "RB", 8.4, MID - 44):
        p.t(36, y, l, "RB", 8.4)
        y += 11
    y += 1
    if d.get("caddr"):
        p.t(36, y, "Address:", size=8)
        for l in wrap(d["caddr"], "R", 8, MID - 78):
            p.t(72, y, l, size=8)
            y += 10.8
    for a, k in (("Mobile:", "cmob"), ("GSTIN:", "cgst"), ("Attn:", "cattn")):
        if d.get(k):
            p.t(36, y + 1, a, size=8)
            p.t(72, y + 1, d[k], size=8)
            y += 11
    left = y
    # daayi taraf ke khaane: pehli line 2, baad me 3-3
    rows, rest = [cells[:2]], cells[2:]
    while rest:
        rows.append(rest[:3])
        rest = rest[3:]
    y = bot
    for i, r in enumerate(rows):
        n = len(r) if len(r) > 1 or i == 0 else 3
        cw = (X1 - MID) / n
        h, blk = 0, []
        for j, (a, v) in enumerate(r):
            la, lv = wrap(a, "RB", 8.4, cw - 8), wrap(v, "R", 8.6, cw - 8)
            blk.append((MID + cw * (j + .5), la, lv))
            h = max(h, len(la) * 10.4 + len(lv) * 10.6)
        for x, la, lv in blk:
            yy = y + 15
            for l in la:
                p.t(x, yy, l, "RB", 8.4, "c")
                yy += 10.4
            for l in lv:
                p.t(x, yy + .6, l, "R", 8.6, "c")
                yy += 10.6
        y += max(35, h + 13)
        if i < len(rows) - 1:
            p.line(MID, y, X1, y)
    end = max(left + 2, y, bot + 79)
    p.box(X0, bot, X1, end)
    p.line(MID, bot, MID, end)
    return end


FOOT0, FOOT1 = 627, 793


COMPANY = dict(img="sign.png", name="")


def _sign(p, s, x, y, w, h):
    """Jis ID se document bana uska signature. s: img (file / bytes / None), name"""
    if s.get("img"):
        p.im(s["img"] if isinstance(s["img"], str) else ImageReader(io.BytesIO(s["img"])), x, y, w, h)


def _foot(p, f, total, qr_amt=0, bank=True, sign=None, terms=True):
    p.box(X0, FOOT0, X1, FOOT1)
    p.t(36, 638.5, "Total Amount (in words)", "RB", 8.4)
    s = 8.2
    while SW(words(total), "R", s) > 520:
        s -= .2
    p.t(36, 651, words(total), size=s)
    p.line(X0, 657, X1, 657)
    p.line(X0, 725, X1, 725)
    p.line(MID, 657, MID, FOOT1)
    if bank:
        p.t(36, 668.5, "Bank Details", "RB", 8.4)
        for i, (a, b) in enumerate((("Name:", f["bank_name"]), ("IFSC Code:", f["ifsc"]), ("Account No:", f["acno"]), ("Bank:", f["bank"]))):
            p.t(36, 681.5 + i * 12.7, a, size=8.1)
            p.t(116, 681.5 + i * 12.7, wrap(b, "R", 8.1, 178)[0], size=8.1)
        if f["upi"]:
            p.t(301, 668.5, "Payment QR Code", "RB", 8.4)
            p.t(301, 684, "UPI ID:", size=8)
            p.t(301, 694, f["upi"], size=8)
            p.im("upi_logos.png", 301, 701.5, 116, 7.6)
            p.im(qr(upi_link(f, qr_amt)), 507, 661.5, 52, 52)
            if qr_amt:
                p.t(533, 721, f"₹ {inr(qr_amt)}", "RB", 7, "c")
    if terms:
        p.t(36, 736.5, "Terms and Conditions", "RB", 8.4)
        for i, l in enumerate(wrap(f["terms"], "R", 7.6, 256)[:5]):
            p.t(36, 748.5 + i * 9.6, l, size=7.6)
    sign = sign or COMPANY
    _sign(p, sign, 394, 733, 75, 37)
    if sign["name"]:
        p.t(561, 735, "Prepared by: " + sign["name"][:34], size=7, al="r")
    p.t(431, 780.5, "Authorised Signatory For", size=8.2, al="c")
    p.t(431, 790, f["name"], size=8.2, al="c")


def bill_pdf(kind, d, f, received=0.0, priced=True, copy="", sign=None):
    """kind: invoice challan quote job. Sab ek hi layout."""
    T = totals({**d, "lines": [dict(x) for x in d["lines"]]})
    dd = ddmm(d["date"])
    if kind == "invoice":
        title = "TAX INVOICE" if d.get("tax") else "BILL OF SUPPLY"
        copy = copy or "ORIGINAL FOR RECIPIENT"
        cells = [("Invoice No.", d["no"]), ("Invoice Date", dd)]
        cells += [x for x in (("Delivery Challan No", d.get("chno")), ("Delivery Challan Date", d.get("chdate")), ("Certificate No", d.get("certno")),
                              ("PO No.", d.get("po")), ("PO Date", ddmm(d.get("po_date", ""))), ("Due Date", ddmm(d.get("due", ""))), ("Vehicle No.", d.get("vehicle"))) if x[1]]
    elif kind == "challan":
        title = "DELIVERY CHALLAN"
        cells = [("Challan No.", d["no"]), ("Challan Date", dd)] + [x for x in (("Vehicle No.", d.get("vehicle")), ("PO No.", d.get("po")), ("PO Date", ddmm(d.get("po_date", "")))) if x[1]]
    elif kind == "quote":
        pf = d.get("ptype") == "Proforma Invoice"
        title = "PROFORMA INVOICE" if pf else "QUOTATION"
        cells = [("Proforma No." if pf else "Quotation No.", d["no"]), ("Date", dd)] + [x for x in (("Valid Till", ddmm(d.get("valid", ""))), ("Enquiry Ref.", d.get("po"))) if x[1]]
    else:
        title = "RECEIVED CHALLAN"
        cells = [("Received Challan No.", d["no"]), ("Received On", dd)] + [x for x in (
            ("PO No.", d.get("po")), ("PO Date", ddmm(d.get("po_date", ""))), ("Ready By", ddmm(d.get("expected", ""))), ("Vehicle No.", d.get("vehicle")), ("Technician", d.get("tech"))) if x[1]]
    if d.get("tax") and d.get("pos"):
        cells.append(("Place of Supply", d["pos"]))
    buf = io.BytesIO()
    c = canvas.Canvas(buf, A4)
    c.setTitle(f"{title} {d['no']} - {d['cname']}")
    p = Pen(c)
    v = [X0, 79, 385, 449, 496, X1] if priced else [X0, 79, 465, X1]
    hd = ["S.NO.", "ITEMS", "QTY.", "RATE", "AMOUNT"] if priced else ["S.NO.", "ITEMS", "QTY."]
    # neeche ke jod
    foot = []
    if priced:
        m = lambda x: "₹ " + inr(x)
        if T["discount"] or T["freight"] or d.get("tax"):
            foot.append(("SUB TOTAL", "", inr(T["sub"])))
        if T["discount"]:
            foot.append(("DISCOUNT", "", "- " + inr(T["discount"])))
        if T["freight"]:
            foot.append(("TRANSPORT / FREIGHT", "", inr(T["freight"])))
        if d.get("tax"):
            foot.append(("TAXABLE AMOUNT", "", inr(T["taxable"], 2)))
            foot += [(a, "", inr(T[k], 2)) for a, k in (("CGST", "cgst"), ("SGST", "sgst"), ("IGST", "igst")) if T[k]]
        if T["round"]:
            foot.append(("ROUND OFF", "", inr(T["round"], 2)))
        nf = len(foot)
        foot.append(("TOTAL", qty(T["qty"]), m(T["total"])))
        if kind == "invoice":
            foot += [("RECEIVED AMOUNT", "", m(received)), ("BALANCE AMOUNT", "", m(T["total"] - received))]
    else:
        nf, foot = 0, [("TOTAL", qty(T["qty"]), "")]
    fh = [15] * nf + [22] * (len(foot) - nf)
    # lines
    L = []
    iw = v[2] - v[1] - 10
    for i, x in enumerate(d["lines"], 1):
        t = [(l, 8.1, "#000000") for l in wrap(x["item"], "R", 8.1, iw)[:4]]
        sub = []
        if x.get("desc"):
            sub.append(x["desc"])
        if d.get("tax"):
            sub.append(" | ".join(a for a in ("HSN/SAC " + x["hsn"] if x.get("hsn") else "", f"GST {qty(x.get('gst'))}%") if a))
        for s in sub:
            t += [(l, 7, "#555555") for l in wrap(s, "R", 7, iw)]
        L.append((i, x, t, 20.1 + (len(t) - 1) * 9.6))
    if d.get("note"):
        L.append((None, None, [(l, 7.8, "#000000") for l in wrap("Note: " + d["note"], "R", 7.8, iw)[:5]], 0))
        L[-1] = L[-1][:3] + (20.1 + (len(L[-1][2]) - 1) * 9.6,)
    # panno me baantna
    end_last = 620 - sum(fh)
    k, page, was = 0, 1, -1
    while True:
        top = _head(p, title, copy, d, f, cells)
        p.box(X0, top, X1, top + 21, "#E1E1E1")
        for a, x0, x1 in zip(hd, v, v[1:]):
            r = a in ("QTY.", "RATE", "AMOUNT")
            p.t(x1 - (10 if a == "AMOUNT" else 12) if r else (x0 + x1) / 2, top + 13.5, a, "RB", 8.1, "r" if r else "c")
        y0 = y = top + 21
        rest = sum(z[3] for z in L[k:])
        last = y + rest + 4 <= end_last or k == was
        was = k
        lim = end_last if last else 770
        while k < len(L) and y + L[k][3] + 4 <= lim:
            n, x, t, h = L[k]
            yy = y + 14.5
            if n:
                p.t((v[0] + v[1]) / 2, yy, n, size=8.1, al="c")
                p.t(v[3] - 5, yy, f"{qty(x['qty'])} {x['unit']}", size=8.1, al="r")
                if priced:
                    p.t(v[4] - 6, yy, inr(x["rate"]), size=8.1, al="r")
                    p.t(v[5] - 6, yy, inr(float(x["qty"]) * float(x["rate"])), size=8.1, al="r")
            for l, s, col in t:
                p.t(v[1] + 4, yy, l, size=s, col=col)
                yy += 9.6
            y += h
            k += 1
            if not last and k >= len(L) - 1 - bool(d.get("note")):      # aakhri panna khaali na jaye
                break
        bot = end_last if last else 775
        p.box(X0, y0, X1, bot)
        if last:
            y = bot
            for (a, q_, m_), h in zip(foot, fh):
                p.box(X0, y, X1, y + h, "#E1E1E1" if a == "TOTAL" else None)
                yy = y + h / 2 + 3
                p.t(v[2] - 6, yy, a, "RB", 8.1, "r")
                p.t(v[3] - 5, yy, q_, "RB", 8.1, "r")
                p.t(v[-1] - 6, yy, m_, "RB", 8.1, "r")
                y += h
            bot = y
        for x in v[1:-1]:
            p.line(x, y0 - 21, x, bot)
        if page > 1 or not last:
            p.t(X1, 24, f"Page {page}", size=8, al="r")
        if last:
            break
        p.t(X1, 788, "Continued on next page...", size=8, al="r")
        c.showPage()
        page += 1
    if priced:
        bal = T["total"] - received
        _foot(p, f, T["total"], bal if f["qr_amount"] and kind == "invoice" and bal > 0 else 0, sign=sign)
    else:
        p.box(X0, FOOT0, X1, FOOT1)
        p.line(MID, FOOT0, MID, 725)
        p.t(36, 640, "Received Extinguisher Sr. Nos. / Condition", "RB", 8.4)
        for i, l in enumerate(wrap(d.get("srnos") or "-", "R", 8.2, MID - 44)[:7]):
            p.t(36, 653 + i * 10.5, l, size=8.2)
        p.t(MID + 6, 640, "Spare Extinguishers Kept With Customer", "RB", 8.4)
        p.t(MID + 6, 650, "(temporary, as a precautionary measure, to be returned)", size=7, col="#555555")
        sp = wrap(spare_text(d) or "None", "R", 8.2, X1 - MID - 14)[:6]
        for i, l in enumerate(sp):
            p.t(MID + 6, 662 + i * 10.5, l, size=8.2)
        if d.get("spare_back"):
            p.t(MID + 6, 722, "Spares received back on " + ddmm(d["spare_back"]), "RB", 8)
        p.line(X0, 725, X1, 725)
        p.line(MID, 725, MID, FOOT1)
        p.t(164, 785, "Customer Signature", size=8.2, al="c")
        sign = sign or COMPANY
        _sign(p, sign, 394, 733, 75, 37)
        if sign["name"]:
            p.t(561, 735, "Received by: " + sign["name"][:34], size=7, al="r")
        p.t(431, 780.5, "Received By, For", size=8.2, al="c")
        p.t(431, 790, f["name"], size=8.2, al="c")
    c.save()
    return buf.getvalue()


# ---------------------------------------------------------------- certificate
def _smallcaps(p, x, y, t, big, small, right=None):
    """Har shabd ka pehla akshar bada (customer ke certificate jaisa)"""
    for w in t.split(" "):
        a, b = w[:1], w[1:]
        p.t(x, y, a, "CB", big)
        x += SW(a, "CB", big)
        p.t(x, y, b.upper(), "C", small)
        x += SW(b.upper(), "C", small) + small * .3
    return x


def _just(p, words_, x0, x1, y, lh):
    """[(shabd, font, size, underline)] dono taraf barabar."""
    line, w = [], 0
    out = []
    for a in words_:
        ww = SW(a[0], a[1], a[2])
        if line and w + ww + len(line) * 4.2 > x1 - x0:
            out.append((line, w, False))
            line, w = [], 0
        line.append((a, ww))
        w += ww
    out.append((line, w, True))
    for ln, w, last in out:
        gap = 4.6 if last or len(ln) < 2 else (x1 - x0 - w) / (len(ln) - 1)
        x = x0
        for i, ((t, fo, s, u), ww) in enumerate(ln):
            p.t(x, y, t, fo, s)
            if u:
                nxt = i + 1 < len(ln) and ln[i + 1][0][3]
                p.line(x, y + 2, x + ww + (gap if nxt else 0), y + 2, 1)
            x += ww + gap
        y += lh
    return y


def cert_pdf(d, f, cyl=(), sign=None):
    buf = io.BytesIO()
    c = canvas.Canvas(buf, A4)
    c.setTitle(f"Certificate {d['no']} - {d['cname']}")
    p = Pen(c)

    def top():
        p.im("logo.png", 27, 18, 130, 68)
        n = f["name"].upper().split()
        s = 29
        while SW(" ".join(n), "Times-Bold", s) > 385:
            s -= .5
        x = 184 + (385 - SW(" ".join(n), "Times-Bold", s)) / 2
        for w in n:
            p.t(x, 63, w, "Times-Bold", s, col="#FF0000" if w == "FIRE" else "#000000")
            x += SW(w + " ", "Times-Bold", s)
        y = 92.5
        for l in wrap(f["cert_address"], "Times-Roman", 10.6, 480):
            p.t(302, y, l, "Times-Roman", 10.6, "c")
            y += 12.4
        s = f"Mobile: {f['mobile']}          Email: {f['email']}" + (f"          PAN Number: {f['pan']}" if f["pan"] else "")
        p.t(302, y, s, "Times-Roman", 10.6, "c")
        if f["gstin"]:
            p.t(302, y + 11.5, "GSTIN: " + f["gstin"], "Times-Roman", 10.6, "c")
        if f["cert_branch"]:
            s = "Branch: " + f["cert_branch"]
            z = 10.6
            while SW(s, "Times-Roman", z) > 545:
                z -= .2
            p.t(302, 128.5, s, "Times-Roman", z, "c")
        p.line(5, 139, 586, 139, 2, "#4F81BD")

    top()
    t = "C E R T I F I C A T E"
    p.t(303, 192, t, "CB", 23, "c")
    w = SW(t, "CB", 23)
    p.line(303 - w / 2, 197, 303 + w / 2, 197, 1.6)
    work = d.get("work") or WORKS[0]
    ws = [(x, "C", 12, 0) for x in "This is to certify that".split()]
    big = 15 if len(d["cname"]) < 60 else 13
    ad = (d.get("caddr") or "").strip(" ,")
    ws += [(x, "CB", big, 1) for x in f"M/s. {d['cname']}{',' if ad else ''}".split()] + [(x, "CB", 12, 1) for x in (ad + "," if ad else "").split()]
    ws += [(x, "C", 12, 0) for x in (f"is one of our clients and their fire extinguishers are {work} by us. The Type, Capacity of extinguishers {work} "
                                     "as follows").split()]
    y = _just(p, ws, 21, 584, 250, 21.5) + 12
    y = max(y, 349)
    for x, h, al in ((21, "Type of Fire Extinguishers", "l"), (290, "Capacity", "c"), (478, "Quantity", "c")):
        p.t(x, y, h, "C", 12, al)
        w = SW(h, "C", 12)
        a = x if al == "l" else x - w / 2
        p.line(a, y + 2, a + w, y + 2, .8)
    rs = d["rows"]
    n = len(rs)
    lh = 16.6 if n <= 6 else max(11, 100 / n + 2)
    fs = 12 if n <= 6 else max(8.5, lh * .72)
    y += 33 if n <= 8 else 22
    for r in rs:
        p.t(85, y, r["type"], "CB", fs, "c")
        p.t(288, y, r["cap"], "CB", fs, "c")
        p.t(504, y, f"{int(r['qty']):02d} NOS", "CB", fs, "r")
        y += lh
    tot = int(sum(r["qty"] for r in rs))
    p.t(481, y - lh + 13 + 2, "----------", "C", 11, "c")
    y += 12
    p.t(21, y, f"TOTAL NO.OF EXTINGUISHERS {WORK_HEAD[work].upper().replace('SERVICED', 'SERVICE') if work in WORK_HEAD else work.upper()}", "CB", 11.6)
    p.t(504, y, f"{tot:02d} NOS", "CB", 12, "r")
    p.t(478, y + 22, f"({num_words(tot).capitalize()})", "C", 12, "c")
    y = max(526, y + 48)
    y = _just(p, [(x, "C", 11.8, 0) for x in "Keep the extinguishers in proper place and properly serviced for better results at the time of emergency.".split()], 21, 584, y, 17)
    p.t(21, y, "Thanking You,", "C", 11.8)
    # daayi taraf: tareekh aur number
    y = max(603, y + 38)
    c.saveState()
    c.setFillColor(colors.HexColor("#FFC896"))
    c.setFont("C", 33)
    c.transform(1, 0, .2, 1, 165, H - y + 12)
    c.drawString(0, 0, "Certificate")
    c.restoreState()
    p.t(21, y, "Yours faithfully,", "C", 11.8)
    s = 12
    lab = WORK_HEAD.get(work, work) + " On"
    while sum(SW(w[:1], "CB", s * 1.35) + SW(w[1:].upper(), "C", s) + s * .3 for w in lab.split()) > 262:
        s -= .25
    x = 322
    _smallcaps(p, x, y, lab, s * 1.35, s)
    p.t(384, y + 23, ddmm(d["date"]), "CB", 15, "c")
    e = _smallcaps(p, x, y + 48, "Next Due On", 17, 12)
    p.im("logo.png", e + 6, y + 32, 40, 21)
    p.t(384, y + 71, ddmm(d["next"]), "CB", 15, "c")
    for i, (a, b) in enumerate((("Certificate No: ", d["no"]), ("Invoice No: ", d.get("invno")), ("Extinguisher Sr.No: ", d.get("srno")))):
        if b:
            yy = y + 97 + i * 31
            p.t(x, yy, a, "C", 14)
            x2 = x + SW(a, "C", 14)
            s = 15
            while SW(b, "CB", s) > 584 - x2 and s > 7.5:
                s -= .25
            lines = wrap(b, "CB", s, 584 - x2)
            if len(lines) > 2:
                lines = ["As per list attached"] if cyl else lines[:2]
            for l in lines:
                p.t(x2, yy, l, "CB", s)
                yy += s + 1
    own = bool(sign and sign["name"] and sign["img"])      # employee ka apna signature
    if own or f["cert_sign"]:
        _sign(p, sign if own else COMPANY, 25, y + 62, 100, 50)
    p.t(21, y + 128, f"({sign['name'] if own else f['owner']})", "C", 14)
    p.t(29, y + 159, f["name"], "C", 16)
    if cyl:
        rows = list(cyl)
        cw = [35, 110, 105, 75, 145, 84]
        for i in range(0, len(rows), 32):
            c.showPage()
            top()
            p.t(303, 165, f"List of Extinguishers - Certificate No. {d['no']}", "CB", 14, "c")
            y = 180
            for j, r in enumerate([["No.", "Sr. No.", "Type", "Capacity", "Location", "Next Due"]] + [
                    [i + z + 1, q["sr"], q["etype"], q["cap"], q.get("loc", ""), ddmm(q.get("next", ""))] for z, q in enumerate(rows[i:i + 32])]):
                xx = 21
                p.box(21, y, 21 + sum(cw), y + 18, "#E1E1E1" if j == 0 else None)
                for q, w in zip(r, cw):
                    p.line(xx, y, xx, y + 18)
                    p.t(xx + 4, y + 12.5, (wrap(q, "RB" if j == 0 else "R", 8.6, w - 6) or [""])[0], "RB" if j == 0 else "R", 8.6)
                    xx += w
                y += 18
    c.save()
    return buf.getvalue()


def _seal(p, x, y, r, name, city, tilt=12):
    """Gol mohar: upar se ghoomta naam, beech me branch"""
    c = p.c
    ink = colors.HexColor("#5B57A6")
    c.saveState()
    c.translate(x, H - y)
    c.rotate(tilt)
    c.setStrokeColor(ink)
    c.setFillColor(ink)
    for q, w in ((r, 1), (r - 2.4, .5), (r * .6, .8)):
        c.setLineWidth(w)
        c.circle(0, 0, q)
    t, s = name.upper(), r * .27
    while sum(SW(a, "R", s) for a in t) + s * .12 * len(t) > 2 * 3.1416 * r * .68 * .84:
        s -= .1
    arc = [(SW(a, "R", s) + s * .12) / (r * .68) for a in t]
    ang = sum(arc) / 2
    c.setFont("R", s)
    for a, z in zip(t, arc):
        c.saveState()
        c.rotate((ang - z / 2) * 57.2958)
        c.drawCentredString(0, r * .68, a)
        c.restoreState()
        ang -= z
    c.setFont("RB", r * .24)
    c.drawCentredString(0, -r * .87, "*")
    s = r * .25
    while SW(city.upper(), "R", s) > r * 1.08:
        s -= .1
    c.setFont("R", s)
    c.drawCentredString(0, -s * .35, city.upper())
    c.restoreState()


def training_pdf(d, f, sign=None):
    """Training / mock drill certificate, customer ke letterhead par"""
    buf = io.BytesIO()
    c = canvas.Canvas(buf, A4)
    c.setTitle(f"Training Certificate {d['no']} - {d['cname']}")
    p = Pen(c)

    def band(y, t, h=17):
        c.setFillColor(colors.HexColor("#2E7D4F"))
        c.rect(0, H - y - h, W, h, stroke=0, fill=1)
        z = 10.5
        while SW(t, "R", z) > W - 30:
            z -= .2
        p.t(W / 2, y + h / 2 + 3.7, t, "R", z, "c", "#FFFFFF")

    def head():
        p.im("logo.png", 18, 20, 182, 97)
        p.im("training_head.png", 255, 32, 318, 47)
        y = 83
        p.line(255, y, 573, y, .8, RED)
        for l in f["tr_phones"].split("\n")[:3]:
            z = 9.6
            while SW(l, "RB", z) > 316:
                z -= .2
            p.t(256, y + 10.5, l, "RB", z, col="#444444")
            y += 11.5
        y += 2.5
        p.line(255, y, 573, y, .8, RED)
        p.t(256, y + 10.5, f["tr_email"], "RB", 9, col="#444444")
        y = max(y + 15, 121)
        p.line(18, y, 577, y, .8, RED)
        z = 18
        while SW(f["tr_tag"], "R", z) > 555:
            z -= .2
        p.t(W / 2, y + 15.5, f["tr_tag"], "R", z, "c", "#555555")
        band(y + 21, f["tr_address"])
        if f["tr_footer"]:
            band(790, f["tr_footer"])
        return y + 38

    y = head() + 42
    T, TB = "Times-Roman", "Times-Bold"
    t = "TO WHOM SO EVER IT MAY CONCERN"
    p.t(W / 2, y, t, TB, 14.5, "c")
    w = SW(t, TB, 14.5)
    p.line(W / 2 - w / 2, y + 3, W / 2 + w / 2, y + 3, 1)
    who = names_of(d["people"])
    s = 12 if len(d["people"]) < 900 else 11
    site = (d.get("site") or "").strip(" ,")
    ws = [(x, T, s, 0) for x in f"This is to certify that we have conducted {d['body'].strip(' .')} at".split()]
    ws += [(x, TB, s, 1) for x in (f"M/s {d['cname']}" + (f", {site}" if site else "")).split()]
    ws += [(x, T, s, 0) for x in (f"on {ddmm(d['date'])}" + (f" from {d['t1']} hrs to {d['t2']} hrs" if d.get("t1") and d.get("t2") else "") + ".").split()]
    y = _just(p, ws, 40, 555, y + 52, s * 1.3) + 14
    if d.get("trainer"):
        y = _just(p, [(x, T, s, 0) for x in "The Training was conducted by".split()] + [(x, TB, s, 0) for x in (d["trainer"].strip(" .") + ".").split()], 40, 555, y, s * 1.3) + 4
    names = ", ".join(who)
    lines = wrap(names, TB, s, 515)
    room = int((470 - y) / (s * 1.3))
    listed = len(lines) > room
    if listed:
        y = _just(p, [(x, T, s, 0) for x in f"Total {len(who)} staff members were present in the Training. The detail list is attached with this certificate.".split()], 40, 555, y, s * 1.3)
    else:
        p.t(40, y, "The detail list of staff present in the Training is mentioned below.", T, s)
        y += s * 1.3
        for l in lines:
            p.t(40, y, l, TB, s)
            y += s * 1.3
    y += 22
    p.t(40, y, "Please feel free to contact for any further assistance in the field", T, 12)
    p.t(40, y + 42, "Thanking You,", T, 12)
    p.t(40, y + 84, "Yours faithfully", T, 12)
    y += 126
    p.t(40, y, "For", T, 12)
    p.t(40 + SW("For ", T, 12), y, f["name"], TB, 12)
    city = d.get("branch") or ""
    if d.get("seal"):
        _seal(p, 480, y - 72, 41, f["name"], city)
        _seal(p, 92, y + 50, 41, f["name"], city)
    sign = sign or COMPANY
    _sign(p, sign, 48, y + 26, 92, 46)
    y += 108
    p.t(40, y, sign["name"] if sign["name"] and sign["img"] else f["tr_sign"], T, 12)
    y = min(y + 32, 770)
    if d.get("place"):
        p.t(40, y, "Place : " + d["place"], T, 12)
    p.t(40, y + 14, "DATE :", T, 12)
    p.t(40 + SW("DATE : ", T, 12), y + 14, ddmm(d.get("issued") or d["date"]), TB, 12)
    if listed:
        for i in range(0, len(who), 62):
            c.showPage()
            y = head() + 28
            p.t(W / 2, y, f"List of staff present in the Training - M/s {d['cname']}"[:95], TB, 12, "c")
            p.t(W / 2, y + 15, f"Training date: {ddmm(d['date'])}", T, 11, "c")
            for j, n in enumerate(who[i:i + 62]):
                x, yy = 40 + (j // 31) * 260, y + 26 + (j % 31) * 18
                p.box(x, yy, x + 255, yy + 18)
                p.line(x + 30, yy, x + 30, yy + 18)
                p.t(x + 15, yy + 12.5, i + j + 1, T, 10.5, "c")
                p.t(x + 36, yy + 12.5, wrap(n, T, 10.5, 214)[0], T, 10.5)
    c.save()
    return buf.getvalue()


def receipt_pdf(d, f, invno="", balance=None, sign=None):
    buf = io.BytesIO()
    c = canvas.Canvas(buf, A4)
    c.setTitle(f"Receipt {d['no']} - {d['cname']}")
    p = Pen(c)
    p.box(30, 30, 565, 330)
    p.im("logo.png", 37, 40, 80, 45)
    p.t(320, 54, f["name"], "RB", 15, "c")
    y = 69
    for l in wrap(f["address"], "R", 8.4, 380):
        p.t(320, y, l, size=8.4, al="c")
        y += 10.5
    p.runs(320, y + 1, [("Mobile:", f["mobile"]), ("Email:", f["email"])], 8.4)
    p.line(30, 104, 565, 104)
    p.t(297, 122, "PAYMENT RECEIPT", "RB", 12, "c")
    p.t(40, 145, f"Receipt No.  {d['no']}", "RB", 9.5)
    p.t(555, 145, f"Date  {ddmm(d['date'])}", "RB", 9.5, "r")
    rows = [("Received from", d["cname"]), ("Amount in words", words(d["amount"])), ("Payment mode", d["mode"] + (f"  |  Ref. {d['ref']}" if d.get("ref") else "")),
            ("Against", f"Invoice No. {invno}" if invno else "On account")]
    if balance is not None:
        rows.append(("Invoice balance", "₹ " + inr(balance)))
    y = 170
    for a, b in rows:
        p.t(40, y, a, size=9.5, col="#555555")
        for l in wrap(b, "RB", 9.5, 420):
            p.t(140, y, l, "RB", 9.5)
            y += 12
        y += 7
    p.box(40, 280, 180, 312, "#E1E1E1")
    p.t(110, 301, "₹ " + inr(d["amount"]), "RB", 15, "c")
    sign = sign or COMPANY
    _sign(p, sign, 440, 262, 80, 38)
    if sign["name"]:
        p.t(555, 258, "Prepared by: " + sign["name"][:34], size=7.5, al="r")
    p.t(480, 310, "Authorised Signatory", size=8.4, al="c")
    p.t(480, 321, "For " + f["name"], size=8.4, al="c")
    c.save()
    return buf.getvalue()


def tags_pdf(tags, f, start=1, sign=None):
    """Due Date Tag: A4 par 10 (95 x 56 mm). tag: sr cname loc etype cap track last next extra[(naam, tareekh)]"""
    buf = io.BytesIO()
    c = canvas.Canvas(buf, A4)
    c.setTitle("Due date tags")
    p = Pen(c)
    w, h = 268, 158
    for i, q in enumerate(tags, start - 1):
        if i % 10 == 0 and i > start - 1:
            c.showPage()
        k = i % 10
        x, y = 24 + (k % 2) * (w + 11), 20 + (k // 2) * (h + 3)
        did, due = DUE_TAG[q["track"]]
        p.box(x, y, x + w, y + h)
        p.c.setFillColor(colors.HexColor(RED))
        p.c.rect(x, H - y - 30, w, 30, stroke=0, fill=1)
        p.t(x + w / 2, y + 14, f["name"].upper(), "RB", 12, "c", "#FFFFFF")
        p.t(x + w / 2, y + 25, "Mobile " + f["mobile"], "R", 8.5, "c", "#FFFFFF")
        rows = [(a, b) for a, b in (("Sr. No.", q.get("sr") or "____________"), ("Client", q["cname"]), ("Location", q.get("loc")), ("Type / Cap.", f"{q['etype']}  {q['cap']}"),
                                    (did, ddmm(q.get("last", ""))), *((a, ddmm(b)) for a, b in q.get("extra", []))) if b]
        T = [(a, wrap(b, "RB", 7.2, 116)[:2] if SW(b, "RB", 8.4) > 116 else [b]) for a, b in rows]
        gap = min(14, 88 / sum(len(t) for _, t in T))
        yy = y + 43
        for a, two in T:
            p.t(x + 8, yy, a, size=7.4, col="#555555")
            for t in two:
                p.t(x + 64, yy, t, "RB", 8.4 if len(two) == 1 else 7.2)
                yy += gap if len(two) == 1 else min(gap, 9)
            yy += 0 if len(two) == 1 else max(0, gap - 9)
        p.c.setFillColor(colors.HexColor("#FFF1C9"))
        p.c.rect(x + 1, H - y - h + 1, w - 2, 23, stroke=0, fill=1)
        p.t(x + 8, y + h - 8.5, due, "RB", 9)
        p.t(x + 88, y + h - 8, ddmm(q.get("next", "")) or "-", "RB", 14, col=RED)
        p.im(qr("\n".join(z for z in (f"{f['name']} {f['mobile']}", f"Sr No: {q['sr']}" if q.get("sr") else "", q["cname"], q.get("loc", ""), f"{q['etype']} {q['cap']}",
                                      f"{did}: {ddmm(q.get('last', ''))}", f"{due.capitalize()}: {ddmm(q.get('next', ''))}", *(f"{a}: {ddmm(b)}" for a, b in q.get("extra", []) if b)) if z)),
             x + w - 76, y + 35, 68, 68)
        s = sign or COMPANY
        _sign(p, s, x + w - 74, y + 105, 64, 20)
        p.t(x + w - 42, y + 131.5, s["name"][:24] or "Signature", size=6.2, al="c", col="#555555")
    c.save()
    return buf.getvalue()


# ---------------------------------------------------------------- report PDF / Excel
def _cell(v):
    if v is None or (isinstance(v, float) and v != v):
        return ""
    if isinstance(v, (int, float)) and not isinstance(v, bool):
        return inr(v)
    return str(v)


def table_pdf(title, df, f, sub=""):
    n = len(df.columns)
    wide = n > 6
    w = (273 if wide else 186) * mm
    fs = 8 if n <= 9 else 7
    num = [pd.api.types.is_numeric_dtype(df[c]) for c in df.columns]
    body = [[_cell(v) for v in r] for r in df.itertuples(index=False)]
    lo, hi = [], []
    for j, c in enumerate(df.columns):
        col = [r[j] for r in body]
        lo.append(min(w / 4, max([SW(x, "RB", fs) for x in str(c).split()] + [SW(x, "RB", fs) for v in col for x in v.split()] + [5]) + 6))
        hi.append(min(w / 3, max([SW(str(c), "RB", fs)] + [SW(v, "R", fs) for v in col]) + 8))
    hi = [max(a, b) for a, b in zip(lo, hi)]
    if sum(lo) >= w:
        cw = [a * w / sum(lo) for a in lo]
    else:
        k = min(1, (w - sum(lo)) / max(1, sum(hi) - sum(lo)))
        cw = [a + (b - a) * k for a, b in zip(lo, hi)]
        cw = [a + (w - sum(cw)) / n for a in cw]
    P = lambda t, b=False, al=0, col="#000000", s=fs: Paragraph(escape(str(t)), ParagraphStyle("x", fontName="RB" if b else "R", fontSize=s, leading=s * 1.25,
                                                                                             alignment=al, textColor=col))
    tot = bool(body) and body[-1][0] == "TOTAL"
    data = [[P(c, True, 2 if m else 0, "#FFFFFF") for c, m in zip(df.columns, num)]]
    data += [[P(v, tot and i == len(body) - 1, 2 if m else 0) for v, m in zip(r, num)] for i, r in enumerate(body)]
    t = Table(data, colWidths=cw, repeatRows=1)
    s = [("GRID", (0, 0), (-1, -1), .4, colors.HexColor("#BBBBBB")), ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor(RED)), ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
         ("LEFTPADDING", (0, 0), (-1, -1), 3), ("RIGHTPADDING", (0, 0), (-1, -1), 3), ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F8F5F2")])]
    if tot:
        s.append(("BACKGROUND", (0, -1), (-1, -1), colors.HexColor("#E1E1E1")))
    t.setStyle(TableStyle(s))
    buf = io.BytesIO()
    pg = landscape(A4) if wide else A4

    def deco(c, _):
        c.drawImage(img("logo.png"), 12 * mm, pg[1] - 24 * mm, 30 * mm, 16 * mm, mask="auto")
        c.setFont("RB", 14)
        c.drawCentredString(pg[0] / 2, pg[1] - 13 * mm, f["name"])
        c.setFont("R", 8)
        c.drawCentredString(pg[0] / 2, pg[1] - 18 * mm, f"Mobile: {f['mobile']}   Email: {f['email']}")
        c.setStrokeColor(colors.HexColor(RED))
        c.line(12 * mm, pg[1] - 26 * mm, pg[0] - 12 * mm, pg[1] - 26 * mm)
        c.drawRightString(pg[0] - 12 * mm, 7 * mm, f"Page {c.getPageNumber()}")

    SimpleDocTemplate(buf, pagesize=pg, leftMargin=12 * mm, rightMargin=12 * mm, topMargin=30 * mm, bottomMargin=12 * mm, title=title).build(
        [P(title, True, 1, "#000000", 12)] + ([P(sub, False, 1, "#444444", 9)] if sub else []) + [Spacer(1, 3 * mm), t if body else P("No data for this period.", s=9)],
        onFirstPage=deco, onLaterPages=deco)
    return buf.getvalue()


def _sheet(ws, df, r=1):
    for j, c in enumerate(df.columns, 1):
        x = ws.cell(r, j, str(c))
        x.font, x.fill = Font(bold=True, color="FFFFFF"), PatternFill("solid", fgColor=RED[1:])
        x.alignment = Alignment(wrap_text=True, vertical="center")
    top = r
    for row in df.itertuples(index=False):
        r += 1
        for j, v in enumerate(row, 1):
            v = v.item() if hasattr(v, "item") else v
            x = ws.cell(r, j)
            x.value = "" if v is None or v != v else v
            if isinstance(v, str):
                x.data_type, x.number_format = "s", "@"
            elif isinstance(v, float) and not v.is_integer():
                x.number_format = "#,##0.00"
            elif isinstance(v, (int, float)):
                x.number_format = "#,##0"
            x.border = Border(bottom=Side(style="thin", color="CCCCCC"))
            if row[0] == "TOTAL":
                x.font = Font(bold=True)
    for j, c in enumerate(df.columns, 1):
        m = max([len(str(c))] + [len(str(v)) for v in df.iloc[:, j - 1]])
        ws.column_dimensions[get_column_letter(j)].width = min(48, m + 4)
    ws.freeze_panes = ws.cell(top + 1, 1)


def xlsx(title, df, f, sub=""):
    wb = Workbook()
    ws = wb.active
    ws.title = "".join(c for c in title if c not in "[]:*?/\\")[:31]
    ws.cell(1, 1, f["name"]).font = Font(bold=True, size=14, color=RED[1:])
    ws.cell(2, 1, title + (" - " + sub if sub else "")).font = Font(bold=True, size=11)
    _sheet(ws, df, 4)
    b = io.BytesIO()
    wb.save(b)
    return b.getvalue()


def xlsx_all(sheets):
    wb = Workbook()
    wb.remove(wb.active)
    for n, df in sheets.items():
        _sheet(wb.create_sheet(n[:31]), df)
    b = io.BytesIO()
    wb.save(b)
    return b.getvalue()
