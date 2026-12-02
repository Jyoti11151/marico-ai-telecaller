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
from marico_agent import db, integrations, ordersvc, telephony, dashboard, llm

D = Data(); SESS = {}; HERE = os.path.dirname(os.path.abspath(__file__)); CNT = [0]

def finish(s):
    """Persist a finished call (+ its order) and push the order to the distributor system (DMS)."""
    rec = s.record(); channel = "telephony" if s.cid in TEL else "voice_agent"
    rec["summary"] = llm.summarize(s.transcript, rec)          # handover note for the sales rep: LLM when available, rules otherwise
    if rec["order"]:
        db.save_order(rec["order"], channel); rec["order"] = integrations.push_order(rec["order"])
    db.save_call(rec, channel); return rec
TEL = set()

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
            return self._json(200, {"call_id": s.cid, "reply": g, "blocked": g is None, "tts_lang": BCP47[s.lang], "llm": s.turn_meta})
        if p == "/api/turn":
            s = SESS.get(body.get("call_id"))
            if not s: return self._json(404, {"error": "unknown call_id"})
            r = s.handle(body["text"], float(body.get("confidence", 1.0))); rec = finish(s) if s.ended else None
            return self._json(200, {"reply": r, "ended": s.ended, "status": s.status, "tts_lang": BCP47[s.lang], "llm": s.turn_meta, "order": {k: v["qty"] for k, v in s.order.items()},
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
