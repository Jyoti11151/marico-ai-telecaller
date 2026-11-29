# Data-quality audit

- **INFO** - Retailers=100, SKUs=20, history rows=1000, inventory rows=200, scenarios=19
- **WARN** - README says 100 inventory rows; workbook has 200 (10 distributors x 20 SKUs) - used all rows
- **WARN** - README says 20 scenarios; workbook has 19 - tested all 19
- **INFO** - Nulls per sheet: README=0, Retailer_Master=0, Product_Master=0, Purchase_History=0, Distributor_Inventory=0, Retailer_Preferences=0, Call_Scenarios=0
- **INFO** - Order_Date + Days_Since_Last_Order = ['2026-11-20'] for all rows -> history is as of 2026-11-20; inventory snapshot dated ['2026-11-20']
- **INFO** - Orphan SKU ids in history: none
- **WARN** - 20 retailer names are NOT unique (e.g. Anand Traders, Balaji Traders, Patel General Store) -> identity must use Retailer_ID / Synthetic_Contact_ID, never name alone
- **WARN** - 3 retailers are Do-Not-Call: R001, R025, R082; includes R001 'Sharma Traders' - the retailer in the brief's sample dialogue. Agent refuses to dial them
- **WARN** - 80 of 1000 history rows (8%) are for SKUs with ZERO stock at the retailer's distributor; 174 rows had last-order qty > current stock -> recommender must stock-cap
- **WARN** - Saffola Gold exists as 1 L (P006) and 5 L (P007); README: 10 litres = 10 units of 1 L. Agent defaults litres->1 L packs and reads the pack back
- **WARN** - No box/carton-to-unit conversion supplied anywhere -> agent must ask, never guess (CS07)
- **INFO** - Billing price / MRP = 0.80-0.80 for all SKUs (retailer margin ~20% of MRP)
- **WARN** - Typical_Order_Value (mean INR 6,336) vs Estimated_Monthly_Sales (mean INR 124,698) -> ~20 orders/month if single-channel; inconsistent with Purchase_Frequency (~18 days) so sales likely include other channels/brands. The business case therefore uses Typical_Order_Value (not Monthly_Sales) as the Marico order size
- **INFO** - Language mismatches between Retailer_Master and Retailer_Preferences: 0
- **INFO** - Phone numbers are TEST-xxxx placeholders; no real dialling anywhere in this repo
