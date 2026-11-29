"""Lightweight SQLite store for calls, orders, callbacks, escalations and the DMS outbox. Stdlib only.
DB path: env MARICO_DB or outputs/marico.db. Seeded from outputs/call_log.jsonl on first use so the dashboard is never empty."""
import os, json, sqlite3, datetime as dt
from . import config

SCHEMA = """
CREATE TABLE IF NOT EXISTS calls(call_id TEXT PRIMARY KEY, retailer_id TEXT, distributor_id TEXT, status TEXT, languages TEXT, duration_sec INT, cost_inr REAL,
  turns INT, order_value REAL, cross_offered INT, cross_accepted INT, channel TEXT, created_at TEXT, record_json TEXT);
CREATE TABLE IF NOT EXISTS orders(order_id TEXT PRIMARY KEY, call_id TEXT, retailer_id TEXT, distributor_id TEXT, order_value REAL, status TEXT,
  needs_review INT, channel TEXT, dms_status TEXT, dms_ref TEXT, created_at TEXT, order_json TEXT);
CREATE TABLE IF NOT EXISTS order_lines(order_id TEXT, sku_id TEXT, name TEXT, qty INT, unit_price REAL, line_value REAL, origin TEXT);
CREATE TABLE IF NOT EXISTS callbacks(call_id TEXT, retailer_id TEXT, when_txt TEXT, reason TEXT);
CREATE TABLE IF NOT EXISTS escalations(call_id TEXT, retailer_id TEXT, kind TEXT, reason TEXT);
CREATE TABLE IF NOT EXISTS outbox(order_id TEXT PRIMARY KEY, status TEXT, attempts INT, response TEXT, updated_at TEXT);
"""
def path(): return os.environ.get("MARICO_DB", os.path.join(config.OUT, "marico.db"))
def conn():
    c = sqlite3.connect(path()); c.row_factory = sqlite3.Row; c.executescript(SCHEMA); return c
def now(): return dt.datetime.now().isoformat(timespec="seconds")

def save_order(order, channel="voice_agent", c=None):
    own = c is None; c = c or conn()
    c.execute("INSERT OR REPLACE INTO orders VALUES(?,?,?,?,?,?,?,?,?,?,?,?)", (order["order_id"], order.get("call_id"), order["retailer_id"], order["distributor_id"], order["order_value_inr"],
              order.get("confirmation_status", "CONFIRMED"), int(bool(order.get("needs_human_review"))), channel, order.get("dms_status", "PENDING"), order.get("dms_ref"), now(), json.dumps(order, ensure_ascii=False)))
    c.execute("DELETE FROM order_lines WHERE order_id=?", (order["order_id"],))
    for l in order["lines"]:
        c.execute("INSERT INTO order_lines VALUES(?,?,?,?,?,?,?)", (order["order_id"], l["sku_id"], l.get("name"), l["qty_units"], l["unit_billing_price_inr"], l["line_value_inr"], l.get("origin")))
    if own: c.commit(); c.close()

def save_call(rec, channel="voice_agent"):
    c = conn()
    c.execute("INSERT OR REPLACE INTO calls VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?)", (rec["call_id"], rec["retailer_id"], rec["distributor_id"], rec["confirmation_status"], ">".join(rec["language_trace"]),
              rec["call_duration_sec"], rec["est_cost_inr"], rec["turns"], rec["order_value_inr"], int(rec["cross_sell_offered"]), int(rec["cross_sell_accepted"]), channel, now(), json.dumps(rec, ensure_ascii=False)))
    c.execute("DELETE FROM callbacks WHERE call_id=?", (rec["call_id"],)); c.execute("DELETE FROM escalations WHERE call_id=?", (rec["call_id"],))
    for e in rec.get("events", []):
        if e["type"] == "callback_task": c.execute("INSERT INTO callbacks VALUES(?,?,?,?)", (rec["call_id"], rec["retailer_id"], e["when"], e["reason"]))
        if e["type"] == "escalation": c.execute("INSERT INTO escalations VALUES(?,?,?,?)", (rec["call_id"], rec["retailer_id"], e["kind"], e["reason"]))
    if rec.get("order"): save_order(rec["order"], channel, c)
    c.commit(); c.close()

def rows(sql, args=()):
    c = conn(); r = [dict(x) for x in c.execute(sql, args)]; c.close(); return r

def seed_if_empty():
    c = conn(); n = c.execute("SELECT COUNT(*) FROM calls").fetchone()[0]; c.close()
    f = os.path.join(config.OUT, "call_log.jsonl")
    if n == 0 and os.path.exists(f):
        for line in open(f, encoding="utf-8"):
            if line.strip(): save_call(json.loads(line), "voice_agent")

def kpis():
    c = conn(); q = lambda s: c.execute(s).fetchone()[0] or 0
    calls = q("SELECT COUNT(*) FROM calls WHERE COALESCE(status,'')!='NOT_CALLED_DNC'")
    orders = q("SELECT COUNT(*) FROM orders WHERE channel='voice_agent' AND status='CONFIRMED'")
    val = q("SELECT SUM(order_value) FROM orders WHERE status='CONFIRMED'")
    cost = q("SELECT SUM(cost_inr) FROM calls")
    k = {"calls": calls, "orders": q("SELECT COUNT(*) FROM orders WHERE status='CONFIRMED'"), "order_value_inr": round(val), "avg_order_value_inr": round(val / max(1, q("SELECT COUNT(*) FROM orders WHERE status='CONFIRMED'"))),
         "conversion_pct": round(100 * orders / max(1, calls), 1), "cost_per_order_inr": round(cost / max(1, orders), 1), "avg_call_sec": round(q("SELECT AVG(duration_sec) FROM calls")),
         "cross_offered": q("SELECT SUM(cross_offered) FROM calls"), "cross_accepted": q("SELECT SUM(cross_accepted) FROM calls"),
         "needs_review": q("SELECT COUNT(*) FROM orders WHERE needs_review=1"), "dms_sent": q("SELECT COUNT(*) FROM orders WHERE dms_status IN ('SENT','SENT_MOCK')"),
         "status": {r[0]: r[1] for r in c.execute("SELECT COALESCE(status,'INCOMPLETE'), COUNT(*) FROM calls GROUP BY 1 ORDER BY 2 DESC")}}
    c.close(); return k
