# =============================================================================
# Task 2 - Queries 1 and 2: aggregation (groupby) + frequent patterns (Apriori)        Owner: Paul CALONNE
# =============================================================================
# SKELETON written by Clément: keep the function names, inputs and outputs (main() calls them),
# replace each body marked "TODO (Paul)". Your code from parts/p02_aggregation.py and
# parts/p03_patterns.py fits here almost as it is. Every plot function RETURNS a plotly figure
# (no fig.show()): the same figure goes into the notebook and into the dashboard.
# Columns available after add_features(): late_rate, cancel_rate, late15_rate, year, month, season,
# route, main_cause, trip_length (+ the raw columns: service, gare_depart, gare_arrivee, nb_train_prevu, ...)
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from mlxtend.frequent_patterns import apriori, association_rules
from task3_functions.function1 import make_placeholder_figure


# ---------------------------------------------------------------- Query 1: aggregation

# Function: compute the punctuality of every route over the whole period and keep the least punctual ones
# Input: df (DataFrame) -> data after add_features(), top_n (int) -> number of routes to return,
#        min_months (int) -> ignore the routes with fewer months of data than this
# Output: route_table (DataFrame) -> one row per route, sorted from the highest to the lowest late_rate (top_n rows)

def aggregate_by_route(df, top_n=10, min_months=24):
    route_table = None                  # TODO (Paul): groupby("route"), weighted late_rate, keep top_n
    return route_table


# Function: compute, for each year, the global late_rate and the share of each cause in the delays
# Input: df (DataFrame) -> data after add_features()
# Output: year_table (DataFrame) -> one row per year: late_rate (%) + one column per cause (share of the delays, %)

def aggregate_causes_by_year(df):
    year_table = None                   # TODO (Paul)
    return year_table


# Function: bar chart of the least punctual routes
# Input: route_table (DataFrame) -> output of aggregate_by_route()
# Output: fig (plotly Figure) -> horizontal bars, one per route

def plot_aggregation(route_table):
    if route_table is None:             # TODO (Paul): remove this placeholder once the function is written
        return make_placeholder_figure("Least punctual TGV routes", "Waiting for Paul's query")
    fig = go.Figure()                   # TODO (Paul)
    return fig


# Function: stacked bar chart of the share of each cause in the delays, year by year
# Input: year_table (DataFrame) -> output of aggregate_causes_by_year()
# Output: fig (plotly Figure) -> one stacked bar per year (one colour per cause, total = 100 %)

def plot_causes_by_year(year_table):
    if year_table is None:              # TODO (Paul): remove this placeholder once the function is written
        return make_placeholder_figure("Causes of delays per year", "Waiting for Paul's query")
    fig = go.Figure()                   # TODO (Paul)
    return fig


# ---------------------------------------------------------------- Query 2: frequent patterns (Apriori)

# Function: turn every route-month into a transaction (a set of "attribute=value" items) and one-hot encode it
# Input: df (DataFrame) -> data after add_features()
# Output: transactions (DataFrame of booleans) -> one row per route-month, one column per item

def build_transactions(df):
    transactions = None                 # TODO (Paul)
    return transactions


# Function: find the frequent itemsets with Apriori and generate the association rules
# Input: transactions (DataFrame of booleans), min_support (float) -> sigma, min_lift (float) -> keep rules with lift >= min_lift
# Output: itemsets (DataFrame) -> frequent itemsets and their support, rules (DataFrame) -> rules with support, confidence, lift

def mine_frequent_patterns(transactions, min_support=0.05, min_lift=1.1):
    itemsets, rules = None, None        # TODO (Paul): apriori(...) then association_rules(...)
    return itemsets, rules


# Function: keep the best non-redundant rules that predict one target item (for example "Delay=High")
# Input: rules (DataFrame) -> output of mine_frequent_patterns(), target (str) -> wanted consequent, top_n (int)
# Output: target_rules (DataFrame) -> best rules A -> target, sorted by lift, with readable text columns

def rules_for_target(rules, target="Delay=High", top_n=10):
    target_rules = None                 # TODO (Paul)
    return target_rules


# Function: bar chart of the rules (lift on the x axis)
# Input: target_rules (DataFrame) -> output of rules_for_target()
# Output: fig (plotly Figure) -> horizontal bars, hover = support, confidence and lift of each rule

def plot_rules(target_rules):
    if target_rules is None:            # TODO (Paul): remove this placeholder once the function is written
        return make_placeholder_figure("Association rules (Apriori)", "Waiting for Paul's query")
    fig = go.Figure()                   # TODO (Paul)
    return fig
