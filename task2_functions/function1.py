# =============================================================================
# Task 2 - Queries 1 and 2: aggregation (groupby) + frequent patterns (Apriori)        Owner: Paul CALONNE
# =============================================================================
# Every plot function RETURNS a plotly figure (no fig.show()): the same figure goes into the notebook and into the dashboard.
# Explanations of the indicators and observations: see task2_functions/function1_notes.md
import time
import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from mlxtend.frequent_patterns import apriori, association_rules


# The 6 cause columns (share of the late trains due to each cause, in %) and their readable names
# (same names as the main_cause column built by add_features())
CAUSE_NAMES = {
    "prct_retard_causes_externes": "External causes",
    "prct_retard_infrastructure": "Infrastructure",
    "prct_retard_gestion_trafic": "Traffic management",
    "prct_retard_materiel_roulant": "Rolling stock",
    "prct_retard_gestion_gare": "Station management",
    "prct_retard_voyageurs": "Passenger management",
}
# Fixed colour of each cause (same colour for the same cause in every chart of the notebook and of the dashboard)
CAUSE_COLORS = {
    "External causes": "#257de0",
    "Infrastructure": "#f47230",
    "Traffic management": "#00b894",
    "Rolling stock": "#f2a600",
    "Station management": "#ee7fac",
    "Passenger management": "#008a17",
}


# ---------------------------------------------------------------- Query 1: aggregation (groupby)

# Function: compute the punctuality of every route over the whole period and keep the least punctual ones
# Input: df (DataFrame) -> data with the indicators of add_features(), top_n (int) -> number of routes to return,
#        min_months (int) -> minimum number of months a route must be observed to be ranked
# Output: route_table (DataFrame) -> one row per route, sorted from the highest to the lowest late_rate (top_n rows)
def aggregate_by_route(df, top_n=10, min_months=24):
    data = df.assign(trains_ran=df["nb_train_prevu"] - df["nb_annulation"])        # trains that really ran
    route_table = data.groupby("route").agg(                                       # one row per route
        service=("service", "first"),                                              # National / International
        months=("date", "count"),                                                  # number of months observed
        trains_planned=("nb_train_prevu", "sum"),
        trains_ran=("trains_ran", "sum"),
        cancelled=("nb_annulation", "sum"),
        late_trains=("nb_train_retard_arrivee", "sum"),
        late15_trains=("nb_train_retard_sup_15", "sum"),
        avg_delay_late=("retard_moyen_arrivee", "mean"),                           # minutes, mean over the months
        trip_minutes=("duree_moyenne", "mean"),
    )
    # Weighted rates: add the trains first, divide after
    route_table["late_rate"] = 100 * route_table["late_trains"] / route_table["trains_ran"]
    route_table["late15_rate"] = 100 * route_table["late15_trains"] / route_table["trains_ran"]
    route_table["cancel_rate"] = 100 * route_table["cancelled"] / route_table["trains_planned"]

    n_routes = len(route_table)
    route_table = route_table[route_table["months"] >= min_months]                 # ignore routes observed too briefly
    print(f"{n_routes} routes, {len(route_table)} observed at least {min_months} months")

    route_table = route_table.sort_values("late_rate", ascending=False).round(2).reset_index()
    columns = ["route", "service", "months", "trains_ran", "late_trains", "late_rate", "late15_rate",
               "cancel_rate", "avg_delay_late", "trip_minutes"]
    return route_table[columns].head(top_n)


# Function: compute, for each year, the global late_rate and the share of each cause in the delays
# Input: df (DataFrame) -> data with the indicators of add_features()
# Output: year_table (DataFrame) -> one row per year: late_rate (%) + one column per cause (share of the delays, %)
def aggregate_causes_by_year(df):
    causes = [c for c in CAUSE_NAMES if c in df.columns]
    late_by_cause = df[causes].mul(df["nb_train_retard_arrivee"], axis=0) / 100    # number of late trains due to each cause
    late_by_cause["year"] = df["year"]
    year_table = late_by_cause.groupby("year").sum()                               # total per year and per cause
    year_table = 100 * year_table.div(year_table.sum(axis=1), axis=0)              # -> share of each cause (sum = 100 %)
    year_table = year_table.rename(columns=CAUSE_NAMES)                          # readable cause names

    counts = df.assign(trains_ran=df["nb_train_prevu"] - df["nb_annulation"]) \
               .groupby("year")[["nb_train_retard_arrivee", "trains_ran"]].sum()
    year_table.insert(0, "late_rate", 100 * counts["nb_train_retard_arrivee"] / counts["trains_ran"])
    return year_table.round(1)


# Function: bar chart of the least punctual routes (plotly figure, reusable in the Dash dashboard)
# Input: route_table (DataFrame) -> output of aggregate_by_route()
# Output: fig (plotly Figure) -> horizontal bars, one per route, hover = details of the route
def plot_aggregation(route_table):
    data = route_table.sort_values("late_rate")                                    # worst route at the top of the chart
    fig = px.bar(
        data, x="late_rate", y="route", orientation="h",
        color="service", color_discrete_map={"National": "#257de0", "International": "#f47230"},
        text=data["late_rate"].map(lambda v: f"{v:.1f} %"),                        # value written at the end of each bar
        hover_data={"months": True, "trains_ran": ":,", "late15_rate": ":.1f", "cancel_rate": ":.1f",
                    "avg_delay_late": ":.0f", "trip_minutes": ":.0f", "route": False},
        labels={"late_rate": "Late trains at arrival (%)", "route": "", "service": "Service",
                "late15_rate": "> 15 min late (%)", "cancel_rate": "Cancelled (%)",
                "avg_delay_late": "Mean delay of late trains (min)", "trip_minutes": "Trip duration (min)",
                "months": "Months observed", "trains_ran": "Trains that ran"},
        title=f"The {len(data)} least punctual TGV routes (2018-2026, weighted share of late trains)",
    )
    fig.update_traces(textposition="outside", marker_line_width=0)
    fig.update_yaxes(categoryorder="total ascending")                              # keep the ranking even with 2 colours
    fig.update_layout(template="plotly_white", height=480, legend_title_text="Service",
                      xaxis_range=[0, data["late_rate"].max() * 1.15], margin=dict(l=10, r=20, t=60, b=40))
    return fig


# Function: stacked bar chart of the share of each cause in the delays, year by year (plotly figure, reusable in Dash)
# Input: year_table (DataFrame) -> output of aggregate_causes_by_year()
# Output: fig (plotly Figure) -> one stacked bar per year (6 colours = 6 causes, total = 100 %)
def plot_causes_by_year(year_table):
    causes = [c for c in CAUSE_COLORS if c in year_table.columns]
    long = year_table[causes].reset_index().melt(id_vars="year", var_name="cause", value_name="share")   # 1 row per (year, cause)
    long["year"] = long["year"].astype(str)                                        # years as categories on the x axis
    fig = px.bar(long, x="year", y="share", color="cause", color_discrete_map=CAUSE_COLORS,
                 category_orders={"cause": causes},
                 labels={"share": "Share of the delays (%)", "year": "Year", "cause": "Cause"},
                 title="Why are TGV trains late? Share of each cause in the delays, by year")
    fig.update_traces(hovertemplate="%{x} - %{fullData.name}: %{y:.1f} %<extra></extra>", marker_line_width=1,
                      marker_line_color="white")
    fig.update_layout(template="plotly_white", height=480, barmode="stack", yaxis_range=[0, 100],
                      legend=dict(orientation="h", y=-0.2), margin=dict(l=10, r=20, t=60, b=40))
    return fig

# ---------------------------------------------------------------- Query 2: frequent patterns (Apriori)

# Function: turn every route-month into a transaction (a set of "attribute=value" items) and one-hot encode it
# Input: df (DataFrame) -> data with the indicators of add_features()
# Output: transactions (DataFrame of booleans) -> one row per route-month, one column per item (True = the row has this item)
def build_transactions(df):
    paris = df["gare_depart"].str.contains("PARIS") | df["gare_arrivee"].str.contains("PARIS")   # one end of the route is in Paris
    cancel_level = np.where(df["cancel_rate"] >= 2, "High (>=2%)", "Low (<2%)")
    items = pd.DataFrame({
        "Delay": pd.qcut(df["late_rate"], 3, labels=["Low", "Medium", "High"]),   # 3 groups of the same size
        "Season": df["season"],
        "Trip": df["trip_length"],
        "Route type": np.where(paris, "Paris route", "Province route"),
        "Service": df["service"],
        "Main cause": df["main_cause"],
        "Cancellations": cancel_level,
    })
    limits = df["late_rate"].quantile([1 / 3, 2 / 3])
    print(f"Delay classes: Low < {limits.iloc[0]:.1f} % <= Medium < {limits.iloc[1]:.1f} % <= High")
    transactions = pd.get_dummies(items.astype(str), prefix_sep="=").astype(bool)   # one boolean column per item
    print(f"{transactions.shape[0]} transactions, {transactions.shape[1]} different items")
    return transactions


# Function: run Apriori for several minimum supports and measure the number of frequent itemsets and the time (lab 9, exercise 1)
# Input: transactions (DataFrame of booleans) -> output of build_transactions(), supports (list of float) -> values of σ to test
# Output: sensitivity (DataFrame) -> one row per σ: min_support, n_itemsets, time_s
def support_sensitivity(transactions, supports=(0.30, 0.25, 0.20, 0.15, 0.10, 0.07, 0.05, 0.03, 0.02, 0.01)):
    rows = []
    for s in supports:
        start = time.time()
        itemsets = apriori(transactions, min_support=s, use_colnames=True, low_memory=True)
        rows.append({"min_support": s, "n_itemsets": len(itemsets), "time_s": round(time.time() - start, 3)})
    return pd.DataFrame(rows)


# Function: line chart of the number of frequent itemsets for each minimum support (plotly figure)
# Input: sensitivity (DataFrame) -> output of support_sensitivity(), chosen_support (float) -> σ used in the analysis
# Output: fig (plotly Figure) -> number of itemsets (log scale) as a function of σ
def plot_support_sensitivity(sensitivity, chosen_support=0.05):
    fig = px.line(sensitivity, x="min_support", y="n_itemsets", markers=True, log_y=True,
                  hover_data={"time_s": True},
                  labels={"min_support": "Minimum support σ", "n_itemsets": "Number of frequent itemsets (log scale)",
                          "time_s": "Time (s)"},
                  title="Number of frequent itemsets explodes when the minimum support decreases")
    fig.update_traces(line_color="#257de0", line_width=2, marker_size=8)
    fig.add_vline(x=chosen_support, line_dash="dash", line_color="#888888",
                  annotation_text=f"chosen σ = {chosen_support}", annotation_position="top left")
    fig.update_yaxes(tickvals=[10, 30, 100, 300, 1000, 3000])                    # readable ticks on the log scale
    fig.update_layout(template="plotly_white", height=420, xaxis_autorange="reversed")
    return fig


# Function: find the frequent itemsets with Apriori and generate the association rules
# Input: transactions (DataFrame of booleans), min_support (float) -> σ, min_lift (float) -> keep the rules with lift >= min_lift
# Output: itemsets (DataFrame) -> frequent itemsets and their support, rules (DataFrame) -> rules with support, confidence, lift
def mine_frequent_patterns(transactions, min_support=0.05, min_lift=1.1):
    itemsets = apriori(transactions, min_support=min_support, use_colnames=True)        # frequent itemsets
    itemsets["length"] = itemsets["itemsets"].apply(len)                                # number of items in the itemset
    # recent versions of mlxtend need the number of transactions as 2nd parameter (as in lab 9)
    rules = association_rules(itemsets, len(transactions), metric="lift", min_threshold=min_lift)
    rules = rules[["antecedents", "consequents", "support", "confidence", "lift"]]
    rules = rules.sort_values("lift", ascending=False).reset_index(drop=True)
    print(f"σ = {min_support}: {len(itemsets)} frequent itemsets, {len(rules)} rules with lift >= {min_lift}")
    return itemsets, rules


# Function: write an itemset as a readable text (sorted items separated by commas)
# Input: itemset (frozenset) -> for example frozenset({"Season=Summer", "Trip=Short (<2h)"})
# Output: text (str) -> "Season=Summer, Trip=Short (<2h)"
def itemset_to_str(itemset):
    return ", ".join(sorted(itemset))


# Function: keep the non-redundant rules that predict one target item (for example "Delay=High")
# Input: rules (DataFrame) -> output of mine_frequent_patterns(), target (str) -> the consequent we want,
#        top_n (int) -> number of rules returned, margin (float) -> minimum lift gain needed to keep a longer antecedent
# Output: target_rules (DataFrame) -> best rules A -> target, sorted by lift, with readable text columns
def rules_for_target(rules, target="Delay=High", top_n=10, margin=0.05):
    candidates = rules[rules["consequents"] == frozenset({target})]               # only the rules "... -> target"
    candidates = candidates.sort_values(["lift", "support"], ascending=[False, False])
    kept = []
    for _, rule in candidates.iterrows():
        # redundant if a shorter antecedent (subset) with the same consequent already reaches the same lift
        redundant = any(other["antecedents"] < rule["antecedents"] and other["lift"] >= rule["lift"] - margin
                        for _, other in candidates.iterrows())
        if not redundant:
            kept.append(rule)
    target_rules = pd.DataFrame(kept).head(top_n).reset_index(drop=True)
    target_rules.insert(0, "rule", target_rules["antecedents"].apply(itemset_to_str) + "  →  " + target)
    return target_rules.round(3)


# Function: bar chart of the rules (lift on the x axis, one colour and one panel per consequent) - plotly figure reusable in Dash
# Input: target_rules (DataFrame) -> output of rules_for_target(), or several of them put together with pd.concat
#        (for example the rules of "Delay=High" and of "Delay=Low")
# Output: fig (plotly Figure) -> horizontal bars, hover = support, confidence and lift of each rule
def plot_rules(target_rules):
    colors = {"Delay=High": "#ec4647", "Delay=Low": "#00b894", "Delay=Medium": "#257de0"}  # one fixed colour per consequent
    data = target_rules.copy()
    data["consequent"] = data["consequents"].apply(itemset_to_str)
    data["antecedent"] = data["antecedents"].apply(itemset_to_str)
    data = data.sort_values(["consequent", "lift"])
    several = data["consequent"].nunique() > 1                                   # one panel per consequent if needed
    fig = px.bar(data, x="lift", y="antecedent", color="consequent", orientation="h",
                 facet_row="consequent" if several else None, color_discrete_map=colors,
                 text=data["lift"].map(lambda v: f"{v:.2f}"),
                 hover_data={"support": ":.3f", "confidence": ":.2f", "lift": ":.2f", "antecedent": False},
                 labels={"lift": "Lift (1 = independence)", "antecedent": "", "consequent": "Consequent"},
                 title="Association rules: which conditions go with " + " / ".join(data["consequent"].unique()) + "?")
    if several:
        fig.update_yaxes(matches=None, showticklabels=True)                      # each panel keeps its own rule names
        fig.for_each_annotation(lambda a: a.update(text=a.text.split("=", 1)[-1]))   # panel title: "Delay=High"
    fig.add_vline(x=1, line_dash="dash", line_color="#888888")                    # lift = 1: no association
    fig.update_traces(textposition="outside", marker_line_width=0)
    fig.update_layout(template="plotly_white", height=650 if several else 450, showlegend=False,
                      xaxis_range=[0, data["lift"].max() * 1.15], margin=dict(l=10, r=20, t=60, b=40))
    return fig


# Function: Sankey diagram of the rules (antecedent -> consequent, link width = confidence), as in lab 9 exercise 4
# Input: target_rules (DataFrame) -> one or several outputs of rules_for_target() put together with pd.concat
# Output: fig (plotly Figure) -> Sankey diagram, hover = support, confidence and lift
def plot_rules_sankey(target_rules):
    consequent_colors = {"Delay=High": "#ec4647", "Delay=Low": "#00b894"}          # same colours as plot_rules()
    ant = target_rules["antecedents"].apply(itemset_to_str)
    cons = target_rules["consequents"].apply(itemset_to_str)
    nodes = list(dict.fromkeys(list(ant) + list(cons)))                          # every distinct itemset = one node
    source = [nodes.index(a) for a in ant]
    target = [nodes.index(c) for c in cons]
    node_colors = [consequent_colors.get(n, "#9e9e9e") for n in nodes]           # conditions in grey, delay levels in colour
    link_colors = [consequent_colors.get(c, "#9e9e9e") for c in cons]
    link_colors = [f"rgba({int(h[1:3], 16)},{int(h[3:5], 16)},{int(h[5:7], 16)},0.35)" for h in link_colors]  # transparent links
    hover = [f"{a} → {c}<br>support = {s:.3f}<br>confidence = {cf:.2f}<br>lift = {l:.2f}"
             for a, c, s, cf, l in zip(ant, cons, target_rules["support"], target_rules["confidence"], target_rules["lift"])]
    fig = go.Figure(go.Sankey(
        node=dict(label=nodes, color=node_colors, pad=15, thickness=18, line=dict(color="white", width=0.5)),
        link=dict(source=source, target=target, value=target_rules["confidence"].tolist(),
                  color=link_colors,
                  customdata=hover, hovertemplate="%{customdata}<extra></extra>"),
    ))
    fig.update_layout(title_text="Association rules as a flow (link width = confidence)", font_size=12, height=550)
    return fig
