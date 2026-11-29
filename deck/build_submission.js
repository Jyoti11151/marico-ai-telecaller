// Builds the two decks the brief asks for: (1) Solution Presentation, max 5 slides; (2) Scalability Approach, 2-3 slides.
const pptxgen = require("pptxgenjs"); const fs = require("fs");
const SK = fs.readFileSync("/tmp/sk_path", "utf8").trim(); const { applyTheme } = require(SK + "/scripts/apply_theme.js");
const N = JSON.parse(fs.readFileSync("../outputs/_numbers.json", "utf8")), MC = JSON.parse(fs.readFileSync("../outputs/_mc.json", "utf8"));
const S = (k) => N["Scale_5L_per_day|" + k], F = (k) => N["Funnel_per_1000|" + k];
const fmt = (x, d = 0) => Number(x).toLocaleString("en-IN", { maximumFractionDigits: d, minimumFractionDigits: d });
const THEME = { name: "Coconut Grove", headFontFace: "Cambria", bodyFontFace: "Calibri", colors: { dk1: "0F2A24", lt1: "FFFFFF", dk2: "0B6E4F", lt2: "F2F5F3", accent1: "0B6E4F", accent2: "E8A33D", accent3: "5B6B66", accent4: "C2410C", accent5: "7FB8A4", accent6: "1F4E79", hlink: "0B6E4F", folHlink: "5B6B66" } };
const HEX = { dark: "0F2A24", green: "0B6E4F", amber: "E8A33D", mid: "5B6B66", sage: "7FB8A4", light: "F2F5F3", line: "D5DDD9" };
function make(title, build, file) {
  const pres = new pptxgen(); pres.layout = "LAYOUT_16x9"; pres.theme = { headFontFace: "Cambria", bodyFontFace: "Calibri" }; pres.title = title; pres.author = "Jyoti Ranjan Sethi";
  const C = pres.SchemeColor, R = pres.shapes.RECTANGLE;
  pres.defineSlideMaster({ title: "CONTENT", background: { color: "FFFFFF" }, slideNumber: { x: 9.1, y: 5.3, w: 0.4, h: 0.25, fontSize: 10, color: C.accent3, align: "right" },
    objects: [{ placeholder: { options: { name: "title", type: "title", x: 0.5, y: 0.3, w: 9.0, h: 0.7, fontFace: "Cambria", fontSize: 21, bold: true, color: C.text1, valign: "middle", align: "left", margin: 0 }, text: "" } },
      { text: { text: "J. R. Sethi | MA25M013 | IIT Madras", options: { x: 6.2, y: 5.3, w: 2.8, h: 0.25, fontSize: 10, color: C.accent3, align: "right", margin: 0 } } }] });
  const sl = (t, tag, src) => { const s = pres.addSlide({ masterName: "CONTENT" }); s.addText(t, { placeholder: "title" });
    s.addText(tag, { x: 0.5, y: 0.1, w: 6, h: 0.2, fontSize: 10, bold: true, color: C.accent1, isTextBox: true, margin: 0, fontFace: "Calibri" });
    if (src) s.addText("Source: " + src, { x: 0.5, y: 5.3, w: 5.6, h: 0.25, fontSize: 10, color: C.accent3, isTextBox: true, margin: 0, fontFace: "Calibri" }); return s; };
  const T = (s, txt, o) => s.addText(txt, Object.assign({ isTextBox: true, fontFace: "Calibri", color: C.text1, margin: 0, valign: "top" }, o));
  const box = (s, x, y, w, h, fill) => s.addShape(R, { x, y, w, h, fill: { color: fill }, line: { color: fill, width: 0 }, objectName: "box" });
  const arrow = (s, x, y) => s.addShape(pres.shapes.RIGHT_ARROW, { x, y, w: 0.16, h: 0.22, fill: { color: HEX.amber }, line: { color: HEX.amber, width: 0 } });
  const stat = (s, x, y, w, h, big, lab, fill, fg, fs) => { box(s, x, y, w, h, fill); T(s, big, { x: x + 0.1, y: y + 0.08, w: w - 0.2, h: h * 0.5, fontSize: fs || 22, bold: true, fontFace: "Cambria", color: fg, valign: "middle" }); T(s, lab, { x: x + 0.1, y: y + h * 0.58, w: w - 0.2, h: h * 0.38, fontSize: 10.5, color: fg }); };
  const bul = (a, o) => a.map((t, i) => ({ text: t, options: Object.assign({ bullet: true, breakLine: i < a.length - 1, paraSpaceAfter: 4 }, o || {}) }));
  const table = (s, rows, o, hs, bs) => s.addTable(rows.map((r, i) => r.map((c, j) => ({ text: c, options: { bold: i === 0 || j === 0, color: i === 0 ? "FFFFFF" : HEX.dark, fill: { color: i === 0 ? HEX.green : (i % 2 ? "FFFFFF" : HEX.light) }, fontSize: i === 0 ? hs : bs, fontFace: "Calibri", valign: "middle" } }))), Object.assign({ border: { type: "solid", pt: 0.5, color: HEX.line }, margin: [0.03, 0.07, 0.03, 0.07] }, o));
  build({ pres, C, sl, T, box, arrow, stat, bul, table });
  return pres.writeFile({ fileName: file }).then(() => applyTheme(file, THEME));
}
const CPO = [F("Human cost per order")[1], F("AI cost per order")[1]];

make("Solution Presentation - AI-Powered General Trade Telecalling", ({ C, sl, T, box, arrow, stat, bul, table }) => {
  // 1 -------- solution overview
  let s = sl("An AI sales representative that captures confirmed orders by voice, with guardrails in code", "SOLUTION OVERVIEW", "prototype test harness; business case workbook (assumptions)");
  const flow = ["Dial in preferred window", "Verify retailer, disclose recording", "Personalised basket from history", "Capture qty, unit, pack", "Check distributor stock", "One cross-sell", "Read back order", "Explicit confirmation", "Structured order to DMS"];
  flow.forEach((t, i) => { const x = 0.5 + i * 1.0; box(s, x, 1.15, 0.92, 1.05, i === 7 ? C.accent2 : (i % 2 ? C.accent1 : C.text1)); T(s, t, { x: x + 0.06, y: 1.2, w: 0.8, h: 0.95, fontSize: 10, color: i === 7 ? C.text1 : C.background1, bold: i === 7 }); if (i < 8) arrow(s, x + 0.92, 1.58); });
  stat(s, 0.5, 2.4, 2.1, 1.0, "59 of 59", "tests passed (37 conversation, 22 platform)", C.accent1, C.background1);
  stat(s, 2.75, 2.4, 2.1, 1.0, "10", "languages; switches mid-call (Hindi to English)", C.text1, C.background1);
  stat(s, 5.0, 2.4, 2.1, 1.0, "0", "stock or price violations across 97 agent-led baskets", C.accent2, C.text1);
  stat(s, 7.25, 2.4, 2.25, 1.0, "Rs " + fmt(CPO[1]) + " vs Rs " + fmt(CPO[0]), "variable cost per order, AI vs human (assumption)", C.background2, C.text1, 19);
  T(s, "What the agent does (brief, section 3)", { x: 0.5, y: 3.6, w: 4.4, h: 0.28, fontSize: 13, bold: true, color: C.accent1 });
  T(s, bul(["Outbound call; retailer identified from data; preferred language", "Recommends from purchase history; checks stock before suggesting", "Understands colloquial quantities, units and pack sizes", "Handles objections, callbacks, complaints, escalation"]), { x: 0.5, y: 3.88, w: 4.4, h: 1.35, fontSize: 10.5 });
  T(s, "How it is different from an IVR", { x: 5.1, y: 3.6, w: 4.4, h: 0.28, fontSize: 13, bold: true, color: C.accent1 });
  T(s, bul(["Free conversation, not menus: switches Hindi to English mid-call", "Personalised: last, previous and average quantity drive the basket", "Deterministic tool layer: stock, MOQ, price and confirmation cannot be hallucinated", "Order only after explicit read-back and yes"]), { x: 5.1, y: 3.88, w: 4.4, h: 1.35, fontSize: 10.5 });
  s.addNotes("Overview of the working prototype. All data is synthetic. The four most important controls (stock, MOQ, billing price, explicit confirmation) are enforced in code, not left to the language model.");

  // 2 -------- architecture
  s = sl("Solution architecture: voice services outside, a deterministic tool layer inside", "SOLUTION ARCHITECTURE", "server.py, marico_agent/; docs/ARCHITECTURE.md");
  const band = (y, h, label, fill) => { box(s, 0.5, y, 0.95, h, fill); T(s, label, { x: 0.55, y, w: 0.85, h, fontSize: 10.5, bold: true, color: C.background1, valign: "middle", align: "center" }); };
  band(1.15, 1.0, "VOICE CHANNEL", C.accent3);
  const ch = [["Retailer phone", "PSTN / mobile"], ["Telephony", "CPaaS, SIP, DND scrub, recording consent"], ["Streaming STT", "Indic ASR, shop noise"], ["Conversation brain", "LLM understanding + rule state machine"], ["Streaming TTS", "one voice per language"]];
  ch.forEach((c, i) => { const x = 1.55 + i * 1.6; box(s, x, 1.15, 1.42, 1.0, i === 3 ? C.accent1 : C.text1); T(s, c[0], { x: x + 0.08, y: 1.2, w: 1.26, h: 0.3, fontSize: 11.5, bold: true, color: C.background1 }); T(s, c[1], { x: x + 0.08, y: 1.52, w: 1.26, h: 0.6, fontSize: 10, color: C.background1 }); if (i < 4) arrow(s, x + 1.43, 1.55); });
  band(2.35, 1.1, "TOOL LAYER (rules enforce)", C.accent2);
  const tl = ["Inventory check", "Recommender (due ratio, qty, cross-sell)", "Line validation (MOQ, stock, unit)", "Order value at billing price", "Finalise only after explicit yes", "Callback, escalation, do-not-call"];
  tl.forEach((t, i) => { const x = 1.55 + i * 1.34; box(s, x, 2.35, 1.26, 1.1, C.background2); T(s, t, { x: x + 0.07, y: 2.42, w: 1.12, h: 0.98, fontSize: 10.5, bold: true }); });
  band(3.65, 1.1, "DATA AND INTEGRATION", C.accent1);
  const di = [["Master data", "Retailer, product, history, preferences (workbook now; DB in production)"], ["Live stock", "Distributor inventory snapshot, TTL-cached"], ["SQLite / Postgres", "calls, orders, lines, callbacks, escalations, outbox"], ["Order API to DMS", "idempotent push, retry queue"], ["Dashboard", "live KPIs, call list, commercial model"]];
  di.forEach((c, i) => { const x = 1.55 + i * 1.6; box(s, x, 3.65, 1.42, 1.1, C.background2); T(s, c[0], { x: x + 0.08, y: 3.7, w: 1.26, h: 0.28, fontSize: 11, bold: true, color: C.accent1 }); T(s, c[1], { x: x + 0.08, y: 3.98, w: 1.26, h: 0.75, fontSize: 10 }); });
  T(s, [{ text: "Latency target under 1.2 s per turn. ", options: { bold: true, color: C.accent1 } }, { text: "The LLM never sees stock or prices, never calls tools directly and is bypassed at confirmation. Built and tested: tool layer, conversation logic, recommender, store, APIs, dashboard. Adapter only: telephony and live LLM." }], { x: 0.5, y: 4.85, w: 9.0, h: 0.42, fontSize: 10.5 });
  s.addNotes("Production flow: carrier to streaming STT to the conversation brain to streaming TTS. In the prototype the browser Web Speech API replaces carrier-side speech and a rule parser handles understanding unless the optional LLM is enabled.");

  // 3 -------- tech stack
  s = sl("Technology stack: what is built in the prototype and what is chosen for production", "TECHNOLOGY STACK", "marico_agent/; docs/ARCHITECTURE.md (production choices are proposals)");
  table(s, [["Layer", "Prototype (built)", "Production choice", "Reason"],
    ["Voice interface", "Browser voice page; Twilio-style webhook", "Indian CPaaS (Exotel, Plivo, Knowlarity), SIP, multi-carrier", "Local numbers, DND scrub, failover"],
    ["Speech-to-text", "Browser Web Speech API", "Streaming Indic ASR with dialect tuning", "Hinglish and shop noise"],
    ["Text-to-speech", "Browser speech synthesis", "Streaming neural TTS, one voice per language", "Natural, low latency"],
    ["Language model", "Optional Claude layer (rescues unreadable speech); off by default", "LLM for understanding and phrasing; small model on standard path", "Flexible language, cost routing"],
    ["Conversation logic", "Python state machine, 6 states, i18n templates", "Same engine, LLM-phrased replies", "Auditable, testable"],
    ["Recommendation engine", "Due ratio, weighted quantity, one cross-sell, call priority", "Same, retrained on live purchase data", "Explainable, cap at 2x history"],
    ["Data", "Excel input; CSV and SQLite outputs", "Postgres plus cache, DMS stock API", "Scale, concurrency"],
    ["Integration and monitoring", "REST order API, mock DMS, HTML dashboard", "DMS/SFA connectors, observability, QA sampling", "Order accuracy and audit"]],
    { x: 0.5, y: 1.15, w: 9.0, colW: [1.55, 2.75, 2.95, 1.75], rowH: [0.34, 0.5, 0.42, 0.42, 0.55, 0.45, 0.5, 0.42, 0.5] }, 11, 10);
  s.addNotes("The prototype deliberately runs offline so every behaviour is testable. Production swaps the voice and language layers; the tool layer and tests stay.");

  // 4 -------- integrations
  s = sl("Key integrations: order capture, distributor system, telephony and stock feeds", "KEY INTEGRATIONS", "server.py, ordersvc.py, integrations.py, telephony.py; tests/test_platform.py");
  table(s, [["Integration", "Mechanism", "Status"],
    ["Distributor order system (DMS)", "Confirmed order posted as JSON with Idempotency-Key; failed posts kept in an outbox and retried", "Built; DMS is a mock, DMS_URL switches to a real one"],
    ["Order-capture API", "POST /api/orders validates stock, MOQ, billing price, do-not-call; GET /api/orders", "Built, 22 tests"],
    ["Telephony / voice platform", "POST /telephony/voice (TwiML Gather and Say), same agent brain", "Adapter built, simulated calls"],
    ["Live stock and prices", "Distributor inventory snapshot, re-checked at finalisation", "Snapshot now; API in production"],
    ["Sales force / CRM", "Callbacks, escalations, complaints and market insights as tasks", "Stored; connector next"]],
    { x: 0.5, y: 1.15, w: 5.5, colW: [1.5, 2.6, 1.4], rowH: [0.32, 0.7, 0.55, 0.55, 0.5, 0.5], margin: [0.03, 0.06, 0.03, 0.06] }, 10.5, 9.5);
  box(s, 6.2, 1.15, 3.3, 3.7, C.text1);
  T(s, "Order record (to DMS)", { x: 6.32, y: 1.2, w: 3.1, h: 0.25, fontSize: 11, bold: true, color: C.accent5 });
  T(s, '{\n "order_id": "ORD-...-R005-001",\n "retailer_id": "R005",\n "distributor_id": "D001",\n "lines": [\n  {"sku_id": "P001", "qty_units": 15,\n   "unit_billing_price_inr": 176,\n   "line_value_inr": 2640,\n   "stock_checked": true},\n  {"sku_id": "P006", "qty_units": 10,\n   "origin": "cross_sell"}\n ],\n "order_value_inr": 5160,\n "confirmation_status": "CONFIRMED",\n "explicit_confirmation_utterance":\n  "Haan, confirm kar dijiye",\n "needs_human_review": false\n}', { x: 6.32, y: 1.48, w: 3.1, h: 3.35, fontSize: 9.5, fontFace: "Courier New", color: "CFE3DA" });
  box(s, 0.5, 4.5, 5.5, 0.7, C.accent2); T(s, "Reliability and compliance: idempotent posting, retry outbox, stock re-checked at finalisation, human review above a value threshold, recording consent, DND scrub, audit log.", { x: 0.6, y: 4.52, w: 5.3, h: 0.66, fontSize: 11, bold: true, valign: "middle" });
  s.addNotes("The record carries retailer ID, distributor ID, SKU, quantity, order value and confirmation status, as required in Part D of the brief, plus the confirmation utterance for audit.");

  // 5 -------- logic, safeguards, impact
  s = sl("Business logic, safeguards and impact: five decisions, explicit rules, measurable outcomes", "BUSINESS LOGIC AND IMPACT", "recommend.py; business case workbook (base case; assumptions)");
  const bl = [["When to call", "Not do-not-call, basket due, inside preferred window; ranked by order value x propensity"], ["What to recommend", "Due ratio at least 0.6, in stock, brand preference; top three lines"], ["How much", "0.5 last + 0.2 previous + 0.3 average, scaled by due ratio, capped by stock and 2x history"], ["When to cross-sell", "After the core order; one offer; not if rushed, complained or declined"], ["When to escalate", "Human asked, complaint, discount request, two failed understandings, abuse"]];
  bl.forEach((b, i) => { const y = 1.15 + i * 0.74; box(s, 0.5, y, 1.55, 0.66, C.accent1); T(s, b[0], { x: 0.58, y, w: 1.4, h: 0.66, fontSize: 11.5, bold: true, color: C.background1, valign: "middle" }); box(s, 2.05, y, 3.65, 0.66, C.background2); T(s, b[1], { x: 2.13, y, w: 3.5, h: 0.66, fontSize: 10.5, valign: "middle" }); });
  stat(s, 5.95, 1.15, 1.75, 1.0, fmt(F("Orders captured#2")[1]) + " vs " + fmt(F("Orders captured")[1]), "orders per 1,000 outlets, AI vs human", C.accent1, C.background1, 18);
  stat(s, 7.75, 1.15, 1.75, 1.0, "Rs " + fmt(CPO[1]) + " vs Rs " + fmt(CPO[0]), "variable cost per order", C.text1, C.background1, 15);
  stat(s, 5.95, 2.3, 1.75, 1.0, fmt(S("Net annual benefit after run cost (INR cr)")[1]) + " cr", "net annual benefit, base case (Rs)", C.accent2, C.text1, 20);
  stat(s, 7.75, 2.3, 1.75, 1.0, fmt(S("Break-even incrementality (share of AI order value that must be new)")[1] * 100, 1) + "%", "break-even incrementality", C.background2, C.text1, 20);
  T(s, bul(["Engagement: more retailers reached in their preferred window", "Productivity: 3,380 concurrent lines instead of headcount", "AOV: +11% from history headroom and cross-sell", "Assortment: 18 new-SKU trials offered across 97 retailers", "Median net benefit Rs " + fmt(MC.p50) + " cr over 20,000 simulations"]), { x: 5.95, y: 3.45, w: 3.55, h: 1.8, fontSize: 10.5 });
  T(s, "All commercial inputs are assumptions until an A/B pilot measures them.", { x: 0.5, y: 4.9, w: 5.2, h: 0.3, fontSize: 10.5, bold: true, color: C.accent4 });
  s.addNotes("Business logic detail is in docs/BUSINESS_LOGIC.md; the full commercial model is the Excel workbook and the supporting deck.");
}, "../submission/01_Solution_Presentation.pptx").then(() => make("Scalability Approach - pilot to 5 lakh retailers", ({ C, sl, T, box, arrow, stat, bul, table }) => {
  // A1 -------- capacity and platform scaling
  let s = sl("Scaling to 5 lakh outlets a day needs about " + fmt(S("Peak concurrent call lines required")[1]) + " concurrent lines and a stateless, queue-driven platform", "SCALABILITY 1 OF 3 | CAPACITY AND PLATFORM", "business case workbook, Scale_5L_per_day (assumptions); Preferred_Calling_Window data");
  stat(s, 0.5, 1.15, 1.7, 1.0, "5,00,000", "outlets called on the peak day", C.accent1, C.background1, 20);
  stat(s, 2.3, 1.15, 1.7, 1.0, fmt(S("Dial attempts")[1] / 1e5, 1) + " lakh", "dial attempts (1.6 per outlet)", C.text1, C.background1, 20);
  stat(s, 4.1, 1.15, 1.7, 1.0, fmt(S("Peak concurrent call lines required")[1]), "peak concurrent lines", C.accent2, C.text1, 20);
  stat(s, 5.9, 1.15, 1.7, 1.0, fmt(S("Human escalation agents on shift that day")[1]), "human agents for escalations", C.background2, C.text1, 20);
  stat(s, 7.7, 1.15, 1.8, 1.0, "Rs " + fmt(S("Variable cost of the peak day (INR lakh)")[1], 1) + " lakh", "variable cost of the peak day", C.background2, C.text1, 18);
  T(s, "How the platform scales", { x: 0.5, y: 2.35, w: 4.4, h: 0.28, fontSize: 13, bold: true, color: C.accent1 });
  T(s, bul(["Stateless call workers behind a queue; one session object per call, autoscaled on concurrent lines", "Call list pre-computed overnight and sharded by distributor and time window", "Multi-carrier, multi-vendor failover; rate limits per provider", "Small model on the standard path, larger model only on unclear turns", "Catalogue, prices and stock cached with time-to-live; stock re-checked at finalisation", "Idempotent order posting, retry outbox, 99.5% availability target"]), { x: 0.5, y: 2.65, w: 4.5, h: 2.6, fontSize: 11 });
  T(s, "Flattening the peak", { x: 5.2, y: 2.35, w: 4.3, h: 0.28, fontSize: 13, bold: true, color: C.accent1 });
  const win = [["10:00-12:00", 12], ["12:00-14:00", 29], ["15:00-17:00", 19], ["17:00-19:00", 40]];
  win.forEach((w, i) => { const y = 2.7 + i * 0.42; T(s, w[0], { x: 5.2, y, w: 1.1, h: 0.32, fontSize: 11, valign: "middle", color: C.accent3 }); box(s, 6.35, y + 0.04, w[1] / 40 * 2.5, 0.24, i === 3 ? C.accent2 : C.accent1); T(s, w[1] + "%", { x: 6.35 + w[1] / 40 * 2.5 + 0.08, y, w: 0.6, h: 0.32, fontSize: 11, bold: true, valign: "middle" }); });
  box(s, 5.2, 4.45, 4.3, 0.75, C.background2); T(s, "5 lakh in one day is treated as peak capacity (about " + fmt(S("Peak-day (5 lakh) as a multiple of average day")[1]) + "x an average day for a 6 lakh universe). Pre-booked callbacks and wider windows reduce the peak.", { x: 5.3, y: 4.47, w: 4.1, h: 0.7, fontSize: 10.5, valign: "middle" });
  s.addNotes("Lines = connected minutes in the peak window divided by window minutes. Window shares come from the Retailer_Preferences sheet. Cost per minute is an assumption stack of Rs 2.70.");

  // A2 -------- geographies and languages
  s = sl("Geographies and languages: roll out by language cluster, gated by recognition accuracy", "SCALABILITY 2 OF 3 | GEOGRAPHIES AND LANGUAGES", "Retailer_Master (15 states, 10 languages, 10 distributors); roll-out order is a proposal");
  const lg = [["Hindi", 30], ["Tamil", 15], ["Gujarati", 10], ["Marathi", 10], ["Telugu", 10], ["Kannada", 5], ["Malayalam", 5], ["Bengali", 5], ["Odia", 5], ["Assamese", 5]];
  T(s, "Retailers by preferred language (sample of 100)", { x: 0.5, y: 1.15, w: 3.6, h: 0.28, fontSize: 12.5, bold: true, color: C.accent1 });
  lg.forEach((l, i) => { const y = 1.5 + i * 0.33; T(s, l[0], { x: 0.5, y, w: 0.95, h: 0.28, fontSize: 10.5, color: C.accent3, valign: "middle" }); box(s, 1.5, y + 0.04, l[1] / 30 * 1.9, 0.2, i < 5 ? C.accent1 : C.accent5); T(s, String(l[1]), { x: 1.5 + l[1] / 30 * 1.9 + 0.06, y, w: 0.4, h: 0.28, fontSize: 10.5, bold: true, valign: "middle" }); });
  table(s, [["Wave", "Languages and states", "Gate to proceed"],
    ["1. Pilot", "Hindi plus Hinglish (Delhi, UP, Rajasthan, MP); Marathi and Gujarati next door", "Order accuracy 99% or more"],
    ["2. South", "Tamil, Telugu, Kannada, Malayalam (TN, Telangana, AP, Karnataka, Kerala)", "ASR error rate under target per language"],
    ["3. East, North-east, long tail", "Bengali, Odia, Assamese (West Bengal, Odisha, Assam), then more dialects", "Opt-out under 2%, human fallback under 15%"]],
    { x: 4.3, y: 1.15, w: 5.2, colW: [1.0, 2.55, 1.65], rowH: [0.3, 0.62, 0.62, 0.62], margin: [0.03, 0.06, 0.03, 0.06] }, 10.5, 10);
  T(s, bul(["Language is read from Retailer_Master and can switch mid-call; templates and speech voices are per language", "Per-language ASR tuning on real shop audio; dialect-specific test scenarios", "Distributor and state sharding: stock, prices and call windows are local; compliance (DND, consent) per region", "Human escalation staffed by language so a handover keeps the retailer's language"]), { x: 4.3, y: 3.75, w: 5.2, h: 1.45, fontSize: 10.5 });
  s.addNotes("The sample has 15 states, 10 languages and 10 distributors. Hindi covers 30% of retailers, so a Hindi-first wave covers the largest group; the southern cluster covers 35% (Tamil, Telugu, Kannada, Malayalam).");

  // A3 -------- phased path
  s = sl("From pilot to 5 lakh: four phases, each closed by a measured gate rather than a date", "SCALABILITY 3 OF 3 | PHASED PATH", "business case workbook, KPIs_Pilot and Assumptions; tools/monte_carlo.py (power analysis)");
  const ph = [["Phase 1: Shadow", "500 outlets, 3 states", "Agent drafts, human listens", "Order accuracy 99% or more", C.accent1, C.background1], ["Phase 2: A/B pilot", "10,000 outlets", "AI, human and control cohorts on live DMS", "Incrementality above break-even (" + fmt(S("Break-even incrementality (share of AI order value that must be new)")[1] * 100, 1) + "%)", C.text1, C.background1], ["Phase 3: Regional ramp", "50,000 to 2,00,000 outlets", "All language waves, scheme engine, WhatsApp follow-up", "Cost per order and opt-out within targets", C.accent2, C.text1], ["Phase 4: National", "Up to 5 lakh a day at peak", "Multi-carrier, autoscaling, 24x7 operations", "Net benefit tracked against the model", C.background2, C.text1]];
  ph.forEach((p, i) => { const x = 0.5 + i * 2.28; box(s, x, 1.15, 2.1, 2.3, p[4]); T(s, p[0], { x: x + 0.1, y: 1.2, w: 1.9, h: 0.3, fontSize: 12.5, bold: true, color: p[5] }); T(s, p[1], { x: x + 0.1, y: 1.55, w: 1.9, h: 0.4, fontSize: 11, bold: true, color: p[5] }); T(s, p[2], { x: x + 0.1, y: 1.98, w: 1.9, h: 0.7, fontSize: 10.5, color: p[5] }); T(s, "Gate: " + p[3], { x: x + 0.1, y: 2.7, w: 1.9, h: 0.7, fontSize: 10.5, bold: true, color: p[5] }); if (i < 3) arrow(s, x + 2.11, 2.2); });
  T(s, "Pilot design", { x: 0.5, y: 3.6, w: 4.4, h: 0.28, fontSize: 13, bold: true, color: C.accent1 });
  T(s, bul(["" + fmt(MC.pilot.outlets_per_arm) + " outlets per arm detect a 3-point lift in order rate (alpha 0.05, power 0.8)", "Hybrid model: sales representatives move to high-value outlets", "Opt-out below 2%; human fallback under 15% of calls"]), { x: 0.5, y: 3.9, w: 4.4, h: 1.3, fontSize: 10.5 });
  T(s, "Cost and risk across scale", { x: 5.1, y: 3.6, w: 4.4, h: 0.28, fontSize: 13, bold: true, color: C.accent1 });
  T(s, bul(["One-time build assumed Rs 1.2 crore; fixed run cost about Rs 6 crore a year", "Net benefit Rs " + fmt(MC.p10) + " crore (P10) to Rs " + fmt(MC.p90) + " crore (P90); largest uncertainty is incrementality", "Compliance: TRAI and DND scrubbing, consent line, DPDP-compliant data handling"]), { x: 5.1, y: 3.9, w: 4.4, h: 1.3, fontSize: 10.5 });
  s.addNotes("Each phase closes on a measured gate. Budgets and ranges are assumptions, not estimates from real operations.");
}, "../submission/02_Scalability_Approach.pptx")).then(() => console.log("both decks written"));
