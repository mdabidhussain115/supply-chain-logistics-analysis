"""
Supply Chain / Logistics Analysis — DataCo Smart Supply Chain dataset.

Analyses late deliveries by shipping mode, category, market/region and
customer segment, quantifies delay days and the sales/profit tied to late
orders, and identifies the worst-performing categories/products.

Data source (public, no login):
  https://raw.githubusercontent.com/ashishpatel26/DataCo-SMART-SUPPLY-CHAIN-FOR-BIG-DATA-ANALYSIS/master/DataCoSupplyChainDataset.csv
  Original dataset: Constante, Silva & Pereira (2019), "DataCo SMART SUPPLY
  CHAIN FOR BIG DATA ANALYSIS", Mendeley Data, doi:10.17632/8gx2fvg2k6.5

Run:  python3 supply_chain_analysis.py
Outputs: findings.json and charts/*.png in this folder.
If the cleaned extract (dataco_supply_chain_clean.csv.gz) is missing, the
script downloads the full public CSV and rebuilds the extract.
"""
import json
import os
import urllib.request

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
CLEAN_CSV = os.path.join(HERE, "dataco_supply_chain_clean.csv.gz")
SOURCE_URL = (
    "https://raw.githubusercontent.com/ashishpatel26/"
    "DataCo-SMART-SUPPLY-CHAIN-FOR-BIG-DATA-ANALYSIS/master/"
    "DataCoSupplyChainDataset.csv"
)

KEEP_COLS = [
    "Type", "Days for shipping (real)", "Days for shipment (scheduled)",
    "Delivery Status", "Late_delivery_risk", "Category Name",
    "Customer Segment", "Department Name", "Market",
    "order date (DateOrders)", "Order Id", "Order Item Discount Rate",
    "Order Item Quantity", "Sales", "Order Item Total",
    "Order Profit Per Order", "Order Region", "Order Country",
    "Order Status", "Product Name", "shipping date (DateOrders)",
    "Shipping Mode",
]

RENAME = {
    "Days for shipping (real)": "days_real",
    "Days for shipment (scheduled)": "days_scheduled",
    "Delivery Status": "delivery_status",
    "Late_delivery_risk": "late_risk",
    "Category Name": "category",
    "Customer Segment": "segment",
    "Department Name": "department",
    "Market": "market",
    "order date (DateOrders)": "order_date",
    "Order Id": "order_id",
    "Order Item Discount Rate": "discount_rate",
    "Order Item Quantity": "quantity",
    "Sales": "sales",
    "Order Item Total": "item_total",
    "Order Profit Per Order": "profit",
    "Order Region": "region",
    "Order Country": "country",
    "Order Status": "order_status",
    "Product Name": "product",
    "shipping date (DateOrders)": "ship_date",
    "Shipping Mode": "shipping_mode",
    "Type": "payment_type",
}


def load_data() -> pd.DataFrame:
    if os.path.exists(CLEAN_CSV):
        df = pd.read_csv(CLEAN_CSV, low_memory=False)
    else:
        raw_path = os.path.join(HERE, "DataCoSupplyChainDataset.csv")
        if not os.path.exists(raw_path):
            print(f"Downloading dataset from {SOURCE_URL} ...")
            urllib.request.urlretrieve(SOURCE_URL, raw_path)
        raw = pd.read_csv(raw_path, encoding="latin1", low_memory=False)
        df = raw[KEEP_COLS].rename(columns=RENAME)
        df.to_csv(CLEAN_CSV, index=False, compression="gzip")
    if "days_real" not in df.columns:  # raw column names present
        df = df.rename(columns=RENAME)
    return df


def clean(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    for c in ["category", "product", "region", "country", "market",
              "segment", "shipping_mode", "delivery_status"]:
        df[c] = df[c].astype(str).str.strip()
    df["order_date"] = pd.to_datetime(df["order_date"], errors="coerce")
    df["ship_date"] = pd.to_datetime(df["ship_date"], errors="coerce")
    df["delay_days"] = df["days_real"] - df["days_scheduled"]
    df["is_late"] = (df["delivery_status"] == "Late delivery").astype(int)
    df["is_canceled"] = (df["delivery_status"] == "Shipping canceled").astype(int)
    return df


def late_rate_table(df, col, min_orders=500):
    g = df.groupby(col).agg(
        order_lines=("order_id", "size"),
        late_lines=("is_late", "sum"),
        avg_delay=("delay_days", "mean"),
        sales=("sales", "sum"),
        profit=("profit", "sum"),
    )
    g["late_rate_pct"] = (g["late_lines"] / g["order_lines"] * 100).round(2)
    g = g[g["order_lines"] >= min_orders].sort_values("late_rate_pct", ascending=False)
    return g.round(2)


def main():
    df = clean(load_data())
    os.makedirs(os.path.join(HERE, "charts"), exist_ok=True)
    findings = {}

    total = len(df)
    delivered = df[df["is_canceled"] == 0]
    late = df[df["is_late"] == 1]
    on_time = df[df["delivery_status"] == "Shipping on time"]
    advance = df[df["delivery_status"] == "Advance shipping"]

    findings["rows_total"] = int(total)
    findings["unique_orders"] = int(df["order_id"].nunique())
    findings["date_min"] = str(df["order_date"].min().date())
    findings["date_max"] = str(df["order_date"].max().date())
    findings["late_lines"] = int(len(late))
    findings["late_rate_pct_all"] = round(len(late) / total * 100, 2)
    findings["late_rate_pct_delivered"] = round(len(late) / len(delivered) * 100, 2)
    findings["on_time_pct"] = round(len(on_time) / total * 100, 2)
    findings["advance_pct"] = round(len(advance) / total * 100, 2)
    findings["canceled_pct"] = round(df["is_canceled"].mean() * 100, 2)
    findings["avg_delay_days_late"] = round(late["delay_days"].mean(), 2)
    findings["median_delay_days_late"] = float(late["delay_days"].median())
    findings["max_delay_days"] = int(df["delay_days"].max())
    findings["avg_days_real"] = round(df["days_real"].mean(), 2)
    findings["avg_days_scheduled"] = round(df["days_scheduled"].mean(), 2)

    # Sales / profit tied to late orders
    findings["total_sales"] = round(df["sales"].sum(), 2)
    findings["late_sales"] = round(late["sales"].sum(), 2)
    findings["late_sales_share_pct"] = round(late["sales"].sum() / df["sales"].sum() * 100, 2)
    findings["total_profit"] = round(df["profit"].sum(), 2)
    findings["late_profit"] = round(late["profit"].sum(), 2)
    findings["late_profit_share_pct"] = round(late["profit"].sum() / df["profit"].sum() * 100, 2)
    findings["avg_profit_late"] = round(late["profit"].mean(), 2)
    findings["avg_profit_on_time"] = round(on_time["profit"].mean(), 2)
    findings["avg_profit_advance"] = round(advance["profit"].mean(), 2)
    findings["avg_sales_late"] = round(late["sales"].mean(), 2)
    findings["avg_sales_on_time"] = round(on_time["sales"].mean(), 2)
    findings["loss_making_pct_late"] = round((late["profit"] < 0).mean() * 100, 2)
    findings["loss_making_pct_on_time"] = round((on_time["profit"] < 0).mean() * 100, 2)

    tables = {}
    for name, col, min_n in [
        ("by_shipping_mode", "shipping_mode", 100),
        ("by_category", "category", 1000),
        ("by_market", "market", 100),
        ("by_region", "region", 1000),
        ("by_segment", "segment", 100),
        ("by_product", "product", 1000),
        ("by_department", "department", 500),
    ]:
        t = late_rate_table(df, col, min_n)
        tables[name] = t
        findings[name] = {
            str(k): {c: (float(v) if not isinstance(v, (int,)) else int(v))
                     for c, v in row.items()}
            for k, row in t.iterrows()
        }

    # Worst combination: shipping mode x market
    combo = df.groupby(["shipping_mode", "market"]).agg(
        order_lines=("order_id", "size"), late_lines=("is_late", "sum"))
    combo["late_rate_pct"] = (combo["late_lines"] / combo["order_lines"] * 100).round(2)
    combo = combo[combo["order_lines"] >= 1000].sort_values("late_rate_pct", ascending=False)
    findings["worst_mode_market"] = [
        {"shipping_mode": k[0], "market": k[1],
         "order_lines": int(v["order_lines"]), "late_rate_pct": float(v["late_rate_pct"])}
        for k, v in combo.head(5).iterrows()
    ]
    findings["best_mode_market"] = [
        {"shipping_mode": k[0], "market": k[1],
         "order_lines": int(v["order_lines"]), "late_rate_pct": float(v["late_rate_pct"])}
        for k, v in combo.tail(5).iterrows()
    ]

    # Promised vs actual shipping days by mode (the scheduling story)
    mode_days = df.groupby("shipping_mode")[["days_real", "days_scheduled"]].mean().round(2)
    findings["avg_days_by_mode"] = {
        str(k): {"avg_days_real": float(v["days_real"]),
                 "avg_days_scheduled": float(v["days_scheduled"])}
        for k, v in mode_days.iterrows()}
    delay_dist = (late["delay_days"].value_counts(normalize=True).sort_index() * 100).round(2)
    findings["late_delay_distribution_pct"] = {int(k): float(v) for k, v in delay_dist.items()}

    # Monthly pattern
    df["month"] = df["order_date"].dt.to_period("M").astype(str)
    monthly = df.groupby("month").agg(
        order_lines=("order_id", "size"), late_rate_pct=("is_late", lambda s: round(s.mean() * 100, 2)),
        sales=("sales", "sum")).round(2)
    findings["monthly"] = {k: {"order_lines": int(v["order_lines"]),
                               "late_rate_pct": float(v["late_rate_pct"]),
                               "sales": float(v["sales"])}
                           for k, v in monthly.iterrows()}
    df["cal_month"] = df["order_date"].dt.month
    cal = df.groupby("cal_month")["is_late"].mean().mul(100).round(2)
    findings["late_rate_by_calendar_month"] = {int(k): float(v) for k, v in cal.items()}

    # Discount vs profit sanity check (profit leakage)
    df["discount_band"] = pd.cut(df["discount_rate"], [-0.01, 0.05, 0.10, 0.15, 0.20, 1.0],
                                 labels=["0-5%", "5-10%", "10-15%", "15-20%", "20%+"])
    disc = df.groupby("discount_band", observed=True).agg(
        order_lines=("order_id", "size"), avg_profit=("profit", "mean"),
        loss_pct=("profit", lambda s: round((s < 0).mean() * 100, 2))).round(2)
    findings["by_discount_band"] = {
        str(k): {"order_lines": int(v["order_lines"]), "avg_profit": float(v["avg_profit"]),
                 "loss_pct": float(v["loss_pct"])} for k, v in disc.iterrows()}

    with open(os.path.join(HERE, "findings.json"), "w") as f:
        json.dump(findings, f, indent=2)

    # ---------- Charts ----------
    plt.rcParams.update({"figure.figsize": (9, 5), "axes.titlesize": 12,
                         "axes.labelsize": 10})
    color, color2 = "#2563eb", "#dc2626"

    def bar(table, title, xlabel, fname, top=None, horizontal=False):
        t = table.head(top) if top else table
        fig, ax = plt.subplots()
        if horizontal:
            ax.barh(t.index[::-1], t["late_rate_pct"][::-1], color=color)
            ax.set_xlabel(xlabel)
            for i, v in enumerate(t["late_rate_pct"][::-1]):
                ax.text(v + 0.4, i, f"{v:.1f}%", va="center", fontsize=9)
            ax.set_xlim(0, max(t["late_rate_pct"]) * 1.15)
        else:
            ax.bar(t.index, t["late_rate_pct"], color=color)
            ax.set_ylabel(xlabel)
            plt.setp(ax.get_xticklabels(), rotation=20, ha="right")
            for i, v in enumerate(t["late_rate_pct"]):
                ax.text(i, v + 0.6, f"{v:.1f}%", ha="center", fontsize=9)
            ax.set_ylim(0, max(t["late_rate_pct"]) * 1.15)
        ax.set_title(title)
        fig.tight_layout()
        fig.savefig(os.path.join(HERE, "charts", fname), dpi=150)
        plt.close(fig)

    bar(tables["by_shipping_mode"], "Late-delivery rate by shipping mode",
        "Late order lines (%)", "late_rate_by_shipping_mode.png")
    bar(tables["by_category"], "Late-delivery rate by category (top 12)",
        "Late order lines (%)", "late_rate_by_category.png", top=12, horizontal=True)
    bar(tables["by_market"], "Late-delivery rate by market",
        "Late order lines (%)", "late_rate_by_market.png")
    bar(tables["by_segment"], "Late-delivery rate by customer segment",
        "Late order lines (%)", "late_rate_by_segment.png")

    fig, ax = plt.subplots()
    months = list(findings["monthly"].keys())
    ax.plot(months, [findings["monthly"][m]["late_rate_pct"] for m in months],
            marker="o", color=color2, linewidth=2)
    ax.set_title("Monthly late-delivery rate (%)")
    ax.set_ylabel("Late order lines (%)")
    ax.tick_params(axis="x", rotation=60, labelsize=8)
    for label in ax.get_xticklabels()[::2]:
        label.set_visible(False)
    fig.tight_layout()
    fig.savefig(os.path.join(HERE, "charts", "monthly_late_rate.png"), dpi=150)
    plt.close(fig)

    fig, axes = plt.subplots(1, 2, figsize=(9, 5))
    labels = ["Late", "On time", "Advance"]
    axes[0].bar(labels, [findings["avg_profit_late"], findings["avg_profit_on_time"],
                         findings["avg_profit_advance"]], color=[color2, color, "#16a34a"])
    axes[0].set_title("Avg profit per order line ($)")
    axes[1].bar(labels, [findings["loss_making_pct_late"],
                         findings["loss_making_pct_on_time"],
                         round((advance["profit"] < 0).mean() * 100, 2)],
                color=[color2, color, "#16a34a"])
    axes[1].set_title("Loss-making order lines (%)")
    fig.suptitle("Profit profile by delivery status")
    fig.tight_layout()
    fig.savefig(os.path.join(HERE, "charts", "profit_by_delivery_status.png"), dpi=150)
    plt.close(fig)

    print(json.dumps({k: findings[k] for k in findings
                      if not isinstance(findings[k], dict)}, indent=2))
    for name in ["by_shipping_mode", "by_market", "by_segment"]:
        print(f"\n{name}\n", tables[name].to_string())
    print("\nby_category (top 12)\n", tables["by_category"].head(12).to_string())
    print("\nby_region (top 8)\n", tables["by_region"].head(8).to_string())
    print("\nby_product (top 8)\n", tables["by_product"].head(8).to_string())
    print("\nworst mode x market:", findings["worst_mode_market"])
    print("best mode x market:", findings["best_mode_market"])
    print("\ncalendar month late %:", findings["late_rate_by_calendar_month"])
    print("\ndiscount bands:\n", disc.to_string())


if __name__ == "__main__":
    main()
