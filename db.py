"""Data store. Secrets me SUPABASE_URL ho to online (Supabase), warna offline (SQLite file)."""
import copy, datetime as dt, hashlib, hmac, json, os, re, secrets as pysecrets, sqlite3, threading, time
from pathlib import Path
import requests
import streamlit as st

TABLE = "rapid_fire"
BASE = Path(__file__).parent
_lock = threading.RLock()
_cache = {}
TTL = 20


class DbError(Exception):
    pass


def secret(k, default=""):
    try:
        return str(st.secrets.get(k, default)).strip()
    except Exception:
        return default


def online():
    return bool(secret("SUPABASE_URL"))


# ---------------------------------------------------------------- SQLite
def _con():
    p = Path(os.environ.get("RAPID_DB", BASE / "data" / "rapid_fire.db"))
    p.parent.mkdir(parents=True, exist_ok=True)
    c = sqlite3.connect(p, timeout=20)
    c.execute(f"create table if not exists {TABLE}(kind text not null,id text not null,"
              "period text not null default '',data text not null,updated_at text,primary key(kind,id))")
    return c


def _sq(fn):
    with _lock:
        c = _con()
        try:
            with c:
                return fn(c)
        finally:
            c.close()


# ---------------------------------------------------------------- Supabase REST
def _rest(method, params=None, body=None, prefer=""):
    m = re.match(r"https?://[^/]+", secret("SUPABASE_URL"))
    if not m:
        raise DbError("SUPABASE_URL is not valid (https://xxxx.supabase.co).")
    key = secret("SUPABASE_KEY")
    head = {"apikey": key, "Content-Type": "application/json"}
    if key.startswith("eyJ"):
        head["Authorization"] = "Bearer " + key
    if prefer:
        head["Prefer"] = prefer
    try:
        r = requests.request(method, f"{m.group(0)}/rest/v1/{TABLE}", params=params, headers=head,
                             data=None if body is None else json.dumps(body), timeout=30)
    except requests.RequestException as e:
        raise DbError("Could not connect to Supabase. Check the internet and try again.") from e
    if r.status_code == 409:
        return None
    if r.status_code in (401, 403):
        raise DbError("SUPABASE_KEY is not valid. Enter the Supabase Secret key (sb_secret_...).")
    if r.status_code == 404:
        raise DbError("Table not found in Supabase. Run supabase_setup.sql in the SQL Editor.")
    if not r.ok:
        raise DbError(f"Supabase error {r.status_code}: {r.text[:200]}")
    return r


def _now():
    return dt.datetime.now(dt.timezone.utc).isoformat()


def _fetch(kind, period):
    if online():
        out, off = [], 0
        while True:
            q = {"select": "id,data", "kind": f"eq.{kind}", "order": "id", "limit": 1000, "offset": off}
            if period is not None:
                q["period"] = f"eq.{period}"
            part = _rest("GET", q).json()
            out += [{**r["data"], "id": r["id"]} for r in part]
            if len(part) < 1000:
                return out
            off += 1000
    sql, a = f"select id,data from {TABLE} where kind=?", [kind]
    if period is not None:
        sql += " and period=?"
        a.append(period)
    return _sq(lambda c: [{**json.loads(d), "id": i} for i, d in c.execute(sql + " order by id", a)])


def rows(kind, period=None, fresh=False):
    k = (kind, period)
    with _lock:
        hit = _cache.get(k)
    if hit and not fresh and time.time() - hit[0] < TTL:
        return copy.deepcopy(hit[1])
    t = time.time()
    out = _fetch(kind, period)
    with _lock:
        _cache[k] = (t, out)
    return copy.deepcopy(out)


def get(kind, id_, fresh=False):
    return next((r for r in rows(kind, fresh=fresh) if r["id"] == id_), None)


def _clear(kinds):
    with _lock:
        for k in [k for k in _cache if k[0] in kinds]:
            _cache.pop(k)


def _strip(d):
    return {k: v for k, v in d.items() if k != "id"}


def put_many(items):
    """items: [(kind, id, period, data)] - sab ek saath save."""
    if not items:
        return
    now = _now()
    try:
        if online():
            for i in range(0, len(items), 500):
                _rest("POST", {"on_conflict": "kind,id"},
                      [{"kind": k, "id": i_, "period": p or "", "data": _strip(d), "updated_at": now}
                       for k, i_, p, d in items[i:i + 500]], "resolution=merge-duplicates,return=minimal")
        else:
            _sq(lambda c: c.executemany(
                f"insert into {TABLE} values(?,?,?,?,?) on conflict(kind,id) do update set "
                "period=excluded.period,data=excluded.data,updated_at=excluded.updated_at",
                [(k, i, p or "", json.dumps(_strip(d), ensure_ascii=False), now) for k, i, p, d in items]))
    finally:
        _clear({x[0] for x in items})


def put(kind, id_, data, period=""):
    put_many([(kind, id_, period, data)])


def insert(kind, id_, data, period=""):
    """Sirf naya record; id pehle se ho to False."""
    try:
        if online():
            return _rest("POST", None, {"kind": kind, "id": id_, "period": period, "data": _strip(data),
                                        "updated_at": _now()}, "return=minimal") is not None
        try:
            _sq(lambda c: c.execute(f"insert into {TABLE} values(?,?,?,?,?)",
                                    (kind, id_, period, json.dumps(_strip(data), ensure_ascii=False), _now())))
            return True
        except sqlite3.IntegrityError:
            return False
    finally:
        _clear({kind})


def add(kind, data, prefix, width=4, start=1, period=""):
    """Agla number apne aap (do log ek saath save karein tab bhi number repeat nahi hoga)."""
    nums = [int(r["id"][len(prefix):]) for r in rows(kind, fresh=True)
            if r["id"].startswith(prefix) and r["id"][len(prefix):].isdigit()]
    n = max([*nums, start - 1]) + 1
    for _ in range(50):
        id_ = f"{prefix}{n:0{width}d}"
        if insert(kind, id_, data, period):
            return id_
        n += 1
    raise DbError("Could not generate a number, please try again.")


def delete(kind, id_):
    if online():
        _rest("DELETE", {"kind": f"eq.{kind}", "id": f"eq.{id_}"}, prefer="return=minimal")
    else:
        _sq(lambda c: c.execute(f"delete from {TABLE} where kind=? and id=?", (kind, id_)))
    _clear({kind})


KINDS = ["settings", "customer", "item", "quote", "job", "challan", "invoice", "cert", "payment", "purchase", "expense",
         "cylinder", "amc", "stockadj", "training"]


def backup():
    out = []
    for k in KINDS:
        for r in rows(k, fresh=True):
            out.append({"kind": k, "id": r["id"], "period": "",
                        "data": _strip(r)})
    return json.dumps({"app": TABLE, "date": _now(), "records": out}, ensure_ascii=False).encode()


def restore(raw):
    d = json.loads(raw)
    if d.get("app") != TABLE:
        raise ValueError("This is not a backup file of this software.")
    items = [(r["kind"], r["id"], r["period"], r["data"]) for r in d["records"] if r["kind"] in KINDS]
    put_many(items)
    return len(items)


def wipe():
    ks = [k for k in KINDS if k != "settings"]
    if online():
        _rest("DELETE", {"kind": f"in.({','.join(ks)})"}, prefer="return=minimal")
    else:
        _sq(lambda c: c.execute(f"delete from {TABLE} where kind in ({','.join('?' * len(ks))})", ks))
    _clear(set(ks))


# ---------------------------------------------------------------- password
def hash_pw(pw, salt=None):
    salt = salt or pysecrets.token_hex(16)
    return salt + "$" + hashlib.pbkdf2_hmac("sha256", pw.encode(), bytes.fromhex(salt), 200_000).hex()


def check_pw(pw, stored):
    return bool(stored) and hmac.compare_digest(hash_pw(pw, stored.split("$")[0]), stored)
