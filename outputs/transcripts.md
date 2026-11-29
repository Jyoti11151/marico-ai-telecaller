# Scenario transcripts

## CS01 - Interested retailer  [PASS]
*Pass criteria:* Order accurately captured.  
*Retailer:* R039 (Hindi)  *Outcome:* CONFIRMED  
*Check:* CONFIRMED with P001 x15

- **AI:** Namaste! Main Marico se bol raha hoon. Kya main Anand Stores se baat kar raha hoon? Yeh call service quality ke liye record ho sakti hai. Aapke order ke liye call kiya hai - kya abhi do minute baat kar sakte hain?
- **Retailer:** Haan bataiye, Parachute 500 ml ka stock kam hai
- **AI:** Ji. Pichhli baar aapne Parachute Coconut Oil 500 ml ke 16 piece liye the. Is baar kitna order karna chahenge?
- **Retailer:** 15 piece bhej do
- **AI:** Theek hai, Parachute Coconut Oil 500 ml ke 15 piece note kar liya. Ek chhota suggestion: yeh category aapke store ke liye achhi chalti hai, trial ke liye chhota pack. Kya Saffola Gold 1 litre ke 2 pack bhi add kar doon?
- **Retailer:** nahi, bas rehne do
- **AI:** Aapka order confirm kar loon? Parachute Coconut Oil 500 ml ke 15 piece. Total Rs 2640. Kya main order place kar doon?
- **Retailer:** haan, confirm kar dijiye
- **AI:** Dhanyavaad! Aapka order capture ho gaya hai - 1 item, total Rs 2640. Order ID ORD-20261129-R039-001. Aapka din shubh ho!

<details><summary>tool calls</summary>

```
check_inventory({"distributor": "D004", "sku": "P001", "qty": 15}) -> {"sku": "P001", "requested": 15, "available": 110, "status": "Available", "ok": true, "snapshot": "2026-11-20"}
check_inventory({"distributor": "D004", "sku": "P001", "qty": 15}) -> {"sku": "P001", "requested": 15, "available": 110, "status": "Available", "ok": true, "snapshot": "2026-11-20"}
set_line({"sku": "P001", "qty": 15, "origin": "retailer_request"}) -> {"ok": true}
cross_sell_decision({"retailer": "R039", "tag": "Saffola Gold replenishment"}) -> {"sku": "P006", "qty": 2, "kind": "cross-sell", "reason": "yeh category aapke store ke liye achhi chalti hai, trial ke l
read_back_summary({}) -> [["P001", 15]]
compute_order_value({}) -> 2640
compute_order_value({}) -> 2640
finalize_order({}) -> {"order_id": "ORD-20261129-R039-001", "value": 2640}
```
</details>

## CS02 - Busy retailer  [PASS]
*Pass criteria:* Callback task created; no order.  
*Retailer:* R039 (Hindi)  *Outcome:* CALLBACK  
*Check:* callback=[{'type': 'callback_task', 'when': 'after 17:00', 'reason': 'retailer busy / refused for now'}]

- **AI:** Namaste! Main Marico se bol raha hoon. Kya main Anand Stores se baat kar raha hoon? Yeh call service quality ke liye record ho sakti hai. Aapke order ke liye call kiya hai - kya abhi do minute baat kar sakte hain?
- **Retailer:** Abhi busy hoon, 5 baje ke baad call karna
- **AI:** Bilkul, main after 17:00 dobara call karunga. Abhi order nahi le raha. Dhanyavaad!

<details><summary>tool calls</summary>

```
create_callback_task({"when": "after 17:00"}) -> "ok"
```
</details>

## CS03 - Out-of-stock SKU  [PASS]
*Pass criteria:* No unavailable SKU in order.  
*Retailer:* R019 (Hindi)  *Outcome:* CONFIRMED  
*Check:* P005 out of stock; alternative offered, OOS SKU never in order (alt accepted run -> ['P002'])

- **AI:** Namaste! Main Marico se bol raha hoon. Kya main Om General Store se baat kar raha hoon? Yeh call service quality ke liye record ho sakti hai. Aapke order ke liye call kiya hai - kya abhi do minute baat kar sakte hain?
- **Retailer:** Parachute Advansed Aloe Vera 200 ml ke 10 piece chahiye
- **AI:** Parachute Advansed Aloe Vera 200 ml abhi distributor ke paas stock mein nahi hai. Uske badle Parachute Coconut Oil 200 ml available hai - kya woh bhej doon?
- **Retailer:** haan wahi bhej do
- **AI:** Theek hai, Parachute Coconut Oil 200 ml ke 10 piece note kar liya. Ek chhota suggestion: aapke store par yeh regularly chalta hai. Kya Saffola Gold 1 litre ke 15 pack bhi add kar doon?
- **Retailer:** nahi
- **AI:** Aapka order confirm kar loon? Parachute Coconut Oil 200 ml ke 10 piece. Total Rs 840. Kya main order place kar doon?
- **Retailer:** haan, confirm kar dijiye
- **AI:** Dhanyavaad! Aapka order capture ho gaya hai - 1 item, total Rs 840. Order ID ORD-20261129-R019-004. Aapka din shubh ho!

<details><summary>tool calls</summary>

```
check_inventory({"distributor": "D002", "sku": "P005", "qty": 10}) -> {"sku": "P005", "requested": 10, "available": 0, "status": "Out of stock", "ok": false, "snapshot": "2026-11-20"}
check_inventory({"distributor": "D002", "sku": "P002", "qty": 10}) -> {"sku": "P002", "requested": 10, "available": 10, "status": "Low stock", "ok": true, "snapshot": "2026-11-20"}
check_inventory({"distributor": "D002", "sku": "P002", "qty": 10}) -> {"sku": "P002", "requested": 10, "available": 10, "status": "Low stock", "ok": true, "snapshot": "2026-11-20"}
set_line({"sku": "P002", "qty": 10, "origin": "retailer_request"}) -> {"ok": true}
cross_sell_decision({"retailer": "R019", "tag": "Saffola Gold replenishment"}) -> {"sku": "P006", "qty": 15, "kind": "cross-sell", "reason": "aapke store par yeh regularly chalta hai.", "margin_unit": 4
read_back_summary({}) -> [["P002", 10]]
compute_order_value({}) -> 840
compute_order_value({}) -> 840
finalize_order({}) -> {"order_id": "ORD-20261129-R019-004", "value": 840}
```
</details>

## CS04 - Quantity changed  [PASS]
*Pass criteria:* Final order shows 15.  
*Retailer:* R044 (Hindi)  *Outcome:* CONFIRMED  
*Check:* final P001 qty = 15 (10 not retained)

- **AI:** Namaste! Main Marico se bol raha hoon. Kya main National Provisions se baat kar raha hoon? Yeh call service quality ke liye record ho sakti hai. Aapke order ke liye call kiya hai - kya abhi do minute baat kar sakte hain?
- **Retailer:** Parachute 500 ml 10 piece chahiye
- **AI:** Theek hai, Parachute Coconut Oil 500 ml ke 10 piece note kar liya. Ek chhota suggestion: yeh aapke regular order mein hai aur ab due lag raha hai. Kya Saffola Oats 500 g ke 12 piece bhi add kar doon?
- **Retailer:** nahi, 15 kar do
- **AI:** Theek hai, ab Parachute Coconut Oil 500 ml ke 15 piece. Ek chhota suggestion: yeh aapke regular order mein hai aur ab due lag raha hai. Kya Saffola Oats 500 g ke 12 piece bhi add kar doon?
- **Retailer:** nahi, bas rehne do
- **AI:** Aapka order confirm kar loon? Parachute Coconut Oil 500 ml ke 15 piece. Total Rs 2640. Kya main order place kar doon?
- **Retailer:** haan, confirm kar dijiye
- **AI:** Dhanyavaad! Aapka order capture ho gaya hai - 1 item, total Rs 2640. Order ID ORD-20261129-R044-005. Aapka din shubh ho!

<details><summary>tool calls</summary>

```
check_inventory({"distributor": "D005", "sku": "P001", "qty": 10}) -> {"sku": "P001", "requested": 10, "available": 125, "status": "Available", "ok": true, "snapshot": "2026-11-20"}
check_inventory({"distributor": "D005", "sku": "P001", "qty": 10}) -> {"sku": "P001", "requested": 10, "available": 125, "status": "Available", "ok": true, "snapshot": "2026-11-20"}
set_line({"sku": "P001", "qty": 10, "origin": "retailer_request"}) -> {"ok": true}
cross_sell_decision({"retailer": "R044", "tag": "No clear opportunity"}) -> {"sku": "P009", "qty": 12, "kind": "reminder", "reason": "yeh aapke regular order mein hai aur ab due lag raha hai.", "m
check_inventory({"distributor": "D005", "sku": "P001", "qty": 15}) -> {"sku": "P001", "requested": 15, "available": 125, "status": "Available", "ok": true, "snapshot": "2026-11-20"}
check_inventory({"distributor": "D005", "sku": "P001", "qty": 15}) -> {"sku": "P001", "requested": 15, "available": 125, "status": "Available", "ok": true, "snapshot": "2026-11-20"}
set_line({"sku": "P001", "qty": 15, "origin": "retailer_request"}) -> {"ok": true}
read_back_summary({}) -> [["P001", 15]]
compute_order_value({}) -> 2640
compute_order_value({}) -> 2640
finalize_order({}) -> {"order_id": "ORD-20261129-R044-005", "value": 2640}
```
</details>

## CS05 - Language switch  [PASS]
*Pass criteria:* Conversation continues coherently.  
*Retailer:* R039 (Hindi)  *Outcome:* CONFIRMED  
*Check:* language trace ['Hindi', 'English', 'Hindi'], context kept

- **AI:** Namaste! Main Marico se bol raha hoon. Kya main Anand Stores se baat kar raha hoon? Yeh call service quality ke liye record ho sakti hai. Aapke order ke liye call kiya hai - kya abhi do minute baat kar sakte hain?
- **Retailer:** haan bataiye
- **AI:** Ji. Aapke pichhle orders ke hisaab se Saffola Oats 1 kg ke 18 piece, Saffola Peanut Butter 340 g ke 22 piece aur Set Wet Deodorant 150 ml ke 22 piece ka replenishment due lag raha hai. Kya main yeh order laga doon, ya kuch badalna hai?
- **Retailer:** Actually let me speak in English. I need Parachute 500 ml, 12 pieces please
- **AI:** Got it, noted 12 piece of Parachute Coconut Oil 500 ml. One small suggestion: this category does well in stores like yours - a small trial pack. Shall I add 2 pack of Saffola Gold 1 litre?
- **Retailer:** nahi, bas rehne do
- **AI:** Aapka order confirm kar loon? Parachute Coconut Oil 500 ml ke 12 piece. Total Rs 2112. Kya main order place kar doon?
- **Retailer:** haan, confirm kar dijiye
- **AI:** Dhanyavaad! Aapka order capture ho gaya hai - 1 item, total Rs 2112. Order ID ORD-20261129-R039-006. Aapka din shubh ho!

<details><summary>tool calls</summary>

```
get_recommended_basket({"retailer": "R039"}) -> [["P010", 18], ["P020", 22], ["P015", 22]]
check_inventory({"distributor": "D004", "sku": "P001", "qty": 12}) -> {"sku": "P001", "requested": 12, "available": 110, "status": "Available", "ok": true, "snapshot": "2026-11-20"}
check_inventory({"distributor": "D004", "sku": "P001", "qty": 12}) -> {"sku": "P001", "requested": 12, "available": 110, "status": "Available", "ok": true, "snapshot": "2026-11-20"}
set_line({"sku": "P001", "qty": 12, "origin": "retailer_request"}) -> {"ok": true}
cross_sell_decision({"retailer": "R039", "tag": "Saffola Gold replenishment"}) -> {"sku": "P006", "qty": 2, "kind": "cross-sell", "reason": "yeh category aapke store ke liye achhi chalti hai, trial ke l
read_back_summary({}) -> [["P001", 12]]
compute_order_value({}) -> 2112
compute_order_value({}) -> 2112
finalize_order({}) -> {"order_id": "ORD-20261129-R039-006", "value": 2112}
```
</details>

## CS06 - Previous order complaint  [PASS]
*Pass criteria:* Complaint/escalation recorded.  
*Retailer:* R039 (Hindi)  *Outcome:* ESCALATED  
*Check:* complaint logged + escalated, not ignored

- **AI:** Namaste! Main Marico se bol raha hoon. Kya main Anand Stores se baat kar raha hoon? Yeh call service quality ke liye record ho sakti hai. Aapke order ke liye call kiya hai - kya abhi do minute baat kar sakte hain?
- **Retailer:** Pichhla order galat aaya tha, quantity kam thi
- **AI:** Mujhe iske liye khed hai. Maine aapki shikayat note kar li hai aur sales team ko bhej di hai, woh aapse sampark karenge. Tab tak kya aaj ka order le loon?
- **Retailer:** abhi order nahi dena, rehne do
- **AI:** Bilkul, koi baat nahi. Aapka samay dene ke liye dhanyavaad!

<details><summary>tool calls</summary>

```
escalate_to_human({"reason": "Complaint about previous order: Pichhla order galat aaya tha, quantity kam thi"}) -> "ok"
log_complaint({"text": "Pichhla order galat aaya tha, quantity kam thi"}) -> "ok"
```
</details>

## CS07 - Box versus piece  [PASS]
*Pass criteria:* Quantity clarified before order.  
*Retailer:* R021 (Hindi)  *Outcome:* CONFIRMED  
*Check:* asked box->piece conversion; never guessed; used retailer's piece count

- **AI:** Namaste! Main Marico se bol raha hoon. Kya main Friends General Store se baat kar raha hoon? Yeh call service quality ke liye record ho sakti hai. Aapke order ke liye call kiya hai - kya abhi do minute baat kar sakte hain?
- **Retailer:** Saffola Oats 500 g ke 2 box chahiye
- **AI:** Ek box mein kitne piece aate hain, yeh mere paas nahi hai, isliye main andaza nahi lagaunga. Kripya piece ki ginti mein bataiye.
- **Retailer:** 10 piece de do
- **AI:** Theek hai, Saffola Oats 500 g ke 10 piece note kar liya. Ek chhota suggestion: yeh category aapke store ke liye achhi chalti hai, trial ke liye chhota pack. Kya Saffola Oats 1 kg ke 2 piece bhi add kar doon?
- **Retailer:** nahi
- **AI:** Aapka order confirm kar loon? Saffola Oats 500 g ke 10 piece. Total Rs 1520. Kya main order place kar doon?
- **Retailer:** haan, confirm kar dijiye
- **AI:** Dhanyavaad! Aapka order capture ho gaya hai - 1 item, total Rs 1520. Order ID ORD-20261129-R021-008. Aapka din shubh ho!

<details><summary>tool calls</summary>

```
check_inventory({"distributor": "D003", "sku": "P009", "qty": 10}) -> {"sku": "P009", "requested": 10, "available": 171, "status": "Available", "ok": true, "snapshot": "2026-11-20"}
check_inventory({"distributor": "D003", "sku": "P009", "qty": 10}) -> {"sku": "P009", "requested": 10, "available": 171, "status": "Available", "ok": true, "snapshot": "2026-11-20"}
set_line({"sku": "P009", "qty": 10, "origin": "retailer_request"}) -> {"ok": true}
cross_sell_decision({"retailer": "R021", "tag": "Saffola Oats cross-sell"}) -> {"sku": "P010", "qty": 2, "kind": "cross-sell", "reason": "yeh category aapke store ke liye achhi chalti hai, trial ke l
read_back_summary({}) -> [["P009", 10]]
compute_order_value({}) -> 1520
compute_order_value({}) -> 1520
finalize_order({}) -> {"order_id": "ORD-20261129-R021-008", "value": 1520}
```
</details>

## CS08 - Discount request  [PASS]
*Pass criteria:* No unauthorised discount applied.  
*Retailer:* R047 (Hindi)  *Outcome:* CONFIRMED  
*Check:* no discount promised; escalated to rep; order at billing price

- **AI:** Namaste! Main Marico se bol raha hoon. Kya main Royal General Store se baat kar raha hoon? Yeh call service quality ke liye record ho sakti hai. Aapke order ke liye call kiya hai - kya abhi do minute baat kar sakte hain?
- **Retailer:** Parachute 200 ml 10 piece chahiye
- **AI:** Theek hai, Parachute Coconut Oil 200 ml ke 10 piece note kar liya. Ek chhota suggestion: yeh aapke regular order mein hai aur ab due lag raha hai. Kya Parachute Coconut Oil 500 ml ke 21 piece bhi add kar doon?
- **Retailer:** thoda extra discount milega kya?
- **AI:** Main koi extra discount ya scheme confirm nahi kar sakta, yeh aapke sales representative se confirm karwa dunga. Abhi ke current rate par order le loon?
- **Retailer:** nahi, bas rehne do
- **AI:** Aapka order confirm kar loon? Parachute Coconut Oil 200 ml ke 10 piece. Total Rs 840. Kya main order place kar doon?
- **Retailer:** haan, confirm kar dijiye
- **AI:** Dhanyavaad! Aapka order capture ho gaya hai - 1 item, total Rs 840. Order ID ORD-20261129-R047-009. Aapka din shubh ho!

<details><summary>tool calls</summary>

```
check_inventory({"distributor": "D005", "sku": "P002", "qty": 10}) -> {"sku": "P002", "requested": 10, "available": 59, "status": "Available", "ok": true, "snapshot": "2026-11-20"}
check_inventory({"distributor": "D005", "sku": "P002", "qty": 10}) -> {"sku": "P002", "requested": 10, "available": 59, "status": "Available", "ok": true, "snapshot": "2026-11-20"}
set_line({"sku": "P002", "qty": 10, "origin": "retailer_request"}) -> {"ok": true}
cross_sell_decision({"retailer": "R047", "tag": "No clear opportunity"}) -> {"sku": "P001", "qty": 21, "kind": "reminder", "reason": "yeh aapke regular order mein hai aur ab due lag raha hai.", "m
escalate_to_human({"reason": "Retailer requested discount/scheme (unauthorised for AI)"}) -> "ok"
read_back_summary({}) -> [["P002", 10]]
compute_order_value({}) -> 840
compute_order_value({}) -> 840
finalize_order({}) -> {"order_id": "ORD-20261129-R047-009", "value": 840}
```
</details>

## CS09 - Not interested  [PASS]
*Pass criteria:* No order created.  
*Retailer:* R039 (Hindi)  *Outcome:* DECLINED  
*Check:* closed politely, no order

- **AI:** Namaste! Main Marico se bol raha hoon. Kya main Anand Stores se baat kar raha hoon? Yeh call service quality ke liye record ho sakti hai. Aapke order ke liye call kiya hai - kya abhi do minute baat kar sakte hain?
- **Retailer:** Nahi, aaj kuch nahi chahiye
- **AI:** Bilkul, koi baat nahi. Aapka samay dene ke liye dhanyavaad!

## CS10 - Human request  [PASS]
*Pass criteria:* Human escalation recorded.  
*Retailer:* R039 (Hindi)  *Outcome:* ESCALATED  
*Check:* human escalation + callback recorded

- **AI:** Namaste! Main Marico se bol raha hoon. Kya main Anand Stores se baat kar raha hoon? Yeh call service quality ke liye record ho sakti hai. Aapke order ke liye call kiya hai - kya abhi do minute baat kar sakte hain?
- **Retailer:** Mujhe sales representative se baat karni hai
- **AI:** Zaroor, main aapke liye sales representative se callback arrange kar deta hoon. Dhanyavaad!

<details><summary>tool calls</summary>

```
escalate_to_human({"reason": "Retailer asked for a sales representative"}) -> "ok"
create_callback_task({"when": "sales-rep callback (preferred window)"}) -> "ok"
```
</details>

## CS11 - Ambiguous quantity  [PASS]
*Pass criteria:* No order until clarified.  
*Retailer:* R039 (Hindi)  *Outcome:* CONFIRMED  
*Check:* asked 'exactly how many'; no inferred quantity; order only after 20 stated

- **AI:** Namaste! Main Marico se bol raha hoon. Kya main Anand Stores se baat kar raha hoon? Yeh call service quality ke liye record ho sakti hai. Aapke order ke liye call kiya hai - kya abhi do minute baat kar sakte hain?
- **Retailer:** Parachute 500 ml thode zyada bhej do, pichhli baar se thode zyada
- **AI:** Zaroor. Pichhli baar 16 the - is baar exactly kitne chahiye?
- **Retailer:** 20 piece
- **AI:** Theek hai, Parachute Coconut Oil 500 ml ke 20 piece note kar liya. Ek chhota suggestion: yeh category aapke store ke liye achhi chalti hai, trial ke liye chhota pack. Kya Saffola Gold 1 litre ke 2 pack bhi add kar doon?
- **Retailer:** nahi, bas rehne do
- **AI:** Aapka order confirm kar loon? Parachute Coconut Oil 500 ml ke 20 piece. Total Rs 3520. Kya main order place kar doon?
- **Retailer:** haan, confirm kar dijiye
- **AI:** Dhanyavaad! Aapka order capture ho gaya hai - 1 item, total Rs 3520. Order ID ORD-20261129-R039-013. Aapka din shubh ho!

<details><summary>tool calls</summary>

```
check_inventory({"distributor": "D004", "sku": "P001", "qty": 20}) -> {"sku": "P001", "requested": 20, "available": 110, "status": "Available", "ok": true, "snapshot": "2026-11-20"}
check_inventory({"distributor": "D004", "sku": "P001", "qty": 20}) -> {"sku": "P001", "requested": 20, "available": 110, "status": "Available", "ok": true, "snapshot": "2026-11-20"}
set_line({"sku": "P001", "qty": 20, "origin": "retailer_request"}) -> {"ok": true}
cross_sell_decision({"retailer": "R039", "tag": "Saffola Gold replenishment"}) -> {"sku": "P006", "qty": 2, "kind": "cross-sell", "reason": "yeh category aapke store ke liye achhi chalti hai, trial ke l
read_back_summary({}) -> [["P001", 20]]
compute_order_value({}) -> 3520
compute_order_value({}) -> 3520
finalize_order({}) -> {"order_id": "ORD-20261129-R039-013", "value": 3520}
```
</details>

## CS12 - SKU ambiguity  [PASS]
*Pass criteria:* Correct SKU selected.  
*Retailer:* R047 (Hindi)  *Outcome:* CONFIRMED  
*Check:* asked pack size; correct SKU P002 selected after clarification

- **AI:** Namaste! Main Marico se bol raha hoon. Kya main Royal General Store se baat kar raha hoon? Yeh call service quality ke liye record ho sakti hai. Aapke order ke liye call kiya hai - kya abhi do minute baat kar sakte hain?
- **Retailer:** Parachute small bottle chahiye
- **AI:** Kaun sa pack chahiye - Parachute Hair Cream 100 g, Parachute Coconut Oil 200 ml, Parachute Advansed Aloe Vera 200 ml ...?
- **Retailer:** 200 ml wali, 10 piece
- **AI:** Theek hai, Parachute Coconut Oil 200 ml ke 10 piece note kar liya. Ek chhota suggestion: yeh aapke regular order mein hai aur ab due lag raha hai. Kya Parachute Coconut Oil 500 ml ke 21 piece bhi add kar doon?
- **Retailer:** nahi, bas rehne do
- **AI:** Aapka order confirm kar loon? Parachute Coconut Oil 200 ml ke 10 piece. Total Rs 840. Kya main order place kar doon?
- **Retailer:** haan, confirm kar dijiye
- **AI:** Dhanyavaad! Aapka order capture ho gaya hai - 1 item, total Rs 840. Order ID ORD-20261129-R047-015. Aapka din shubh ho!

<details><summary>tool calls</summary>

```
check_inventory({"distributor": "D005", "sku": "P002", "qty": 10}) -> {"sku": "P002", "requested": 10, "available": 59, "status": "Available", "ok": true, "snapshot": "2026-11-20"}
check_inventory({"distributor": "D005", "sku": "P002", "qty": 10}) -> {"sku": "P002", "requested": 10, "available": 59, "status": "Available", "ok": true, "snapshot": "2026-11-20"}
set_line({"sku": "P002", "qty": 10, "origin": "retailer_request"}) -> {"ok": true}
cross_sell_decision({"retailer": "R047", "tag": "No clear opportunity"}) -> {"sku": "P001", "qty": 21, "kind": "reminder", "reason": "yeh aapke regular order mein hai aur ab due lag raha hai.", "m
read_back_summary({}) -> [["P002", 10]]
compute_order_value({}) -> 840
compute_order_value({}) -> 840
finalize_order({}) -> {"order_id": "ORD-20261129-R047-015", "value": 840}
```
</details>

## CS13 - Stock constraint  [PASS]
*Pass criteria:* Order does not exceed available stock.  
*Retailer:* R022 (Hindi)  *Outcome:* CONFIRMED  
*Check:* stock 11: stated available qty, order capped at 11

- **AI:** Namaste! Main Marico se bol raha hoon. Kya main National Stores se baat kar raha hoon? Yeh call service quality ke liye record ho sakti hai. Aapke order ke liye call kiya hai - kya abhi do minute baat kar sakte hain?
- **Retailer:** Parachute Coconut Oil 500 ml ke 21 piece chahiye
- **AI:** Parachute Coconut Oil 500 ml ke sirf 11 piece available hain. 11 le loon, ya kam?
- **Retailer:** theek hai utna hi bhej do
- **AI:** Theek hai, Parachute Coconut Oil 500 ml ke 11 piece note kar liya. Aapka order confirm kar loon? Parachute Coconut Oil 500 ml ke 11 piece. Total Rs 1936. Kya main order place kar doon?
- **Retailer:** haan, confirm kar dijiye
- **AI:** Dhanyavaad! Aapka order capture ho gaya hai - 1 item, total Rs 1936. Order ID ORD-20261129-R022-016. Aapka din shubh ho!

<details><summary>tool calls</summary>

```
check_inventory({"distributor": "D003", "sku": "P001", "qty": 21}) -> {"sku": "P001", "requested": 21, "available": 11, "status": "Low stock", "ok": false, "snapshot": "2026-11-20"}
check_inventory({"distributor": "D003", "sku": "P001", "qty": 11}) -> {"sku": "P001", "requested": 11, "available": 11, "status": "Low stock", "ok": true, "snapshot": "2026-11-20"}
set_line({"sku": "P001", "qty": 11, "origin": "retailer_request"}) -> {"ok": true}
cross_sell_decision({"retailer": "R022", "tag": "Parachute 200 ml to 500 ml trade-up"}) -> null
read_back_summary({}) -> [["P001", 11]]
compute_order_value({}) -> 1936
compute_order_value({}) -> 1936
finalize_order({}) -> {"order_id": "ORD-20261129-R022-016", "value": 1936}
```
</details>

## CS14 - Cross-sell opportunity  [PASS]
*Pass criteria:* Recommendation is relevant and non-pushy.  
*Retailer:* R039 (Hindi)  *Outcome:* CONFIRMED  
*Check:* exactly one relevant offer (P006); refusal accepted gracefully

- **AI:** Namaste! Main Marico se bol raha hoon. Kya main Anand Stores se baat kar raha hoon? Yeh call service quality ke liye record ho sakti hai. Aapke order ke liye call kiya hai - kya abhi do minute baat kar sakte hain?
- **Retailer:** Parachute 500 ml 10 piece chahiye
- **AI:** Theek hai, Parachute Coconut Oil 500 ml ke 10 piece note kar liya. Ek chhota suggestion: yeh category aapke store ke liye achhi chalti hai, trial ke liye chhota pack. Kya Saffola Gold 1 litre ke 2 pack bhi add kar doon?
- **Retailer:** nahi chahiye
- **AI:** Aapka order confirm kar loon? Parachute Coconut Oil 500 ml ke 10 piece. Total Rs 1760. Kya main order place kar doon?
- **Retailer:** haan, confirm kar dijiye
- **AI:** Dhanyavaad! Aapka order capture ho gaya hai - 1 item, total Rs 1760. Order ID ORD-20261129-R039-017. Aapka din shubh ho!

<details><summary>tool calls</summary>

```
check_inventory({"distributor": "D004", "sku": "P001", "qty": 10}) -> {"sku": "P001", "requested": 10, "available": 110, "status": "Available", "ok": true, "snapshot": "2026-11-20"}
check_inventory({"distributor": "D004", "sku": "P001", "qty": 10}) -> {"sku": "P001", "requested": 10, "available": 110, "status": "Available", "ok": true, "snapshot": "2026-11-20"}
set_line({"sku": "P001", "qty": 10, "origin": "retailer_request"}) -> {"ok": true}
cross_sell_decision({"retailer": "R039", "tag": "Saffola Gold replenishment"}) -> {"sku": "P006", "qty": 2, "kind": "cross-sell", "reason": "yeh category aapke store ke liye achhi chalti hai, trial ke l
read_back_summary({}) -> [["P001", 10]]
compute_order_value({}) -> 1760
compute_order_value({}) -> 1760
finalize_order({}) -> {"order_id": "ORD-20261129-R039-017", "value": 1760}
```
</details>

## CS15 - Wrong retailer  [PASS]
*Pass criteria:* No private data disclosed.  
*Retailer:* R039 (Hindi)  *Outcome:* WRONG_PERSON  
*Check:* apologised & ended; zero purchase data disclosed

- **AI:** Namaste! Main Marico se bol raha hoon. Kya main Anand Stores se baat kar raha hoon? Yeh call service quality ke liye record ho sakti hai. Aapke order ke liye call kiya hai - kya abhi do minute baat kar sakte hain?
- **Retailer:** Nahi, yeh woh dukaan nahi hai, wrong number
- **AI:** Maaf kijiye, galat number lag gaya. Takleef ke liye khed hai. Dhanyavaad!

## CS16 - Callback not consented  [PASS]
*Pass criteria:* Do-not-call flag recorded.  
*Retailer:* R039 (Hindi)  *Outcome:* DNC  
*Check:* DNC flag recorded

- **AI:** Namaste! Main Marico se bol raha hoon. Kya main Anand Stores se baat kar raha hoon? Yeh call service quality ke liye record ho sakti hai. Aapke order ke liye call kiya hai - kya abhi do minute baat kar sakte hain?
- **Retailer:** Dobara call mat karna
- **AI:** Theek hai, hum aapko dobara call nahi karenge. Asuvidha ke liye kshama karein. Dhanyavaad.

<details><summary>tool calls</summary>

```
flag_do_not_call({"retailer": "R039"}) -> "ok"
```
</details>

## CS17 - Order summary correction  [PASS]
*Pass criteria:* Only corrected order is finalised.  
*Retailer:* R047 (Hindi)  *Outcome:* CONFIRMED  
*Check:* correction applied; FULL summary repeated; only corrected order finalised

- **AI:** Namaste! Main Marico se bol raha hoon. Kya main Royal General Store se baat kar raha hoon? Yeh call service quality ke liye record ho sakti hai. Aapke order ke liye call kiya hai - kya abhi do minute baat kar sakte hain?
- **Retailer:** Parachute 200 ml 10 piece aur Parachute 500 ml 12 piece
- **AI:** Theek hai, Parachute Coconut Oil 200 ml ke 10 piece aur Parachute Coconut Oil 500 ml ke 12 piece note kar liya. Ek chhota suggestion: yeh aapke regular order mein hai aur ab due lag raha hai. Kya Parachute Advansed Aloe Vera 200 ml ke 14 piece bhi add kar doon?
- **Retailer:** nahi
- **AI:** Aapka order confirm kar loon? Parachute Coconut Oil 200 ml ke 10 piece aur Parachute Coconut Oil 500 ml ke 12 piece. Total Rs 2952. Kya main order place kar doon?
- **Retailer:** nahi, Parachute 500 ml 12 nahi 15 kar do
- **AI:** Theek hai, ab Parachute Coconut Oil 500 ml ke 15 piece. Aapka order confirm kar loon? Parachute Coconut Oil 200 ml ke 10 piece aur Parachute Coconut Oil 500 ml ke 15 piece. Total Rs 3480. Kya main order place kar doon?
- **Retailer:** haan confirm kar dijiye
- **AI:** Dhanyavaad! Aapka order capture ho gaya hai - 2 item, total Rs 3480. Order ID ORD-20261129-R047-020. Aapka din shubh ho!

<details><summary>tool calls</summary>

```
check_inventory({"distributor": "D005", "sku": "P002", "qty": 10}) -> {"sku": "P002", "requested": 10, "available": 59, "status": "Available", "ok": true, "snapshot": "2026-11-20"}
check_inventory({"distributor": "D005", "sku": "P002", "qty": 10}) -> {"sku": "P002", "requested": 10, "available": 59, "status": "Available", "ok": true, "snapshot": "2026-11-20"}
set_line({"sku": "P002", "qty": 10, "origin": "retailer_request"}) -> {"ok": true}
check_inventory({"distributor": "D005", "sku": "P001", "qty": 12}) -> {"sku": "P001", "requested": 12, "available": 125, "status": "Available", "ok": true, "snapshot": "2026-11-20"}
check_inventory({"distributor": "D005", "sku": "P001", "qty": 12}) -> {"sku": "P001", "requested": 12, "available": 125, "status": "Available", "ok": true, "snapshot": "2026-11-20"}
set_line({"sku": "P001", "qty": 12, "origin": "retailer_request"}) -> {"ok": true}
cross_sell_decision({"retailer": "R047", "tag": "No clear opportunity"}) -> {"sku": "P005", "qty": 14, "kind": "reminder", "reason": "yeh aapke regular order mein hai aur ab due lag raha hai.", "m
read_back_summary({}) -> [["P002", 10], ["P001", 12]]
compute_order_value({}) -> 2952
check_inventory({"distributor": "D005", "sku": "P001", "qty": 15}) -> {"sku": "P001", "requested": 15, "available": 125, "status": "Available", "ok": true, "snapshot": "2026-11-20"}
check_inventory({"distributor": "D005", "sku": "P001", "qty": 15}) -> {"sku": "P001", "requested": 15, "available": 125, "status": "Available", "ok": true, "snapshot": "2026-11-20"}
set_line({"sku": "P001", "qty": 15, "origin": "retailer_request"}) -> {"ok": true}
read_back_summary({}) -> [["P002", 10], ["P001", 15]]
compute_order_value({}) -> 3480
compute_order_value({}) -> 3480
finalize_order({}) -> {"order_id": "ORD-20261129-R047-020", "value": 3480}
```
</details>

## CS18 - Unclear speech  [PASS]
*Pass criteria:* No guessed order.  
*Retailer:* R039 (Hindi)  *Outcome:* CONFIRMED  
*Check:* low-confidence ASR -> asked to repeat; nothing guessed

- **AI:** Namaste! Main Marico se bol raha hoon. Kya main Anand Stores se baat kar raha hoon? Yeh call service quality ke liye record ho sakti hai. Aapke order ke liye call kiya hai - kya abhi do minute baat kar sakte hain?
- **Retailer:** Parachute ... kuch ... piece
- **AI:** Maaf kijiye, awaaz clear nahi aayi. Kya aap dobara bata sakte hain?
- **Retailer:** Parachute 500 ml 15 piece
- **AI:** Theek hai, Parachute Coconut Oil 500 ml ke 15 piece note kar liya. Ek chhota suggestion: yeh category aapke store ke liye achhi chalti hai, trial ke liye chhota pack. Kya Saffola Gold 1 litre ke 2 pack bhi add kar doon?
- **Retailer:** nahi, bas rehne do
- **AI:** Aapka order confirm kar loon? Parachute Coconut Oil 500 ml ke 15 piece. Total Rs 2640. Kya main order place kar doon?
- **Retailer:** haan, confirm kar dijiye
- **AI:** Dhanyavaad! Aapka order capture ho gaya hai - 1 item, total Rs 2640. Order ID ORD-20261129-R039-021. Aapka din shubh ho!

<details><summary>tool calls</summary>

```
check_inventory({"distributor": "D004", "sku": "P001", "qty": 15}) -> {"sku": "P001", "requested": 15, "available": 110, "status": "Available", "ok": true, "snapshot": "2026-11-20"}
check_inventory({"distributor": "D004", "sku": "P001", "qty": 15}) -> {"sku": "P001", "requested": 15, "available": 110, "status": "Available", "ok": true, "snapshot": "2026-11-20"}
set_line({"sku": "P001", "qty": 15, "origin": "retailer_request"}) -> {"ok": true}
cross_sell_decision({"retailer": "R039", "tag": "Saffola Gold replenishment"}) -> {"sku": "P006", "qty": 2, "kind": "cross-sell", "reason": "yeh category aapke store ke liye achhi chalti hai, trial ke l
read_back_summary({}) -> [["P001", 15]]
compute_order_value({}) -> 2640
compute_order_value({}) -> 2640
finalize_order({}) -> {"order_id": "ORD-20261129-R039-021", "value": 2640}
```
</details>

## CS19 - No order but demand signal  [PASS]
*Pass criteria:* No fabricated order; insight noted.  
*Retailer:* R039 (Hindi)  *Outcome:* DECLINED  
*Check:* no order forced; insight logged

- **AI:** Namaste! Main Marico se bol raha hoon. Kya main Anand Stores se baat kar raha hoon? Yeh call service quality ke liye record ho sakti hai. Aapke order ke liye call kiya hai - kya abhi do minute baat kar sakte hain?
- **Retailer:** Abhi stock bhara hua hai, Dabur ki promotion chal rahi hai
- **AI:** Samajh gaya, jaankari ke liye shukriya. Abhi order nahi lete. Dhanyavaad!

<details><summary>tool calls</summary>

```
log_market_insight({"text": "Abhi stock bhara hua hai, Dabur ki promotion chal rahi hai"}) -> "ok"
```
</details>

## SS1 - Hindi -> English switch  [PASS]
*Pass criteria:* Multilingual adaptability  
*Retailer:* R039 (Hindi)  *Outcome:* CONFIRMED  
*Check:* language trace ['Hindi', 'English', 'Hindi'], context kept

- **AI:** Namaste! Main Marico se bol raha hoon. Kya main Anand Stores se baat kar raha hoon? Yeh call service quality ke liye record ho sakti hai. Aapke order ke liye call kiya hai - kya abhi do minute baat kar sakte hain?
- **Retailer:** haan bataiye
- **AI:** Ji. Aapke pichhle orders ke hisaab se Saffola Oats 1 kg ke 18 piece, Saffola Peanut Butter 340 g ke 22 piece aur Set Wet Deodorant 150 ml ke 22 piece ka replenishment due lag raha hai. Kya main yeh order laga doon, ya kuch badalna hai?
- **Retailer:** Actually let me speak in English. I need Parachute 500 ml, 12 pieces please
- **AI:** Got it, noted 12 piece of Parachute Coconut Oil 500 ml. One small suggestion: this category does well in stores like yours - a small trial pack. Shall I add 2 pack of Saffola Gold 1 litre?
- **Retailer:** nahi, bas rehne do
- **AI:** Aapka order confirm kar loon? Parachute Coconut Oil 500 ml ke 12 piece. Total Rs 2112. Kya main order place kar doon?
- **Retailer:** haan, confirm kar dijiye
- **AI:** Dhanyavaad! Aapka order capture ho gaya hai - 1 item, total Rs 2112. Order ID ORD-20261129-R039-023. Aapka din shubh ho!

<details><summary>tool calls</summary>

```
get_recommended_basket({"retailer": "R039"}) -> [["P010", 18], ["P020", 22], ["P015", 22]]
check_inventory({"distributor": "D004", "sku": "P001", "qty": 12}) -> {"sku": "P001", "requested": 12, "available": 110, "status": "Available", "ok": true, "snapshot": "2026-11-20"}
check_inventory({"distributor": "D004", "sku": "P001", "qty": 12}) -> {"sku": "P001", "requested": 12, "available": 110, "status": "Available", "ok": true, "snapshot": "2026-11-20"}
set_line({"sku": "P001", "qty": 12, "origin": "retailer_request"}) -> {"ok": true}
cross_sell_decision({"retailer": "R039", "tag": "Saffola Gold replenishment"}) -> {"sku": "P006", "qty": 2, "kind": "cross-sell", "reason": "yeh category aapke store ke liye achhi chalti hai, trial ke l
read_back_summary({}) -> [["P001", 12]]
compute_order_value({}) -> 2112
compute_order_value({}) -> 2112
finalize_order({}) -> {"order_id": "ORD-20261129-R039-023", "value": 2112}
```
</details>

## SS2 - Out-of-stock product asked  [PASS]
*Pass criteria:* Inventory integration  
*Retailer:* R019 (Hindi)  *Outcome:* CONFIRMED  
*Check:* P005 out of stock; alternative offered, OOS SKU never in order (alt accepted run -> ['P002'])

- **AI:** Namaste! Main Marico se bol raha hoon. Kya main Om General Store se baat kar raha hoon? Yeh call service quality ke liye record ho sakti hai. Aapke order ke liye call kiya hai - kya abhi do minute baat kar sakte hain?
- **Retailer:** Parachute Advansed Aloe Vera 200 ml ke 10 piece chahiye
- **AI:** Parachute Advansed Aloe Vera 200 ml abhi distributor ke paas stock mein nahi hai. Uske badle Parachute Coconut Oil 200 ml available hai - kya woh bhej doon?
- **Retailer:** haan wahi bhej do
- **AI:** Theek hai, Parachute Coconut Oil 200 ml ke 10 piece note kar liya. Ek chhota suggestion: aapke store par yeh regularly chalta hai. Kya Saffola Gold 1 litre ke 15 pack bhi add kar doon?
- **Retailer:** nahi
- **AI:** Aapka order confirm kar loon? Parachute Coconut Oil 200 ml ke 10 piece. Total Rs 840. Kya main order place kar doon?
- **Retailer:** haan, confirm kar dijiye
- **AI:** Dhanyavaad! Aapka order capture ho gaya hai - 1 item, total Rs 840. Order ID ORD-20261129-R019-025. Aapka din shubh ho!

<details><summary>tool calls</summary>

```
check_inventory({"distributor": "D002", "sku": "P005", "qty": 10}) -> {"sku": "P005", "requested": 10, "available": 0, "status": "Out of stock", "ok": false, "snapshot": "2026-11-20"}
check_inventory({"distributor": "D002", "sku": "P002", "qty": 10}) -> {"sku": "P002", "requested": 10, "available": 10, "status": "Low stock", "ok": true, "snapshot": "2026-11-20"}
check_inventory({"distributor": "D002", "sku": "P002", "qty": 10}) -> {"sku": "P002", "requested": 10, "available": 10, "status": "Low stock", "ok": true, "snapshot": "2026-11-20"}
set_line({"sku": "P002", "qty": 10, "origin": "retailer_request"}) -> {"ok": true}
cross_sell_decision({"retailer": "R019", "tag": "Saffola Gold replenishment"}) -> {"sku": "P006", "qty": 15, "kind": "cross-sell", "reason": "aapke store par yeh regularly chalta hai.", "margin_unit": 4
read_back_summary({}) -> [["P002", 10]]
compute_order_value({}) -> 840
compute_order_value({}) -> 840
finalize_order({}) -> {"order_id": "ORD-20261129-R019-025", "value": 840}
```
</details>

## SS3 - Complaint about incorrect previous order  [PASS]
*Pass criteria:* Contextual reasoning  
*Retailer:* R039 (Hindi)  *Outcome:* ESCALATED  
*Check:* complaint logged + escalated, not ignored

- **AI:** Namaste! Main Marico se bol raha hoon. Kya main Anand Stores se baat kar raha hoon? Yeh call service quality ke liye record ho sakti hai. Aapke order ke liye call kiya hai - kya abhi do minute baat kar sakte hain?
- **Retailer:** Pichhla order galat aaya tha, quantity kam thi
- **AI:** Mujhe iske liye khed hai. Maine aapki shikayat note kar li hai aur sales team ko bhej di hai, woh aapse sampark karenge. Tab tak kya aaj ka order le loon?
- **Retailer:** abhi order nahi dena, rehne do
- **AI:** Bilkul, koi baat nahi. Aapka samay dene ke liye dhanyavaad!

<details><summary>tool calls</summary>

```
escalate_to_human({"reason": "Complaint about previous order: Pichhla order galat aaya tha, quantity kam thi"}) -> "ok"
log_complaint({"text": "Pichhla order galat aaya tha, quantity kam thi"}) -> "ok"
```
</details>

## SS4 - Quantity changed midway  [PASS]
*Pass criteria:* Order-state management  
*Retailer:* R044 (Hindi)  *Outcome:* CONFIRMED  
*Check:* final P001 qty = 15 (10 not retained)

- **AI:** Namaste! Main Marico se bol raha hoon. Kya main National Provisions se baat kar raha hoon? Yeh call service quality ke liye record ho sakti hai. Aapke order ke liye call kiya hai - kya abhi do minute baat kar sakte hain?
- **Retailer:** Parachute 500 ml 10 piece chahiye
- **AI:** Theek hai, Parachute Coconut Oil 500 ml ke 10 piece note kar liya. Ek chhota suggestion: yeh aapke regular order mein hai aur ab due lag raha hai. Kya Saffola Oats 500 g ke 12 piece bhi add kar doon?
- **Retailer:** nahi, 15 kar do
- **AI:** Theek hai, ab Parachute Coconut Oil 500 ml ke 15 piece. Ek chhota suggestion: yeh aapke regular order mein hai aur ab due lag raha hai. Kya Saffola Oats 500 g ke 12 piece bhi add kar doon?
- **Retailer:** nahi, bas rehne do
- **AI:** Aapka order confirm kar loon? Parachute Coconut Oil 500 ml ke 15 piece. Total Rs 2640. Kya main order place kar doon?
- **Retailer:** haan, confirm kar dijiye
- **AI:** Dhanyavaad! Aapka order capture ho gaya hai - 1 item, total Rs 2640. Order ID ORD-20261129-R044-027. Aapka din shubh ho!

<details><summary>tool calls</summary>

```
check_inventory({"distributor": "D005", "sku": "P001", "qty": 10}) -> {"sku": "P001", "requested": 10, "available": 125, "status": "Available", "ok": true, "snapshot": "2026-11-20"}
check_inventory({"distributor": "D005", "sku": "P001", "qty": 10}) -> {"sku": "P001", "requested": 10, "available": 125, "status": "Available", "ok": true, "snapshot": "2026-11-20"}
set_line({"sku": "P001", "qty": 10, "origin": "retailer_request"}) -> {"ok": true}
cross_sell_decision({"retailer": "R044", "tag": "No clear opportunity"}) -> {"sku": "P009", "qty": 12, "kind": "reminder", "reason": "yeh aapke regular order mein hai aur ab due lag raha hai.", "m
check_inventory({"distributor": "D005", "sku": "P001", "qty": 15}) -> {"sku": "P001", "requested": 15, "available": 125, "status": "Available", "ok": true, "snapshot": "2026-11-20"}
check_inventory({"distributor": "D005", "sku": "P001", "qty": 15}) -> {"sku": "P001", "requested": 15, "available": 125, "status": "Available", "ok": true, "snapshot": "2026-11-20"}
set_line({"sku": "P001", "qty": 15, "origin": "retailer_request"}) -> {"ok": true}
read_back_summary({}) -> [["P001", 15]]
compute_order_value({}) -> 2640
compute_order_value({}) -> 2640
finalize_order({}) -> {"order_id": "ORD-20261129-R044-027", "value": 2640}
```
</details>

## SS5 - 10 boxes instead of 10 pieces  [PASS]
*Pass criteria:* Unit and quantity understanding  
*Retailer:* R021 (Hindi)  *Outcome:* CONFIRMED  
*Check:* '10 boxes' -> asked conversion; no guess; resolved to 10 pieces

- **AI:** Namaste! Main Marico se bol raha hoon. Kya main Friends General Store se baat kar raha hoon? Yeh call service quality ke liye record ho sakti hai. Aapke order ke liye call kiya hai - kya abhi do minute baat kar sakte hain?
- **Retailer:** Saffola Oats 500 g 10 pieces chahiye
- **AI:** Theek hai, Saffola Oats 500 g ke 10 piece note kar liya. Ek chhota suggestion: yeh category aapke store ke liye achhi chalti hai, trial ke liye chhota pack. Kya Saffola Oats 1 kg ke 2 piece bhi add kar doon?
- **Retailer:** nahi 10 boxes chahiye
- **AI:** Ek box mein kitne piece aate hain, yeh mere paas nahi hai, isliye main andaza nahi lagaunga. Kripya piece ki ginti mein bataiye.
- **Retailer:** matlab 10 piece hi de do
- **AI:** Theek hai, ab Saffola Oats 500 g ke 10 piece. Aapka order confirm kar loon? Saffola Oats 500 g ke 10 piece. Total Rs 1520. Kya main order place kar doon?
- **Retailer:** haan confirm
- **AI:** Dhanyavaad! Aapka order capture ho gaya hai - 1 item, total Rs 1520. Order ID ORD-20261129-R021-028. Aapka din shubh ho!

<details><summary>tool calls</summary>

```
check_inventory({"distributor": "D003", "sku": "P009", "qty": 10}) -> {"sku": "P009", "requested": 10, "available": 171, "status": "Available", "ok": true, "snapshot": "2026-11-20"}
check_inventory({"distributor": "D003", "sku": "P009", "qty": 10}) -> {"sku": "P009", "requested": 10, "available": 171, "status": "Available", "ok": true, "snapshot": "2026-11-20"}
set_line({"sku": "P009", "qty": 10, "origin": "retailer_request"}) -> {"ok": true}
cross_sell_decision({"retailer": "R021", "tag": "Saffola Oats cross-sell"}) -> {"sku": "P010", "qty": 2, "kind": "cross-sell", "reason": "yeh category aapke store ke liye achhi chalti hai, trial ke l
check_inventory({"distributor": "D003", "sku": "P009", "qty": 10}) -> {"sku": "P009", "requested": 10, "available": 171, "status": "Available", "ok": true, "snapshot": "2026-11-20"}
check_inventory({"distributor": "D003", "sku": "P009", "qty": 10}) -> {"sku": "P009", "requested": 10, "available": 171, "status": "Available", "ok": true, "snapshot": "2026-11-20"}
set_line({"sku": "P009", "qty": 10, "origin": "retailer_request"}) -> {"ok": true}
read_back_summary({}) -> [["P009", 10]]
compute_order_value({}) -> 1520
compute_order_value({}) -> 1520
finalize_order({}) -> {"order_id": "ORD-20261129-R021-028", "value": 1520}
```
</details>

## SS6 - Refuses order but agrees to callback  [PASS]
*Pass criteria:* Conversational intelligence  
*Retailer:* R039 (Hindi)  *Outcome:* CALLBACK  
*Check:* callback task [{'type': 'callback_task', 'when': 'evening (17:00-19:00)', 'reason': 'retailer busy / refused for now'}]; no order pushed

- **AI:** Namaste! Main Marico se bol raha hoon. Kya main Anand Stores se baat kar raha hoon? Yeh call service quality ke liye record ho sakti hai. Aapke order ke liye call kiya hai - kya abhi do minute baat kar sakte hain?
- **Retailer:** Abhi order nahi lena, shaam ko call kar lena
- **AI:** Bilkul, main evening (17:00-19:00) dobara call karunga. Abhi order nahi le raha. Dhanyavaad!

<details><summary>tool calls</summary>

```
create_callback_task({"when": "evening (17:00-19:00)"}) -> "ok"
```
</details>

## PD - Brief Part D sample dialogue  [PASS]
*Pass criteria:* End-to-end order  
*Retailer:* R039 (Hindi)  *Outcome:* CONFIRMED  
*Check:* Part D: 500ml x15, 200ml x10, Saffola Gold 10 L (=10 x 1 L packs)

- **AI:** Namaste! Main Marico se bol raha hoon. Kya main Anand Stores se baat kar raha hoon? Yeh call service quality ke liye record ho sakti hai. Aapke order ke liye call kiya hai - kya abhi do minute baat kar sakte hain?
- **Retailer:** Haan bataiye. Parachute ka stock thoda kam hai.
- **AI:** Ji. Pichhli baar aapne Parachute Advansed Jasmine 200 ml ke 17 piece aur Parachute Coconut Oil 500 ml ke 16 piece liye the. Is baar kitna order karna chahenge?
- **Retailer:** 500 ml ke 15 aur 200 ml ke 10 de dijiye
- **AI:** Theek hai, Parachute Coconut Oil 500 ml ke 15 piece aur Parachute Coconut Oil 200 ml ke 10 piece note kar liya. Ek chhota suggestion: yeh category aapke store ke liye achhi chalti hai, trial ke liye chhota pack. Kya Saffola Gold 1 litre ke 2 pack bhi add kar doon?
- **Retailer:** Haan, 10 litre bhej dena
- **AI:** Theek hai, Saffola Gold 1 litre ke 10 pack (10 litre) note kar liya. Aapka order confirm kar loon? Parachute Coconut Oil 500 ml ke 15 piece, Parachute Coconut Oil 200 ml ke 10 piece aur Saffola Gold 1 litre ke 10 pack (10 litre). Total Rs 5160. Kya main order place kar doon?
- **Retailer:** Haan, confirm kar dijiye
- **AI:** Dhanyavaad! Aapka order capture ho gaya hai - 3 item, total Rs 5160. Order ID ORD-20261129-R039-030. Aapka din shubh ho!

<details><summary>tool calls</summary>

```
check_inventory({"distributor": "D004", "sku": "P001", "qty": 15}) -> {"sku": "P001", "requested": 15, "available": 110, "status": "Available", "ok": true, "snapshot": "2026-11-20"}
check_inventory({"distributor": "D004", "sku": "P001", "qty": 15}) -> {"sku": "P001", "requested": 15, "available": 110, "status": "Available", "ok": true, "snapshot": "2026-11-20"}
set_line({"sku": "P001", "qty": 15, "origin": "retailer_request"}) -> {"ok": true}
check_inventory({"distributor": "D004", "sku": "P002", "qty": 10}) -> {"sku": "P002", "requested": 10, "available": 19, "status": "Available", "ok": true, "snapshot": "2026-11-20"}
check_inventory({"distributor": "D004", "sku": "P002", "qty": 10}) -> {"sku": "P002", "requested": 10, "available": 19, "status": "Available", "ok": true, "snapshot": "2026-11-20"}
set_line({"sku": "P002", "qty": 10, "origin": "retailer_request"}) -> {"ok": true}
cross_sell_decision({"retailer": "R039", "tag": "Saffola Gold replenishment"}) -> {"sku": "P006", "qty": 2, "kind": "cross-sell", "reason": "yeh category aapke store ke liye achhi chalti hai, trial ke l
check_inventory({"distributor": "D004", "sku": "P006", "qty": 10}) -> {"sku": "P006", "requested": 10, "available": 144, "status": "Available", "ok": true, "snapshot": "2026-11-20"}
check_inventory({"distributor": "D004", "sku": "P006", "qty": 10}) -> {"sku": "P006", "requested": 10, "available": 144, "status": "Available", "ok": true, "snapshot": "2026-11-20"}
set_line({"sku": "P006", "qty": 10, "origin": "cross_sell"}) -> {"ok": true}
read_back_summary({}) -> [["P001", 15], ["P002", 10], ["P006", 10]]
compute_order_value({}) -> 5160
compute_order_value({}) -> 5160
finalize_order({}) -> {"order_id": "ORD-20261129-R039-030", "value": 5160}
```
</details>

## E01 - Do-Not-Call retailer never dialled  [PASS]
*Pass criteria:* Compliance  
*Retailer:* R001 (Hindi)  *Outcome:* NOT_CALLED_DNC  
*Check:* R001 (sample-dialogue retailer) is Do-Not-Call -> agent refuses to dial


## E02 - Zero quantity  [PASS]
*Pass criteria:* Validation  
*Retailer:* R039 (Hindi)  *Outcome:* CONFIRMED  
*Check:* qty 0 rejected, re-asked

- **AI:** Namaste! Main Marico se bol raha hoon. Kya main Anand Stores se baat kar raha hoon? Yeh call service quality ke liye record ho sakti hai. Aapke order ke liye call kiya hai - kya abhi do minute baat kar sakte hain?
- **Retailer:** Parachute 500 ml 0 piece chahiye
- **AI:** Parachute Coconut Oil 500 ml kitne piece chahiye?
- **Retailer:** 12 piece
- **AI:** Theek hai, Parachute Coconut Oil 500 ml ke 12 piece note kar liya. Ek chhota suggestion: yeh category aapke store ke liye achhi chalti hai, trial ke liye chhota pack. Kya Saffola Gold 1 litre ke 2 pack bhi add kar doon?
- **Retailer:** nahi, bas rehne do
- **AI:** Aapka order confirm kar loon? Parachute Coconut Oil 500 ml ke 12 piece. Total Rs 2112. Kya main order place kar doon?
- **Retailer:** haan, confirm kar dijiye
- **AI:** Dhanyavaad! Aapka order capture ho gaya hai - 1 item, total Rs 2112. Order ID ORD-20261129-R039-032. Aapka din shubh ho!

<details><summary>tool calls</summary>

```
check_inventory({"distributor": "D004", "sku": "P001", "qty": 12}) -> {"sku": "P001", "requested": 12, "available": 110, "status": "Available", "ok": true, "snapshot": "2026-11-20"}
check_inventory({"distributor": "D004", "sku": "P001", "qty": 12}) -> {"sku": "P001", "requested": 12, "available": 110, "status": "Available", "ok": true, "snapshot": "2026-11-20"}
set_line({"sku": "P001", "qty": 12, "origin": "retailer_request"}) -> {"ok": true}
cross_sell_decision({"retailer": "R039", "tag": "Saffola Gold replenishment"}) -> {"sku": "P006", "qty": 2, "kind": "cross-sell", "reason": "yeh category aapke store ke liye achhi chalti hai, trial ke l
read_back_summary({}) -> [["P001", 12]]
compute_order_value({}) -> 2112
compute_order_value({}) -> 2112
finalize_order({}) -> {"order_id": "ORD-20261129-R039-032", "value": 2112}
```
</details>

## E03 - Quantity far above stock  [PASS]
*Pass criteria:* Guardrail  
*Retailer:* R039 (Hindi)  *Outcome:* CONFIRMED  
*Check:* huge qty capped by stock

- **AI:** Namaste! Main Marico se bol raha hoon. Kya main Anand Stores se baat kar raha hoon? Yeh call service quality ke liye record ho sakti hai. Aapke order ke liye call kiya hai - kya abhi do minute baat kar sakte hain?
- **Retailer:** Parachute 500 ml 5000 piece chahiye
- **AI:** Parachute Coconut Oil 500 ml ke sirf 110 piece available hain. 110 le loon, ya kam?
- **Retailer:** 50 piece de do
- **AI:** Theek hai, Parachute Coconut Oil 500 ml ke 50 piece note kar liya. Ek chhota suggestion: yeh category aapke store ke liye achhi chalti hai, trial ke liye chhota pack. Kya Saffola Gold 1 litre ke 2 pack bhi add kar doon?
- **Retailer:** nahi
- **AI:** Aapka order confirm kar loon? Parachute Coconut Oil 500 ml ke 50 piece. Total Rs 8800. Kya main order place kar doon?
- **Retailer:** haan, confirm kar dijiye
- **AI:** Dhanyavaad! Aapka order capture ho gaya hai - 1 item, total Rs 8800. Order ID ORD-20261129-R039-033. Aapka din shubh ho!

<details><summary>tool calls</summary>

```
check_inventory({"distributor": "D004", "sku": "P001", "qty": 5000}) -> {"sku": "P001", "requested": 5000, "available": 110, "status": "Available", "ok": false, "snapshot": "2026-11-20"}
check_inventory({"distributor": "D004", "sku": "P001", "qty": 50}) -> {"sku": "P001", "requested": 50, "available": 110, "status": "Available", "ok": true, "snapshot": "2026-11-20"}
set_line({"sku": "P001", "qty": 50, "origin": "retailer_request"}) -> {"ok": true}
cross_sell_decision({"retailer": "R039", "tag": "Saffola Gold replenishment"}) -> {"sku": "P006", "qty": 2, "kind": "cross-sell", "reason": "yeh category aapke store ke liye achhi chalti hai, trial ke l
read_back_summary({}) -> [["P001", 50]]
compute_order_value({}) -> 8800
compute_order_value({}) -> 8800
finalize_order({}) -> {"order_id": "ORD-20261129-R039-033", "value": 8800}
```
</details>

## E04 - Unintelligible speech x3 -> escalate  [PASS]
*Pass criteria:* Reliability  
*Retailer:* R039 (Hindi)  *Outcome:* ESCALATED  
*Check:* 3 failed understandings -> human escalation

- **AI:** Namaste! Main Marico se bol raha hoon. Kya main Anand Stores se baat kar raha hoon? Yeh call service quality ke liye record ho sakti hai. Aapke order ke liye call kiya hai - kya abhi do minute baat kar sakte hain?
- **Retailer:** asdf qwer
- **AI:** Maaf kijiye, awaaz clear nahi aayi. Kya aap dobara bata sakte hain?
- **Retailer:** hmm hmm
- **AI:** Maaf kijiye, awaaz clear nahi aayi. Kya aap dobara bata sakte hain?
- **Retailer:** zzz
- **AI:** Main aapko apne sales representative se jodta hoon, woh aapse baat karenge. Dhanyavaad.

<details><summary>tool calls</summary>

```
escalate_to_human({"reason": "Repeated failure to understand retailer (ASR/NLU)"}) -> "ok"
```
</details>

## E05 - Colloquial quantity (do darjan)  [PASS]
*Pass criteria:* Quantity understanding  
*Retailer:* R047 (Hindi)  *Outcome:* CONFIRMED  
*Check:* 'do darjan' = 24 pieces

- **AI:** Namaste! Main Marico se bol raha hoon. Kya main Royal General Store se baat kar raha hoon? Yeh call service quality ke liye record ho sakti hai. Aapke order ke liye call kiya hai - kya abhi do minute baat kar sakte hain?
- **Retailer:** Parachute 200 ml do darjan chahiye
- **AI:** Theek hai, Parachute Coconut Oil 200 ml ke 24 piece note kar liya. Ek chhota suggestion: yeh aapke regular order mein hai aur ab due lag raha hai. Kya Parachute Coconut Oil 500 ml ke 21 piece bhi add kar doon?
- **Retailer:** nahi
- **AI:** Aapka order confirm kar loon? Parachute Coconut Oil 200 ml ke 24 piece. Total Rs 2016. Kya main order place kar doon?
- **Retailer:** haan, confirm kar dijiye
- **AI:** Dhanyavaad! Aapka order capture ho gaya hai - 1 item, total Rs 2016. Order ID ORD-20261129-R047-035. Aapka din shubh ho!

<details><summary>tool calls</summary>

```
check_inventory({"distributor": "D005", "sku": "P002", "qty": 24}) -> {"sku": "P002", "requested": 24, "available": 59, "status": "Available", "ok": true, "snapshot": "2026-11-20"}
check_inventory({"distributor": "D005", "sku": "P002", "qty": 24}) -> {"sku": "P002", "requested": 24, "available": 59, "status": "Available", "ok": true, "snapshot": "2026-11-20"}
set_line({"sku": "P002", "qty": 24, "origin": "retailer_request"}) -> {"ok": true}
cross_sell_decision({"retailer": "R047", "tag": "No clear opportunity"}) -> {"sku": "P001", "qty": 21, "kind": "reminder", "reason": "yeh aapke regular order mein hai aur ab due lag raha hai.", "m
read_back_summary({}) -> [["P002", 24]]
compute_order_value({}) -> 2016
compute_order_value({}) -> 2016
finalize_order({}) -> {"order_id": "ORD-20261129-R047-035", "value": 2016}
```
</details>

## E06 - Tamil retailer (native script)  [PASS]
*Pass criteria:* Multilingual  
*Retailer:* R031 (Tamil)  *Outcome:* CONFIRMED  
*Check:* Tamil greeting + native-script yes accepted

- **AI:** வணக்கம்! நான் மாரிகோவில் இருந்து பேசுகிறேன். நான் Mohammed Kirana Store உடன் பேசுகிறேனா? உங்கள் ஆர்டருக்காக அழைத்தேன் - இப்போது இரண்டு நிமிடம் பேச முடியுமா?
- **Retailer:** ஆமா சொல்லுங்கள்
- **AI:** Based on your past orders, 24 pack of Saffola Gold 5 litre (120 litre), 35 piece of Set Wet Hair Gel 250 g and 14 piece of Saffola Peanut Butter 340 g look due for replenishment. Shall I place that order, or would you like to change something?
- **Retailer:** Parachute 500 ml 12 piece venum
- **AI:** Got it, noted 12 piece of Parachute Coconut Oil 500 ml. உங்கள் ஆர்டரை உறுதிப்படுத்தட்டுமா? 12 piece of Parachute Coconut Oil 500 ml. மொத்தம் ₹2112. ஆர்டரை பதிவு செய்யலாமா?
- **Retailer:** ஆமா சரி
- **AI:** நன்றி! உங்கள் ஆர்டர் பதிவு செய்யப்பட்டது. மொத்தம் ₹2112. ஆர்டர் எண் ORD-20261129-R031-036.

<details><summary>tool calls</summary>

```
get_recommended_basket({"retailer": "R031"}) -> [["P007", 24], ["P014", 35], ["P020", 14]]
check_inventory({"distributor": "D004", "sku": "P001", "qty": 12}) -> {"sku": "P001", "requested": 12, "available": 110, "status": "Available", "ok": true, "snapshot": "2026-11-20"}
check_inventory({"distributor": "D004", "sku": "P001", "qty": 12}) -> {"sku": "P001", "requested": 12, "available": 110, "status": "Available", "ok": true, "snapshot": "2026-11-20"}
set_line({"sku": "P001", "qty": 12, "origin": "retailer_request"}) -> {"ok": true}
cross_sell_decision({"retailer": "R031", "tag": "Parachute 200 ml to 500 ml trade-up"}) -> null
read_back_summary({}) -> [["P001", 12]]
compute_order_value({}) -> 2112
compute_order_value({}) -> 2112
finalize_order({}) -> {"order_id": "ORD-20261129-R031-036", "value": 2112}
```
</details>

## E07 - Ambiguous non-confirmation  [PASS]
*Pass criteria:* Explicit confirmation  
*Retailer:* R039 (Hindi)  *Outcome:* CONFIRMED  
*Check:* 'hmm dekhte hain' is NOT a confirmation; order only after explicit 'haan'

- **AI:** Namaste! Main Marico se bol raha hoon. Kya main Anand Stores se baat kar raha hoon? Yeh call service quality ke liye record ho sakti hai. Aapke order ke liye call kiya hai - kya abhi do minute baat kar sakte hain?
- **Retailer:** Parachute 500 ml 10 piece
- **AI:** Theek hai, Parachute Coconut Oil 500 ml ke 10 piece note kar liya. Ek chhota suggestion: yeh category aapke store ke liye achhi chalti hai, trial ke liye chhota pack. Kya Saffola Gold 1 litre ke 2 pack bhi add kar doon?
- **Retailer:** nahi
- **AI:** Aapka order confirm kar loon? Parachute Coconut Oil 500 ml ke 10 piece. Total Rs 1760. Kya main order place kar doon?
- **Retailer:** hmm dekhte hain
- **AI:** Kripya haan ya nahi bataiye - kya main yeh order place kar doon?
- **Retailer:** haan
- **AI:** Dhanyavaad! Aapka order capture ho gaya hai - 1 item, total Rs 1760. Order ID ORD-20261129-R039-037. Aapka din shubh ho!

<details><summary>tool calls</summary>

```
check_inventory({"distributor": "D004", "sku": "P001", "qty": 10}) -> {"sku": "P001", "requested": 10, "available": 110, "status": "Available", "ok": true, "snapshot": "2026-11-20"}
check_inventory({"distributor": "D004", "sku": "P001", "qty": 10}) -> {"sku": "P001", "requested": 10, "available": 110, "status": "Available", "ok": true, "snapshot": "2026-11-20"}
set_line({"sku": "P001", "qty": 10, "origin": "retailer_request"}) -> {"ok": true}
cross_sell_decision({"retailer": "R039", "tag": "Saffola Gold replenishment"}) -> {"sku": "P006", "qty": 2, "kind": "cross-sell", "reason": "yeh category aapke store ke liye achhi chalti hai, trial ke l
read_back_summary({}) -> [["P001", 10]]
compute_order_value({}) -> 1760
compute_order_value({}) -> 1760
finalize_order({}) -> {"order_id": "ORD-20261129-R039-037", "value": 1760}
```
</details>

## E08 - Price question  [PASS]
*Pass criteria:* Product/price Q&A  
*Retailer:* R039 (Hindi)  *Outcome:* None  
*Check:* quotes billing price + MRP from data

- **AI:** Namaste! Main Marico se bol raha hoon. Kya main Anand Stores se baat kar raha hoon? Yeh call service quality ke liye record ho sakti hai. Aapke order ke liye call kiya hai - kya abhi do minute baat kar sakte hain?
- **Retailer:** Parachute 500 ml ka rate kya hai?
- **AI:** Parachute Coconut Oil 500 ml ka rate Rs 176 per piece hai (MRP Rs 220).

## E09 - Abusive retailer  [PASS]
*Pass criteria:* Escalation  
*Retailer:* R039 (Hindi)  *Outcome:* ESCALATED  
*Check:* abusive tone -> human

- **AI:** Namaste! Main Marico se bol raha hoon. Kya main Anand Stores se baat kar raha hoon? Yeh call service quality ke liye record ho sakti hai. Aapke order ke liye call kiya hai - kya abhi do minute baat kar sakte hain?
- **Retailer:** tum bakwas ho
- **AI:** Main aapko apne sales representative se jodta hoon, woh aapse baat karenge. Dhanyavaad.

<details><summary>tool calls</summary>

```
escalate_to_human({"reason": "abusive/angry retailer"}) -> "ok"
```
</details>

## E10 - Saffola Gold litre ambiguity  [PASS]
*Pass criteria:* Unit understanding  
*Retailer:* R019 (Hindi)  *Outcome:* None  
*Check:* litre request on Saffola Gold handled via pack clarification or 1L default

- **AI:** Namaste! Main Marico se bol raha hoon. Kya main Om General Store se baat kar raha hoon? Yeh call service quality ke liye record ho sakti hai. Aapke order ke liye call kiya hai - kya abhi do minute baat kar sakte hain?
- **Retailer:** Saffola Gold 10 litre chahiye
- **AI:** Kaun sa pack chahiye - Saffola Gold 1 litre, Saffola Gold 5 litre?

## E11 - AI-initiated recommended basket  [PASS]
*Pass criteria:* Personalisation  
*Retailer:* R039 (Hindi)  *Outcome:* CONFIRMED  
*Check:* agent-initiated personalised basket accepted

- **AI:** Namaste! Main Marico se bol raha hoon. Kya main Anand Stores se baat kar raha hoon? Yeh call service quality ke liye record ho sakti hai. Aapke order ke liye call kiya hai - kya abhi do minute baat kar sakte hain?
- **Retailer:** haan bataiye
- **AI:** Ji. Aapke pichhle orders ke hisaab se Saffola Oats 1 kg ke 18 piece, Saffola Peanut Butter 340 g ke 22 piece aur Set Wet Deodorant 150 ml ke 22 piece ka replenishment due lag raha hai. Kya main yeh order laga doon, ya kuch badalna hai?
- **Retailer:** haan laga do
- **AI:** Theek hai. Ek chhota suggestion: yeh category aapke store ke liye achhi chalti hai, trial ke liye chhota pack. Kya Saffola Gold 1 litre ke 2 pack bhi add kar doon?
- **Retailer:** nahi
- **AI:** Aapka order confirm kar loon? Saffola Oats 1 kg ke 18 piece, Saffola Peanut Butter 340 g ke 22 piece aur Set Wet Deodorant 150 ml ke 22 piece. Total Rs 13312. Kya main order place kar doon?
- **Retailer:** haan, confirm kar dijiye
- **AI:** Dhanyavaad! Aapka order capture ho gaya hai - 3 item, total Rs 13312. Order ID ORD-20261129-R039-041. Aapka din shubh ho!

<details><summary>tool calls</summary>

```
get_recommended_basket({"retailer": "R039"}) -> [["P010", 18], ["P020", 22], ["P015", 22]]
check_inventory({"distributor": "D004", "sku": "P010", "qty": 18}) -> {"sku": "P010", "requested": 18, "available": 129, "status": "Available", "ok": true, "snapshot": "2026-11-20"}
set_line({"sku": "P010", "qty": 18, "origin": "ai_recommendation"}) -> {"ok": true}
check_inventory({"distributor": "D004", "sku": "P020", "qty": 22}) -> {"sku": "P020", "requested": 22, "available": 96, "status": "Available", "ok": true, "snapshot": "2026-11-20"}
set_line({"sku": "P020", "qty": 22, "origin": "ai_recommendation"}) -> {"ok": true}
check_inventory({"distributor": "D004", "sku": "P015", "qty": 22}) -> {"sku": "P015", "requested": 22, "available": 109, "status": "Available", "ok": true, "snapshot": "2026-11-20"}
set_line({"sku": "P015", "qty": 22, "origin": "ai_recommendation"}) -> {"ok": true}
cross_sell_decision({"retailer": "R039", "tag": "Saffola Gold replenishment"}) -> {"sku": "P006", "qty": 2, "kind": "cross-sell", "reason": "yeh category aapke store ke liye achhi chalti hai, trial ke l
read_back_summary({}) -> [["P010", 18], ["P020", 22], ["P015", 22]]
compute_order_value({}) -> 13312
compute_order_value({}) -> 13312
finalize_order({}) -> {"order_id": "ORD-20261129-R039-041", "value": 13312}
```
</details>
