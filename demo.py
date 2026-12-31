"""Item list (customer ke apne bill / challan se) aur demo data."""
import db
from calc import cert_rows, totals

# name, cat, type, cap, unit, rate, track
_I = [("Refilling of ABC Type Fire Extinguisher 04 kgs capacity", "Refilling", "ABC", "04 Kgs", "EACH", 550, 0),
      ("Refilling of ABC Type Fire Extinguisher 06 kgs capacity", "Refilling", "ABC", "06 Kgs", "EACH", 650, 0),
      ("Refilling of ABC Type Fire Extinguisher 09 kgs capacity", "Refilling", "ABC", "09 Kgs", "EACH", 850, 0),
      ("Refilling Of DCP Type 9kg Fire Extinguisher", "Refilling", "DCP", "09 Kgs", "NOS", 500, 0),
      ("Refilling Of DCP Type 75kg Fire Extinguisher", "Refilling", "DCP", "75 Kgs", "NOS", 3850, 0),
      ("INSTRUCTION STICKER", "Spare Part", "", "", "PCS", 50, 1), ("WASHER SET", "Spare Part", "", "", "PCS", 45, 1),
      ("SIPHON TUBE", "Spare Part", "", "", "PCS", 145, 1), ("SAFETY PIN", "Spare Part", "", "", "PCS", 35, 1),
      ("ABC VALVE", "Spare Part", "", "", "NOS", 180, 1), ("ABC HOSE PIPE", "Spare Part", "", "", "NOS", 140, 1)]


def item(name, cat="Other", etype="", cap="", unit="NOS", rate=0, track=0, **k):
    return {**dict(name=name, cat=cat, etype=etype, cap=cap, unit=unit, rate=float(rate), cost=0.0, hsn="", gst=18.0, track=bool(track), opening=0.0, min=0.0), **k}


ITEMS = [item(*x) for x in _I]


def seed_items():
    """Pehli baar item list apne aap."""
    if not db.rows("item", fresh=True):
        db.put_many([("item", f"IT{i:04d}", "", x) for i, x in enumerate(ITEMS, 1)])


def _l(n, q, r):
    x = next(i for i in ITEMS if n.lower() in i["name"].lower())
    return dict(item=x["name"], qty=float(q), unit=x["unit"], rate=float(r), gst=18.0, hsn="")


def load():
    """Demo: Grindly Gases ka bill 862, challan 8 / 9 aur certificate."""
    cu = dict(name="GRINDLY GASES AND PETROCHEMICALS PRIVATE LIMITED", address="570-573, Mobha Gavasad Road, Mobha, Padra, Padra, Gujarat", mobile="9825296554",
              contact="", email="", gstin="", state="24 Gujarat", opening=0.0, note="")
    s = dict(cust="CU0001", cname=cu["name"], caddr=cu["address"], cmob=cu["mobile"], cgst="", cattn="", branch="Vadodara", discount=0.0, freight=0.0, tax=False, note="", po="")
    inv = [_l("ABC Type Fire Extinguisher 06", 7, 650), _l("ABC Type Fire Extinguisher 09", 16, 850), _l("INSTRUCTION", 24, 50), _l("WASHER", 29, 45), _l("SIPHON", 5, 145),
           _l("SAFETY", 29, 35), _l("VALVE", 4, 180), _l("HOSE", 2, 140), _l("75kg", 2, 3250), _l("ABC Type Fire Extinguisher 04", 4, 550)]
    c9 = [_l("DCP Type 9kg", 4, 500), _l("75kg", 2, 3850), _l("ABC Type Fire Extinguisher 04", 4, 450), _l("INSTRUCTION", 5, 50), _l("SAFETY", 10, 35), _l("WASHER", 10, 45)]
    c8 = [_l("ABC Type Fire Extinguisher 06", 7, 650), _l("ABC Type Fire Extinguisher 09", 16, 850), _l("SIPHON", 5, 145), _l("VALVE", 4, 180), _l("HOSE", 2, 140)]
    T = lambda d: {**d, "total": totals(d)["total"]}
    out = [("customer", "CU0001", "", cu),
           ("challan", "DC0001", "", T({**s, "no": "8", "date": "2026-03-03", "lines": c8, "vehicle": "GJ06BV1503"})),
           ("challan", "DC0002", "", T({**s, "no": "9", "date": "2026-03-21", "lines": c9, "vehicle": "GJ06BV1503"})),
           ("invoice", "IN0001", "", T({**s, "no": "862", "date": "2026-03-21", "lines": inv, "challans": ["DC0001", "DC0002"], "chno": "8 & 9",
                                        "chdate": "03/03/2026 & 21/03/2026", "certno": "862", "due": "", "vehicle": ""})),
           ("payment", "RC0001", "", dict(no="1", date="2026-03-21", cust="CU0001", cname=cu["name"], inv="IN0001", amount=32095.0, mode="UPI", ref="", note="")),
           ("cert", "CT0001", "", dict(no="862", date="2026-03-21", next="2027-03-20", cust="CU0001", cname=cu["name"], caddr=cu["address"], work="Supplied Refilling & Services",
                                       rows=cert_rows(inv, ITEMS), inv="IN0001", invno="862", srno="314", cyl=[]))]
    db.put_many(out)
