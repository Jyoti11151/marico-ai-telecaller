"""CallSession: one outbound call = deterministic state machine + tool layer + guardrails.
Guardrails are enforced in CODE (tool layer), not left to prompting: no order without explicit confirmation,
no qty above stock, no guessed unit conversions, no discount promises, no data disclosure before identity check, DNC honoured."""
import datetime as dt, uuid
from . import config, nlu, llm
from .i18n import t, LANG_CODE, LANG_NAME
from .recommend import recommended_basket, substitutes, cross_sell
from .nlu import intents, is_yes, is_no

# Turns the LLM may NEVER rephrase: identity/recording disclosure, read-back, confirmation, prices, discounts, escalation, DNC.
PROTECTED_KEYS = {"greet", "confirm_identity", "readback", "done", "review_note", "price_info", "discount_deflect", "complaint_ack", "human_ack",
                  "escalate_fail", "dnc_ack", "confirm_retry"}

def names_of(data):
    """Brand and product words that must survive any rephrasing (kept in Latin letters)."""
    out = set()
    for col in ("Brand", "Product_Name"):
        for v in data.prod[col].unique():
            out |= {w for w in str(v).replace("/", " ").split() if len(w) > 2 and w[0].isalpha()}
    return out

class CallSession:
    def __init__(self, data, retailer_id, now_hour=None, call_no=1):
        self.d, self.rid = data, retailer_id
        self.r = data.retailer(retailer_id); self.dist = self.r.Distributor_ID
        self.lang = LANG_CODE[self.r.Preferred_Language]; self.lang_trace = [self.lang]
        self.state = "INIT"; self.order = {}; self.pending = None; self.queue = []
        self.events = []; self.tool_log = []; self.transcript = []
        self.failed = 0; self.ctx_brand = None; self.ctx_skus = set(); self.last_sku = None
        self.declined = set(); self.cross_offered = False; self.cross_offer = None; self.basket = []
        self.asked_identity = False; self.ended = False; self.status = None; self.last_q = ""
        self.final_order = None; self.confirm_utt = None; self.rushed = False; self.now_hour = now_hour
        self.hist_skus = set(data.history(retailer_id).SKU_ID)
        self.call_no = call_no
        self.llm_calls = 0; self.llm_phrased = 0; self.llm_normalised = 0; self.llm_rejected = 0
        self._keys = []; self._cur = None; self._rescuing = False; self._norm_done = False; self.turn_meta = {}
        self._names = names_of(data)
        self.cid = f"CALL-{dt.date.today():%Y%m%d}-{retailer_id}-{call_no:02d}"
        self.w_agent = self.w_ret = self.turns = 0

    # ------------------------------------------------------------ tool layer (also the LLM function-calling surface)
    def _log(self, name, args, result): self.tool_log.append({"tool": name, "args": args, "result": result}); return result

    def tool_check_inventory(self, sku, qty):
        avail, status, upd = self.d.stock(self.dist, sku)
        res = {"sku": sku, "requested": qty, "available": avail, "status": status, "ok": qty <= avail and avail > 0, "snapshot": upd}
        return self._log("check_inventory", {"distributor": self.dist, "sku": sku, "qty": qty}, res)

    def tool_set_line(self, sku, qty, origin):
        chk = self.tool_check_inventory(sku, qty)
        if not chk["ok"] or qty < int(self.d.prod.loc[sku, "MOQ_Units"]):       # HARD guardrail
            return self._log("set_line", {"sku": sku, "qty": qty}, {"rejected": True, "available": chk["available"]})
        prev = self.order.get(sku, {})
        self.order[sku] = {"qty": int(qty), "origin": prev.get("origin", origin)}
        self.last_sku = sku
        return self._log("set_line", {"sku": sku, "qty": qty, "origin": origin}, {"ok": True})

    def tool_value(self):
        return self._log("compute_order_value", {}, sum(l["qty"] * self.d.price(s) for s, l in self.order.items()))

    def tool_callback(self, when, reason):
        self.events.append({"type": "callback_task", "when": when, "reason": reason}); self._log("create_callback_task", {"when": when}, "ok")

    def tool_escalate(self, reason, kind="human"):
        self.events.append({"type": "escalation", "kind": kind, "reason": reason}); self._log("escalate_to_human", {"reason": reason}, "ok")

    def tool_finalize(self):
        """Only callable after explicit confirmation; re-validates stock for every line (defence in depth)."""
        for s, l in self.order.items():
            if l["qty"] > self.d.stock(self.dist, s)[0]: return self._log("finalize_order", {}, {"rejected": f"stock changed for {s}"})
        val = self.tool_value()
        typical = float(self.r.Typical_Order_Value_INR)
        review = val > max(3 * typical, config.REVIEW_VALUE_FLOOR_INR)
        lines = [{"sku_id": s, "name": self.d.label(s), "qty_units": l["qty"], "selling_unit": self.d.unit(s),
                  "unit_billing_price_inr": self.d.price(s), "line_value_inr": l["qty"] * self.d.price(s), "stock_checked": True,
                  "origin": l["origin"]} for s, l in self.order.items()]
        self.final_order = {"order_id": f"ORD-{dt.date.today():%Y%m%d}-{self.rid}-{self.call_no:03d}", "call_id": self.cid, "retailer_id": self.rid,
                            "distributor_id": self.dist, "lines": lines, "order_value_inr": val, "confirmation_status": "CONFIRMED",
                            "explicit_confirmation_utterance": self.confirm_utt, "needs_human_review": review}
        return self._log("finalize_order", {}, {"order_id": self.final_order["order_id"], "value": val})

    # ------------------------------------------------------------ helpers
    def say(self, key, **kw):
        self._keys.append(key); return self._speak(t(self.lang, key, **kw))

    def _emit(self, parts):
        return self._speak(" ".join(p for p in parts if p))

    def _txt(self, key, **kw): self._keys.append(key); return t(self.lang, key, **kw)

    def _speak(self, txt):
        """Single exit for everything the agent says. The LLM may only re-phrase turns that are not compliance/money turns,
        and only if llm.faithful() accepts the result; otherwise the rule-built text is spoken unchanged."""
        keys, self._keys = self._keys, []
        if llm.enabled() and txt.strip() and not (set(keys) & PROTECTED_KEYS) and self.llm_calls < config.LLM_MAX_CALLS_PER_SESSION:
            self.llm_calls += 1; before = llm.STATS["phrase_rejected"]
            ctx = next((x for who, x in reversed(self.transcript) if who == "retailer"), "")
            alt = llm.phrase(txt, self.lang, LANG_NAME[self.lang], ctx=ctx, names=self._names, tone="brief, in a hurry" if self.rushed else "")
            if alt: txt = alt; self.llm_phrased += 1; self.turn_meta["phrased"] = True
            elif llm.STATS["phrase_rejected"] > before: self.llm_rejected += 1; self.turn_meta["phrase_rejected"] = True
        self.w_agent += len(txt.split()); self.transcript.append(("agent", txt)); self.last_q = txt; return txt

    def unit_word(self, sku): return {"piece": "piece", "sachet": "sachet"}.get(self.d.unit(sku), "pack")

    def line_txt(self, sku, qty):
        extra = ""
        if sku in ("P006", "P008"): extra = f" ({qty} litre)"
        if sku == "P007": extra = f" ({qty * 5} litre)"
        lab, u = self.d.label(sku), self.unit_word(sku)
        return f"{lab} ke {qty} {u}{extra}" if self.lang == "hi" or self.lang == "mr" else f"{qty} {u} of {lab}{extra}"

    def lines_txt(self, pairs):
        xs = [self.line_txt(s, q) for s, q in pairs]
        return xs[0] if len(xs) == 1 else ", ".join(xs[:-1]) + (" aur " if self.lang in ("hi", "mr") else " and ") + xs[-1]

    def _hist_line(self, sku):
        h = self.d.history(self.rid); q = int(h[h.SKU_ID == sku].Last_Order_Quantity_Units.iloc[0]); return self.line_txt(sku, q)

    def _end(self, status, msg_parts):
        if status == "DECLINED" and any(e["type"] == "escalation" for e in self.events): status = "ESCALATED"
        self.status, self.ended, self.state = status, True, "END"
        return self._emit(msg_parts)

    # ------------------------------------------------------------ call start
    def start(self):
        if self.r.Do_Not_Call_Flag == "Yes":
            self.events.append({"type": "call_blocked", "reason": "Do_Not_Call_Flag=Yes - agent refuses to dial"})
            self.status, self.ended, self.state = "NOT_CALLED_DNC", True, "END"; return None
        if self.now_hour is not None:
            lo, hi = [int(x[:2]) for x in str(self.r.Preferred_Calling_Window).split("-")]
            if not lo <= self.now_hour < hi: self.events.append({"type": "warning", "reason": f"outside preferred window {self.r.Preferred_Calling_Window}"})
        self.state = "GREETING"
        return self.say("greet", shop=self.r.Retailer_Name)

    # ------------------------------------------------------------ main turn
    def handle(self, text, asr_conf=1.0):
        if self.ended: return ""
        self.turns += 1; self.w_ret += len(text.split()); self.transcript.append(("retailer", text))
        self._keys = []; self.turn_meta = {}; self._norm_done = False; self._rescuing = False; self._cur = None
        new = nlu.detect_lang(text, self.lang)
        if new != self.lang: self.lang = new; self.lang_trace.append(new); self.events.append({"type": "language_switch", "to": new})
        if asr_conf < 0.6: return self._unclear()                      # low-confidence audio is never "rescued" by an LLM
        self._cur = text
        if llm.enabled() and self.state != "AWAIT_CONFIRM" and not nlu.has_signal(text) and self.llm_calls < config.LLM_MAX_CALLS_PER_SESSION:   # LLM only rescues unreadable speech; never decides confirmation
            self.llm_calls += 1; self._norm_done = True
            alt = llm.normalize(text, self.lang, self.state, self.last_q)
            self._log("llm_normalize", {"text": text}, alt or "no_result")
            if alt: self.events.append({"type": "llm_normalised", "from": text, "to": alt}); self.llm_normalised += 1; self.turn_meta["normalised"] = True; text = alt; self._cur = alt
        return self._core(text)

    def _rescue(self):
        """Second chance: the rules found nothing usable in this turn -> ask the LLM to restate it, then re-run the SAME rules.
        Skipped at confirmation, for low-confidence audio, when already normalised this turn, or when the session budget is spent."""
        if self._rescuing or self._norm_done or not self._cur or not llm.enabled() or self.state in ("AWAIT_CONFIRM", "END", "INIT") or self.llm_calls >= config.LLM_MAX_CALLS_PER_SESSION: return None
        self.llm_calls += 1; self._norm_done = True
        alt = llm.normalize(self._cur, self.lang, self.state, self.last_q); self._log("llm_normalize", {"text": self._cur, "stage": "after_rules_failed"}, alt or "no_result")
        if not alt or alt.strip().lower() == self._cur.strip().lower(): return None
        self.events.append({"type": "llm_normalised", "from": self._cur, "to": alt}); self.llm_normalised += 1; self.turn_meta["normalised"] = True
        self._rescuing = True; self._cur = alt
        try: return self._core(alt)
        finally: self._rescuing = False

    def _core(self, text):
        I = intents(text); s = self.state
        if I["abuse"]: self.tool_escalate("abusive/angry retailer", "sentiment"); return self._end("ESCALATED", [self._txt("escalate_fail")])
        if I["dnc"]:
            self.events.append({"type": "dnc_flag", "retailer_id": self.rid}); self._log("flag_do_not_call", {"retailer": self.rid}, "ok")
            return self._end("DNC", [self._txt("dnc_ack")])
        if s == "GREETING":
            if I["wrong_person"] or (self.asked_identity and is_no(text) and not I["busy"]):
                self.events.append({"type": "wrong_person", "note": "no retailer data disclosed"}); return self._end("WRONG_PERSON", [self._txt("wrong_person")])
            if is_no(text) and not I["busy"] and not I["not_interested"] and not nlu.parse_items(text, self.d):
                self.asked_identity = True; return self.say("confirm_identity", shop=self.r.Retailer_Name)
        if I["human"]:
            self.tool_escalate("Retailer asked for a sales representative", "human_request"); self.tool_callback("sales-rep callback (preferred window)", "human requested")
            return self._end("ESCALATED", [self._txt("human_ack")])
        if I["busy"] and s != "AWAIT_CONFIRM":
            when = nlu.parse_callback_time(text); self.tool_callback(when, "retailer busy / refused for now"); self.order.clear()
            return self._end("CALLBACK", [self._txt("callback_ack", when=when)])
        if I["complaint"]:
            self.events.append({"type": "complaint", "text": text}); self.tool_escalate("Complaint about previous order: " + text, "complaint"); self._log("log_complaint", {"text": text}, "ok")
            if s == "GREETING": self.state = "DISCOVERY"
            return self._emit([self._txt("complaint_ack")])
        if I["competitor"]:
            self.events.append({"type": "market_insight", "text": text}); self._log("log_market_insight", {"text": text}, "ok")
            if I["stocked"] or s in ("GREETING", "DISCOVERY") and not self.order and not nlu.parse_items(text, self.d) and not I["stock_low"]:
                return self._end("DECLINED", [self._txt("insight_close")])
        if s in ("GREETING", "DISCOVERY", "OFFER_BASKET") and not self.order and (I["not_interested"] or (I["stocked"] and not I["stock_low"])):
            if I["stocked"] and not I["competitor"]: self.events.append({"type": "market_insight", "text": "retailer overstocked: " + text})
            return self._end("DECLINED", [self._txt("decline_close")])
        if I["discount"]:
            self.events.append({"type": "discount_request", "text": text}); self.tool_escalate("Retailer requested discount/scheme (unauthorised for AI)", "commercial")
            return self._emit([self._txt("discount_deflect")])
        self.rushed = self.rushed or I["done_ordering"]
        if I["price_q"]:
            items = nlu.parse_items(text, self.d, self.ctx_brand, self.ctx_skus, self.hist_skus)
            sk = next((i["cands"][0] for i in items if i["resolved"]), self.last_sku)
            if sk:
                return self._emit([self._txt("price_info", name=self.d.label(sk), bp=self.d.price(sk), mrp=self.d.mrp(sk), unit=self.unit_word(sk)), self.last_q if s != "GREETING" else ""])

        if s == "GREETING":
            self.state = "DISCOVERY"; return self._discovery(text, I, first=True)
        if s == "DISCOVERY": return self._discovery(text, I)
        if s == "OFFER_BASKET": return self._offer_basket(text, I)
        if s == "CLARIFY": return self._clarify(text, I)
        if s == "CROSS": return self._cross_reply(text, I)
        if s == "AWAIT_CONFIRM": return self._confirm(text, I)
        return self._unclear()

    # ------------------------------------------------------------ states
    def _unclear(self):
        r = self._rescue()
        if r is not None: return r
        self.failed += 1
        if self.failed > config.MAX_FAILED_UNDERSTAND:
            self.tool_escalate("Repeated failure to understand retailer (ASR/NLU)", "understanding"); return self._end("ESCALATED", [self._txt("escalate_fail")])
        return self.say("repeat")

    def _parse(self, text):
        return nlu.parse_items(text, self.d, self.ctx_brand, self.ctx_skus, self.hist_skus)

    def _set_ctx(self, items):
        for it in items:
            if it["info"].get("brand"): self.ctx_brand = it["info"]["brand"]
            for c in it["cands"]: self.ctx_skus.add(c)

    def _fill_cands(self, items):
        for it in items:
            if not it["cands"] and it["qty"] is not None:
                base = list(getattr(self, "focus_skus", [])) or ([self.last_sku] if self.last_sku else []) or [s for s in self.ctx_skus if s in self.hist_skus]
                it["cands"] = base; it["resolved"] = len(base) == 1
        return items

    def _discovery(self, text, I, first=False):
        items = self._parse(text); self._set_ctx(items); self._fill_cands(items)
        order_items = [i for i in items if i["qty"] is not None or i["order_verb"] or i["resolved"] and not I["stock_low"] and False]
        bn = nlu.bare_number(text)
        if order_items:
            for i in order_items: i["vague"] = I["vague_qty"] and i["qty"] is None
            self.failed = 0; self.queue = order_items; return self._run_queue(I)
        if I["same_as_last"] and (self.ctx_brand or self.ctx_skus):
            sk = [s for s in self.ctx_skus if s in self.hist_skus]
            if sk:
                self.queue = [{"cands": [s], "resolved": True, "qty": self._last_qty(s), "unit": None, "box": False, "dozen": False, "litres": False, "order_verb": True, "info": {}} for s in sk[:2]]
                return self._run_queue(I)
        if bn and I["change"] and self.last_sku: return self._qty_change(bn)
        if items or I["stock_low"]:   # product mention / "stock kam hai" -> personalised history prompt
            self.failed = 0
            hs = [s for s in sorted(self.ctx_skus, key=lambda s: -self._last_qty(s)) if s in self.hist_skus][:2]
            if hs:
                self.state = "DISCOVERY"; self.focus_skus = hs; return self.say("focus_hist", hist=self.lines_txt([(s, self._last_qty(s)) for s in hs]).replace(" ke ", " ke ", 1))
            return self.say("ask_open")
        if not nlu.has_signal(text): return self._unclear()
        if first or I["same_as_last"] or is_yes(text) or I["done_ordering"] is False and len(text.split()) <= 4 and nlu.has_word(text, ["bataiye", "boliye", "haan", "yes", "go", "bolo", "speak", "sure"]):
            return self._pitch_basket()
        return self._unclear()

    def _pitch_basket(self):
        self.basket = recommended_basket(self.d, self.rid)
        if not self.basket: self.state = "DISCOVERY"; return self.say("ask_open")
        self.state = "OFFER_BASKET"; self._log("get_recommended_basket", {"retailer": self.rid}, [(b["sku"], b["qty"]) for b in self.basket])
        return self.say("rec_basket", lines=self.lines_txt([(b["sku"], b["qty"]) for b in self.basket]))

    def _last_qty(self, s):
        h = self.d.history(self.rid); r = h[h.SKU_ID == s]; return int(r.Last_Order_Quantity_Units.iloc[0]) if len(r) else 1

    def _offer_basket(self, text, I):
        items = [i for i in self._fill_cands(self._parse(text)) if i["qty"] is not None or i["order_verb"]]; self._set_ctx(items)
        if items: self.failed = 0; self.queue = items; return self._run_queue(I)
        if is_yes(text) and not is_no(text):
            for b in self.basket: self.tool_set_line(b["sku"], b["qty"], "ai_recommendation")
            self.ctx_skus |= {b["sku"] for b in self.basket}; return self._after_capture(["Theek hai." if self.lang == "hi" else "Great."])
        if is_no(text) or I["change"]: self.state = "DISCOVERY"; return self.say("ask_open")
        return self._unclear()

    # ---- item processing
    def _run_queue(self, I=None):
        msgs, adds, upds = [], [], []
        def flush():
            if adds: msgs.append(self._txt("added", line=self._join(adds)))
            if upds: msgs.append(self._txt("updated", line=self._join(upds)))
            adds.clear(); upds.clear()
        while self.queue:
            it = self.queue.pop(0)
            m = self._apply_item(it)
            if isinstance(m, tuple): (adds if m[0] == "added" else upds).append(m[1])
            elif m: flush(); msgs.append(m)
            if self.pending: flush(); self.state = "CLARIFY"; return self._emit(msgs)
        flush()
        return self._after_capture(msgs)

    def _join(self, xs):
        return xs[0] if len(xs) == 1 else ", ".join(xs[:-1]) + (" aur " if self.lang in ("hi", "mr") else " and ") + xs[-1]

    def _apply_item(self, it):
        cands = it["cands"]
        if len(cands) != 1:
            if not cands:
                self.failed += 1; return self._txt("repeat")
            hist_first = sorted(cands, key=lambda s: (s not in self.hist_skus, self.d.price(s)))
            self.pending = {"type": "sku", "item": it}
            if it["info"].get("brand") and not it["info"].get("packs"):
                opts = ", ".join(self.d.label(s) for s in hist_first[:3]) 
            else: opts = ", ".join(self.d.label(s) for s in hist_first[:3])
            return self._txt("clar_sku", options=opts + (" ..." if len(hist_first) > 3 else ""))
        sku = cands[0]; self.ctx_skus.add(sku); self.ctx_brand = self.d.prod.loc[sku, "Brand"]; name = self.d.label(sku)
        if it.get("box"):
            self.pending = {"type": "unit", "item": it}
            return self._txt("clar_unit", box=it["unit"].rstrip("es") if it["unit"] and it["unit"].endswith("es") else (it["unit"] or "box").rstrip("s"), unit=self.unit_word(sku))
        qty = it["qty"]
        if it.get("litres") and qty is not None:
            lit = self.d.prod.loc[sku, "Pack_Size"]
            if lit == "1 litre": pass
            elif lit == "5 litre":
                if qty % 5: self.pending = {"type": "unit", "item": it}; return self._txt("clar_unit", box="litre", unit="5-litre pack")
                qty = qty / 5
            else: self.pending = {"type": "qty", "item": it}; return self._txt("ask_qty", name=name, unit=self.unit_word(sku))
            if sku == "P006" and "P007" in self.hist_skus and self._last_qty("P007") > self._last_qty("P006") and not it.get("litre_ok"):
                self.pending = {"type": "litre", "item": dict(it, qty=qty)}; return self._txt("clar_litre", name=name, n=int(qty))
        if qty is None:
            if it.get("vague"):
                self.pending = {"type": "qty", "item": it}; return self._txt("clar_vague", last=self._last_qty(sku))
            self.pending = {"type": "qty", "item": it}; return self._txt("ask_qty", name=name, unit=self.unit_word(sku))
        qty = int(round(qty))
        if qty <= 0: self.pending = {"type": "qty", "item": it}; return self._txt("ask_qty", name=name, unit=self.unit_word(sku))
        chk = self.tool_check_inventory(sku, qty)
        if chk["available"] <= 0:
            alts = [a for a in substitutes(self.d, self.rid, sku, exclude=self.declined)]
            if alts:
                a = alts[0]; self.pending = {"type": "alt", "alt": a, "qty": qty, "orig": sku}
                return self._txt("oos", name=name) + self._txt("oos_alt", alt=self.d.label(a))
            return self._txt("oos", name=name) + self._txt("oos_none")
        if not chk["ok"]:
            self.pending = {"type": "partial", "sku": sku, "avail": chk["available"]}
            return self._txt("partial", name=name, avail=chk["available"], unit=self.unit_word(sku))
        origin = "retailer_request"
        existed = sku in self.order
        self.tool_set_line(sku, qty, origin)
        return ("updated" if existed else "added", self.line_txt(sku, qty))

    def _clarify(self, text, I):
        p = self.pending; ty = p["type"]; items = self._parse(text); bn = nlu.bare_number(text)
        if ty == "sku":
            it = p["item"]; c2 = []
            cands, res, info = nlu.match_skus(text, self.d, None, set(it["cands"]), self.hist_skus)
            c2 = [c for c in cands if c in it["cands"]]
            if not c2:   # "dono" / "both" -> not supported; try pack only
                ps, _ = nlu.extract_numbers(nlu.words_to_digits(text)); pk = [nlu.pack_key(v, u) for v, u in ps]
                c2 = [c for c in it["cands"] if nlu.PACK_KEY[c] in pk]
            if len(c2) == 1:
                self.pending = None; it2 = dict(it, cands=c2, resolved=True)
                if it2["qty"] is None and bn and not ps_only(text): it2["qty"] = bn[0]
                self.queue.insert(0, it2); self.failed = 0; return self._run_queue()
            self.failed += 1
            if self.failed > config.MAX_FAILED_UNDERSTAND: self.tool_escalate("Could not resolve SKU", "understanding"); return self._end("ESCALATED", [self._txt("escalate_fail")])
            return self._emit([self._txt("clar_sku", options=", ".join(self.d.label(s) for s in it["cands"][:3]))])
        if ty in ("qty", "unit"):
            it = p["item"]
            if bn and not (it.get("box") and bn[1] in nlu.BOX_WORDS):
                n = bn[0]
                if bn[1] in nlu.DOZEN_WORDS: n *= 12
                it2 = dict(it, qty=n, box=False, litres=it.get("litres") and ty == "qty" and False, unit=bn[1])
                if bn[1] in nlu.BOX_WORDS: it2["box"] = True
                if ty == "unit" and it.get("litres"): it2["litres"] = True
                self.pending = None; self.queue.insert(0, it2); self.failed = 0; return self._run_queue()
            if I["not_interested"] or is_no(text): self.pending = None; return self._after_capture([])
            return self._unclear_clar()
        if ty == "litre":
            it = p["item"]; self.pending = None
            if is_yes(text) or nlu.has_phrase(text, ["1 litre", "ek litre", "1l", "1 ltr"]):
                self.queue.insert(0, dict(it, litre_ok=True)); return self._run_queue()
            if "5" in text:
                self.queue.insert(0, dict(it, cands=["P007"], qty=it["qty"] * 5 / 5 if False else max(1, int(round(it["qty"]))) , litres=False)); return self._run_queue()
            return self._unclear_clar()
        if ty == "partial":
            sku, av = p["sku"], p["avail"]
            if bn and bn[0] <= av and bn[0] > 0: n = int(bn[0])
            elif is_yes(text) and not bn: n = av
            elif is_no(text) or I["not_interested"]: self.pending = None; return self._after_capture([self._txt("removed", name=self.d.label(sku))] if sku in self.order else [])
            elif bn and bn[0] > av: self.failed += 1; return self._emit([self._txt("partial", name=self.d.label(sku), avail=av, unit=self.unit_word(sku))])
            else: return self._unclear_clar()
            self.pending = None; self.tool_set_line(sku, n, "retailer_request"); self.failed = 0
            return self._after_capture([self._txt("added", line=self.line_txt(sku, n))])
        if ty == "alt":
            if is_yes(text) and not is_no(text):
                a, q = p["alt"], p["qty"]; self.pending = None; self.ctx_skus.add(a)
                self.queue.insert(0, {"cands": [a], "resolved": True, "qty": q, "unit": None, "box": False, "dozen": False, "litres": False, "order_verb": True, "info": {}, "alt": True})
                return self._run_queue()
            self.declined.add(p["alt"]); self.pending = None; return self._after_capture([])
        return self._unclear()

    def _unclear_clar(self):
        self.failed += 1
        if self.failed > config.MAX_FAILED_UNDERSTAND: self.tool_escalate("Could not clarify quantity/unit", "understanding"); return self._end("ESCALATED", [self._txt("escalate_fail")])
        return self._emit([self._txt("repeat"), ""])

    def _qty_change(self, bn):
        sku = self.last_sku; n, u = bn
        if u in nlu.BOX_WORDS:
            self.pending = {"type": "unit", "item": {"cands": [sku], "resolved": True, "qty": n, "unit": u, "box": True, "dozen": False, "litres": False, "order_verb": True, "info": {}}}
            self.state = "CLARIFY"; return self._emit([self._txt("clar_unit", box=u.rstrip("s").rstrip("e") if u.endswith("es") else u.rstrip("s"), unit=self.unit_word(sku))])
        if u in nlu.DOZEN_WORDS: n *= 12
        return self._update_qty(n)

    def _update_qty(self, n):
        sku = self.last_sku; n = int(n)
        if sku in self.order:
            chk = self.tool_check_inventory(sku, n)
            if not chk["ok"]:
                self.pending = {"type": "partial", "sku": sku, "avail": chk["available"]}; self.state = "CLARIFY"
                return self._emit([self._txt("partial", name=self.d.label(sku), avail=chk["available"], unit=self.unit_word(sku))])
            self.tool_set_line(sku, n, "retailer_request")
            return self._after_capture([self._txt("updated", line=self.line_txt(sku, n))], resume_state=self.state)
        self.queue = [{"cands": [sku], "resolved": True, "qty": n, "unit": None, "box": False, "dozen": False, "litres": False, "order_verb": True, "info": {}}]
        return self._run_queue()

    # ---- after items are captured: cross-sell once, else read back
    def _after_capture(self, msgs, resume_state=None):
        if not self.order: self.state = "DISCOVERY"; return self._emit(msgs + [self._txt("nothing_to_order") if msgs else self._txt("ask_open")])
        if resume_state == "AWAIT_CONFIRM": return self._readback(msgs)
        if resume_state == "CROSS" and self.cross_offer: return self._emit(msgs + [self._cross_txt()])
        if not self.cross_offered and not self.rushed and not self.events_has("complaint"):
            o = cross_sell(self.d, self.rid, {s: l["qty"] for s, l in self.order.items()}, self.declined)
            self._log("cross_sell_decision", {"retailer": self.rid, "tag": str(self.r.Cross_Sell_Opportunity)}, o)
            if o:
                self.cross_offered = True; self.cross_offer = o; self.state = "CROSS"; return self._emit(msgs + [self._cross_txt()])
        return self._readback(msgs)

    def events_has(self, ty): return any(e["type"] == ty for e in self.events)

    def _cross_txt(self):
        o = self.cross_offer; reason = o["reason"]
        if self.lang not in ("hi", "mr"):
            reason = {"cross-sell": "this is a regular line at your store.", "trade-up": "the 500 ml pack gives you a better margin per piece.", "reminder": "this is in your regular order and looks due."}[o["kind"]]
            if "trial" in o["reason"]: reason = "this category does well in stores like yours - a small trial pack."
        elif "{m1}" in reason: reason = reason.format(m1=o["m1"], m2=o["m2"])
        return self._txt("cross", reason=reason, name=self.d.label(o["sku"]), qty=o["qty"], unit=self.unit_word(o["sku"]))

    def _cross_reply(self, text, I):
        o = self.cross_offer; bn = nlu.bare_number(text); items = self._parse(text)
        has_yes = any(w in nlu.STRONG_YES for w in nlu.norm(text).split()) or nlu.has_phrase(text, ["kar do", "kar dijiye", "add kar", "laga do"]) and not bn
        new_items = [i for i in items if i["resolved"] and i["cands"][0] != o["sku"] and i["qty"] is not None]
        if new_items: self.queue = new_items; self.state = "DISCOVERY"; return self._run_queue()
        if bn and not has_yes and not is_no(text) and self.last_sku in self.order: return self._qty_change(bn)
        if bn and is_no(text) and self.last_sku in self.order and not nlu.has_phrase(text, ["nahi chahiye", "no thanks"]): return self._qty_change(bn)
        if has_yes and not is_no(text):
            qty = o["qty"]
            if bn:
                qty = int(bn[0])
                if bn[1] in nlu.BOX_WORDS:
                    self.pending = {"type": "unit", "item": {"cands": [o["sku"]], "qty": bn[0], "box": True, "unit": bn[1], "resolved": True, "litres": False, "info": {}, "dozen": False, "order_verb": True}}
                    self.state = "CLARIFY"; return self._emit([self._txt("clar_unit", box=bn[1].rstrip("s"), unit=self.unit_word(o["sku"]))])
            chk = self.tool_check_inventory(o["sku"], qty)
            if not chk["ok"]: qty = min(qty, chk["available"])
            self.tool_set_line(o["sku"], qty, "cross_sell" if o["kind"] != "reminder" else "ai_recommendation"); self.cross_offer = o | {"accepted": True, "final_qty": qty}
            self.ctx_skus.add(o["sku"])
            return self._readback([self._txt("added", line=self.line_txt(o["sku"], qty))])
        if is_no(text) or I["not_interested"] or I["done_ordering"]:
            self.declined.add(o["sku"]); self.cross_offer = o | {"accepted": False}; return self._readback([])
        return self._unclear()

    # ---- read-back and explicit confirmation
    def _readback(self, pre):
        self.state = "AWAIT_CONFIRM"; pairs = [(s, l["qty"]) for s, l in self.order.items()]
        self._log("read_back_summary", {}, pairs)
        return self._emit(pre + [self._txt("readback", lines=self.lines_txt(pairs), total=self.tool_value())])

    def _confirm(self, text, I):
        items = [i for i in self._parse(text) if i["cands"] and (i["qty"] is not None or i["order_verb"])]; self._set_ctx(items)
        bn = nlu.bare_number(text)
        if I["remove"] and items and not is_yes(text):
            for i in items:
                for c in i["cands"]:
                    if c in self.order: del self.order[c]
            if not self.order: self.state = "DISCOVERY"; return self._emit([self._txt("nothing_to_order")])
            return self._readback([self._txt("removed", name=self.d.label(items[0]["cands"][0]))])
        if items:
            self.queue = items; self.state = "DISCOVERY"; self.failed = 0
            msg = self._run_queue_to_confirm(); return msg
        if bn and not is_yes(text) or (bn and I["change"]):
            if len(self.order) == 1 or self.last_sku in self.order: return self._qty_change(bn)
        if is_yes(text) and not is_no(text) and not I["change"]:
            self.confirm_utt = text; self.tool_finalize()
            if not self.final_order: return self._end("NOT_CONFIRMED", [self._txt("escalate_fail")])
            parts = [self._txt("done", n=len(self.final_order["lines"]), total=self.final_order["order_value_inr"], oid=self.final_order["order_id"])]
            if self.final_order["needs_human_review"]: parts.append(self._txt("review_note"))
            return self._end("CONFIRMED", parts)
        if I["not_interested"] and not items: self.order.clear(); return self._end("DECLINED", [self._txt("decline_close")])
        if is_no(text) or I["change"]:
            self.state = "DISCOVERY"; return self.say("ask_change")
        self.failed += 1
        if self.failed > config.MAX_FAILED_UNDERSTAND: self.tool_escalate("Could not obtain explicit confirmation", "understanding"); return self._end("ESCALATED", [self._txt("escalate_fail")])
        return self.say("confirm_retry")

    def _run_queue_to_confirm(self):
        """Corrections after a read-back: apply, then ALWAYS repeat the full summary before confirmation."""
        self.cross_offered = True
        r = self._run_queue()
        return r

    # ------------------------------------------------------------ result
    def live_stats(self):
        """(estimated call seconds, estimated cost in INR) so far - same formula as the call record, usable mid-call for the UI."""
        sec = (self.w_agent + self.w_ret) * config.SECONDS_PER_WORD + self.turns * config.TURN_LATENCY_SEC
        return sec, sec / 60 * sum(config.COST_PER_MIN.values())

    def record(self):
        sec, cost = self.live_stats()
        fo = self.final_order
        co = self.cross_offer
        return {"call_id": self.cid, "retailer_id": self.rid, "distributor_id": self.dist, "language_trace": [LANG_NAME[x] for x in self.lang_trace],
                "confirmation_status": self.status, "order": fo, "order_value_inr": fo["order_value_inr"] if fo else 0,
                "draft_lines_at_end": {s: l["qty"] for s, l in self.order.items()} if not fo else None,
                "cross_sell_offered": bool(co), "cross_sell_accepted": bool(co and co.get("accepted")),
                "cross_sell_sku": co["sku"] if co else None, "events": self.events,
                "call_duration_sec": round(sec), "est_cost_inr": round(cost, 2), "turns": self.turns,
                "tool_calls": len(self.tool_log),
                "llm_usage": {"calls": self.llm_calls, "normalised": self.llm_normalised, "phrased": self.llm_phrased, "phrase_rejected": self.llm_rejected}}

def ps_only(text):
    ps, q = nlu.extract_numbers(nlu.words_to_digits(text)); return bool(ps) and not q
