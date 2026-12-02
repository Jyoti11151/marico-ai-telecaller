"""Platform tests: SQLite store, order-capture API, DMS integration (idempotent), telephony webhook, optional-LLM guardrails, dashboard payload.
Runs against a temp DB and an in-process server.  python tests/test_platform.py"""
import os, sys, json, tempfile, threading, urllib.request, urllib.parse
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ["MARICO_DB"] = os.path.join(tempfile.mkdtemp(), "t.db"); os.environ.pop("DMS_URL", None); os.environ.pop("MARICO_LLM", None)
import server
from http.server import ThreadingHTTPServer
srv = ThreadingHTTPServer(("127.0.0.1", 0), server.H); PORT = srv.server_address[1]; threading.Thread(target=srv.serve_forever, daemon=True).start()
B = f"http://127.0.0.1:{PORT}"; D = server.D; res = []
def call(path, body=None, form=None):
    data = json.dumps(body).encode() if body is not None else (urllib.parse.urlencode(form).encode() if form is not None else None)
    req = urllib.request.Request(B + path, data=data, method="POST" if data is not None else "GET", headers={"Content-Type": "application/json"} if body is not None else {})
    try:
        with urllib.request.urlopen(req) as r: raw = r.read().decode(); return r.status, (json.loads(raw) if raw[:1] in "{[" else raw)
    except urllib.error.HTTPError as e: return e.code, json.loads(e.read())
def check(name, ok, info=""): res.append((name, bool(ok))); print(("PASS " if ok else "FAIL ") + name + ("" if ok else f"  <- {info}"))

# pick data
rid = next(r for r in D.ret.index if D.ret.loc[r, "Do_Not_Call_Flag"] != "Yes" and D.stock(D.ret.loc[r, "Distributor_ID"], "P001")[0] >= 40)
dist = D.ret.loc[rid, "Distributor_ID"]; stock = D.stock(dist, "P001")[0]
# 1 order API: valid order valued at billing price, pushed to DMS (idempotent ref), persisted
c, o = call("/api/orders", {"retailer_id": rid, "lines": [{"sku_id": "P001", "qty": 12}]})
check("order API accepts valid order", c == 201 and o["order_value_inr"] == 12 * D.price("P001"), (c, o))
check("order valued at billing price, not MRP", o["lines"][0]["unit_billing_price_inr"] == D.price("P001") != D.mrp("P001"))
check("order pushed to (mock) DMS with reference", o["dms_status"] == "SENT_MOCK" and o["dms_ref"], o.get("dms_status"))
c2, g = call("/api/orders/" + o["order_id"]); check("GET /api/orders/<id> returns stored order", c2 == 200 and g["dms_ref"] == o["dms_ref"])
c3, r1 = call("/mock/dms/orders", o); c4, r2 = call("/mock/dms/orders", o); check("mock DMS is idempotent (same ref on replay)", r1["dms_ref"] == r2["dms_ref"] == o["dms_ref"])
# 2 order API rejections (hard guardrails)
c, e = call("/api/orders", {"retailer_id": rid, "lines": [{"sku_id": "P001", "qty": stock + 1}]}); check("rejects qty above stock (422)", c == 422 and "exceeds" in e["errors"][0], e)
c, e = call("/api/orders", {"retailer_id": "R001", "lines": [{"sku_id": "P001", "qty": 5}]}); check("rejects do-not-call retailer", c == 422 and "do-not-call" in e["errors"][0], e)
c, e = call("/api/orders", {"retailer_id": rid, "lines": [{"sku_id": "PXXX", "qty": 5}]}); check("rejects unknown SKU", c == 422, e)
c, e = call("/api/orders", {"retailer_id": rid, "lines": [{"sku_id": "P001", "qty": -3}]}); check("rejects non-positive qty", c == 422, e)
c, e = call("/api/orders", {"retailer_id": "R999", "lines": [{"sku_id": "P001", "qty": 5}]}); check("rejects unknown retailer", c == 422, e)
# 3 voice demo flow persists call + order and syncs to DMS
c, st = call("/api/start", {"retailer_id": rid}); cid = st["call_id"]
for t in ["P001 500 ml ke 12 piece chahiye", "nahi bas", "haan confirm kar dijiye"]:
    c, tr = call("/api/turn", {"call_id": cid, "text": t})
    if tr["ended"]: break
for _ in range(3):
    if tr["ended"]: break
    c, tr = call("/api/turn", {"call_id": cid, "text": "haan confirm kar dijiye" if "confirm" in tr["reply"].lower() or "place" in tr["reply"].lower() else "nahi bas"})
check("voice call ends CONFIRMED and order is DMS-synced", tr["ended"] and tr["status"] == "CONFIRMED" and tr["record"]["order"]["dms_status"] == "SENT_MOCK", (tr.get("status"), tr["reply"]))
c, calls = call("/api/calls"); check("call persisted in SQLite", any(x["call_id"] == cid for x in calls))
# 4 telephony webhook (Twilio-style)
sid = "CA123"; c, x = call(f"/telephony/voice?rid={rid}&CallSid={sid}", form={"CallSid": sid})
check("telephony: first hit returns TwiML <Gather> with greeting", "<Gather" in x and 'language="' in x, x[:80])
ended = False
for sp in ["P001 500 ml ke 12 piece chahiye", "nahi bas", "haan confirm kar dijiye", "haan confirm kar dijiye"]:
    c, x = call(f"/telephony/voice?rid={rid}&CallSid={sid}", form={"CallSid": sid, "SpeechResult": sp, "Confidence": "0.9"})
    if "<Hangup/>" in x: ended = True; break
check("telephony: call completes with <Hangup/>", ended, x[:120])
c, orders = call("/api/orders"); check("telephony order stored with channel=telephony", any(x["channel"] == "telephony" and x["status"] == "CONFIRMED" for x in orders), [x["channel"] for x in orders])
c, x = call("/telephony/voice?rid=R001&CallSid=CA-dnc", form={"CallSid": "CA-dnc"}); check("telephony: do-not-call retailer is hung up on, not dialled", "<Hangup/>" in x and "<Gather" not in x)
# 5 LLM layer
from marico_agent import llm
from marico_agent.agent import CallSession
check("LLM off by default", not llm.enabled())
os.environ["MARICO_LLM"] = "mock"
s = CallSession(D, rid, call_no=901); s.start(); s.handle("arre bhai samajh lo na")
check("LLM rescues unreadable speech (event logged, rules still decide)", any(e["type"] == "llm_normalised" for e in s.events) and s.state != "END", s.events)
s = CallSession(D, rid, call_no=902); s.start(); s.handle("P001 500 ml ke 12 piece chahiye")
for _ in range(4):
    if s.state == "AWAIT_CONFIRM": break
    s.handle("nahi bas")
n0 = len([e for e in s.events if e["type"] == "llm_normalised"]); s.handle("arre bhai samajh lo na")
check("LLM can NEVER confirm an order (bypassed in AWAIT_CONFIRM)", s.final_order is None and len([e for e in s.events if e["type"] == "llm_normalised"]) == n0 and s.state != "END", (s.state, s.status))
os.environ.pop("MARICO_LLM"); os.environ["MARICO_LLM"] = "anthropic"; os.environ.pop("ANTHROPIC_API_KEY", None)
check("LLM failure (no key) degrades gracefully to rules", llm.normalize("kuch bhi") is None); os.environ.pop("MARICO_LLM")
# 6 dashboard
c, d = call("/api/dashboard"); check("dashboard payload has KPIs, model, call list", c == 200 and d["kpis"]["orders"] >= 3 and d["calllist"] and "funnel" in d["model"], list(d))
c, h = call("/dashboard"); check("dashboard page served", c == 200 and "Business Dashboard" in h)
# 7 UI backend: static assets, retailer profile, demos, live view
c, css = call("/static/app.css"); check("static css served", c == 200 and "--brand" in css)
c, _ = call("/static/../server.py"); check("static route blocks path traversal", c == 404, c)
c, pr = call("/api/retailers/" + rid); check("retailer profile has plan + stt lang", c == 200 and pr["plan"] and pr["stt_lang"].endswith("-IN"), pr if c != 200 else "")
c, _ = call("/api/retailers/NOPE"); check("unknown retailer is 404", c == 404, c)
c, dm = call("/api/demos?retailer_id=" + rid); check("demo scripts offered", c == 200 and len(dm) >= 6 and all(d["lines"] for d in dm), dm if c != 200 else "")
c, dn = call("/api/demos?retailer_id=R001"); check("DNC retailer gets single demo", c == 200 and len(dn) == 1, dn)
c, st = call("/api/start", {"retailer_id": rid}); c, tr = call("/api/turn", {"call_id": st["call_id"], "text": "\u0939\u093e\u0902 \u091c\u0940 \u092c\u093e\u0924 \u0915\u0930 \u0938\u0915\u0924\u0947 \u0939\u0948\u0902"})
check("Devanagari reply understood, view returned", "awaaz clear" not in tr["reply"] and tr["view"]["state"] != "GREETING" and "lines" in tr["view"], tr["reply"])
c, h = call("/"); check("home page served", c == 200 and "Start call" in h)
p = sum(ok for _, ok in res); print(f"\n{p}/{len(res)} platform tests passed"); sys.exit(0 if p == len(res) else 1)
