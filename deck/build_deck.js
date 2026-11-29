const pptxgen = require("pptxgenjs");
const fs = require("fs");
const SK = fs.readFileSync("/tmp/sk_path", "utf8").trim();
const { applyTheme } = require(SK + "/scripts/apply_theme.js");
const N = JSON.parse(fs.readFileSync("../outputs/_numbers.json", "utf8"));
const MC = JSON.parse(fs.readFileSync("../outputs/_mc.json", "utf8"));
const g = (sheet, key) => N[sheet + "|" + key];
const F = (k) => g("Funnel_per_1000", k), S = (k) => g("Scale_5L_per_day", k), AS = (k) => N["A|" + k];
const fmt = (x, d = 0) => Number(x).toLocaleString("en-IN", { maximumFractionDigits: d, minimumFractionDigits: d });

const THEME = { name: "Coconut Grove", headFontFace: "Cambria", bodyFontFace: "Calibri",
  colors: { dk1: "0F2A24", lt1: "FFFFFF", dk2: "0B6E4F", lt2: "F2F5F3", accent1: "0B6E4F", accent2: "E8A33D", accent3: "5B6B66", accent4: "C2410C", accent5: "7FB8A4", accent6: "1F4E79", hlink: "0B6E4F", folHlink: "5B6B66" } };
const HEX = { dark: "0F2A24", green: "0B6E4F", amber: "E8A33D", mid: "5B6B66", red: "C2410C", sage: "7FB8A4", light: "F2F5F3", line: "D5DDD9" };

const pres = new pptxgen(); pres.layout = "LAYOUT_16x9"; pres.theme = { headFontFace: "Cambria", bodyFontFace: "Calibri" };
pres.title = "AI-Powered Telecalling for Marico General Trade"; pres.author = "Jyoti Ranjan Sethi"; pres.company = "IIT Madras";
const C = pres.SchemeColor, R = pres.shapes.RECTANGLE;

pres.defineSlideMaster({ title: "TITLE_DARK", background: { color: HEX.dark },
  objects: [{ placeholder: { options: { name: "title", type: "title", x: 0.6, y: 1.0, w: 5.4, h: 1.7, fontFace: "Cambria", fontSize: 34, bold: true, color: C.background1, valign: "top", align: "left", margin: 0 }, text: "" } },
            { placeholder: { options: { name: "body", type: "body", x: 0.6, y: 2.85, w: 5.2, h: 0.9, fontSize: 16, color: "CFE3DA", valign: "top", margin: 0 }, text: "" } }] });
pres.defineSlideMaster({ title: "CONTENT", background: { color: "FFFFFF" },
  slideNumber: { x: 9.1, y: 5.25, w: 0.4, h: 0.25, fontSize: 10, color: C.accent3, align: "right" },
  objects: [{ placeholder: { options: { name: "title", type: "title", x: 0.5, y: 0.38, w: 9.0, h: 0.75, fontFace: "Cambria", fontSize: 22, bold: true, color: C.text1, valign: "middle", align: "left", margin: 0 }, text: "" } },
            { text: { text: "J. R. Sethi | MA25M013 | IIT Madras", options: { x: 6.4, y: 5.25, w: 2.6, h: 0.25, fontSize: 10, color: C.accent3, align: "right", margin: 0 } } }] });
pres.defineSlideMaster({ title: "CLOSE_DARK", background: { color: HEX.dark },
  objects: [{ placeholder: { options: { name: "title", type: "title", x: 0.6, y: 0.4, w: 8.8, h: 0.9, fontFace: "Cambria", fontSize: 28, bold: true, color: C.background1, valign: "middle", align: "left", margin: 0 }, text: "" } }] });

let sec = null;
const SECS = { 1: "1 | CONTEXT AND APPROACH", 2: "2 | SOLUTION", 3: "3 | VALIDATION", 4: "4 | COMMERCIAL CASE", 5: "5 | SCALE AND RISK", 6: "6 | TECHNOLOGY AND IMPLEMENTATION", 7: "7 | RECOMMENDATIONS", 8: "APPENDIX" };
const slide = (master, n, title, source) => { const label = n ? SECS[n] : "Overview"; if (label !== sec) { pres.addSection({ title: label }); sec = label; }
  const s = pres.addSlide({ masterName: master, sectionTitle: label });
  if (master === "CONTENT") { s.addText(title, { placeholder: "title" }); s.addText(SECS[n], { x: 0.5, y: 0.14, w: 6, h: 0.22, fontSize: 10, bold: true, color: C.accent1, isTextBox: true, margin: 0, fontFace: "Calibri" });
    if (source) s.addText("Source: " + source, { x: 0.5, y: 5.25, w: 5.8, h: 0.25, fontSize: 10, color: C.accent3, isTextBox: true, margin: 0, fontFace: "Calibri" }); }
  return s; };
const T = (s, txt, o) => s.addText(txt, Object.assign({ isTextBox: true, fontFace: "Calibri", color: C.text1, margin: 0, valign: "top" }, o));
const box = (s, x, y, w, h, fill, name) => s.addShape(R, { x, y, w, h, fill: { color: fill }, line: { color: fill, width: 0 }, objectName: name || "box" });
const stat = (s, x, y, w, h, big, label, fill, fg, fs) => { box(s, x, y, w, h, fill, "stat card"); T(s, big, { x: x + 0.15, y: y + 0.12, w: w - 0.3, h: h * 0.5, fontSize: fs || 26, bold: true, fontFace: "Cambria", color: fg, valign: "middle" }); T(s, label, { x: x + 0.15, y: y + h * 0.58, w: w - 0.3, h: h * 0.38, fontSize: 12, color: fg }); };
const card = (s, x, y, w, h, head, body) => { box(s, x, y, w, h, C.background2, "card"); T(s, head, { x: x + 0.15, y: y + 0.1, w: w - 0.3, h: 0.35, fontSize: 15, bold: true, color: C.accent1 }); T(s, body, { x: x + 0.15, y: y + 0.5, w: w - 0.3, h: h - 0.6, fontSize: 14 }); };
const bullets = (arr, o) => arr.map((t, i) => ({ text: t, options: Object.assign({ bullet: true, breakLine: i < arr.length - 1, paraSpaceAfter: 6 }, o || {}) }));
const table = (s, rows, o, hdrSize, bodySize, hi) => s.addTable(rows.map((r, i) => r.map((c, j) => ({ text: c, options: { bold: i === 0 || j === 0, color: i === 0 ? "FFFFFF" : HEX.dark, fill: { color: i === 0 ? HEX.green : (hi && j === hi ? "E3F0EA" : (i % 2 ? "FFFFFF" : HEX.light)) }, fontSize: i === 0 ? (hdrSize || 14) : (bodySize || 12), fontFace: "Calibri", valign: "middle" } }))), Object.assign({ border: { type: "solid", pt: 0.5, color: HEX.line }, margin: [0.04, 0.1, 0.04, 0.1] }, o));
const chartBase = { catAxisLabelFontFace: "+mn-lt", valAxisLabelFontFace: "+mn-lt", dataLabelFontFace: "+mn-lt", legendFontFace: "+mn-lt", titleFontFace: "+mn-lt",
  catAxisLabelColor: HEX.mid, valAxisLabelColor: HEX.mid, catAxisLabelFontSize: 12, valAxisLabelFontSize: 11, dataLabelFontSize: 11, dataLabelColor: HEX.dark, legendFontSize: 12, legendColor: HEX.dark,
  valGridLine: { color: HEX.line, size: 0.5 }, catGridLine: { style: "none" } };
const hCPO = F("Human cost per order"), aCPO = F("AI cost per order");

// 1 ---------------------------------------------------------------- title
let s = slide("TITLE_DARK", 0);
s.addText("AI-Powered Telecalling for Marico General Trade", { placeholder: "title" });
s.addText("Working prototype, business case and scale roadmap", { placeholder: "body" });
[["Prototype", "Voice agent, APIs and dashboard; 59 tests passed"], ["Business case", "Three scenarios, break-even and risk analysis"], ["Roadmap", "From pilot to 5 lakh outlets a day"]].forEach((r, i) => { const y = 1.0 + i * 1.15; box(s, 6.4, y, 3.1, 1.0, i === 0 ? C.accent1 : (i === 1 ? C.accent2 : C.background2)); T(s, r[0], { x: 6.55, y: y + 0.1, w: 2.8, h: 0.35, fontSize: 17, bold: true, fontFace: "Cambria", color: i === 0 ? C.background1 : C.text1 }); T(s, r[1], { x: 6.55, y: y + 0.52, w: 2.8, h: 0.42, fontSize: 12, color: i === 0 ? C.background1 : C.text1 }); });
T(s, "Marico x IIT Madras Candidate Challenge", { x: 0.6, y: 3.95, w: 5.4, h: 0.3, fontSize: 14, bold: true, color: "FFFFFF" });
T(s, "Jyoti Ranjan Sethi | MA25M013\nM.Tech (Industrial Mathematics and Scientific Computing), IIT Madras\nNovember 2026", { x: 0.6, y: 4.3, w: 5.6, h: 0.8, fontSize: 12, color: "CFE3DA" });
s.addNotes("Open with the three deliverables: a tested prototype, a quantified business case and a roadmap. All data is synthetic and no real calls were placed.");

// 2 ---------------------------------------------------------------- agenda
s = slide("CONTENT", 0, "Agenda");
const ag = [["1", "Context and approach", "4-5"], ["2", "Solution", "6-9"], ["3", "Validation", "10"], ["4", "Commercial case", "11-13"], ["5", "Scale and risk", "14-16"], ["6", "Technology and implementation", "17-20"], ["7", "Recommendations", "21"], ["A", "Appendix", "22-23"]];
ag.forEach((a, i) => { const col = i % 2, row = Math.floor(i / 2), x = 0.5 + col * 4.6, y = 1.35 + row * 0.95; box(s, x, y, 0.65, 0.75, i === 7 ? C.accent3 : C.accent1); T(s, a[0], { x, y, w: 0.65, h: 0.75, fontSize: 24, bold: true, fontFace: "Cambria", color: C.background1, align: "center", valign: "middle" });
  box(s, x + 0.65, y, 3.8, 0.75, C.background2); T(s, a[1], { x: x + 0.8, y: y + 0.05, w: 3.1, h: 0.65, fontSize: 14, bold: true, valign: "middle" }); T(s, "Slides " + a[2], { x: x + 0.8, y: y + 0.5, w: 3.5, h: 0.22, fontSize: 10, color: C.accent3 }); });
s.addNotes("Seven sections. The commercial case and the risk analysis carry the most weight in this submission.");

// 3 ---------------------------------------------------------------- executive summary
s = slide("CONTENT", 0, "Executive summary: a tested agent with a quantified, conditional business case", "business case workbook (base case); Monte Carlo analysis; test harness");
stat(s, 0.5, 1.25, 2.1, 1.15, N.tests.pass + " of " + N.tests.total, "test scenarios passed", C.accent1, C.background1);
stat(s, 2.75, 1.25, 2.1, 1.15, "Rs " + fmt(aCPO[1]) + " vs Rs " + fmt(hCPO[1]), "variable cost per order, AI vs human", C.text1, C.background1, 17);
stat(s, 5.0, 1.25, 2.1, 1.15, fmt(S("Break-even incrementality (share of AI order value that must be new)")[1] * 100, 1) + "%", "break-even incrementality", C.accent2, C.text1);
stat(s, 7.25, 1.25, 2.25, 1.15, "Rs " + fmt(S("Net annual benefit after run cost (INR cr)")[1]) + " crore", "base-case net annual benefit", C.background2, C.text1, 22);
const ex = [["Solution", "An outbound voice agent that verifies the retailer, personalises from purchase history, validates stock, reads the order back and records it only after explicit confirmation. Business rules are enforced in code."],
  ["Commercial case", "Value arises from reaching retailers that human telecalling cannot economically serve, within their preferred calling window, at about one quarter of the variable cost per order."],
  ["Conditions", "Connect rate, conversion and incrementality are assumptions until an A/B pilot measures them. The model reports the break-even and a 20,000-scenario risk analysis."]];
ex.forEach((e, i) => { const y = 2.6 + i * 0.84; box(s, 0.5, y, 1.7, 0.74, C.accent1); T(s, e[0], { x: 0.6, y, w: 1.5, h: 0.74, fontSize: 14, bold: true, color: C.background1, valign: "middle" }); box(s, 2.2, y, 7.3, 0.74, C.background2); T(s, e[1], { x: 2.35, y, w: 7.05, h: 0.74, fontSize: 12.5, valign: "middle" }); });
s.addNotes("Three statements: what was built, why it is worth building, and under which conditions the case holds.");

// 4 ---------------------------------------------------------------- context
s = slide("CONTENT", 1, "Business context: five constraints limit General Trade telecalling today", "challenge brief, Part A; synthetic dataset (Retailer_Preferences)");
const rows = [["Humans reach a limited number of retailers a day", "Concurrent AI calls; variable cost per order Rs " + fmt(aCPO[1]) + " versus Rs " + fmt(hCPO[1])],
  ["Retailers are unavailable when called", "Calls placed in the stated window (40% prefer 17:00-19:00), with two retries"],
  ["Conversations are transactional", "History-based basket with " + (AS("headroom")[1]).toFixed(1) + "x headroom against the typical order"],
  ["Language and regional differences", "Ten languages in the data; language switching within a call"],
  ["Cross-sell and assortment opportunities are missed", "One relevant offer on 72% of callable retailers"]];
T(s, "Current constraint", { x: 0.5, y: 1.2, w: 4.2, h: 0.3, fontSize: 14, bold: true, color: C.accent3 }); T(s, "Design response", { x: 5.0, y: 1.2, w: 4.5, h: 0.3, fontSize: 14, bold: true, color: C.accent1 });
rows.forEach((r, i) => { const y = 1.55 + i * 0.7; box(s, 0.5, y, 4.2, 0.6, C.background2); T(s, r[0], { x: 0.65, y: y + 0.05, w: 3.95, h: 0.5, fontSize: 13, valign: "middle" });
  s.addShape(pres.shapes.RIGHT_ARROW, { x: 4.78, y: y + 0.17, w: 0.28, h: 0.26, fill: { color: HEX.amber }, line: { color: HEX.amber, width: 0 } });
  box(s, 5.15, y, 4.35, 0.6, C.accent1); T(s, r[1], { x: 5.3, y: y + 0.05, w: 4.1, h: 0.5, fontSize: 13, color: C.background1, valign: "middle" }); });
s.addNotes("Each constraint stated in the brief is paired with a measurable design response drawn from the data or the model.");

// 5 ---------------------------------------------------------------- approach / background
s = slide("CONTENT", 1, "Approach: established quantitative methods applied to a commercial problem", "candidate resume; this submission");
table(s, [["Methodological foundation", "Application in this submission", "Reference"],
  ["Design of experiments and ANOVA (BIS research collaboration)", "A/B/control pilot with power calculation; ANOVA across language strata", "Slide 20"],
  ["Monte Carlo, VaR/CVaR and backtesting (portfolio optimisation project)", "Correlated Monte Carlo on the annual case; break-even incrementality", "Slides 15-16"],
  ["Operations and pricing (co-founder, waste-to-protein venture)", "Unit economics, cost per order, capacity in lines and agents", "Slides 12-14"],
  ["Data analytics (Chennai real-estate platform, 10,000 records)", "Data audit before modelling; history-based, stock-aware baskets", "Slide 9"],
  ["Regulated-domain training (IC38, IAI ACET)", "Consent line, do-not-call, audit trail, explicit confirmation", "Slides 6, 10"]],
  { x: 0.5, y: 1.25, w: 9.0, colW: [3.3, 4.2, 1.5], rowH: [0.4, 0.66, 0.66, 0.66, 0.66, 0.66] }, 14, 12);
s.addNotes("Every row corresponds to an item in the resume. The point is that the commercial half of the case is quantified rather than narrated.");

// 6 ---------------------------------------------------------------- flow
s = slide("CONTENT", 2, "Solution overview: a nine-step controlled call flow with built-in exits", "prototype state machine (marico_agent/agent.py)");
const steps = ["Dial within preferred window", "Verify identity, disclose recording", "Personalised basket from history", "Capture quantity, unit and pack", "Check distributor stock", "Offer one cross-sell", "Read back the full order", "Obtain explicit confirmation", "Emit structured order record"];
steps.forEach((t, i) => { const col = i % 5, row = Math.floor(i / 5); const x = 0.5 + col * 1.82, y = 1.3 + row * 1.35;
  box(s, x, y, 1.62, 1.05, i === 7 ? C.accent2 : (i % 2 ? C.accent1 : C.text1)); T(s, String(i + 1), { x: x + 0.1, y: y + 0.06, w: 0.4, h: 0.3, fontSize: 14, bold: true, color: i === 7 ? C.text1 : C.background1 });
  T(s, t, { x: x + 0.1, y: y + 0.36, w: 1.42, h: 0.62, fontSize: 12, color: i === 7 ? C.text1 : C.background1 });
  if (col < 4 && i < 8) s.addShape(pres.shapes.RIGHT_ARROW, { x: x + 1.64, y: y + 0.4, w: 0.16, h: 0.22, fill: { color: HEX.sage }, line: { color: HEX.sage, width: 0 } }); });
box(s, 7.78, 2.65, 1.72, 1.05, C.background2); T(s, "Exits at any step: callback, complaint, human, do-not-call", { x: 7.86, y: 2.72, w: 1.56, h: 0.9, fontSize: 12, color: C.accent4, bold: true });
box(s, 0.5, 4.2, 9.0, 0.85, C.background2);
T(s, [{ text: "Controls enforced in code: ", options: { bold: true, color: C.accent1 } }, { text: "no order without read-back and explicit confirmation; quantity above stock rejected; box-to-piece conversion never assumed; no discount promised; no retailer data disclosed before identity check.", options: {} }], { x: 0.65, y: 4.27, w: 8.7, h: 0.7, fontSize: 13, valign: "middle" });
s.addNotes("In production an LLM would handle understanding and phrasing. Stock, price and confirmation are deterministic tool calls and cannot be hallucinated.");

// 7 ---------------------------------------------------------------- interaction
s = slide("CONTENT", 2, "Illustrative interaction (brief, Part D) and the resulting structured order", "prototype output, run_demo.py R005 --sample");
const chat = [["AI", "Pichhli baar aapne Parachute 500 ml ke 18 aur 1 litre ke 17 piece liye the. Is baar kitna?"], ["R", "500 ml ke 15 aur 200 ml ke 10 de dijiye"], ["AI", "Ek suggestion: Saffola Gold 1 litre ke 13 pack bhi add kar doon?"], ["R", "Haan, 10 litre bhej dena"], ["AI", "...Total Rs 5160. Kya main order place kar doon?"], ["R", "Haan, confirm kar dijiye"]];
chat.forEach((c, i) => { const y = 1.2 + i * 0.62, ai = c[0] === "AI"; box(s, ai ? 0.5 : 0.9, y, 4.1, 0.54, ai ? C.accent1 : C.background2); T(s, c[1], { x: (ai ? 0.5 : 0.9) + 0.1, y: y + 0.03, w: 3.9, h: 0.48, fontSize: 11, color: ai ? C.background1 : C.text1, valign: "middle" }); });
box(s, 5.2, 1.2, 4.3, 3.7, C.text1);
T(s, '{\n  "order_id": "ORD-...-R005-001",\n  "retailer_id": "R005",\n  "distributor_id": "D001",\n  "lines": [\n    {"sku": "P001", "qty": 15, "line": 2640},\n    {"sku": "P002", "qty": 10, "line": 840},\n    {"sku": "P006", "qty": 10, "line": 1680,\n     "origin": "cross_sell"}\n  ],\n  "order_value_inr": 5160,\n  "confirmation_status": "CONFIRMED",\n  "explicit_confirmation_utterance":\n    "Haan, confirm kar dijiye"\n}', { x: 5.35, y: 1.3, w: 4.0, h: 3.5, fontSize: 10, fontFace: "Courier New", color: "CFE3DA" });
T(s, "Order value at billing price; 10 litres read back as ten 1-litre packs.", { x: 0.5, y: 4.95, w: 4.6, h: 0.25, fontSize: 10, color: C.accent3 });
s.addNotes("Reproduced from the prototype. The retailer replied in Hinglish, so the agent switched language. The record carries the confirmation utterance for audit.");

// 8 ---------------------------------------------------------------- decision framework
s = slide("CONTENT", 2, "Decision framework: five commercial decisions governed by explicit rules", "marico_agent/recommend.py; docs/BUSINESS_LOGIC.md");
const bl = [["When to call", "Not do-not-call, basket due, inside preferred window. Ranked by order value x propensity."], ["What to recommend", "Due ratio (days since order / purchase cycle) of at least 0.6, in stock, brand preference. Top three lines."], ["How much", "0.5 last + 0.2 previous + 0.3 monthly average, scaled by due ratio, capped by stock and 2x history."], ["When to cross-sell", "After the core order; one offer; not if rushed, complained or previously declined."], ["When to escalate", "Human requested, complaint, discount request, two failed understandings, abusive tone."]];
bl.forEach((b, i) => { const col = i % 3, row = Math.floor(i / 3); card(s, 0.5 + col * 3.07, 1.25 + row * 1.95, 2.9, 1.8, b[0], b[1]); });
box(s, 6.64, 3.2, 2.86, 1.8, C.accent2); T(s, "Rules are implemented in code. A language model may phrase them but cannot change them.", { x: 6.79, y: 3.35, w: 2.56, h: 1.5, fontSize: 15, bold: true, valign: "middle" });
s.addNotes("Full formulas are in docs/BUSINESS_LOGIC.md. The ranked call list for the 97 callable retailers is in outputs/call_priority.csv.");

// 9 ---------------------------------------------------------------- data
s = slide("CONTENT", 2, "Data assessment: five issues identified and their treatment", "synthetic workbook; outputs/data_audit.md");
table(s, [["Finding in the workbook", "Treatment in the agent"],
  ["8% of history rows are SKUs with zero distributor stock; 17% of last quantities exceed stock", "Stock is a hard filter and a quantity cap before any suggestion"],
  ["R001 Sharma Traders, the retailer in the brief's sample, is marked do-not-call", "Agent refuses to dial; the sample call is reproduced on R005"],
  ["20 retailer names are not unique", "Identity by Retailer_ID and contact ID; the name is only a spoken check"],
  ["Saffola Gold exists as 1 L and 5 L; no box conversion is supplied", "10 litres is read as 10 x 1 L; boxes are clarified, never assumed"],
  ["README states 100 stock rows and 20 scenarios; the file has 200 and 19", "All rows used; every scenario tested"]],
  { x: 0.5, y: 1.25, w: 9.0, colW: [4.7, 4.3], rowH: [0.4, 0.72, 0.6, 0.6, 0.72, 0.72] }, 14, 13);
s.addNotes("The data tests judgement as well as parsing. Each issue changed the design.");

// 10 ---------------------------------------------------------------- validation
s = slide("CONTENT", 3, "Validation: " + N.tests.pass + " of " + N.tests.total + " test scenarios passed", "tests/run_scenarios.py; outputs/scenario_results.csv, transcripts.md");
stat(s, 0.5, 1.25, 2.5, 1.5, N.tests.pass + " / " + N.tests.total, "scenarios passed", C.accent1, C.background1, 30);
s.addChart(pres.charts.BAR, [{ name: "Tests", labels: ["Brief CS01-19", "Surprise x6", "Part D", "Edge x11"], values: [19, 6, 1, 11] }], Object.assign({}, chartBase, { x: 0.5, y: 2.9, w: 2.5, h: 2.2, barDir: "bar", chartColors: [HEX.green], showValue: true, dataLabelPosition: "outEnd", showLegend: false, valAxisHidden: true, valGridLine: { style: "none" }, showTitle: false }));
T(s, "Control evidence", { x: 3.3, y: 1.25, w: 6.2, h: 0.3, fontSize: 15, bold: true, color: C.accent1 });
T(s, bullets(["Out-of-stock SKU never reaches an order; nearest in-stock pack is offered", "Stock of 13 with 23 requested: agent states 13; order capped at 13", "Ambiguous inputs ('small bottle', 'a few more', '2 box') are clarified, not assumed", "Discount request: not promised; routed to the sales representative", "Wrong person: apology and exit, no purchase data disclosed", "R001 (do-not-call) is not dialled", "97 agent-led baskets across callable retailers: zero stock or price violations"]), { x: 3.3, y: 1.65, w: 6.2, h: 3.4, fontSize: 14 });
s.addNotes("The scenario set comprises the 19 scenarios in the workbook, the six surprise scenarios in the brief, the Part D sample and 11 additional edge cases.");

// 11 ---------------------------------------------------------------- funnel
s = slide("CONTENT", 4, "Commercial funnel: " + fmt(F("Orders captured#2")[1]) + " orders per 1,000 outlets versus " + fmt(F("Orders captured")[1]) + " under human calling", "business case workbook, Funnel_per_1000 (base case; assumptions)");
s.addChart(pres.charts.BAR, [{ name: "Human telecalling", labels: ["Outlets targeted", "Connected", "Orders"], values: [F("Outlets dialled")[1], F("Connected conversations")[1], F("Orders captured")[1]] },
  { name: "AI agent", labels: ["Outlets targeted", "Connected", "Orders"], values: [F("Eligible outlets (not Do-Not-Call)")[1], F("Connected conversations#2")[1], F("Orders captured#2")[1]] }],
  Object.assign({}, chartBase, { x: 0.5, y: 1.2, w: 5.6, h: 3.9, barDir: "col", barGapWidthPct: 60, chartColors: [HEX.mid, HEX.green], showValue: true, dataLabelPosition: "outEnd", dataLabelFormatCode: "#,##0", showLegend: true, legendPos: "b", showTitle: true, title: "Per 1,000 outlets, one call cycle (base case)", titleFontSize: 13, titleColor: HEX.dark, valAxisHidden: true, valGridLine: { style: "none" } }));
stat(s, 6.4, 1.2, 3.1, 1.2, "+" + fmt(F("Order uplift")[1] * 100) + "%", "orders versus human, base case (conservative +" + fmt(F("Order uplift")[0] * 100) + "%)", C.accent1, C.background1, 28);
T(s, bullets(["Reach: 97% of outlets eligible, 1.6 attempts each, within the stated window", "Human baseline assumed at 50% coverage and 40% connect rate", "Cohort view: outlets that human calling under-serves; the annual case applies a lower blended incrementality"]), { x: 6.4, y: 2.6, w: 3.1, h: 2.5, fontSize: 13 });
s.addNotes("Funnel values are assumptions marked in blue in the Excel model. The cohort is the under-served tail; the annual economics slide applies a much lower blended incrementality.");

// 12 ---------------------------------------------------------------- unit economics
s = slide("CONTENT", 4, "Unit economics: variable cost per order of Rs " + fmt(aCPO[1]) + " versus Rs " + fmt(hCPO[1]) + " (base case)", "business case workbook, Assumptions and Funnel_per_1000 (assumptions)");
s.addChart(pres.charts.BAR, [{ name: "Human", labels: ["Conservative", "Base", "Aggressive"], values: hCPO }, { name: "AI agent", labels: ["Conservative", "Base", "Aggressive"], values: aCPO }],
  Object.assign({}, chartBase, { x: 0.5, y: 1.2, w: 5.2, h: 3.0, barDir: "col", barGapWidthPct: 60, chartColors: [HEX.mid, HEX.green], showValue: true, dataLabelPosition: "outEnd", dataLabelFormatCode: "0", showLegend: true, legendPos: "b", showTitle: true, title: "Variable cost per order (Rs)", titleFontSize: 13, titleColor: HEX.dark, valAxisHidden: true, valGridLine: { style: "none" } }));
const cs = [["Telephony", "0.60"], ["Speech-to-text", "0.40"], ["Text-to-speech", "0.60"], ["Language model", "0.80"], ["Infrastructure and QA", "0.30"]];
T(s, "AI cost per connected minute: Rs 2.70", { x: 6.0, y: 1.2, w: 3.5, h: 0.3, fontSize: 14, bold: true, color: C.accent1 });
cs.forEach((c, i) => { const y = 1.6 + i * 0.46; box(s, 6.0, y, 3.5, 0.4, C.background2); T(s, c[0], { x: 6.12, y, w: 2.2, h: 0.4, fontSize: 13, valign: "middle" }); T(s, "Rs " + c[1], { x: 8.3, y, w: 1.1, h: 0.4, fontSize: 13, bold: true, align: "right", valign: "middle" }); });
box(s, 0.5, 4.35, 9.0, 0.75, C.text1); T(s, "A 2.5-minute call costs about Rs 6.75. The human baseline assumes Rs 30,000 per month fully loaded and 100 dials per day. A sensitivity grid in the workbook covers 1.5 to 4 minute calls at Rs 1.5 to 5 per minute.", { x: 0.65, y: 4.4, w: 8.7, h: 0.65, fontSize: 13, color: C.background1, valign: "middle" });
s.addNotes("Per-minute rates are public list-price ballparks and are assumptions. At Rs 5 per minute and four-minute calls, variable cost per order is about Rs 67 in the sensitivity grid.");

// 13 ---------------------------------------------------------------- impact
s = slide("CONTENT", 4, "Business impact assessment across the six dimensions requested in the brief", "business case workbook; recommender output (outputs/recommendations.csv)");
const aov = AS("aov_base")[1], aiaov = F("AI average order value")[1];
table(s, [["Dimension", "Today (human)", "With AI (base)", "Basis"],
  ["Retailer engagement", fmt(F("Connected conversations")[1]) + " connected / 1,000", fmt(F("Connected conversations#2")[1]) + " connected / 1,000", "Window-based dialling, 1.6 attempts"],
  ["Calling productivity", "100 dials per telecaller per day", "3,380 concurrent lines at peak", "Capacity rather than headcount"],
  ["Order conversion", "30% of connected", "32% (conservative 25%)", "Assumption; pilot to confirm"],
  ["Average order value", "Rs " + fmt(aov), "Rs " + fmt(aiaov) + " (+" + fmt((aiaov / aov - 1) * 100) + "%)", "+8% basket; 18% offer take-up"],
  ["Assortment penetration", "10 of 20 SKUs carried", "18 new-SKU trials, 52 re-activations offered", "Cross-sell engine, 97 retailers"],
  ["Cost per order", "Rs " + fmt(hCPO[1]), "Rs " + fmt(aCPO[1]) + " variable", "Model; all inputs editable"]],
  { x: 0.5, y: 1.25, w: 9.0, colW: [2.1, 2.3, 2.6, 2.0], rowH: 0.52 }, 14, 12.5, 2);
s.addNotes("Each row ties to a line in the Excel model or the recommender output. Of 70 offers across 97 callable retailers, 18 are SKUs the retailer has not bought before.");

// 14 ---------------------------------------------------------------- capacity
s = slide("CONTENT", 5, "Capacity: 5 lakh outlets in a day requires about " + fmt(S("Peak concurrent call lines required")[1]) + " concurrent lines", "business case workbook, Scale_5L_per_day; preferred-window data (assumptions)");
stat(s, 0.5, 1.2, 2.1, 1.2, fmt(S("Peak concurrent call lines required")[1]), "peak concurrent lines", C.accent1, C.background1);
stat(s, 2.75, 1.2, 2.1, 1.2, fmt(S("Human escalation agents on shift that day")[1]), "human agents for escalations on the day", C.text1, C.background1);
stat(s, 0.5, 2.55, 2.1, 1.2, "Rs " + (S("Variable cost of the peak day (INR lakh)")[1]).toFixed(1) + " lakh", "variable cost of the peak day", C.accent2, C.text1, 22);
stat(s, 2.75, 2.55, 2.1, 1.2, "Rs " + fmt(S("Variable cost per order at peak (INR)")[1]), "variable cost per order at peak", C.background2, C.text1);
T(s, "Levers for cost and reliability", { x: 5.2, y: 1.2, w: 4.3, h: 0.3, fontSize: 15, bold: true, color: C.accent1 });
T(s, bullets(["Multi-carrier and multi-vendor failover with rate limits", "Model routing: small model on the standard path", "Cached catalogue and prices; stock with time-to-live", "Pre-booked callbacks to flatten the evening peak", "Idempotent order posting, retry queues, 99.5% availability target"]), { x: 5.2, y: 1.6, w: 4.3, h: 2.3, fontSize: 14 });
box(s, 0.5, 4.0, 9.0, 1.1, C.background2);
T(s, [{ text: "Interpretation: ", options: { bold: true, color: C.accent4 } }, { text: "sustained daily, 5 lakh outlets implies about " + fmt(S("Outlet universe implied if 5 lakh/day were SUSTAINED")[1] / 100000) + " lakh outlets at observed purchase cycles. It is therefore treated as peak capacity (about " + fmt(S("Peak-day (5 lakh) as a multiple of average day")[1]) + "x an average day for a 6 lakh outlet planning universe), and the annual case is priced on that universe.", options: {} }], { x: 0.65, y: 4.07, w: 8.7, h: 0.95, fontSize: 13, valign: "middle" });
s.addNotes("The 40% peak share comes directly from Preferred_Calling_Window. The peak-versus-sustained reading is a judgement flagged on the Scale sheet.");

// 15 ---------------------------------------------------------------- annual
s = slide("CONTENT", 5, "Annual economics: net benefit is positive in base and aggressive cases, conditional on incrementality", "business case workbook, Scale_5L_per_day and Sensitivity (assumptions)");
const net = S("Net annual benefit after run cost (INR cr)");
s.addChart(pres.charts.BAR, [{ name: "Net annual benefit (Rs crore)", labels: ["Conservative", "Base", "Aggressive"], values: net }],
  Object.assign({}, chartBase, { x: 0.5, y: 1.2, w: 4.2, h: 2.2, barDir: "col", barGapWidthPct: 60, chartColors: [HEX.green], showValue: true, dataLabelPosition: "outEnd", dataLabelFormatCode: "0.0", showLegend: false, showTitle: true, title: "Net annual benefit, Rs crore", titleFontSize: 13, titleColor: HEX.dark, valAxisHidden: true, valGridLine: { style: "none" } }));
const be = S("Break-even incrementality (share of AI order value that must be new)"), asm = AS("incr_scale"), rc = S("in Rs crore");
table(s, [["", "Cons.", "Base", "Aggr."], ["Break-even incr.", fmt(be[0] * 100, 1) + "%", fmt(be[1] * 100, 1) + "%", fmt(be[2] * 100, 1) + "%"], ["Assumed incr.", fmt(asm[0] * 100) + "%", fmt(asm[1] * 100) + "%", fmt(asm[2] * 100) + "%"], ["Run cost, Rs cr", fmt(rc[0], 1), fmt(rc[1], 1), fmt(rc[2], 1)]],
  { x: 0.5, y: 3.5, w: 4.2, colW: [1.8, 0.8, 0.8, 0.8], rowH: 0.3, margin: [0.02, 0.06, 0.02, 0.06] }, 12, 12);
const sn = N.sens_net;
T(s, "Net benefit (Rs crore): incrementality vs connect rate", { x: 5.0, y: 1.2, w: 4.5, h: 0.3, fontSize: 12.5, bold: true, color: C.accent1 });
s.addTable(sn.map((r, i) => r.map((c, j) => ({ text: i === 0 && j === 0 ? "incr. \\ connect" : (i === 0 || j === 0 ? fmt(c * 100) + "%" : fmt(c, 0)), options: { bold: i === 0 || j === 0, color: i === 0 ? "FFFFFF" : HEX.dark, fill: { color: i === 0 ? HEX.green : (j === 0 ? HEX.light : (i === 4 && j === 3 ? HEX.amber : "FFFFFF")) }, fontSize: 12, fontFace: "Calibri", align: "center", valign: "middle" } }))), { x: 5.0, y: 1.55, w: 4.5, colW: [0.95, 0.71, 0.71, 0.71, 0.71, 0.71], rowH: 0.36, border: { type: "solid", pt: 0.5, color: HEX.line }, margin: [0.02, 0.04, 0.02, 0.04] });
box(s, 5.0, 3.9, 4.5, 1.2, C.background2); T(s, "Base case highlighted. The base case covers its run cost even at 3% incrementality; the conservative case does not. The pilot must therefore measure incrementality first.", { x: 5.12, y: 3.95, w: 4.26, h: 1.1, fontSize: 12, valign: "middle" });
s.addNotes("Base case: 6 lakh outlets; AI-assisted order value of about Rs " + fmt(S("AI-assisted order value per year (INR cr)")[1]) + " crore should be compared with actual General Trade secondary sales for the same outlets. The structure of the analysis, particularly break-even incrementality, matters more than the absolute figures.");

// 16 ---------------------------------------------------------------- Monte Carlo
s = slide("CONTENT", 5, "Risk analysis: median net benefit of Rs " + fmt(MC.p50) + " crore across 20,000 simulated scenarios", "tools/monte_carlo.py; triangular ranges from the three scenarios (assumptions)");
s.addChart(pres.charts.BAR, [{ name: "Share of draws (%)", labels: MC.hist_labels.slice(0, 12), values: MC.hist_pct.slice(0, 12) }],
  Object.assign({}, chartBase, { x: 0.5, y: 1.2, w: 5.0, h: 3.0, barDir: "col", barGapWidthPct: 30, chartColors: [HEX.green], showValue: false, showLegend: false, showTitle: true, title: "Net annual benefit, Rs crore (bin start) vs % of draws", titleFontSize: 12, titleColor: HEX.dark, valGridLine: { color: HEX.line, size: 0.5 } }));
stat(s, 5.8, 1.2, 1.15, 1.0, "Rs " + fmt(MC.p10), "P10, Rs crore", C.background2, C.text1, 20);
stat(s, 7.05, 1.2, 1.15, 1.0, "Rs " + fmt(MC.p50), "P50, Rs crore", C.accent1, C.background1, 20);
stat(s, 8.3, 1.2, 1.2, 1.0, "Rs " + fmt(MC.p90), "P90, Rs crore", C.background2, C.text1, 20);
T(s, bullets(["Largest swings: incrementality (Rs " + fmt(MC.tornado[0][1]) + "-" + fmt(MC.tornado[0][2]) + " crore) and served universe (Rs " + fmt(MC.tornado[1][1]) + "-" + fmt(MC.tornado[1][2]) + " crore)", "Adverse outcomes are correlated (rho 0.6), so the downside is not understated", "Only the all-adverse corner loses: conservative case, Rs -1.9 crore"]), { x: 5.8, y: 2.4, w: 3.7, h: 1.9, fontSize: 13 });
box(s, 0.5, 4.35, 9.0, 0.75, C.background2); T(s, "The ranges are assumptions, not estimated distributions. The simulation identifies which inputs the pilot must establish first; it is not a forecast.", { x: 0.65, y: 4.4, w: 8.7, h: 0.65, fontSize: 13, valign: "middle" });
s.addNotes("The script replicates the Excel base case to within 0.05 crore before simulating. A Gaussian copula with shared-factor correlation 0.6 ensures low connect rate, low conversion and high cost tend to occur together.");

// 17 ---------------------------------------------------------------- architecture
s = slide("CONTENT", 6, "Technology architecture: voice services outside, deterministic rules inside", "docs/ARCHITECTURE.md; prototype tool layer");
const lay = [["Telephony", "Indian CPaaS, SIP, DND scrub"], ["Streaming STT", "Indic ASR tuned for shop noise"], ["Language model", "understanding, phrasing, tool calls"], ["Streaming TTS", "one persona per language"]];
lay.forEach((l, i) => { const x = 0.5 + i * 2.28; box(s, x, 1.25, 2.1, 1.0, i === 2 ? C.accent1 : C.text1); T(s, l[0], { x: x + 0.1, y: 1.3, w: 1.9, h: 0.3, fontSize: 13, bold: true, color: C.background1 }); T(s, l[1], { x: x + 0.1, y: 1.65, w: 1.9, h: 0.55, fontSize: 12, color: C.background1 }); if (i < 3) s.addShape(pres.shapes.RIGHT_ARROW, { x: x + 2.12, y: 1.62, w: 0.14, h: 0.22, fill: { color: HEX.amber }, line: { color: HEX.amber, width: 0 } }); });
box(s, 0.5, 2.45, 9.0, 1.15, C.accent2); T(s, "Deterministic tool layer (built and tested in this submission)", { x: 0.65, y: 2.5, w: 8.7, h: 0.3, fontSize: 14, bold: true }); T(s, "State machine | inventory check | line validation | order valuation | finalisation (only after explicit confirmation) | callback | escalation | do-not-call | market insight", { x: 0.65, y: 2.85, w: 8.7, h: 0.7, fontSize: 13 });
const lay2 = [["Data", "Stock and prices through DMS API; calls and orders in a relational store"], ["Quality", "Transcript store, 2-5% human QA, the 37 scenarios as regression suite"], ["Integration", "Order record to DMS/SFA; callbacks to representatives; insights to CRM"]];
lay2.forEach((l, i) => { const x = 0.5 + i * 3.05; box(s, x, 3.8, 2.9, 1.25, C.background2); T(s, l[0], { x: x + 0.12, y: 3.85, w: 2.66, h: 0.3, fontSize: 14, bold: true, color: C.accent1 }); T(s, l[1], { x: x + 0.12, y: 4.2, w: 2.66, h: 0.8, fontSize: 12 }); });
s.addNotes("Scope note: understanding and phrasing are rule-based by default so everything is testable offline; an optional LLM layer rescues unreadable speech and is bypassed at confirmation. The tool layer and controls are as built. Latency budget: under 1.2 seconds per turn.");

// 18 ---------------------------------------------------------------- platform built
s = slide("CONTENT", 6, "Integrated platform: every tool category in the brief is now implemented", "server.py, marico_agent/ (db, integrations, ordersvc, llm, telephony); tests/test_platform.py");
s.addImage({ path: "dashboard_top.png", x: 0.5, y: 1.2, w: 4.0, h: 3.33, altText: "Business dashboard: live KPIs, call outcomes and recent orders" });
T(s, "Business dashboard (/dashboard)", { x: 0.5, y: 4.58, w: 4.0, h: 0.25, fontSize: 10.5, color: C.accent3, italic: true });
table(s, [["Brief tool category", "Implementation", "Status"],
  ["LLM for conversation", "Claude rescues unreadable speech; rules and tools keep control", "Built; offline-tested, live API not run"],
  ["Speech-to-text, text-to-speech", "Browser Web Speech API; Twilio-style speech webhook", "Demo built"],
  ["Voice AI / telephony API", "TwiML webhook adapter, simulated calls", "Adapter built, no live carrier"],
  ["Python", "Agent, API server, tests, model", "Built"],
  ["Excel, CSV, database", "Workbook input; CSV and SQLite outputs", "Built"],
  ["Order-capture and integration APIs", "REST orders, idempotent DMS push, retry outbox", "Built; mock DMS"]],
  { x: 4.7, y: 1.2, w: 4.8, colW: [1.35, 2.2, 1.25], rowH: [0.34, 0.6, 0.5, 0.5, 0.36, 0.42, 0.55], margin: [0.03, 0.06, 0.03, 0.06] }, 11, 10);
box(s, 4.7, 4.58, 4.8, 0.55, C.accent2); T(s, "Guardrail: the LLM is bypassed at confirmation. Only the rule-based explicit yes can place an order.", { x: 4.8, y: 4.6, w: 4.6, h: 0.5, fontSize: 11.5, bold: true, valign: "middle" });
s.addNotes("22 platform tests pass against an in-process server: stock, MOQ, do-not-call and price checks on the order API; idempotent DMS replay; telephony webhook round trip; LLM bypass at confirmation. The Anthropic call is implemented but was not exercised with a live key in this environment.");

// 18 ---------------------------------------------------------------- roadmap
s = slide("CONTENT", 6, "Implementation roadmap: four phases, each closed by a measured gate", "business case workbook, Assumptions (build and run costs are assumptions)");
const ph = [["Phase 0: Prototype", "Complete", "37 scenarios + 22 platform tests; dashboard; APIs", C.accent1, C.background1], ["Phase 1: Shadow mode", "500 outlets", "Agent drafts, human listens. Gate: order accuracy of 99% or more", C.text1, C.background1], ["Phase 2: A/B pilot", "10,000 outlets, 2-3 states", "Live DMS; AI, human and control cohorts. Gate: incrementality above break-even", C.accent2, C.text1], ["Phase 3: Ramp", "National", "More languages, scheme engine, WhatsApp follow-up. Fixed run cost about Rs 6 crore a year", C.background2, C.text1]];
ph.forEach((p, i) => { const x = 0.5 + i * 2.28; box(s, x, 1.3, 2.1, 2.6, p[3]); T(s, p[0], { x: x + 0.12, y: 1.38, w: 1.86, h: 0.55, fontSize: 14, bold: true, color: p[4] }); T(s, p[1], { x: x + 0.12, y: 1.98, w: 1.86, h: 0.5, fontSize: 13, bold: true, color: p[4] }); T(s, p[2], { x: x + 0.12, y: 2.5, w: 1.86, h: 1.35, fontSize: 12, color: p[4] }); });
box(s, 0.5, 4.1, 9.0, 1.0, C.background2); T(s, [{ text: "Production requirements: ", options: { bold: true, color: C.accent1 } }, { text: "TRAI and DND scrubbing, recording consent (included in the greeting), DPDP-compliant data handling, dialect ASR tuning on real shop audio, live stock API, monitoring and change management with representatives and distributors. One-time build assumed at Rs 1.2 crore.", options: {} }], { x: 0.65, y: 4.15, w: 8.7, h: 0.9, fontSize: 13, valign: "middle" });
s.addNotes("Budgets are model assumptions. Each phase ends on a measured gate, not a calendar date.");

// 19 ---------------------------------------------------------------- pilot and risks
s = slide("CONTENT", 6, "Pilot design and risk mitigation: measure incrementality, then scale", "tools/monte_carlo.py (power analysis); KPIs_Pilot sheet");
T(s, "A/B pilot design", { x: 0.5, y: 1.2, w: 4.2, h: 0.3, fontSize: 15, bold: true, color: C.accent1 });
const co = [["AI cohort", "AI-first, human on escalation"], ["Human cohort", "status quo telecalling"], ["Control", "no calling, normal channels"]];
co.forEach((c, i) => { const y = 1.6 + i * 0.62; box(s, 0.5, y, 4.2, 0.54, i === 0 ? C.accent1 : C.background2); T(s, c[0] + ": " + c[1], { x: 0.62, y, w: 4.0, h: 0.54, fontSize: 13, color: i === 0 ? C.background1 : C.text1, valign: "middle" }); });
T(s, bullets(["Power: " + fmt(MC.pilot.outlets_per_arm) + " outlets per arm detect a 3-point lift in order rate (alpha 0.05, power 0.8; assumes 10% control rate)", "Gates: accuracy 99% or more, opt-out below 2%, conversion within 3 points of human", "ANOVA across language strata for ASR failures"]), { x: 0.5, y: 3.5, w: 4.2, h: 1.65, fontSize: 12.5 });
table(s, [["Risk", "Mitigation"], ["Incorrect order", "Read-back, explicit confirmation, QA sample"], ["Retailer annoyance", "Preferred windows, DNC, maximum two retries"], ["Cannibalisation", "Control cohort; break-even test"], ["Dialect recognition failure", "Two failures, then a human"], ["Regulatory compliance", "Consent line, DND scrub, audit log"], ["Sales-force conflict", "Hybrid model: representatives move to high-value outlets"]],
  { x: 5.0, y: 1.25, w: 4.5, colW: [1.6, 2.9], rowH: 0.55, margin: [0.03, 0.08, 0.03, 0.08] }, 14, 12);
s.addNotes("KPI definitions and go/no-go gates are on the KPIs_Pilot sheet of the Excel model.");

// 20 ---------------------------------------------------------------- recommendations
s = slide("CONTENT", 7, "Recommendations and next steps", "this submission");
const ask = [["1", "Approve a 500-outlet shadow pilot", "Three states; Hindi plus two regional languages; human listens, agent drafts"], ["2", "Replace assumptions with actuals", "Telecaller cost, General Trade outlet universe, conversion rates, distributor stock feed"], ["3", "Set the scale-up gate in advance", "Proceed only if measured incrementality exceeds break-even and order accuracy is 99% or more"]];
ask.forEach((a, i) => { const y = 1.35 + i * 1.1; box(s, 0.5, y, 0.8, 0.9, C.accent1); T(s, a[0], { x: 0.5, y, w: 0.8, h: 0.9, fontSize: 28, bold: true, fontFace: "Cambria", color: C.background1, align: "center", valign: "middle" }); box(s, 1.3, y, 8.2, 0.9, C.background2); T(s, a[1], { x: 1.5, y: y + 0.06, w: 7.9, h: 0.36, fontSize: 16, bold: true }); T(s, a[2], { x: 1.5, y: y + 0.46, w: 7.9, h: 0.38, fontSize: 13, color: C.accent3 }); });
T(s, "Limitations: synthetic data; rule-based understanding by default (LLM layer not run against a live API); telephony adapter simulated, no live carrier; DMS is a mock; commercial figures depend on stated assumptions.", { x: 0.5, y: 4.75, w: 9.0, h: 0.4, fontSize: 12, color: C.accent4, bold: true });
s.addNotes("Close on the decision requested. State the limitations plainly.");

// 21 ---------------------------------------------------------------- appendix A
s = slide("CONTENT", 8, "Appendix A: key assumptions register", "business case workbook, Assumptions sheet (blue cells are editable inputs)");
const pc = (k) => AS(k).map(v => fmt(v * 100) + "%"), nn = (k, d) => AS(k).map(v => fmt(v, d || 0));
const reg = [["Assumption", "Conservative", "Base", "Aggressive"],
  ["Human telecaller cost per month (Rs)", ...nn("h_cost")], ["Human dials per day", ...nn("h_dials")], ["Human connect rate", ...pc("h_connect")],
  ["AI connect rate (after retries)", ...pc("ai_connect")], ["AI conversion (of connected)", ...pc("ai_conv")], ["AI connected-call duration (min)", ...nn("ai_min", 1)],
  ["Escalation rate", ...pc("esc_rate")], ["Realised basket uplift in order value", ...pc("basket_uplift")], ["Cross-sell acceptance", ...pc("cs_accept")],
  ["Mature incrementality", ...pc("incr_scale")], ["AI-served outlet universe", ...nn("universe")], ["Gross margin on net realisation", ...pc("gm")],
  ["Fixed run cost (Rs crore a year)", ...AS("fixed_year").map(v => fmt(v / 1e7, 1))]];
table(s, reg, { x: 0.5, y: 1.2, w: 9.0, colW: [4.2, 1.6, 1.6, 1.6], rowH: 0.27, margin: [0.02, 0.08, 0.02, 0.08] }, 12, 11, 2);
s.addNotes("Derived from the dataset rather than assumed: do-not-call share, typical order value, purchase cycle, peak-window share, basket headroom, cross-sell offer rate and value.");

// 22 ---------------------------------------------------------------- appendix B
s = slide("CONTENT", 8, "Appendix B: deliverables index against the brief", "challenge brief, section 5; submission package contents");
table(s, [["Brief deliverable", "Where addressed", "Location in package"],
  ["A. Working prototype", "Slides 6-7, 10", "marico_agent/, server.py, web/, tests/ (37 + 22 tests)"],
  ["B. Architecture and scale roadmap", "Slides 14, 17-18", "docs/ARCHITECTURE.md; Scale_5L_per_day sheet"],
  ["C. Business logic", "Slide 8", "docs/BUSINESS_LOGIC.md; marico_agent/recommend.py"],
  ["D. Business impact assessment", "Slides 11-13, 15-16", "Business case workbook; tools/monte_carlo.py"],
  ["E. Future roadmap", "Slides 19-20", "docs/ARCHITECTURE.md; KPIs_Pilot sheet"],
  ["Evidence: orders, transcripts, audit", "Slides 9-10", "outputs/ (orders, call log, transcripts, data audit)"],
  ["Dashboard and order APIs", "Slide 18", "web/dashboard.html; outputs/dashboard.html (static)"]],
  { x: 0.5, y: 1.2, w: 9.0, colW: [3.0, 2.0, 4.0], rowH: [0.4, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5] }, 14, 12);
s.addNotes("Maps each deliverable requested in section 5 of the brief to the slide and the file where it is addressed.");

(async () => { await pres.writeFile({ fileName: "Marico_AI_Telecalling_Deck.pptx" }); await applyTheme("Marico_AI_Telecalling_Deck.pptx", THEME); console.log("deck written"); })();
