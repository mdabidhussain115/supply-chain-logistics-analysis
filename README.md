# Supply Chain & Logistics Analysis — Why Are Deliveries Late?

A data analysis project by **Abid Hussain** on the public DataCo Smart Supply
Chain dataset: 180,519 order lines (65,752 orders) from a global retail
supply chain, January 2015 – January 2018. The analysis finds where late
deliveries concentrate, how much sales/profit they touch, and what operations
should fix first.

> Why this project: I spent a year as a Logistics Trainee at JSW Steel
> Limited, tracking inventory and logistics data in SAP HANA and preparing
> operational reports where accuracy mattered daily. This project applies the
> same operations lens — promised vs actual movement, documentation and
> reporting discipline — to a public supply-chain dataset with Python and SQL.
> (This analysis was done independently on public data, not at JSW.)

## Business problem

More than half of all order lines arrive late. Operations leadership needs to
know: is this a regional problem, a product problem, a customer-segment
problem — or something systemic? And how much revenue is exposed?

## Dataset

- **Source:** DataCo Smart Supply Chain dataset, downloaded without login from
  https://raw.githubusercontent.com/ashishpatel26/DataCo-SMART-SUPPLY-CHAIN-FOR-BIG-DATA-ANALYSIS/master/DataCoSupplyChainDataset.csv
- **Original authors:** Constante, Silva & Pereira (2019), "DataCo SMART
  SUPPLY CHAIN FOR BIG DATA ANALYSIS", Mendeley Data, doi:10.17632/8gx2fvg2k6.5
  (also on Kaggle as "DataCo Smart Supply Chain for Big Data Analysis").
- **Verified size:** 180,519 rows × 53 columns; 65,752 unique orders;
  order dates 2015-01-01 to 2018-01-31.
- **Extract used:** `dataco_supply_chain_clean.csv.gz` — the 22 analysis
  columns, renamed to snake_case. The full raw CSV (~92 MB) is not committed;
  `supply_chain_analysis.py` re-downloads it automatically if the extract is
  missing. No sampling — every number below is computed on all 180,519 lines.

## Tools

Python (pandas, matplotlib), SQL (standard/MySQL-compatible queries in
`supply_chain_queries.sql`), and an interactive Power BI-style dashboard
(see `power-bi-dashboard.md` for layout, DAX measures and rebuild steps).

## Approach

1. **Cleaning:** trimmed text fields, parsed order/ship dates, derived
   `delay_days = days_real − days_scheduled` and late/canceled flags from
   `Delivery Status`. No duplicate rows; irrelevant columns (masked customer
   PII, product image/description) dropped from the extract.
2. **Segmentation:** late-delivery rate by shipping mode, category, market,
   region, customer segment, product, and mode × market combinations
   (minimum-volume thresholds to avoid small-sample noise).
3. **Impact:** sales/profit tied to late lines, average profit and
   loss-making share by delivery status, discount-depth vs profit check.
4. **Time check:** monthly and calendar-month late-rate trend for seasonality.

## Key findings (all computed from the data)

1. **54.83% of order lines are late** (98,977 of 180,519; 57.29% of
   non-canceled lines). Only 17.84% ship on time, 23.04% arrive early
   ("advance"), 4.30% are canceled. Average delay on late lines is
   **1.62 days** (median 1, max 4); 58.56% of late lines are exactly 1 day late.
2. **The promise is the problem, not the route.** First Class promises
   1.00 day but actually takes 2.00 days → **95.32% late**. Second Class
   promises 2.00 days, takes 3.99 → **76.63% late**. Standard Class promises
   4.00 and takes 4.00 → 38.07% late. Same Day: 45.74% late. The worst
   combination is First Class × Africa at **96.99% late**; Standard Class is
   ~38% in every market.
3. **Everything else is flat — it's systemic.** Late rate by market ranges
   only 54.36% (LATAM) to 55.21% (Europe); by segment 54.72%–55.07%; by
   category (≥1,000 lines) 54.49% (Men's Footwear) to 56.97% (Accessories);
   by region 52.84%–57.96% (worst: Central Africa, then South Asia 56.27%).
   No region, category or segment explains the problem — scheduling does.
4. **$20.13M of sales (54.71% of $36.78M total) sits on late lines**, and
   $2.14M of profit (53.95%). But per-line profit barely moves: late $21.62
   vs on-time $22.71 average, loss-making share 18.74% vs 18.54%. In this
   data, lateness is a customer-experience and repeat-purchase risk, not an
   immediate margin leak.
5. **No seasonality, no improvement.** Monthly late rate stays ~54–56% from
   Jan 2015 (54.11%) to Jan 2018 (56.29%); calendar months range only
   54.06%–55.79%. Three years, same problem — nobody fixed the promise.
6. **Discounts quietly erode profit:** average profit per line falls from
   $23.94 at 0–5% discount to $18.41 at 20%+ discount.

## Recommendations

1. **Re-promise honestly:** set First Class promise to 2 days and Second
   Class to 4 days (their actual averages), or invest in genuinely faster
   fulfilment for premium modes. Even a +1 day promise would reclassify
   58.56% of currently-late lines. Selling speed you don't deliver destroys
   trust with your best-paying customers.
2. **Protect premium-mode customers first:** First/Second Class buyers paid
   for speed and get 95%/77% lateness — proactive delay alerts and service
   recovery for these segments before Standard Class.
3. **Watch Central Africa and South Asia** (57.96% / 56.27% late) for
   carrier/warehouse review, while recognising the gap vs other regions is
   small — fix scheduling globally first.
4. **Cap deep discounting:** review approval for 15%+ discounts, where
   average profit drops ~16–23% versus low-discount lines.
5. **Track promise-keeping as a KPI:** weekly late-rate by mode with the
   promised-vs-actual gap — the metric that would have caught this in week 1.

## Power BI dashboard

Interactive dashboard proof on the same 180,519 order lines: Shipping Mode
and Market slicers, KPI cards (54.83% late, $20.13M sales on late lines),
late % by mode/market, promised-vs-actual days, delivery-status donut,
monthly trend and mode × market matrix. Layout, copy-ready DAX measures
(Late %, Sales on Late Lines, Promise Gap) and Power BI Desktop rebuild
steps are in [`power-bi-dashboard.md`](power-bi-dashboard.md).
Honest note: a native `.pbix` is not committed yet; the rebuild steps
create one from the cleaned extract in ~30 minutes.

## How to run

```bash
pip install pandas matplotlib
python3 supply_chain_analysis.py
```

Outputs `findings.json` (every number cited above) and 6 charts in `charts/`.
SQL equivalents of every finding are in `supply_chain_queries.sql`
(table name `dataco_supply_chain`, results in comments).

## How to explain this in an interview

**30-second pitch:** "I analysed 180,519 order lines from the public DataCo
supply-chain dataset with Python and SQL. 54.8% of lines were late, and my
first instinct was to check regions and categories — but they were all flat
at ~55%. The real driver was the delivery promise itself: First Class
promised 1 day and took 2, so 95.3% were late, while Standard Class promised
4 and took 4. $20.1M of sales sat on late lines. My recommendation was to
fix the promise or the fulfilment speed for premium modes first. This connects
directly to my year at JSW Steel, where I tracked inventory and logistics
data in SAP HANA — I saw daily how a plan-versus-actual gap, if nobody
measures it, becomes normal. This project is me measuring it."

**Likely questions:**
- *Why is First Class the latest?* Because its promise (1 day) is half its
  actual average (2.00 days). Second Class is the same story (2 promised,
  3.99 actual). Standard Class promises what it delivers, so it's "best".
- *Did late delivery hurt profit?* Barely, per line ($21.62 vs $22.71).
  That's an important honest finding — the risk is churn/repeat purchase,
  which this dataset can't measure. I'd join returns/repeat-order data next.
- *How do you know it's not a regional issue?* Market late rates span less
  than 1 percentage point (54.36–55.21%) on 11k–52k lines each; category and
  segment are equally flat. A systemic cause fits; a local one doesn't.
- *What would you do with this at JSW / in our company?* Build the
  promised-vs-actual tracker I wished existed: dispatch plan vs actual by
  mode/route, reviewed weekly, with alerts when the gap widens — the same
  reporting discipline I practised on SAP HANA inventory data, automated.
- *Limitations?* Public, historical (2015–2018) retail data, not steel;
  no returns, carrier, warehouse or inventory-on-hand fields; delivery
  status is taken as recorded. Findings are descriptive, not causal.

## Files

- `supply_chain_analysis.py` — runnable end-to-end analysis
- `supply_chain_queries.sql` — 11 SQL queries with actual results
- `dataco_supply_chain_clean.csv.gz` — cleaned 22-column extract (all rows)
- `findings.json` — every computed number
- `charts/` — 6 PNG charts
- `project-summary.md` — resume bullets + interview Q&A
- `power-bi-dashboard.md` — dashboard layout, DAX measures, rebuild steps
