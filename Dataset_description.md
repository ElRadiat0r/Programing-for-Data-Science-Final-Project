# Programming in datascience - Final Project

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

## Missing values analysis

We analyse the completeness of the dataset by counting the 
number of missing values in each column.

This step is important because missing values can affect 
statistical analyses and machine learning models.

### Removal of columns with missing values

The three columns "Commentaire annulations", 
"Commentaire retards au départ" and 
"Commentaire retards à l'arrivée" were removed from the dataset.

These variables contained between 94.6% and 100% missing values.
Keeping them would provide very little useful information and 
could complicate further data analysis.

The remaining columns are retained for the next steps of the project.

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