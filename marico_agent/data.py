"""Data layer: loads the synthetic workbook, runs a data-quality audit, exposes lookups."""
import pandas as pd
from . import config

class Data:
    def __init__(self, path=None):
        x = pd.read_excel(path or config.XLSX, sheet_name=None)
        self.raw = x
        self.prod = x["Product_Master"].set_index("SKU_ID")
        r = x["Retailer_Master"].merge(
            x["Retailer_Preferences"].drop(columns=["Preferred_Language"]), on="Retailer_ID")
        self.ret = r.set_index("Retailer_ID")
        self.by_contact = {row.Synthetic_Contact_ID: rid for rid, row in self.ret.iterrows()}
        self.hist = x["Purchase_History"]
        inv = x["Distributor_Inventory"]
        self.inv = {(a, b): (int(c), d, str(e)[:10]) for a, b, c, d, e in
                    inv[["Distributor_ID", "SKU_ID", "Available_Stock_Units", "Stock_Status", "Last_Updated"]].itertuples(index=False)}
        self.scen = x["Call_Scenarios"]

    # ---- lookups
    def retailer(self, rid): return self.ret.loc[rid]
    def stock(self, dist, sku): return self.inv.get((dist, sku), (0, "Unknown", None))
    def history(self, rid): return self.hist[self.hist.Retailer_ID == rid]
    def price(self, sku): return int(self.prod.loc[sku, "Distributor_Billing_Price_INR"])
    def mrp(self, sku): return int(self.prod.loc[sku, "MRP_INR"])
    def unit(self, sku): return str(self.prod.loc[sku, "Selling_Unit"])
    def label(self, sku):
        p = self.prod.loc[sku]
        return f"{p.Product_Name} {p.Pack_Size}"

    def audit(self):
        """Data-quality audit -> list of findings (dict)."""
        x, f = self.raw, []
        def add(sev, msg): f.append({"severity": sev, "finding": msg})
        add("info", f"Retailers={len(self.ret)}, SKUs={len(self.prod)}, history rows={len(self.hist)}, inventory rows={len(self.inv)}, scenarios={len(self.scen)}")
        if len(self.inv) != 100: add("warn", f"README says 100 inventory rows; workbook has {len(self.inv)} (10 distributors x 20 SKUs) - used all rows")
        if len(self.scen) != 20: add("warn", f"README says 20 scenarios; workbook has {len(self.scen)} - tested all {len(self.scen)}")
        add("info", "Nulls per sheet: " + ", ".join(f"{k}={int(v.isna().sum().sum())}" for k, v in x.items()))
        h = self.hist.copy()
        h["asof_date"] = (pd.to_datetime(h.Order_Date) + pd.to_timedelta(h.Days_Since_Last_Order, "D")).dt.strftime("%Y-%m-%d")
        add("info", f"Order_Date + Days_Since_Last_Order = {sorted(h["asof_date"].unique())} for all rows -> history is as of {config.AS_OF}; inventory snapshot dated {sorted({v[2] for v in self.inv.values()})}")
        orphan = set(h.SKU_ID) - set(self.prod.index)
        add("info" if not orphan else "error", f"Orphan SKU ids in history: {sorted(orphan) or 'none'}")
        dups = self.ret.Retailer_Name[self.ret.Retailer_Name.duplicated(keep=False)].unique()
        add("warn", f"{len(dups)} retailer names are NOT unique (e.g. {', '.join(dups[:3])}) -> identity must use Retailer_ID / Synthetic_Contact_ID, never name alone")
        dnc = self.ret[self.ret.Do_Not_Call_Flag == "Yes"]
        add("warn", f"{len(dnc)} retailers are Do-Not-Call: {', '.join(dnc.index)}; includes R001 'Sharma Traders' - the retailer in the brief's sample dialogue. Agent refuses to dial them")
        m = h.merge(self.ret[["Distributor_ID"]].reset_index(), on="Retailer_ID")
        m["avail"] = [self.stock(d, s)[0] for d, s in zip(m.Distributor_ID, m.SKU_ID)]
        add("warn", f"{(m.avail == 0).sum()} of {len(m)} history rows ({(m.avail==0).mean():.0%}) are for SKUs with ZERO stock at the retailer's distributor; {(m.Last_Order_Quantity_Units > m.avail).sum()} rows had last-order qty > current stock -> recommender must stock-cap")
        add("warn", "Saffola Gold exists as 1 L (P006) and 5 L (P007); README: 10 litres = 10 units of 1 L. Agent defaults litres->1 L packs and reads the pack back")
        add("warn", "No box/carton-to-unit conversion supplied anywhere -> agent must ask, never guess (CS07)")
        bill_ratio = (self.prod.Distributor_Billing_Price_INR / self.prod.MRP_INR)
        add("info", f"Billing price / MRP = {bill_ratio.min():.2f}-{bill_ratio.max():.2f} for all SKUs (retailer margin ~20% of MRP)")
        t = self.ret.Typical_Order_Value_INR.mean(); s = self.ret.Estimated_Monthly_Sales_INR.mean()
        add("warn", f"Typical_Order_Value (mean INR {t:,.0f}) vs Estimated_Monthly_Sales (mean INR {s:,.0f}) -> ~{s/t:.0f} orders/month if single-channel; inconsistent with Purchase_Frequency (~{self.ret.Purchase_Frequency_Days.mean():.0f} days) so sales likely include other channels/brands. The business case therefore uses Typical_Order_Value (not Monthly_Sales) as the Marico order size")
        mism = int((self.raw['Retailer_Master'].set_index('Retailer_ID').Preferred_Language != self.raw['Retailer_Preferences'].set_index('Retailer_ID').Preferred_Language).sum())
        add("info", f"Language mismatches between Retailer_Master and Retailer_Preferences: {mism}")
        add("info", "Phone numbers are TEST-xxxx placeholders; no real dialling anywhere in this repo")
        return f
