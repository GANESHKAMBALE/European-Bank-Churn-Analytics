import pandas as pd
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

RETAINED_COLOR = "#4c9f70"
CHURNED_COLOR = "#d9534f"
BAR_COLOR = "#3b6ea5"


def churn_table(data, column):
    """Customers, churned count and churn rate (%) for each value of a column."""
    t = (
        data.groupby(column, observed=True)["Exited"]
        .agg(Customers="count", Churned="sum", ChurnRate="mean")
        .reset_index()
    )
    t["ChurnRate"] = (t["ChurnRate"] * 100).round(2)
    return t


def bar_churn(table, x, title, benchmark=None):
    """Bar chart of churn rate with an optional benchmark line."""
    fig, ax = plt.subplots(figsize=(6.5, 3.8))
    labels = table[x].astype(str)
    bars = ax.bar(labels, table["ChurnRate"], color=BAR_COLOR)
    if benchmark is not None:
        ax.axhline(benchmark, color="red", linestyle="--", label=f"All customers {benchmark:.2f}%")
        ax.legend()
    for b in bars:
        ax.annotate(f"{b.get_height():.1f}%", (b.get_x() + b.get_width() / 2, b.get_height()),
                    ha="center", va="bottom", fontsize=9)
    ax.set_title(title)
    ax.set_ylabel("Churn Rate (%)")
    ax.set_ylim(0, max(table["ChurnRate"].max() * 1.2, 5))
    plt.setp(ax.get_xticklabels(), rotation=15, ha="right")
    fig.tight_layout()
    return fig


def pie_churn(data):
    fig, ax = plt.subplots(figsize=(4.2, 3.8))
    retained = int((data["Exited"] == 0).sum())
    churned = int((data["Exited"] == 1).sum())
    values = [retained, churned]
    if sum(values) == 0:
        ax.text(0.5, 0.5, "No data", ha="center")
    else:
        ax.pie(values, labels=["Retained", "Churned"], autopct="%1.1f%%",
               colors=[RETAINED_COLOR, CHURNED_COLOR], startangle=90)
    ax.set_title("Retained vs Churned")
    fig.tight_layout()
    return fig


def age_histogram(data):
    fig, ax = plt.subplots(figsize=(6.5, 3.8))
    ax.hist([data.loc[data["Exited"] == 0, "Age"], data.loc[data["Exited"] == 1, "Age"]],
            bins=25, stacked=True, color=[RETAINED_COLOR, CHURNED_COLOR],
            label=["Retained", "Churned"])
    ax.set_title("Age Distribution")
    ax.set_xlabel("Age")
    ax.set_ylabel("Customers")
    ax.legend()
    fig.tight_layout()
    return fig