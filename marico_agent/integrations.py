"""Order integration: push a confirmed order to the distributor system (DMS/SFA) with an idempotency key and an outbox for retries.
env DMS_URL set  -> real HTTP POST (JSON, header Idempotency-Key = order_id).   unset -> in-process mock DMS (same contract), so the flow is testable offline."""
import os, json, urllib.request
from . import db

_MOCK = {}   # order_id -> dms_ref  (the mock DMS is idempotent: a replay returns the same reference)
def mock_dms_receive(order):
    ref = _MOCK.setdefault(order["order_id"], f"DMS-{order['distributor_id']}-{len(_MOCK) + 1:05d}")
    return {"accepted": True, "dms_ref": ref, "order_id": order["order_id"]}

def push_order(order):
    """Returns the updated order dict with dms_status / dms_ref and records the attempt in the outbox. Never raises."""
    url = os.environ.get("DMS_URL"); status, ref, resp = "FAILED", None, ""
    try:
        if url:
            req = urllib.request.Request(url, data=json.dumps(order).encode(), method="POST", headers={"content-type": "application/json", "Idempotency-Key": order["order_id"]})
            with urllib.request.urlopen(req, timeout=5) as r: resp = r.read().decode()[:500]; ref = json.loads(resp).get("dms_ref"); status = "SENT"
        else:
            out = mock_dms_receive(order); ref = out["dms_ref"]; resp = json.dumps(out); status = "SENT_MOCK"
    except Exception as e:
        resp = str(e)[:300]
    c = db.conn()
    prev = c.execute("SELECT attempts FROM outbox WHERE order_id=?", (order["order_id"],)).fetchone()
    c.execute("INSERT OR REPLACE INTO outbox VALUES(?,?,?,?,?)", (order["order_id"], status, (prev[0] if prev else 0) + 1, resp, db.now()))
    c.execute("UPDATE orders SET dms_status=?, dms_ref=? WHERE order_id=?", (status, ref, order["order_id"]))
    c.commit(); c.close()
    return dict(order, dms_status=status, dms_ref=ref)

def retry_failed():
    c = db.conn(); ids = [r[0] for r in c.execute("SELECT order_id FROM outbox WHERE status='FAILED'")]; c.close(); n = 0
    for oid in ids:
        r = db.rows("SELECT order_json FROM orders WHERE order_id=?", (oid,))
        if r and push_order(json.loads(r[0]["order_json"]))["dms_status"] != "FAILED": n += 1
    return n

def push_pending():
    """Send every order still PENDING (e.g. seeded or created while the DMS was down)."""
    n = 0
    for r in db.rows("SELECT order_json FROM orders WHERE dms_status='PENDING'"):
        push_order(json.loads(r["order_json"])); n += 1
    return n
