import pandas as pd
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

RETAINED_COLOR = "#2DD4BF"
CHURNED_COLOR = "#FF7A7A"
BAR_COLOR = "#5B7CB5"

plt.rcParams.update({
    "figure.facecolor": "none", "axes.facecolor": "none", "savefig.facecolor": "none",
    "text.color": "#C3D0E6", "axes.labelcolor": "#93A4BF", "axes.titlecolor": "#E6EDF7",
    "xtick.color": "#93A4BF", "ytick.color": "#93A4BF", "axes.edgecolor": "#26344F",
    "axes.spines.top": False, "axes.spines.right": False, "legend.frameon": False,
})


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
    if benchmark is not None:
        # bars within 10% of the average stay neutral, so small differences do not look like a signal
        colors = [BAR_COLOR if abs(v - benchmark) <= benchmark * 0.10
                  else CHURNED_COLOR if v >= benchmark * 1.5 else "#F5B942" if v > benchmark else RETAINED_COLOR
                  for v in table["ChurnRate"]]
    else:
        colors = BAR_COLOR
    bars = ax.bar(labels, table["ChurnRate"], color=colors)
    if benchmark is not None:
        ax.axhline(benchmark, color="#E6EDF7", linestyle="--", linewidth=1, label=f"All customers {benchmark:.2f}%")
        ax.legend()
    for b in bars:
        ax.annotate(f"{b.get_height():.1f}%", (b.get_x() + b.get_width() / 2, b.get_height()),
                    ha="center", va="bottom", fontsize=9, color="#E6EDF7")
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
               colors=[RETAINED_COLOR, CHURNED_COLOR], startangle=90, textprops={"color": "#0B1220"})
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


def country_map(geo, selected=None):
    """Plotly map of France, Germany and Spain coloured by churn rate. Returns None if plotly is missing."""
    try:
        import plotly.graph_objects as go
    except ImportError:
        return None
    iso = {"France": "FRA", "Germany": "DEU", "Spain": "ESP"}
    g = geo[geo["Geography"].isin(iso)]
    fig = go.Figure(go.Choropleth(
        locations=[iso[c] for c in g["Geography"]], z=g["ChurnRate"], text=g["Geography"],
        zmin=10, zmax=35, showscale=False,
        colorscale=[[0, "#2DD4BF"], [0.5, "#F5B942"], [1, "#FF7A7A"]],
        marker_line_color="#0B1220", marker_line_width=1.5,
        hovertemplate="%{text}: %{z:.2f}% churn<extra></extra>",
    ))
    fig.update_geos(fitbounds="locations", visible=False, showland=True, landcolor="#162238",
                    showcountries=True, countrycolor="#26344F", bgcolor="rgba(0,0,0,0)")
    fig.update_layout(margin=dict(l=0, r=0, t=0, b=0), height=300, dragmode=False,
                      paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)")
    return fig