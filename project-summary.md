# Project Summary — Supply Chain & Logistics Analysis

## Resume-ready title
**Supply Chain & Logistics Analysis — Late Delivery Diagnostics (Python, SQL)**

Tools line: Python (pandas, matplotlib), SQL, Excel-ready cleaned extract
(180,519 order lines, DataCo Smart Supply Chain public dataset).
Charts built in Python; no Power BI dashboard is claimed for this project.

## Resume bullets (only real computed numbers)
- Analysed 180,519 supply-chain order lines (65,752 orders, 2015–2018) with
  Python (pandas) and SQL; found 54.8% of lines delivered late, with $20.1M
  of sales (54.7% of total) sitting on late orders.
- Diagnosed unrealistic delivery promises as the root cause: First Class
  promised 1 day but averaged 2.0 days (95.3% late) and Second Class
  promised 2 but averaged 4.0 (76.6% late), while Standard Class met its
  4-day promise (38.1% late).
- Ruled out regional/product causes by segmenting late rate by market,
  region, category and customer segment (all flat at ~54–56%), and showed
  the problem persisted unchanged for 37 months with no seasonality.
- Built 6 charts and 11 SQL queries with retention-style recommendations
  (re-promise premium modes, protect premium customers, weekly
  promised-vs-actual KPI), connecting findings to SAP HANA logistics
  reporting experience at JSW Steel.

## Interview Q&A pointers
1. **"Walk me through the project."** Problem → 180,519 lines → 54.83% late →
   segmented by mode/market/category/segment → only mode explained it →
   promised vs actual days → recommendations. End with the JSW connection:
   plan-vs-actual discipline from SAP HANA inventory/logistics reporting.
2. **"Why were premium modes latest?"** Promise half of reality: First
   1.00 promised vs 2.00 actual; Second 2.00 vs 3.99; Standard 4.00 vs 4.00.
   It's a scheduling/expectation failure, not slower trucks.
3. **"What was the business impact?"** $20.13M sales (54.71%) on late lines;
   per-line profit almost unchanged ($21.62 late vs $22.71 on-time), so the
   honest answer is customer-trust/repeat-purchase risk, not instant margin
   loss. Mention you'd join returns/repeat data to quantify churn risk.
4. **"How did you clean/validate the data?"** Parsed dates, trimmed text,
   derived delay = real − scheduled days, checked duplicates (none),
   volume thresholds (≥1,000 lines) before ranking categories/regions,
   cross-checked Python results with SQL queries.
5. **"What would you build next / do here?"** A weekly promised-vs-actual
   dashboard by mode and route with alerts — exactly the reporting I did
   manually at JSW Steel, automated; plus carrier/warehouse drill-down if
   those fields existed. Acknowledge limits: public 2015–2018 retail data,
   no inventory-on-hand or returns fields, descriptive not causal.
