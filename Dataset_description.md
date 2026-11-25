# Programming in datascience - Final Project

## 1. Selection - What is this dataset about?

 Every month, SNCF and the French transport quality authority (AQST) publish the punctuality of each
 **TGV route** (for example *Paris Lyon → Marseille St Charles*). **One row = one route during one month.**

 | Dimension | Columns | Meaning |
 |---|---|---|
 | **Temporal** (when) | `date` | month of the measure (January 2018 → today) |
 | **Spatial** (where) | `gare_depart`, `gare_arrivee` | departure and arrival stations (GPS positions added from the *Gares de voyageurs* dataset) |
 | **Analytical** (what) | `nb_train_prevu`, `nb_annulation`, `nb_train_retard_arrivee`, `retard_moyen_arrivee`, `nb_train_retard_sup_15/30/60`, `prct_cause_*`, ... | how many trains were planned, cancelled, late, by how many minutes, and **why** they were late |

 A train is counted as *late at arrival* when it arrives after the AQST threshold, which depends on the journey length
 (5 min for trips under 1h30, 10 min between 1h30 and 3h, 15 min above 3h).
 The six `prct_cause_*` columns split the late trains between six causes (external factors such as weather or people on the
 tracks, rail infrastructure, traffic management, rolling stock, station management and passenger handling). They add up to about 100 %.

 This dataset is **multidimensional**: it tells us *when* (month), *where* (stations and routes) and *what happened*
 (delays and their causes). This lets us answer the questions of this project: which routes are the worst,
 which conditions go together with delays, how punctuality will evolve, and whether some regions are less punctual.

## Dataset description

The dataset `regularite-mensuelle-tgv-aqst.csv` contains monthly 
statistics about the regularity and punctuality of TGV trains in France.

It is based on data published by SNCF and describes the quality of 
TGV services over time. It includes information about train routes, 
the number of scheduled and cancelled trains, the number of delayed 
trains, and punctuality or regularity indicators.

The dataset can be used to analyse the evolution of TGV service 
reliability, compare routes, identify periods with higher levels 
of disruption, and investigate factors affecting train punctuality.

The data is structured as a table, where each row represents a 
monthly observation for a given TGV route.

## General dataset information

We first examine the general structure of the dataset, including 
the number of observations, the number of variables and their 
respective data types.

`explore_data` shows what the project asks for:
- the **number of rows and columns** (`df.shape`),
- the **data type** of each column (`int64` = integer, `float64` = decimal number, `object` = text),
- the **number and share of missing values** per column,
- the **range of values** of each variable: min / max for numbers and dates, number of distinct values and examples for text.
- the **statistical description** (`describe()`): mean, standard deviation, min, max and quartiles of each numerical
  variable, and number of distinct values / most frequent value of each text variable.
  *Count* = number of non-missing values, *mean* = average, *std* = how spread the values are around the mean,
  *25% / 50% / 75%* = quartiles (50% is the median: half of the rows are below this value).

## Missing values analysis

We analyse the completeness of the dataset by counting the 
number of missing values in each column.

This step is important because missing values can affect 
statistical analyses and machine learning models.

### Cleaning - Decisions and why we take them

 | # | Decision | Why |
 |---|---|---|
 | 1 | **Drop the 3 comment columns** (`commentaire_annulation`, `commentaire_retards_depart`, `commentaires_retard_arrivee`) | Free text, almost always empty (see the missing-value table), and none of our methods uses text. |
 | 2 | **Drop `retard_moyen_trains_retard_sup15`** | We do not use it, and we cannot trust it: in 16.5 % of the rows it holds exactly the same value as `retard_moyen_tous_trains_arrivee` (the mean delay of trains more than 15 min late cannot equal the mean delay of all trains), and it has negative values. The source says it is only filled "if the route competes with flights". |
 | 3 | **Convert `date` to a real date** (`datetime`, first day of the month) | Needed to sort, group by year/month and forecast. Unreadable dates become `NaT` and the row is removed. |
 | 4 | **Remove exact duplicated rows** | The same route/month counted twice would bias every sum and mean. |
 | 5 | **Remove rows where no train actually ran** (`nb_train_prevu - nb_annulation <= 0`) or where counts are missing | The share of late trains would be a division by zero. This happens mainly during the COVID-19 lockdown (spring 2020) and big strikes. |
 | 6 | **Remove impossible rows**: negative counts, more late trains than trains that ran, more trains ">15 min late" than late trains, negative mean delay of late trains, trip duration of 0 min | Data entry errors: these values cannot exist in reality. |
 | 6b | **Replace average delays of all trains below -15 min by NaN** | A slightly negative average is possible (trains a little early), but an average of 15+ minutes early is impossible. We keep the row because its other columns are fine. |
 | 7 | **Replace missing cause percentages by 0** | When no train is late, SNCF leaves the causes empty: 0 % for every cause is the correct meaning. |
 | 8 | **Clip cause percentages to [0, 100]** | A percentage cannot be outside this range (rounding errors). |

 The function prints how many rows each step removes, so every decision can be checked.

## Statistical description

We use descriptive statistics to understand the distribution 
and range of the variables.

For numerical variables, we examine:
- Count: number of non-missing observations.
- Mean: average value.
- Standard deviation: dispersion of values.
- Minimum and maximum: range of values.
- Quartiles: distribution of observations.

For categorical variables, we examine the number of unique 
values and their most frequent occurrences.