### Query 1 - Aggregation - Which routes are the least punctual, and why are trains late each year?

We answer two questions with `groupby` (split the rows into groups, apply a calculation to each group, combine the results):
1. **Which TGV routes have the highest share of late trains?** → group the rows by `route`.
2. **How does the share of each delay cause change from one year to the next?** → group the rows by `year`.

**Indicator 1 - `late_rate` of a route over the whole period (%)**
- *What it represents:* out of 100 trains that ran on this route between 2018 and 2026, how many arrived late.
- *How it is calculated:* `sum(late trains) / sum(trains that ran) × 100`, over all the months of the route.
  We add the trains first and divide after (a **weighted** average). We do **not** take the mean of the monthly `late_rate`
  values, because a month with 20 trains would then count as much as a month with 500 trains.
- *How to interpret it:* the higher, the worse. It can be compared between routes of different sizes.
- We only keep routes observed for at least **24 months**, so that a new route with a few bad months does not end up at the top by chance.

**Other columns of the route table:** `months` (number of months observed), `trains_ran`, `late_trains`,
`late15_rate` (% of trains more than 15 min late = serious delays), `cancel_rate` (% of planned trains cancelled),
`avg_delay_late` (mean delay of the late trains, in minutes, averaged over the months) and `trip_minutes` (average trip duration).

**Indicator 2 - share of each cause in the delays of a year (%)**
- *What it represents:* out of 100 late trains in a year, how many were late because of each of the 6 causes.
- *How it is calculated:* for each row, `prct_retard_X × late trains / 100` gives the number of late trains due to cause X.
  We sum these numbers by year, then divide by the total of the 6 causes of that year (so the 6 shares add up to 100 %).
  Again, a big route weighs more than a small one.
- *How to interpret it:* if the share of "Infrastructure" goes up, a bigger part of the delays comes from the tracks and signals
  (SNCF Réseau), not from the trains themselves.


**What we observe on our data** (12,758 clean route-months, 130 routes, 123 of them observed at least 24 months)
- Over the whole period, **14.7 % of the TGV trains arrived late** (all routes together, weighted).
- The least punctual route is **Italie → Paris Lyon (33.1 % late)**, an international route that crosses the Alps, followed by
  **Chambéry → Paris Lyon (27.4 %)**, **Lyon Part-Dieu → Lille (26.6 %)** and **Mâcon Loché → Paris Lyon (26.4 %)**.
- **Lyon Part-Dieu is the departure of 3 of the 10 worst routes** (to Lille, Marne-la-Vallée and Marseille; Lyon → Montpellier is 11th),
  and 3 others arrive at Paris Lyon station. These routes
  use the busy South-East high-speed line and the Lyon junction, where a small incident delays many trains.
- The short northern routes **Douai → Paris Nord** and **Arras → Paris Nord (22 %)** are often late, but their share of trains
  more than 15 min late is low (7-8 %): many small delays, few big ones. On long routes like *Marseille → Lille*, almost every late train is more than 15 min late.
- At the other end, *Paris Est → Nancy* and *Paris Lyon → Lyon Part-Dieu* have only **about 8 % of late trains**.
- **By year:** the share of late trains was 17.8 % in 2018 (long SNCF strike), went down to 11.3 % in 2021 (less traffic after COVID),
  then went back up to 15.1 % in 2025 and 18.7 % in 2026 (January to September only).
- **Causes:** until 2020, external causes (weather, objects or people on the tracks) and infrastructure were the two main causes
  (about 25 % each; infrastructure reached 30 % in 2020). Since 2022, **traffic management** is the first or second cause (22-25 %).
  **Passenger management** jumped to 15.7 % in 2021 (health checks, boarding rules during COVID) then went back down.
  2026 looks very different (external causes 29.8 %, station management 19.1 %, infrastructure only 10.8 %): the year is incomplete
  and this sudden change may also come from a change in how SNCF records the causes, so we do not draw conclusions from it.

---

### Query 2 - Frequent patterns - Which conditions often go together with a high delay rate?

**Idea (same method as lab 9).** In a supermarket, a *transaction* is a basket of products and Apriori finds the products that are
often bought together. Here, **one transaction = one route during one month** (one row of the clean data), and the *items* of
the transaction describe this route-month:

| Attribute | Items (`attribute=value`) | How it is built |
|---|---|---|
| `Delay` | `Low`, `Medium`, `High` | `late_rate` cut into 3 groups of the same size (tertiles): Low < 10.7 %, Medium 10.7-16.5 %, High > 16.5 % |
| `Season` | `Winter`, `Spring`, `Summer`, `Autumn` | from the month (column `season`) |
| `Trip` | `Short (<2h)`, `Medium (2h-3h30)`, `Long (>3h30)` | from the average trip duration (column `trip_length`) |
| `Route type` | `Paris route`, `Province route` | Paris route = the departure or the arrival is a Paris station; otherwise the route links two other cities |
| `Service` | `National`, `International` | column `service` |
| `Main cause` | the 6 causes or `No delay` | the cause with the highest % this month (column `main_cause`) |
| `Cancellations` | `Low (<2%)`, `High (>=2%)` | `cancel_rate` below or above 2 % (about 2/3 of the route-months are below) |

Apriori needs items, not numbers: that is why the continuous variables (`late_rate`, trip duration, `cancel_rate`) are cut into classes.
We use tertiles for `Delay` so that each delay level has a support of exactly 1/3 and can be compared fairly.
Then `pd.get_dummies` turns the table into a **boolean matrix** (one column per item, `True` if the route-month has this item),
which is the format required by `mlxtend`.

**The three measures of a rule A → B** (for example `{Season=Summer} → {Delay=High}`):
- **support** = share of the route-months that contain A **and** B. *Interpretation:* how often the rule applies (0.10 = 10 % of the rows).
- **confidence** = support(A ∪ B) / support(A). *Interpretation:* when A is true, how often B is also true (estimated probability of B knowing A).
- **lift** = confidence / support(B) = support(A ∪ B) / (support(A) × support(B)).
  *Interpretation:* how much A increases the chance of B compared to a random route-month.
  lift = 1 → A and B are independent (the rule tells nothing); lift > 1 → A and B go together; lift < 1 → A makes B less likely.
  Since support(`Delay=High`) = 1/3, a rule A → `Delay=High` with lift 1.5 means that **half** of the route-months with A are highly delayed
  instead of one third.

**Choice of the minimum support.** As in lab 9, we first run Apriori for several values of σ and count the frequent itemsets.
We keep **σ = 0.05** (an itemset must appear in at least 5 % of the route-months, i.e. about 640 rows): low enough to see combinations
of 2-3 conditions, high enough to avoid rare coincidences. We keep rules with **lift ≥ 1.1** (at least 10 % above independence).

**Redundant rules.** If `{Province route} → {Delay=High}` has lift 1.53, the rule `{Province route, National} → {Delay=High}` will have
almost the same lift: the extra item adds nothing. We remove a rule when a rule with a smaller antecedent (a subset) and the same
consequent has a lift at least as high (minus a 0.05 margin), so that only the informative rules are shown.


**What we observe on our data** (12,758 transactions, 23 items, σ = 0.05)
- **Choice of σ:** the number of frequent itemsets grows very fast when σ decreases (18 itemsets at σ = 0.3, 167 at σ = 0.1, 532 at σ = 0.05 and
  2,664 at σ = 0.01: almost a straight line on the log scale, i.e. an **exponential** growth, as in lab 9).
  This comes from the Apriori property: every subset of a frequent itemset is frequent, so when more single items pass σ,
  many more combinations of them pass too.
- **Routes that do not go through Paris are much more often late:** `{Province route} → {Delay=High}` has a confidence of 0.51 and a
  **lift of 1.53**: 51 % of these route-months are in the most delayed third, instead of 33 % on average. These routes (for example Lyon → Lille,
  Marseille → Lille) cross several lines and junctions, so they collect the incidents of every line they use.
- **Traffic management goes with high delays:** `{Main cause=Traffic management} → {Delay=High}` (lift 1.44), and even more on short trips
  `{Trip=Short, Main cause=Traffic management} → {Delay=High}` (lift 1.51). When the network is saturated, the trains wait for each other.
- **Summer is the worst season:** `{Season=Summer} → {Delay=High}` (support 0.11, confidence 0.44, lift 1.32): heat, works on the tracks and
  full trains in the holidays.
- **Cancellations and delays come together:** `{Cancellations=High (>=2%)} → {Delay=High}` (lift 1.14): a disrupted month
  (strike, incident, bad weather) gives both cancelled trains and late trains.
- **Spring on Paris routes is the most punctual combination:** `{Paris route, Season=Spring} → {Delay=Low}` (lift 1.38), and when
  **rolling stock** is the main cause, delays tend to stay low (`{Paris route, Main cause=Rolling stock} → {Delay=Low}`, lift 1.26).
- The lifts stay moderate (1.1 to 1.6): no single condition explains the delays alone, but these rules show **where and when** to look first.
  Note that the rules show associations, not causes: they do not prove that summer *causes* the delays.
