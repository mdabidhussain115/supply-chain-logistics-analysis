# Power BI Dashboard — Supply Chain Late Deliveries

Interactive dashboard proof for this project, built on the same cleaned data
(`dataco_supply_chain_clean.csv.gz`, 180,519 order lines) and the same numbers
as `findings.json`.

**Honest note:** this is an interactive dashboard proof with Power BI-style
slicers, KPI cards and DAX measures below. A native `.pbix` file is not
committed yet — follow the rebuild steps (~30 minutes in Power BI Desktop)
to create one from the cleaned extract.

## Dashboard layout

- **Slicers:** Shipping Mode, Market (cross-filtering, like Power BI)
- **KPI cards:** Total order lines (180,519), Late lines (98,977),
  Late % (54.83%), Sales on late lines ($20.13M), Avg delay on late lines (1.62 days)
- **Charts:** Late % by shipping mode, Late % by market,
  Promised vs actual days by mode, Delivery status donut,
  Monthly late-rate trend, Mode × Market matrix

Key result the dashboard shows: First Class promised 1 day, averaged 2.0 days,
95.32% late — the delivery promise, not the region, drives lateness.

## DAX measures (copy-ready)

```dax
Total Lines = COUNTROWS ( dataco_supply_chain )

Late Lines =
CALCULATE (
    [Total Lines],
    dataco_supply_chain[delivery_status] = "Late delivery"
)

Late % = DIVIDE ( [Late Lines], [Total Lines] )

Sales on Late Lines =
CALCULATE (
    SUM ( dataco_supply_chain[sales] ),
    dataco_supply_chain[delivery_status] = "Late delivery"
)

Avg Delay (Late) =
CALCULATE (
    AVERAGE ( dataco_supply_chain[delay_days] ),
    dataco_supply_chain[delivery_status] = "Late delivery"
)

Promise Gap =
AVERAGE ( dataco_supply_chain[days_real] )
    - AVERAGE ( dataco_supply_chain[days_scheduled] )
```

## Rebuild in Power BI Desktop (~30 min)

1. Get Data → Text/CSV → load the cleaned extract (unzip the `.csv.gz` first).
2. In Power Query, set types: dates as Date, sales/profit as Decimal,
   days_real/days_scheduled/delay_days as Whole Number.
3. Create the DAX measures above in a Measures table.
4. Add slicers for `shipping_mode` and `market`.
5. Add KPI cards: Total Lines, Late Lines, Late %, Sales on Late Lines.
6. Add bar chart Late % by shipping_mode, bar chart Late % by market,
   clustered column promised vs actual days, donut by delivery_status,
   line chart monthly Late %, matrix mode × market.
7. Save as `.pbix`, publish, and replace this note with the report link.

## Resume bullet

Built an interactive Power BI-style dashboard on 180,519 supply-chain order
lines with DAX measures and slicers, showing 54.8% late deliveries and
$20.1M sales at risk, driven by unrealistic premium delivery promises.
