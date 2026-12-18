-- ============================================================
-- Supply Chain / Logistics Analysis — SQL queries
-- Dataset: DataCo Smart Supply Chain (180,519 order lines,
--          65,752 orders, Jan 2015 – Jan 2018)
-- Table:   dataco_supply_chain
--          (load dataco_supply_chain_clean.csv.gz, or the raw
--           DataCoSupplyChainDataset.csv with columns renamed
--           as in supply_chain_analysis.py)
-- Dialect: standard SQL / MySQL compatible
-- Each query's actual result (computed in Python) is in comments.
-- ============================================================

-- Q1. Overall delivery performance
SELECT delivery_status,
       COUNT(*) AS order_lines,
       ROUND(COUNT(*) * 100.0 / SUM(COUNT(*)) OVER (), 2) AS pct
FROM dataco_supply_chain
GROUP BY delivery_status
ORDER BY order_lines DESC;
-- Result: Late delivery 98,977 (54.83%) | Advance shipping 41,592 (23.04%)
--         Shipping on time 32,196 (17.84%) | Shipping canceled 7,754 (4.30%)

-- Q2. Late-delivery rate and promised vs actual days by shipping mode
SELECT shipping_mode,
       COUNT(*) AS order_lines,
       SUM(CASE WHEN delivery_status = 'Late delivery' THEN 1 ELSE 0 END) AS late_lines,
       ROUND(AVG(CASE WHEN delivery_status = 'Late delivery' THEN 1.0 ELSE 0 END) * 100, 2) AS late_rate_pct,
       ROUND(AVG(days_scheduled), 2) AS avg_promised_days,
       ROUND(AVG(days_real), 2) AS avg_actual_days
FROM dataco_supply_chain
GROUP BY shipping_mode
ORDER BY late_rate_pct DESC;
-- Result: First Class  27,814 lines, 95.32% late, promised 1.00d, actual 2.00d
--         Second Class 35,216 lines, 76.63% late, promised 2.00d, actual 3.99d
--         Same Day      9,737 lines, 45.74% late, promised 0.00d, actual 0.48d
--         Standard     107,752 lines, 38.07% late, promised 4.00d, actual 4.00d
-- Insight: premium modes promise 1-2 days but actually take 2-4 days.

-- Q3. Average delay (days beyond promise) for late orders
SELECT ROUND(AVG(days_real - days_scheduled), 2) AS avg_delay_days,
       MAX(days_real - days_scheduled) AS max_delay_days,
       COUNT(*) AS late_lines
FROM dataco_supply_chain
WHERE delivery_status = 'Late delivery';
-- Result: avg delay 1.62 days, max 4 days, 98,977 late lines
-- Delay mix: 1 day 58.56% | 2 days 27.84% | 3 days 6.84% | 4 days 6.77%

-- Q4. Sales and profit tied to late orders
SELECT delivery_status,
       COUNT(*) AS order_lines,
       ROUND(SUM(sales), 2) AS total_sales,
       ROUND(SUM(profit), 2) AS total_profit,
       ROUND(AVG(profit), 2) AS avg_profit_per_line,
       ROUND(AVG(CASE WHEN profit < 0 THEN 1.0 ELSE 0 END) * 100, 2) AS loss_making_pct
FROM dataco_supply_chain
GROUP BY delivery_status
ORDER BY total_sales DESC;
-- Result: Late    sales $20,126,395.27 (54.71% of $36,784,735.01 total),
--                 profit $2,140,051.68, avg profit $21.62, loss-making 18.74%
--         On time avg profit $22.71, loss-making 18.54%
--         Advance avg profit $22.49
-- Insight: late orders barely dent per-line profit in this data; the risk
--          is customer experience / repeat purchase, not immediate margin.

-- Q5. Late rate by market
SELECT market,
       COUNT(*) AS order_lines,
       ROUND(AVG(CASE WHEN delivery_status = 'Late delivery' THEN 1.0 ELSE 0 END) * 100, 2) AS late_rate_pct
FROM dataco_supply_chain
GROUP BY market
ORDER BY late_rate_pct DESC;
-- Result: Europe 55.21% | Pacific Asia 55.05% | USCA 54.80%
--         Africa 54.59% | LATAM 54.36%  (almost flat -> systemic issue)

-- Q6. Late rate by region (min 1,000 lines), worst first
SELECT region,
       COUNT(*) AS order_lines,
       ROUND(AVG(CASE WHEN delivery_status = 'Late delivery' THEN 1.0 ELSE 0 END) * 100, 2) AS late_rate_pct,
       ROUND(SUM(sales), 2) AS sales
FROM dataco_supply_chain
GROUP BY region
HAVING COUNT(*) >= 1000
ORDER BY late_rate_pct DESC
LIMIT 8;
-- Result: Central Africa 57.96% | South Asia 56.27% | East Africa 55.94%
--         Western Europe 55.85% | South of USA 55.77% | East of USA 55.66%
--         Eastern Europe 55.66% | Southeast Asia 55.53%
--         (best: West Africa 52.84% — range is narrow)

-- Q7. Late rate by category (min 1,000 lines), worst first
SELECT category,
       COUNT(*) AS order_lines,
       ROUND(AVG(CASE WHEN delivery_status = 'Late delivery' THEN 1.0 ELSE 0 END) * 100, 2) AS late_rate_pct,
       ROUND(SUM(sales), 2) AS sales,
       ROUND(SUM(profit), 2) AS profit
FROM dataco_supply_chain
GROUP BY category
HAVING COUNT(*) >= 1000
ORDER BY late_rate_pct DESC
LIMIT 10;
-- Result: Accessories 56.97% | Golf Gloves 56.26% | Electronics 56.08%
--         Girls' Apparel 55.29% | Shop By Sport 55.15% | Cleats 54.97%
--         Fishing 54.93% | Water Sports 54.81% | Indoor/Outdoor Games 54.75%
--         Golf Balls 54.58%  (best: Men's Footwear 54.49% — flat again)

-- Q8. Late rate by customer segment
SELECT segment,
       COUNT(*) AS order_lines,
       ROUND(AVG(CASE WHEN delivery_status = 'Late delivery' THEN 1.0 ELSE 0 END) * 100, 2) AS late_rate_pct
FROM dataco_supply_chain
GROUP BY segment
ORDER BY late_rate_pct DESC;
-- Result: Home Office 55.07% | Consumer 54.81% | Corporate 54.72%

-- Q9. Worst shipping-mode x market combinations (min 1,000 lines)
SELECT shipping_mode, market,
       COUNT(*) AS order_lines,
       ROUND(AVG(CASE WHEN delivery_status = 'Late delivery' THEN 1.0 ELSE 0 END) * 100, 2) AS late_rate_pct
FROM dataco_supply_chain
GROUP BY shipping_mode, market
HAVING COUNT(*) >= 1000
ORDER BY late_rate_pct DESC
LIMIT 5;
-- Result: First Class x Africa 96.99% (1,727) | First Class x Europe 95.82%
--         First Class x USCA 95.16% | First Class x Pacific Asia 95.08%
--         First Class x LATAM 94.74%
--         (best: Standard Class ~37.9-38.5% in every market)

-- Q10. Monthly late-rate trend (seasonality check)
SELECT DATE_FORMAT(order_date, '%Y-%m') AS order_month,
       COUNT(*) AS order_lines,
       ROUND(AVG(CASE WHEN delivery_status = 'Late delivery' THEN 1.0 ELSE 0 END) * 100, 2) AS late_rate_pct,
       ROUND(SUM(sales), 2) AS sales
FROM dataco_supply_chain
GROUP BY order_month
ORDER BY order_month;
-- Result: late rate stays ~54-56% every month, Jan 2015 (54.11%) to
--         Jan 2018 (56.29%); calendar-month range only 54.06%-55.79%.
--         No meaningful seasonality — the problem is structural.

-- Q11. Discount depth vs profit (profit leakage check)
SELECT CASE
         WHEN discount_rate <= 0.05 THEN '0-5%'
         WHEN discount_rate <= 0.10 THEN '5-10%'
         WHEN discount_rate <= 0.15 THEN '10-15%'
         WHEN discount_rate <= 0.20 THEN '15-20%'
         ELSE '20%+'
       END AS discount_band,
       COUNT(*) AS order_lines,
       ROUND(AVG(profit), 2) AS avg_profit,
       ROUND(AVG(CASE WHEN profit < 0 THEN 1.0 ELSE 0 END) * 100, 2) AS loss_making_pct
FROM dataco_supply_chain
GROUP BY discount_band
ORDER BY MIN(discount_rate);
-- Result: 0-5% avg profit $23.94 | 5-10% $23.51 | 10-15% $21.47
--         15-20% $20.14 | 20%+ $18.41 (loss-making 18.43%-19.03%)
