"""Marico AI telecaller platform server (stdlib only).   python server.py  ->  http://localhost:8000
  /                      browser voice demo (Web Speech API STT+TTS)         /dashboard   business dashboard
  POST /api/start|turn   conversation API used by the demo (persists the call + order and pushes the order to the DMS when the call ends)
  GET  /api/dashboard    KPIs + commercial model + call list              GET /api/orders[/<id>] /api/calls /api/callbacks /api/escalations
  POST /api/orders       order-capture API for external callers (SFA, WhatsApp bot, human console): validated against stock, MOQ, billing price
  POST /mock/dms/orders  mock distributor system (idempotent). Set DMS_URL to push to a real one.   POST /api/dms/retry  re-push failed orders
  POST /telephony/voice  Twilio-style webhook (?rid=R005): speech in, TwiML out - same CallSession brain
Optional LLM rescue for unreadable speech: MARICO_LLM=anthropic + ANTHROPIC_API_KEY (see marico_agent/llm.py)."""
import json, os, urllib.parse
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from marico_agent.data import Data
from marico_agent.agent import CallSession
from marico_agent.i18n import BCP47
from marico_agent import db, integrations, ordersvc, telephony, dashboard, llm, config
from marico_agent.i18n import LANG_NAME
from marico_agent.recommend import sku_candidates, recommended_basket, call_priority

D = Data(); SESS = {}; HERE = os.path.dirname(os.path.abspath(__file__)); CNT = [0]

def finish(s):
    """Persist a finished call (+ its order) and push the order to the distributor system (DMS)."""
    rec = s.record(); channel = "telephony" if s.cid in TEL else "voice_agent"
    rec["summary"] = llm.summarize(s.transcript, rec)          # handover note for the sales rep: LLM when available, rules otherwise
    if rec["order"]:
        db.save_order(rec["order"], channel); rec["order"] = integrations.push_order(rec["order"])
    db.save_call(rec, channel); return rec
TEL = set()

STT = {"Hindi": "hi-IN", "English": "en-IN", "Tamil": "ta-IN", "Gujarati": "gu-IN", "Marathi": "mr-IN", "Telugu": "te-IN", "Kannada": "kn-IN",
       "Malayalam": "ml-IN", "Bengali": "bn-IN", "Odia": "or-IN", "Assamese": "as-IN"}
_PRIO = {}
def priority():
    if not _PRIO: _PRIO["df"] = call_priority(D)
    return _PRIO["df"]

def _short(x, n=88):
    t = x if isinstance(x, str) else json.dumps(x, ensure_ascii=False, default=str)
    return t if len(t) <= n else t[:n - 1] + "..."

def view(s):
    """Everything the demo UI needs after each turn: state, cart, new tool calls, live stats."""
    seen = getattr(s, "_seen", 0); new = s.tool_log[seen:]; s._seen = len(s.tool_log); sec, cost = s.live_stats()
    lines = [{"sku": k, "name": D.label(k), "qty": l["qty"], "unit": D.unit(k), "price": D.price(k), "value": l["qty"] * D.price(k), "origin": l["origin"]} for k, l in s.order.items()]
    return {"state": s.state, "lines": lines, "value": sum(x["value"] for x in lines), "tools": [{"tool": t["tool"], "args": _short(t["args"]), "result": _short(t["result"])} for t in new],
            "turns": s.turns, "seconds": round(sec), "cost_inr": round(cost, 2), "langs": [LANG_NAME[x] for x in s.lang_trace], "llm": s.turn_meta, "llm_usage": {"calls": s.llm_calls, "phrased": s.llm_phrased, "normalised": s.llm_normalised}}

def retailer_profile(rid):
    r = D.retailer(rid); pr = priority(); row = pr[pr.retailer_id == rid].iloc[0]
    plan = []
    if r.Do_Not_Call_Flag != "Yes":
        basket = {b["sku"] for b in recommended_basket(D, rid)}
        for c in sku_candidates(D, rid):
            base = 0.5 * c["last"] + 0.2 * c["prev"] + 0.3 * c["avg"]
            plan.append({**c, "label": D.label(c["sku"]), "base": round(base, 1), "bump": round(min(config.OVERDUE_BUMP_CAP, max(0.8, c["due"])), 2), "in_basket": c["sku"] in basket,
                         "price": D.price(c["sku"]), "unit": D.unit(c["sku"])})
    return {"id": rid, "name": r.Retailer_Name, "city": r.City, "state": r.State, "language": r.Preferred_Language, "stt_lang": STT.get(r.Preferred_Language, "hi-IN"), "outlet_type": r.Outlet_Type,
            "segment": r.Retailer_Segment, "distributor": r.Distributor_ID, "window": r.Preferred_Calling_Window, "brands": str(r.Preferred_Brands), "cycle_days": int(r.Purchase_Frequency_Days),
            "typical_order": int(r.Typical_Order_Value_INR), "monthly_sales": int(r.Estimated_Monthly_Sales_INR), "cross_sell": str(r.Cross_Sell_Opportunity), "dnc": r.Do_Not_Call_Flag == "Yes",
            "priority_rank": int(row["rank"]) if bool(row["eligible"]) else None, "priority_score": int(row["score"]), "callable": int(pr.eligible.sum()), "plan": plan}

def demos(rid):
    """Ready-made scripted calls for the chosen retailer (built from its own history, so quantities are valid)."""
    r = D.retailer(rid)
    if r.Do_Not_Call_Flag == "Yes": return [{"id": "dnc", "title": "Try to call a Do-Not-Call retailer", "note": "The agent refuses to dial.", "lines": []}]
    plan = [c for c in sku_candidates(D, rid) if c["qty"] > 0]; top = plan[0] if plan else None
    nm = D.label(top["sku"]) if top else "Parachute Coconut Oil 500 ml"; q = max(1, min(top["qty"], top["suggested_qty"])) if top else 12
    out = [{"id": "accept", "title": "Accept the AI's suggested basket", "note": "Greeting, personalised basket from purchase history, read-back, confirmation.", "lines": ["haan ji baat kar sakte hain", "haan theek hai", "nahi bas", "haan confirm kar dijiye"]},
           {"id": "own", "title": "Place my own order", "note": "Product, pack and quantity captured, stock checked, one cross-sell, read-back.", "lines": [f"{nm} ke {q} piece chahiye", "nahi bas", "haan confirm kar dijiye"]},
           {"id": "hindi", "title": "Speak in Hindi (Devanagari)", "note": "What Chrome's Hindi voice recognition returns - understood the same way.", "lines": ["हां जी बात कर सकते हैं", "हाँ ठीक है", "नहीं बस", "हाँ कन्फर्म कर दीजिए"]},
           {"id": "price", "title": "Ask the price, then order", "note": "Price quoted at billing price (MRP for reference only).", "lines": ["haan bataiye", f"{nm} ka rate kya hai", f"{nm} ke {q} piece chahiye", "nahi bas", "haan confirm kar dijiye"]},
           {"id": "discount", "title": "Ask for a discount", "note": "The agent never promises one; it escalates to a human.", "lines": ["haan bataiye", "kuch discount ya scheme milegi kya"]},
           {"id": "busy", "title": "Busy - call me tomorrow evening", "note": "A callback task is created in the preferred window.", "lines": ["abhi busy hoon kal shaam call karna"]},
           {"id": "complaint", "title": "Complain about the last order", "note": "Complaint logged, escalated to a human first.", "lines": ["pichhla order galat aaya tha complaint hai"]},
           {"id": "dnc", "title": "Ask not to be called again", "note": "Do-Not-Call flag is set immediately.", "lines": ["dobara call mat karna"]}]
    return out

STATIC = {"app.css": "text/css", "favicon.svg": "image/svg+xml"}

class H(BaseHTTPRequestHandler):
    def _send(self, code, body, ctype="application/json"):
        b = body if isinstance(body, bytes) else body.encode("utf-8")
        self.send_response(code); self.send_header("Content-Type", ctype + "; charset=utf-8"); self.send_header("Content-Length", str(len(b))); self.end_headers(); self.wfile.write(b)
    def _json(self, code, obj): self._send(code, json.dumps(obj, ensure_ascii=False, default=str))
    def _page(self, name): return self._send(200, open(os.path.join(HERE, "web", name), encoding="utf-8").read(), "text/html")

    def do_GET(self):
        u = urllib.parse.urlparse(self.path); p = u.path
        if p == "/": return self._page("index.html")
        if p == "/dashboard": return self._page("dashboard.html")
        if p.startswith("/static/") and p[8:] in STATIC:
            return self._send(200, open(os.path.join(HERE, "web", "static", p[8:]), "rb").read(), STATIC[p[8:]])
        if p == "/favicon.ico": return self._send(200, open(os.path.join(HERE, "web", "static", "favicon.svg"), "rb").read(), "image/svg+xml")
        if p.startswith("/api/retailers/") and p.count("/") == 3:
            rid = p.rsplit("/", 1)[1]
            return self._json(200, retailer_profile(rid)) if rid in D.ret.index else self._json(404, {"error": "unknown retailer"})
        if p == "/api/demos": return self._json(200, demos(urllib.parse.parse_qs(u.query).get("retailer_id", ["R005"])[0]))
        if p == "/api/dashboard": return self._json(200, dashboard.payload())
        if p == "/healthz": return self._json(200, {"ok": True})
        if p == "/api/status": return self._json(200, {"ok": True, "llm": llm.status(), "dms": "live" if os.environ.get("DMS_URL") else "mock", "retailers": len(D.ret)})
        if p == "/api/retailers":
            return self._json(200, [{"id": r, "name": x.Retailer_Name, "lang": x.Preferred_Language, "city": x.City, "dnc": x.Do_Not_Call_Flag == "Yes"} for r, x in D.ret.iterrows()])
        db.seed_if_empty()
        if p == "/api/orders": return self._json(200, db.rows("SELECT order_id, call_id, retailer_id, distributor_id, order_value, status, needs_review, channel, dms_status, dms_ref FROM orders ORDER BY created_at DESC"))
        if p.startswith("/api/orders/"):
            r = db.rows("SELECT order_json, dms_status, dms_ref FROM orders WHERE order_id=?", (p.rsplit("/", 1)[1],))
            return self._json(200, dict(json.loads(r[0]["order_json"]), dms_status=r[0]["dms_status"], dms_ref=r[0]["dms_ref"])) if r else self._json(404, {"error": "order not found"})
        if p == "/api/calls": return self._json(200, db.rows("SELECT call_id, retailer_id, status, languages, duration_sec, cost_inr, order_value, channel FROM calls ORDER BY created_at DESC"))
        if p == "/api/callbacks": return self._json(200, db.rows("SELECT * FROM callbacks"))
        if p == "/api/escalations": return self._json(200, db.rows("SELECT * FROM escalations"))
        self._json(404, {"error": "not found"})

    def do_POST(self):
        u = urllib.parse.urlparse(self.path); p = u.path; n = int(self.headers.get("Content-Length", 0)); raw = self.rfile.read(n) or b""
        if p == "/telephony/voice": return self._voice(u, raw)
        try: body = json.loads(raw or b"{}")
        except ValueError: return self._json(400, {"error": "invalid JSON"})
        if p == "/api/start":
            CNT[0] += 1; s = CallSession(D, body["retailer_id"], call_no=CNT[0] + 100); g = s.start(); SESS[s.cid] = s
            if g is None: finish(s)
            return self._json(200, {"call_id": s.cid, "reply": g, "blocked": g is None, "tts_lang": BCP47[s.lang], "llm": s.turn_meta, "view": view(s)})
        if p == "/api/turn":
            s = SESS.get(body.get("call_id"))
            if not s: return self._json(404, {"error": "unknown call_id"})
            r = s.handle(body["text"], float(body.get("confidence", 1.0))); rec = finish(s) if s.ended else None
            return self._json(200, {"reply": r, "ended": s.ended, "status": s.status, "tts_lang": BCP47[s.lang], "llm": s.turn_meta, "view": view(s), "order": {k: v["qty"] for k, v in s.order.items()},
                                    "value": s.tool_value() if s.order else 0, "record": rec})
        if p == "/api/orders":
            order, errs = ordersvc.capture(D, body, channel=body.get("channel", "api"))
            return self._json(201, order) if order else self._json(422, {"errors": errs})
        if p == "/mock/dms/orders": return self._json(200, integrations.mock_dms_receive(body))
        if p == "/api/dms/retry": return self._json(200, {"retried_ok": integrations.retry_failed(), "pushed_pending": integrations.push_pending()})
        self._json(404, {"error": "not found"})

    def _voice(self, u, raw):
        """Twilio-style webhook. First hit (no SpeechResult) starts the call; later hits carry the recognised speech."""
        f = {k: v[0] for k, v in urllib.parse.parse_qs(raw.decode("utf-8")).items()}; q = {k: v[0] for k, v in urllib.parse.parse_qs(u.query).items()}
        sid = f.get("CallSid") or q.get("CallSid", "CA-local"); rid = q.get("rid") or f.get("rid"); action = f"/telephony/voice?rid={rid}&CallSid={sid}"
        s = SESS.get(sid)
        if s is None:
            if rid not in D.ret.index: return self._send(200, telephony.twiml_hangup(), "text/xml")
            CNT[0] += 1; s = CallSession(D, rid, call_no=CNT[0] + 200); SESS[sid] = s; TEL.add(s.cid); g = s.start()
            if g is None: finish(s); return self._send(200, telephony.twiml_hangup(), "text/xml")
            return self._send(200, telephony.twiml_gather(g, BCP47[s.lang], action), "text/xml")
        sp = f.get("SpeechResult", "")
        r = s.handle(sp, float(f.get("Confidence", 1.0))) if sp else s._unclear()
        if s.ended: finish(s); return self._send(200, telephony.twiml_say_hangup(r or "", BCP47[s.lang]), "text/xml")
        self._send(200, telephony.twiml_gather(r, BCP47[s.lang], action), "text/xml")
    def log_message(self, *a): pass

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 8000)); db.seed_if_empty()
    print(f"Marico AI telecaller platform: voice demo http://localhost:{port}  |  dashboard http://localhost:{port}/dashboard"); ThreadingHTTPServer(("", port), H).serve_forever()
